"""Train a candidate on a pinned Git snapshot and publish after scoring."""
from datetime import datetime, timezone
from pathlib import Path
import subprocess
from threading import Lock, Thread
import time
import logging
import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import workflow as wf


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True,
                                   encoding="utf-8", timeout=15).strip()


class Monitor:
    def __init__(self, repo):
        self.repo = repo
        self.lock = Lock()
        self.busy = Lock()
        self.active = (wf.MODEL_ID, joblib.load(wf.MODEL), pd.read_csv(wf.PROFILES).set_index("cluster"))
        self.history = [dict(id=wf.MODEL_ID, source="Part III", total=1793, score=None, at=None)]
        self.error = None
        self.head = None
        self.checked = None

    def sync(self, revision="HEAD"):
        if not self.busy.acquire(blocking=False):
            return
        try:
            head = git(self.repo, "rev-parse", "--verify", revision+"^{commit}")
            if head == self.head:
                wf.refresh(self.repo, *self.active)
            else:
                counts = wf.git_counts(self.repo, [head], history=True)
                frame = pd.DataFrame.from_dict(counts, orient="index").sort_index()
                x = wf.features(frame)
                if len(frame) < 10 or len(x.drop_duplicates()) < 2:
                    raise ValueError("Insufficient distinct Git data")
                candidate = make_pipeline(StandardScaler(), KMeans(n_clusters=2, n_init=20, random_state=42))
                groups = candidate.fit_predict(x)
                score = silhouette_score(candidate[0].transform(x), groups,
                                         sample_size=min(2500, len(x)), random_state=42)
                centers = frame.groupby(groups).median().add_prefix("median_")
                if score <= 0 or (centers.median_code_files > 0).sum() != 1:
                    raise ValueError("Candidate groups cannot be mapped to the two review profiles")
                model_id = "git-v1-"+head
                if git(self.repo,"rev-parse",revision+"^{commit}") != head:
                    return
                wf.refresh(self.repo, model_id, candidate, centers)
                from activity import publish
                publish(self.repo, head, model_id, frame, groups, centers)
                record = dict(id=model_id, source=head, total=len(frame), score=round(score,3),
                              at=datetime.now(timezone.utc).isoformat())
                with self.lock:
                    self.active = (model_id, candidate, centers)
                    self.head = head
                    self.history.append(record)
            self.error = None
        except Exception:
            logging.exception("Git refresh failed")
            self.error = "Refresh failed. The previous model is still active."
        finally:
            self.checked = datetime.now(timezone.utc).isoformat()
            self.busy.release()

    def start(self):
        def watch():
            while True:
                self.sync()
                time.sleep(60)
        Thread(target=watch, daemon=True).start()
