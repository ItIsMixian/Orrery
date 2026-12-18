-- Scenario test for orrery_schema.sql (run on an empty database after the schema).
-- Positive path follows the real "Task A / Task B" story; negative cases must each be rejected.
SET search_path = orrery, public;
\set ON_ERROR_STOP 1

CREATE FUNCTION pg_temp.expect_error(stmt text, label text) RETURNS text LANGUAGE plpgsql AS $$
BEGIN
  BEGIN
    EXECUTE stmt;
    EXECUTE 'SET CONSTRAINTS ALL IMMEDIATE';
  EXCEPTION WHEN OTHERS THEN
    RETURN 'PASS  ' || label || '  -> ' || SQLERRM;
  END;
  RETURN 'FAIL  ' || label || '  (statement was accepted)';
END $$;

-- ids
\set p   '''10000000-0000-0000-0000-000000000001'''
\set mod '''20000000-0000-0000-0000-000000000001'''
\set doc '''30000000-0000-0000-0000-000000000001'''
\set ta  '''40000000-0000-0000-0000-00000000000a'''
\set tb  '''40000000-0000-0000-0000-00000000000b'''
\set hum '''50000000-0000-0000-0000-000000000001'''
\set cla '''50000000-0000-0000-0000-000000000002'''
\set cdx '''50000000-0000-0000-0000-000000000003'''
\set hst '''60000000-0000-0000-0000-000000000001'''
\set s1  '''70000000-0000-0000-0000-000000000001'''
\set r1  '''80000000-0000-0000-0000-000000000001'''
\set r2  '''80000000-0000-0000-0000-000000000002'''
\set r3  '''80000000-0000-0000-0000-000000000003'''
\set r4  '''80000000-0000-0000-0000-000000000004'''

BEGIN;
INSERT INTO project VALUES (:p, 'Orrery', 'https://example.invalid/orrery', now());
INSERT INTO module VALUES (:mod, :p, 'WT', 'multi-worktree collaboration', '多工作树协作');
INSERT INTO document VALUES (:doc, :p, 'Plan', 'Refresh manifest plan', 'docs/implementation/plans/x.md');
INSERT INTO document_revision VALUES (:doc, 1, repeat('a',40), now(), repeat('0',64), NULL);

INSERT INTO participant VALUES (:hum, 'maintainer', 'human'), (:cla, 'Claude', 'agent'), (:cdx, 'Codex', 'agent');
INSERT INTO human (participant_id, email, role) VALUES (:hum, NULL, 'maintainer');
INSERT INTO agent (participant_id, harness) VALUES (:cla, 'claude_code'), (:cdx, 'codex');
INSERT INTO host VALUES (:hst, 'desk', 'Windows 11');
INSERT INTO session VALUES (:s1, :cla, :hst, 'claude-session', 'claude/refresh', 'wt-claude', now() - interval '8 hours', NULL);

INSERT INTO task (task_id, project_id, readable_code, title, task_type) VALUES
  (:ta, :p, 'A', 'reduce git calls per refresh', 'performance'),
  (:tb, :p, 'B1', 'follow-up on A', 'performance');
INSERT INTO task_module VALUES (:p, :ta, :mod, 'primary'), (:p, :tb, :mod, 'primary');
INSERT INTO scope_revision VALUES (:ta, 1, 'cache stat results', now() - interval '7 hours'),
                                  (:ta, 2, 'cache stat results + capture.py', now() - interval '5 hours'),
                                  (:tb, 1, 'build on A scope 1', now() - interval '4 hours');
INSERT INTO scope_acceptance_kind VALUES (:ta, 1, 'technical'), (:ta, 2, 'technical'), (:tb, 1, 'technical');
INSERT INTO scope_authorization VALUES (:ta, 1, :doc, 1), (:ta, 2, :doc, 1), (:tb, 1, :doc, 1);
INSERT INTO scope_dependency VALUES (:tb, 1, :ta, 1);     -- B scope 1 needs A scope 1

-- A, scope 1: one execution, three delivery versions
INSERT INTO execution (task_id, exec_no, scope_rev_no, session_id, model, effort, started_at, ended_at,
                       input_tokens, output_tokens, data_source)
VALUES (:ta, 1, 1, :s1, 'claude-opus', 'high', now() - interval '7 hours', now() - interval '3 hours',
        900000, 40000, 'local_observation');
