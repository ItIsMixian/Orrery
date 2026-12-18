-- Execute only on a disposable database after the schema and scenario_test.sql.
-- All extra rows and benchmark indexes are rolled back together.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL search_path = orrery, public;
CREATE TEMP TABLE benchmark_seed AS
SELECT d.task_id, d.exec_no, d.scope_rev_no, c.participant_id
FROM delivery_version d
JOIN contribution c USING (task_id, version_no)
ORDER BY d.task_id, d.version_no, c.participant_id
LIMIT 1;

INSERT INTO delivery_version (task_id, version_no, exec_no, scope_rev_no, commit_sha, delivered_at)
SELECT task_id, n, exec_no, scope_rev_no, md5('part3-benchmark-' || n), now()
FROM benchmark_seed CROSS JOIN generate_series(1001, 11000) n;

INSERT INTO contribution (task_id, version_no, participant_id, role)
SELECT task_id, n, participant_id, 'implementer'
FROM benchmark_seed CROSS JOIN generate_series(1001, 11000) n;

INSERT INTO test_run (task_id, version_no, test_no, suite, result, run_at)
SELECT task_id, n, 1, 'synthetic', 'fail', now()
FROM benchmark_seed CROSS JOIN generate_series(1001, 11000) n;

-- Stress one delivery's history with 999 retries and one final pass.
INSERT INTO test_run (task_id, version_no, test_no, suite, result, run_at)
SELECT task_id, 5000, n, 'synthetic',
       CASE WHEN n = 1001 THEN 'pass' ELSE 'fail' END, now()
FROM benchmark_seed CROSS JOIN generate_series(2, 1001) n;

SET CONSTRAINTS ALL IMMEDIATE;
ANALYZE delivery_version;
ANALYZE test_run;
SELECT task_id AS benchmark_task FROM benchmark_seed \gset

\echo BASELINE commit lookup
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT task_id, version_no FROM delivery_version WHERE commit_sha = md5('part3-benchmark-5000')::char(40);
\echo BASELINE passing result lookup
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT EXISTS (SELECT 1 FROM test_run
               WHERE task_id = :'benchmark_task' AND version_no = 5000 AND result = 'pass');

\ir physical_design.sql

\echo OPTIMIZED commit lookup
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT task_id, version_no FROM delivery_version WHERE commit_sha = md5('part3-benchmark-5000')::char(40);
\echo OPTIMIZED passing result lookup
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT EXISTS (SELECT 1 FROM test_run
               WHERE task_id = :'benchmark_task' AND version_no = 5000 AND result = 'pass');
ROLLBACK;

