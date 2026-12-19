-- Course-only scenario with synthetic identities, scope and test outcomes.
SET search_path=orrery,public;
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
  (:ta, :p, 'A', 'Test dependency refresh', 'performance'),
  (:tb, :p, 'B1', 'Document dependency checks', 'performance');
INSERT INTO task_module VALUES (:p, :ta, :mod, 'primary'), (:p, :tb, :mod, 'primary');
INSERT INTO scope_revision VALUES (:ta, 1, 'Show new tasks', now() - interval '7 hours'),
                                  (:ta, 2, 'Check dependencies after refresh', now() - interval '5 hours'),
                                  (:tb, 1, 'Document the new task graph behavior', now() - interval '4 hours');
INSERT INTO scope_acceptance_kind VALUES (:ta, 1, 'technical'), (:ta, 2, 'technical'), (:tb, 1, 'technical');
INSERT INTO scope_authorization VALUES (:ta, 1, :doc, 1), (:ta, 2, :doc, 1), (:tb, 1, :doc, 1);
INSERT INTO scope_dependency VALUES (:tb, 1, :ta, 2);     -- B scope 1 needs A scope 2

-- A, scope 1: one execution, three delivery versions
INSERT INTO execution (task_id, exec_no, scope_rev_no, session_id, model, effort, started_at, ended_at,
                       input_tokens, output_tokens, data_source)
VALUES (:ta, 1, 2, :s1, 'claude-opus', 'high', now() - interval '7 hours', now() - interval '3 hours',
        900000, 40000, 'local_observation');

INSERT INTO execution (task_id,exec_no,scope_rev_no,session_id,started_at)
VALUES (:tb,1,1,:s1,now());
INSERT INTO delivery_version (task_id,version_no,scope_rev_no,exec_no,commit_sha,delivered_at)
VALUES (:ta,1,2,1,:'code',now()), (:tb,1,1,1,:'docs',now());
INSERT INTO contribution VALUES (:cla,:ta,1,'implementer'),(:cla,:tb,1,'implementer');
INSERT INTO test_run (task_id,version_no,test_no,suite,result,run_at)
VALUES (:ta,1,1,'demo','pass',now()),(:tb,1,1,'demo','fail',now());
COMMIT;