INSERT INTO wait_period VALUES (:ta, 1, 1, now() - interval '6 hours', now() - interval '5 hours', 'waiting_for_review');
INSERT INTO delivery_version (task_id, version_no, scope_rev_no, exec_no, commit_sha, delivered_at)
VALUES (:ta, 1, 1, 1, repeat('1',40), now() - interval '6 hours'),
       (:ta, 2, 1, 1, repeat('2',40), now() - interval '4 hours');
INSERT INTO contribution VALUES (:cla, :ta, 1, 'implementer'), (:cla, :ta, 2, 'implementer'),
                                (:cdx, :ta, 2, 'integrator'), (:cdx, :ta, 2, 'committer');
COMMIT;

-- Codex review R1: v1 needs rework, with a blocking finding
BEGIN;
INSERT INTO review (review_id, kind, reviewer_id, reviewed_at) VALUES (:r1, 'technical', :cdx, now() - interval '5 hours');
INSERT INTO review_coverage (review_id, kind, task_id, version_no, verdict) VALUES (:r1, 'technical', :ta, 1, 'needs_rework');
INSERT INTO finding VALUES (:r1, 1, 'blocking', 'correctness', 'stale cache after commit', 'commit during refresh');
INSERT INTO finding_impact VALUES (:r1, 1, :ta, 1);
INSERT INTO version_event (task_id, version_no, event_no, event_type, occurred_at) VALUES (:ta, 1, 1, 'superseded', now() - interval '4 hours');
COMMIT;

\echo '--- after R1 (v1 needs rework): B ready?'
SELECT task_id = :tb AS is_b, ready FROM v_task_ready WHERE task_id = :tb;

-- Codex review R2 accepts v2
INSERT INTO review (review_id, kind, reviewer_id, reviewed_at) VALUES (:r2, 'technical', :cdx, now() - interval '3 hours');
INSERT INTO review_coverage (review_id, kind, task_id, version_no, verdict) VALUES (:r2, 'technical', :ta, 2, 'accepted');

\echo '--- after R2 accepts v2: accepted version of A scope 1, and B ready?'
SELECT scope_rev_no, version_no FROM v_accepted_version WHERE task_id = :ta;
SELECT ready FROM v_task_ready WHERE task_id = :tb;

-- A submits an unaccepted v3 under the same scope: B must stay ready
BEGIN;
INSERT INTO delivery_version (task_id, version_no, scope_rev_no, exec_no, commit_sha, delivered_at)
VALUES (:ta, 3, 1, 1, repeat('3',40), now() - interval '2 hours');
INSERT INTO contribution VALUES (:cla, :ta, 3, 'implementer');
COMMIT;
INSERT INTO test_run (task_id, version_no, test_no, suite, result, run_at) VALUES (:ta, 3, 1, 'smoke', 'pass', now());

\echo '--- after unaccepted v3: latest candidate, accepted version, B ready, tested-not-accepted'
SELECT version_no AS latest_candidate FROM v_latest_candidate WHERE task_id = :ta;
SELECT version_no AS accepted FROM v_accepted_version WHERE task_id = :ta AND scope_rev_no = 1;
SELECT ready FROM v_task_ready WHERE task_id = :tb;
SELECT version_no AS tested_not_accepted FROM v_tested_not_accepted WHERE task_id = :ta;

-- Coverage-level supersession: R3 accepts v2 AND v3; R4 withdraws only v3
BEGIN;
INSERT INTO review (review_id, kind, reviewer_id, reviewed_at) VALUES (:r3, 'technical', :cdx, now() - interval '1 hour');
INSERT INTO review_coverage (review_id, kind, task_id, version_no, verdict) VALUES
  (:r3, 'technical', :ta, 2, 'accepted'), (:r3, 'technical', :ta, 3, 'accepted');
INSERT INTO review (review_id, kind, reviewer_id, reviewed_at) VALUES (:r4, 'technical', :cdx, now());
INSERT INTO review_coverage (review_id, kind, task_id, version_no, verdict) VALUES (:r4, 'technical', :ta, 3, 'withdrawn');
INSERT INTO coverage_supersession (old_review_id, new_review_id, task_id, version_no, kind, supersession_type)
VALUES (:r3, :r4, :ta, 3, 'technical', 'withdraw');
COMMIT;

