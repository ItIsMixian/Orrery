-- A profile attaches to an immutable Git object and a particular model.
SET search_path = orrery, public;
CREATE TABLE commit_profile (
    commit_sha char(40) NOT NULL,
    model_id text NOT NULL,
    cluster_id integer NOT NULL,
    label text NOT NULL,
    counts jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (commit_sha, model_id)
);
CREATE VIEW technical_inbox AS
SELECT t.readable_code, t.title, d.task_id, d.scope_rev_no, d.version_no, d.commit_sha
FROM task t
JOIN delivery_version d USING (task_id)
JOIN v_latest_candidate lc USING (task_id, version_no, scope_rev_no)
JOIN v_current_scope cs USING (task_id, scope_rev_no)
JOIN v_task_ready ready USING (task_id, scope_rev_no)
JOIN scope_acceptance_kind k USING (task_id, scope_rev_no)
WHERE ready.ready AND k.kind = 'technical'
  AND (SELECT result FROM test_run r WHERE r.task_id=d.task_id
       AND r.version_no=d.version_no ORDER BY test_no DESC LIMIT 1) = 'pass'
  AND NOT EXISTS (SELECT 1 FROM v_current_verdict v WHERE v.task_id=d.task_id
                  AND v.version_no=d.version_no AND v.kind='technical');
