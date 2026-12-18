-- Add three independent examples for the interactive course session.
SET search_path=orrery,public;
BEGIN;
CREATE TABLE work_order (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title text NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 180),
    owner_id uuid REFERENCES agent(participant_id),
    phase text NOT NULL DEFAULT 'Assigned' CHECK(phase IN ('Backlog','Assigned','In progress','Completed')),
    revision integer NOT NULL DEFAULT 1, CHECK ((phase='Backlog')=(owner_id IS NULL))
);
INSERT INTO session
SELECT gen_random_uuid(),a.participant_id,h.host_id,'codex-demo','codex/checkpoints','wt-codex',now(),NULL
FROM agent a CROSS JOIN host h WHERE a.harness='codex';
CREATE TEMP TABLE examples AS
SELECT gen_random_uuid() AS id, *
FROM (VALUES
 ('C','Reuse validated checkpoint payloads',:'c'),
 ('D','Document the sealed snapshot',:'d'),
 ('E','Resume capture from the first unsealed endpoint',:'e')
) AS entries(code,title,sha);
INSERT INTO task(task_id,project_id,readable_code,title,task_type)
SELECT id,project_id,code,e.title,'performance' FROM examples e CROSS JOIN project;
INSERT INTO task_module SELECT project_id,id,module_id,'primary' FROM examples CROSS JOIN module;
INSERT INTO scope_revision SELECT id,1,title,now() FROM examples;
INSERT INTO scope_acceptance_kind SELECT id,1,'technical' FROM examples;
INSERT INTO scope_authorization SELECT id,1,doc_id,1 FROM examples CROSS JOIN document;
INSERT INTO execution(task_id,exec_no,scope_rev_no,session_id,started_at)
SELECT id,1,1,session_id,now() FROM examples CROSS JOIN session JOIN agent USING(participant_id) WHERE harness=CASE WHEN code='D' THEN 'claude_code' ELSE 'codex' END;
INSERT INTO delivery_version(task_id,version_no,scope_rev_no,exec_no,commit_sha,delivered_at)
SELECT id,1,1,1,sha,now() FROM examples;
INSERT INTO contribution SELECT participant_id,id,1,'implementer' FROM examples JOIN execution ON task_id=id JOIN session USING(session_id);
INSERT INTO test_run(task_id,version_no,test_no,suite,result,run_at)
SELECT id,1,1,'demo','pass',now() FROM examples;
INSERT INTO test_run(task_id,version_no,test_no,suite,result,run_at)
SELECT task_id,1,2,'demo','pass',now() FROM task WHERE readable_code='B1';
COMMIT;


