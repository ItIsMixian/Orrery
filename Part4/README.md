# Orrery engineering activity and delivery review

Use Python 3.13, Git and PostgreSQL 16 with btree_gist. Put initdb, pg_ctl and psql on PATH. Run as an ordinary user from this folder, using a fresh virtual environment.

    python -m pip install -r requirements.txt
    python scenario.py --check
    python scenario.py

Open http://127.0.0.1:5195/ once Flask starts. Stop with Ctrl+C. The first command after installation tests training on two successive synthetic Git snapshots and skips the unchanged third scan. The check then exercises the Flask routes against PostgreSQL. It assigns a backlog item, rejects a stale edit and a blocked review, accepts A, checks that B1 receives a profile, and sends B1 back for changes. A duplicate approval must fail. These checks run synchronously for repeatability. The last command creates a disposable Git repository and an isolated PostgreSQL cluster. All sample identities, assignments, tests, documents, sessions and Git commits in this mode are synthetic. The bundled Part III model is fitted on project features. Only load trusted model files.

## Walkthrough

1. Activity shows session usage and project-wide Git clusters separately. Pick an agent or day, select a session and add an investigation. Save to Backlog to keep it unassigned, then edit it to assign an agent. Assignments update the database only.
2. Graph shows A blocking B1. Review A, inspect the diff and accept the version. Return to Graph to see the dependency clear. Inspect B1 for a failed test followed by a pass. Request changes and look in Reviewed.
3. Models lists the baseline and validated replacement. Refresh checks Git. A change of HEAD triggers a new fit, while an unchanged revision only scores outstanding work. The automatic check runs every minute after the prior check finishes.
4. Authorizations, tests and reviews are scenario data. Verify separates scope, delivery, tests and acceptance. Missing evidence stays unknown. The public example excludes private project records.

## Local measurement mode

To collect only from a repository you control, use collect.py with --repo REPO --codex CODEX_HOME --claude PROJECT_LOG_DIR --out PRIVATE_CSV. Both log options are optional. Codex uses the local state_5.sqlite thread index in read-only mode and matches the exact checkout. Claude uses only top-level project JSONL files. Regenerate the snapshot and restart to include new log events. Do not publish the export. Set ORRERY_USAGE to its absolute path and run python app.py REPO. Use a trusted local Git repository with at least five recent non-merge commits and a mixture of code and docs. This mode displays local Git subjects and diffs on loopback. It is for a single operator, without external authentication. The latest five non-merge commits seed the demonstration. The session data does not identify the authors of those changes.

The collector deduplicates provider message and tool IDs across files. For older Codex files lacking response records it uses nondecreasing token counter differences. Shared events count once, assigned to the first file encountered. Five-minute bins record activity, not labor hours. Input and cache conventions differ by provider. A completed assignment is not an accepted version.

## Database checks

Run python verify.py REPO for the transaction and stale-review tests with two nonempty non-merge commits. The app uses SQLAlchemy ORM for reviews and coverage in one transaction. The queue consults the latest test and scope dependencies. The physical design includes a commit index and a partial index for passing-test probes. A latest-result check must still consider failed tests. All demo changes reset when the server restarts.

## Commit follow-up

In Activity, select November 11 in the synthetic example. Click View recap. Open Follow up on this day after the model has trained. Choose Check early task visibility and ask whether dependencies are current when a new task appears. Keep or override the suggested owner. Save the record, select Inconclusive and enter the missing evidence. Reopen Follow up on this day and expand Recorded outcomes to check the model revision and decision. The recap displays the finding on that date. Weekly groups the results by Monday. Select a day to return to its investigation list.

The activity date narrows a search. It does not identify an author or attribute the full daily token volume to that commit. The course application groups both Git history and activity by UTC date. A result records a finding for this run only. It cannot dispatch a worker or approve a delivery.

## Development effort and changes

In Recap, select a day or week. The comparison uses the active K-means labels from PostgreSQL. It counts each commit once, shows additions plus deletions and compares each change with the median for its own group. Open either profile to inspect its commits. Inspect change preselects a revision for follow-up. Code changes with unresolved questions take priority, then larger unchecked changes. This is a transparent review rule, not a learned quality score.

The private deployment can also show verified dispatch usage for an entire scope alongside commits that touched that scope's validation record. The public walkthrough does not include these private records. A scope can mix both profiles, so no per-commit or per-profile token cost is inferred.