\echo '--- after R4 withdraws only (R3, v3): current verdicts'
SELECT version_no, kind, verdict FROM v_current_verdict WHERE task_id = :ta ORDER BY version_no;
SELECT version_no AS accepted FROM v_accepted_version WHERE task_id = :ta AND scope_rev_no = 1;
\echo '--- active time of A exec 1 (4h minus 1h wait)'
SELECT active_time FROM v_execution_active_time WHERE task_id = :ta;

\echo '--- negative cases (all must PASS = rejected)'
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO review VALUES ('80000000-0000-0000-0000-0000000000f1','technical',%L,now(),NULL,NULL,NULL);
     INSERT INTO review_coverage (review_id, kind, task_id, version_no, verdict)
     VALUES ('80000000-0000-0000-0000-0000000000f1','technical',%L,3,'accepted')$q$, :cla, :ta),
  'implementer reviews own version');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO review VALUES ('80000000-0000-0000-0000-0000000000f2','user',%L,now(),NULL,NULL,NULL);
     INSERT INTO review_coverage (review_id, kind, task_id, version_no, verdict)
     VALUES ('80000000-0000-0000-0000-0000000000f2','user',%L,2,'accepted')$q$, :cdx, :ta),
  'agent performs user acceptance');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO coverage_supersession VALUES (%L,%L,%L,2,'technical','overturn')$q$, :r1, :r4, :ta),
  'supersession across different versions');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO finding_impact VALUES (%L,1,%L,3)$q$, :r1, :ta),
  'finding affects a version its review did not cover');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO delivery_version (task_id, version_no, scope_rev_no, exec_no, commit_sha, delivered_at)
     VALUES (%L,9,2,1,repeat('9',40),now())$q$, :ta),
  'delivery scope differs from producing execution scope');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO wait_period VALUES (%L,1,2,now()-interval '5 hours 30 minutes',now()-interval '4 hours','quota')$q$, :ta),
  'overlapping wait periods');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO scope_dependency VALUES (%L,1,%L,1)$q$, :ta, :tb),
  'dependency cycle A -> B -> A');
SELECT pg_temp.expect_error(format(
  $q$UPDATE delivery_version SET commit_sha = repeat('f',40) WHERE task_id = %L AND version_no = 1$q$, :ta),
  'rewrite an append-only delivery version');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO task (task_id, project_id, readable_code, title, task_type)
     VALUES ('40000000-0000-0000-0000-0000000000ff',%L,'X','no scope, no module','misc')$q$, :p),
  'task without scope revision or primary module');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO rating VALUES (%L,%L,2,5,5,NULL,now()); INSERT INTO rating VALUES (%L,%L,2,4,4,NULL,now())$q$,
  :hum, :ta, :hum, :ta),
  'same person rates the same version twice');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO rating VALUES (%L,%L,2,5,5,NULL,now())$q$, :cdx, :ta),
  'agent submits a rating (rating is Human-only)');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO human (participant_id, email, role) VALUES (%L,NULL,'x')$q$, :cla),
  'agent also registered as human (disjoint specialisation)');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO task_module VALUES (%L,%L,'20000000-0000-0000-0000-000000000002','primary')$q$, :p, :ta),
  'second primary module');
SELECT pg_temp.expect_error(format(
  $q$INSERT INTO execution (task_id, exec_no, scope_rev_no, session_id, started_at) VALUES (%1$L,2,2,%3$L,now());
     INSERT INTO delivery_version (task_id, version_no, scope_rev_no, exec_no, commit_sha, delivered_at)
       VALUES (%1$L,4,2,2,repeat('4',40),now());
     INSERT INTO contribution VALUES (%4$L,%1$L,4,'implementer');
     INSERT INTO execution (task_id, exec_no, scope_rev_no, session_id, started_at) VALUES (%2$L,1,1,%3$L,now());
     INSERT INTO execution_basis VALUES (%2$L,1,%1$L,4)$q$, :ta, :tb, :s1, :cla),
  'B builds on A v4 (scope 2) but only depends on A scope 1');

\echo '--- positive: B builds on A v2 (scope 1) is allowed'
BEGIN;
INSERT INTO execution (task_id, exec_no, scope_rev_no, session_id, started_at) VALUES (:tb, 1, 1, :s1, now());
INSERT INTO execution_basis VALUES (:tb, 1, :ta, 2);
COMMIT;
SELECT count(*) AS basis_rows FROM execution_basis;
