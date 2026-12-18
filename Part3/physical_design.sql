-- The review queue only probes passing results for an exact delivery version.
CREATE INDEX test_run_passing_version_idx
    ON orrery.test_run (task_id, version_no)
    WHERE result = 'pass';

-- Look up a delivery from the commit ID stored in the Git extract.
CREATE INDEX delivery_version_commit_idx
    ON orrery.delivery_version (commit_sha);

ANALYZE orrery.test_run;
ANALYZE orrery.delivery_version;
