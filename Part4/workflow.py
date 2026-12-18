"""Orrery course review workflow. PostgreSQL connection via standard PG variables."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
from uuid import UUID, uuid4

import joblib
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text, Table, MetaData
from sqlalchemy.orm import Session, registry
from sqlalchemy.dialects.postgresql import insert

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "commit_cluster_model.joblib"
PROFILES = ROOT / "cluster_profiles.csv"
MODEL_ID = sha256(MODEL.read_bytes() + PROFILES.read_bytes()).hexdigest()
engine = create_engine("postgresql+psycopg://", connect_args={
    "options": "-c search_path=orrery,public -c lock_timeout=5000", "connect_timeout": 5})
metadata = MetaData(schema="orrery")
mapper = registry(metadata=metadata)


def reflect(name):
    return Table(name, metadata, autoload_with=engine, resolve_fks=True)


class Review:
    pass


class Coverage:
    pass


mapper.map_imperatively(Review, reflect("review"))
mapper.map_imperatively(Coverage, reflect("review_coverage"))
profiles = reflect("commit_profile")


def pending(model_id=MODEL_ID):
    with Session(engine) as db:
        rows = db.execute(text("""
            SELECT i.*, p.label, p.counts
            FROM technical_inbox i
            LEFT JOIN commit_profile p ON p.commit_sha=i.commit_sha AND p.model_id=:model
            ORDER BY i.readable_code, i.task_id
        """), {"model": model_id})
        return [dict(row) for row in rows.mappings()]


def git_counts(repo, commits, *, history=False, files=None):
    if any(not re.fullmatch('[0-9a-f]{40}', oid) for oid in commits):
        raise ValueError("Invalid Git object ID")
    if history:
        if len(commits) != 1:
            raise ValueError("Expected one revision for history extraction")
        command = ["git", "-C", str(repo), "log", "--no-merges", "--numstat",
                   "--format=@%H", commits[0], "--"]
    else:
        command = ["git", "-C", str(repo), "log", "--no-walk=unsorted", "--no-merges",
                   "--numstat", "--format=@%H", "--stdin"]
    result = subprocess.run(
        command,
        input="\n".join(commits)+"\n", text=True, capture_output=True,
        encoding="utf-8", errors="replace", check=True)
    rows = {}
    for line in result.stdout.splitlines():
        if line.startswith("@"):
            row = dict(files_changed=0, lines_added=0, lines_removed=0,
                       code_files=0, doc_files=0, test_files=0)
            oid = line[1:]
            rows[oid] = row
            if files is not None:
                files[oid] = []
        elif line.strip():
            added, removed, path = line.split("\t", 2)
            if files is not None:
                files[oid].append(dict(path=path, added=added, removed=removed))
            row["files_changed"] += 1
            row["lines_added"] += int(added) if added.isdigit() else 0
            row["lines_removed"] += int(removed) if removed.isdigit() else 0
            if re.search(r"^(docs/|AGENTS\.md|README)", path):
                row["doc_files"] += 1
            elif re.search(r"^tests?/|/tests?/|_test\.|test_", path):
                row["test_files"] += 1
            else:
                row["code_files"] += 1
    if not history and set(rows) != set(commits):
        raise ValueError("Missing commit or unsupported merge in review batch")
    return rows


def features(frame):
    size = ["files_changed", "lines_added", "lines_removed"]
    x = np.log1p(frame[size]).add_prefix("log1p_")
    for key in ["code_files", "doc_files", "test_files"]:
        x[key+"_share"] = frame[key] / frame.files_changed.clip(lower=1)
    return x


def refresh(repo, model_id=MODEL_ID, model=None, centers=None):
    commits = sorted({r["commit_sha"] for r in pending(model_id) if r["label"] is None})
    if not commits:
        return 0
    changes = git_counts(repo, commits)
    frame = pd.DataFrame.from_dict(changes, orient="index")
    x = features(frame)
    if model is None:
        model = joblib.load(MODEL)
        centers = pd.read_csv(PROFILES).set_index("cluster")
    records = []
    for oid, group in zip(x.index, model.predict(x)):
        label = ("Documentation-heavy changes" if centers.loc[group, "median_code_files"] == 0
                 else "Code and test changes")
        records.append(dict(commit_sha=oid, model_id=model_id, cluster_id=int(group),
                            label=label, counts=changes[oid]))
    with Session(engine) as db, db.begin():
        stmt = insert(profiles).values(records).on_conflict_do_nothing()
        return len(db.scalars(stmt.returning(profiles.c.commit_sha)).all())


def decide(task, scope, version, commit, reviewer, verdict, note):
    if verdict not in {"accepted", "needs_rework", "rejected"}:
        raise ValueError("Unsupported verdict")
    key = dict(task=task, scope=scope, version=version, commit=commit, reviewer=reviewer)
    review_id = uuid4()
    with Session(engine) as db, db.begin():
        db.execute(text("SELECT task_id FROM task WHERE task_id=:task FOR UPDATE"), key)
        eligible = db.scalar(text("""
            SELECT 1 FROM technical_inbox
            WHERE task_id=:task AND scope_rev_no=:scope AND version_no=:version
              AND commit_sha=CAST(:commit AS text) AND length(:commit)=40
              AND EXISTS (SELECT 1 FROM human WHERE participant_id=:reviewer)
        """), key)
        if not eligible:
            raise ValueError("Refresh the queue and check the reviewer and delivery identity")
        db.add(Review(review_id=review_id, reviewer_id=reviewer, recorded_by=reviewer, kind="technical",
                      reviewed_at=text("clock_timestamp()"), summary=note))
        db.flush()
        db.add(Coverage(review_id=review_id, task_id=task, version_no=version,
                        kind="technical", recorded_by=reviewer, verdict=verdict))
    return review_id


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    commands.add_parser("queue")
    commands.add_parser("refresh").add_argument("repo", type=Path)
    review = commands.add_parser("review")
    review.add_argument("task", type=UUID)
    review.add_argument("scope", type=int)
    review.add_argument("version", type=int)
    review.add_argument("commit")
    review.add_argument("reviewer", type=UUID)
    review.add_argument("verdict", choices=["accepted", "needs_rework", "rejected"])
    review.add_argument("--note", default="")
    args = vars(cli.parse_args())
    action = args.pop("action")
    if action == "review":
        print(decide(**args))
    else:
        if action == "refresh":
            refresh(args["repo"])
        print(json.dumps(pending(), default=str, indent=2))

