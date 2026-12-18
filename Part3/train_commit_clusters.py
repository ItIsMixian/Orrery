"""Train a review-triage clustering model from the Part II Git lake extract."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commits_csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    commits = pd.read_csv(args.commits_csv)
    commits["committed_at"] = pd.to_datetime(commits["committed_at"], utc=True)
    commits = commits.sort_values(["committed_at", "commit_sha"]).reset_index(drop=True)
    counts = ["files_changed", "lines_added", "lines_removed",
              "code_files", "doc_files", "test_files"]
    if commits[counts].isna().any().any() or (commits[counts] < 0).any().any():
        raise ValueError("Commit counts must be complete and nonnegative")
    features = np.log1p(commits[counts[:3]]).add_prefix("log1p_")
    denominator = commits["files_changed"].clip(lower=1)
    for name in counts[3:]:
        features[f"{name}_share"] = commits[name] / denominator

    cutoff = commits["committed_at"].iloc[int(len(commits) * 0.8)]
    earlier = commits["committed_at"] < cutoff
    train, holdout = features.loc[earlier], features.loc[~earlier]
    candidates = {}
    trained = {}
    for k in range(2, 6):
        model = make_pipeline(StandardScaler(), KMeans(n_clusters=k, n_init=20, random_state=42))
        model.fit(train)
        labels = model.predict(train)
        candidates[k] = float(silhouette_score(model[0].transform(train), labels))
        trained[k] = model
    best = max(candidates, key=candidates.get)
    model = trained[best]
    holdout_labels = model.predict(holdout)
    holdout_score = None
    if 1 < len(np.unique(holdout_labels)) < len(holdout):
        holdout_score = float(silhouette_score(model[0].transform(holdout), holdout_labels))

    assignments = commits[counts].copy()
    assignments.insert(0, "cluster", model.predict(features))
    assignments.insert(1, "split", np.where(earlier, "train", "holdout"))
    summaries = []
    for cluster, rows in assignments.groupby("cluster", sort=True):
        summary = dict(cluster=int(cluster), commits=len(rows),
                       holdout_commits=int((rows["split"] == "holdout").sum()))
        summary.update({f"median_{name}": float(rows[name].median()) for name in counts})
        summaries.append(summary)
    aggregate = pd.DataFrame(summaries)
    aggregate.to_csv(args.output_dir / "cluster_profiles.csv", index=False)

    report = {
        "objective": "Group commits by size and file mix to support manual review triage.",
        "limitation": "Clusters describe commits; they have not been validated as rework risk.",
        "sklearn_version": sklearn.__version__,
        "features": list(features.columns),
        "commits": len(commits),
        "train_commits": len(train),
        "holdout_commits": len(holdout),
        "holdout_start_utc": cutoff.isoformat(),
        "candidate_train_silhouettes": candidates,
        "selected_k": best,
        "holdout_silhouette": holdout_score,
        "clusters": summaries,
    }
    joblib.dump(model, args.output_dir / "commit_cluster_model.joblib")
    saved = joblib.load(args.output_dir / "commit_cluster_model.joblib")
    np.testing.assert_array_equal(saved.predict(holdout), holdout_labels)
    (args.output_dir / "training_results.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
