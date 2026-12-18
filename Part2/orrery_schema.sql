-- =====================================================================
-- Orrery logical schema (PostgreSQL 16)
-- Derived from conceptual model v3.1 (Chen/EER). See Orrery_Logical_Schema.md.
--
-- Conventions
--   * Strong-entity keys are UUIDs (multi-host safe); weak entities use
--     (owner key, partial key) composite primary keys.
--   * Enumerations are CHECK constraints (portable to SQLite later), not ENUM types.
--   * Cross-relationship "same task / same project / same version" rules are
--     enforced declaratively with composite foreign keys wherever possible;
--     only rules that span several rows use triggers (section 9).
--   * Fact tables are append-only (section 10).
-- =====================================================================

CREATE SCHEMA IF NOT EXISTS orrery;
SET search_path = orrery, public;
CREATE EXTENSION IF NOT EXISTS btree_gist;   -- for the WaitPeriod exclusion constraint

-- ---------------------------------------------------------------------
-- 0. Data lake bridge (unstructured objects stored in Azure Blob Storage)
-- ---------------------------------------------------------------------
CREATE TABLE lake_object (
    object_id      uuid PRIMARY KEY,
    storage_uri    text NOT NULL UNIQUE,          -- e.g. abfss://orrery@acct.dfs.core.windows.net/docs/...
    zone           text NOT NULL CHECK (zone IN ('raw_sanitized','curated','derived')),
    media_type     text NOT NULL,                 -- text/markdown, application/json, text/plain ...
    content_hash   char(64) NOT NULL,             -- sha256; detects drift between DB and lake
    byte_size      bigint CHECK (byte_size >= 0),
    sanitized      boolean NOT NULL DEFAULT true, -- raw transcripts are never uploaded
    created_at     timestamptz NOT NULL DEFAULT now(),
    CHECK (zone <> 'raw_sanitized' OR sanitized)
);

-- ---------------------------------------------------------------------
-- 1. Organisation (Figure 1)
-- ---------------------------------------------------------------------
CREATE TABLE project (
    project_id  uuid PRIMARY KEY,
    name        text NOT NULL,
    repo_url    text,
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE workstream (
    workstream_id uuid PRIMARY KEY,
    project_id    uuid NOT NULL REFERENCES project,
    name          text NOT NULL,
    goal          text,
    status        text NOT NULL DEFAULT 'active'
                  CHECK (status IN ('active','completed','stopped')),
    UNIQUE (project_id, workstream_id)            -- target of composite FKs
);

CREATE TABLE module (
    module_id    uuid PRIMARY KEY,
    project_id   uuid NOT NULL REFERENCES project,
    short_label  text NOT NULL,
    name_en      text NOT NULL,
    name_zh      text,
    UNIQUE (project_id, module_id),
    UNIQUE (project_id, short_label)
);

CREATE TABLE document (
    doc_id      uuid PRIMARY KEY,
    project_id  uuid NOT NULL REFERENCES project,
    doc_type    text NOT NULL CHECK (doc_type IN ('ADR','Plan','Design','Validation')),
    title       text NOT NULL,
    path        text NOT NULL,
    UNIQUE (project_id, doc_id),
    UNIQUE (project_id, path)
);

CREATE TABLE document_revision (                  -- weak entity of document
    doc_id        uuid NOT NULL REFERENCES document,
    rev_no        integer NOT NULL CHECK (rev_no >= 1),
    commit_sha    char(40) NOT NULL,
    revised_at    timestamptz NOT NULL,
    content_hash  char(64) NOT NULL,
    lake_object_id uuid REFERENCES lake_object,   -- body lives in the lake (and Git)
    PRIMARY KEY (doc_id, rev_no)
);

CREATE TABLE task (
    task_id               uuid PRIMARY KEY,
    project_id            uuid NOT NULL REFERENCES project,
    readable_code         text NOT NULL,          -- e.g. "W8.8", "A", "B1"
    title                 text NOT NULL,
    task_type             text NOT NULL,
    involves_ui           boolean NOT NULL DEFAULT false,
    involves_architecture boolean NOT NULL DEFAULT false,
    created_at            timestamptz NOT NULL DEFAULT now(),
    UNIQUE (project_id, task_id),
    UNIQUE (project_id, readable_code)
);

-- M:N  Task — Workstream  (服务于); project_id makes "same project" declarative
CREATE TABLE task_workstream (
    project_id    uuid NOT NULL,
    task_id       uuid NOT NULL,
    workstream_id uuid NOT NULL,
    PRIMARY KEY (task_id, workstream_id),
    FOREIGN KEY (project_id, task_id)       REFERENCES task (project_id, task_id),
    FOREIGN KEY (project_id, workstream_id) REFERENCES workstream (project_id, workstream_id)
);

-- M:N  Task — Module  (涉及) with role
CREATE TABLE task_module (
    project_id uuid NOT NULL,
    task_id    uuid NOT NULL,
    module_id  uuid NOT NULL,
    role       text NOT NULL CHECK (role IN ('primary','additional')),
    PRIMARY KEY (task_id, module_id),
    FOREIGN KEY (project_id, task_id)   REFERENCES task (project_id, task_id),
    FOREIGN KEY (project_id, module_id) REFERENCES module (project_id, module_id)
);
-- at most one primary module per task (the "at least one" half is a deferred trigger)
CREATE UNIQUE INDEX task_module_one_primary ON task_module (task_id) WHERE role = 'primary';

-- M:N self relationship (任务关系): lineage only, never blocks work
CREATE TABLE task_relation (
    project_id     uuid NOT NULL,
    source_task_id uuid NOT NULL,
    target_task_id uuid NOT NULL,
    relation_type  text NOT NULL CHECK (relation_type IN ('derived_from','absorbs')),
    PRIMARY KEY (source_task_id, target_task_id, relation_type),
    CHECK (source_task_id <> target_task_id),
    FOREIGN KEY (project_id, source_task_id) REFERENCES task (project_id, task_id),
    FOREIGN KEY (project_id, target_task_id) REFERENCES task (project_id, task_id)
);

CREATE TABLE scope_revision (                     -- weak entity of task
    task_id       uuid NOT NULL REFERENCES task,
    scope_rev_no  integer NOT NULL CHECK (scope_rev_no >= 1),
    scope_summary text NOT NULL,
    effective_at  timestamptz NOT NULL,
    PRIMARY KEY (task_id, scope_rev_no)
);

-- multivalued attribute {acceptance_kinds}
CREATE TABLE scope_acceptance_kind (
    task_id      uuid NOT NULL,
    scope_rev_no integer NOT NULL,
    kind         text NOT NULL CHECK (kind IN ('technical','user')),
    PRIMARY KEY (task_id, scope_rev_no, kind),
    FOREIGN KEY (task_id, scope_rev_no) REFERENCES scope_revision
);

-- M:N  DocumentRevision — ScopeRevision  (授权)
CREATE TABLE scope_authorization (
    task_id      uuid NOT NULL,
    scope_rev_no integer NOT NULL,
    doc_id       uuid NOT NULL,
    rev_no       integer NOT NULL,
    PRIMARY KEY (task_id, scope_rev_no, doc_id, rev_no),
    FOREIGN KEY (task_id, scope_rev_no) REFERENCES scope_revision,
    FOREIGN KEY (doc_id, rev_no)        REFERENCES document_revision
);

-- M:N self relationship on ScopeRevision  (依赖): downstream scope needs upstream scope
CREATE TABLE scope_dependency (
    down_task_id      uuid NOT NULL,
    down_scope_rev_no integer NOT NULL,
    up_task_id        uuid NOT NULL,
    up_scope_rev_no   integer NOT NULL,
    PRIMARY KEY (down_task_id, down_scope_rev_no, up_task_id, up_scope_rev_no),
    CHECK (down_task_id <> up_task_id),
    FOREIGN KEY (down_task_id, down_scope_rev_no) REFERENCES scope_revision,
    FOREIGN KEY (up_task_id, up_scope_rev_no)     REFERENCES scope_revision
);

-- ---------------------------------------------------------------------
-- 2. Participants (EER specialisation, total + disjoint)
--    Mapping: superclass table + one table per subclass, with a
--    discriminator copied into the subclass so a composite FK makes the
--    specialisation disjoint declaratively.
-- ---------------------------------------------------------------------
CREATE TABLE participant (
    participant_id   uuid PRIMARY KEY,
    display_name     text NOT NULL,
    participant_type text NOT NULL CHECK (participant_type IN ('human','agent')),
    UNIQUE (participant_id, participant_type)
);

CREATE TABLE human (
    participant_id   uuid PRIMARY KEY,
    participant_type text NOT NULL DEFAULT 'human' CHECK (participant_type = 'human'),
    email            text UNIQUE,
    role             text,
    FOREIGN KEY (participant_id, participant_type) REFERENCES participant (participant_id, participant_type)
);

CREATE TABLE agent (
    participant_id   uuid PRIMARY KEY,
    participant_type text NOT NULL DEFAULT 'agent' CHECK (participant_type = 'agent'),
    harness          text NOT NULL CHECK (harness IN ('claude_code','codex','other')),
    FOREIGN KEY (participant_id, participant_type) REFERENCES participant (participant_id, participant_type)
);

-- ---------------------------------------------------------------------
-- 3. Execution (Figure 2)
-- ---------------------------------------------------------------------
CREATE TABLE host (
    host_id   uuid PRIMARY KEY,
    host_name text NOT NULL,
    os        text
);

CREATE TABLE session (
    session_id          uuid PRIMARY KEY,
    participant_id      uuid NOT NULL REFERENCES participant,   -- 持有 (total)
    host_id             uuid REFERENCES host,                   -- 运行于 (partial: host may be unknown)
    harness_session_ref text,
    branch              text,
    worktree            text,
    opened_at           timestamptz NOT NULL,
    closed_at           timestamptz,
    CHECK (closed_at IS NULL OR closed_at >= opened_at)
);

CREATE TABLE execution (                          -- weak entity of task
    task_id         uuid NOT NULL REFERENCES task,
    exec_no         integer NOT NULL CHECK (exec_no >= 1),
    scope_rev_no    integer NOT NULL,             -- 按范围
    session_id      uuid NOT NULL REFERENCES session,  -- 在会话中
    model           text,
    model_version   text,
    effort          text,
    fast_mode       boolean,
    started_at      timestamptz NOT NULL,
    ended_at        timestamptz,
    -- composite attribute usage, flattened (1NF)
    input_tokens    bigint CHECK (input_tokens  >= 0),
    cached_tokens   bigint CHECK (cached_tokens >= 0),
    output_tokens   bigint CHECK (output_tokens >= 0),
    model_calls     integer CHECK (model_calls >= 0),
    tool_calls      integer CHECK (tool_calls  >= 0),
    est_cost_usd    numeric(10,4) CHECK (est_cost_usd >= 0),
    raw_log_ref     text,                         -- local path only; never uploaded
    usage_summary_object_id uuid REFERENCES lake_object,  -- sanitized aggregate in the lake
    data_source     text NOT NULL DEFAULT 'unknown'
                    CHECK (data_source IN ('author_record','local_observation','harness_telemetry','unknown')),
    PRIMARY KEY (task_id, exec_no),
    UNIQUE (task_id, exec_no, scope_rev_no),      -- lets delivery_version pin the same scope
    FOREIGN KEY (task_id, scope_rev_no) REFERENCES scope_revision,  -- same task by construction
    CHECK (ended_at IS NULL OR ended_at >= started_at)
);
CREATE INDEX execution_session_idx ON execution (session_id);

CREATE TABLE wait_period (                        -- weak entity of execution
    task_id    uuid NOT NULL,
    exec_no    integer NOT NULL,
    wait_no    integer NOT NULL CHECK (wait_no >= 1),
    started_at timestamptz NOT NULL,
    ended_at   timestamptz NOT NULL,
    reason     text NOT NULL CHECK (reason IN ('procedure','quota','waiting_for_human','waiting_for_review')),
    PRIMARY KEY (task_id, exec_no, wait_no),
    FOREIGN KEY (task_id, exec_no) REFERENCES execution,
    CHECK (ended_at > started_at),
    -- constraint 15: wait periods of one execution never overlap
    EXCLUDE USING gist (task_id WITH =, exec_no WITH =,
                        tstzrange(started_at, ended_at) WITH &&)
);

-- ---------------------------------------------------------------------
-- 4. Delivery (Figure 3)
-- ---------------------------------------------------------------------
CREATE TABLE delivery_version (                   -- weak entity of task
    task_id       uuid NOT NULL REFERENCES task,
    version_no    integer NOT NULL CHECK (version_no >= 1),
    scope_rev_no  integer NOT NULL,               -- 交付依据
    exec_no       integer NOT NULL,               -- 产出
    commit_sha    char(40) NOT NULL,
    delivered_at  timestamptz NOT NULL,
    files_changed integer CHECK (files_changed >= 0),
    lines_added   integer CHECK (lines_added   >= 0),
    lines_removed integer CHECK (lines_removed >= 0),
    PRIMARY KEY (task_id, version_no),
    FOREIGN KEY (task_id, scope_rev_no) REFERENCES scope_revision,
    -- constraint 9: producing execution belongs to the same task AND the same scope revision
    FOREIGN KEY (task_id, exec_no, scope_rev_no) REFERENCES execution (task_id, exec_no, scope_rev_no)
);
CREATE INDEX delivery_version_scope_idx ON delivery_version (task_id, scope_rev_no, version_no DESC);

-- M:N  Execution — upstream DeliveryVersion  (基于)
CREATE TABLE execution_basis (
    task_id         uuid NOT NULL,
    exec_no         integer NOT NULL,
    up_task_id      uuid NOT NULL,
    up_version_no   integer NOT NULL,
    PRIMARY KEY (task_id, exec_no, up_task_id, up_version_no),
    CHECK (task_id <> up_task_id),
    FOREIGN KEY (task_id, exec_no)          REFERENCES execution,
    FOREIGN KEY (up_task_id, up_version_no) REFERENCES delivery_version
);

-- M:N  Participant — DeliveryVersion  (贡献); role is part of the key
CREATE TABLE contribution (
    participant_id uuid NOT NULL REFERENCES participant,
    task_id        uuid NOT NULL,
    version_no     integer NOT NULL,
    role           text NOT NULL CHECK (role IN ('implementer','integrator','committer')),
    PRIMARY KEY (task_id, version_no, participant_id, role),
    FOREIGN KEY (task_id, version_no) REFERENCES delivery_version
);

-- M:N  Task — DeliveryVersion  (修复)
CREATE TABLE fix (
    fix_task_id       uuid NOT NULL REFERENCES task,
    target_task_id    uuid NOT NULL,
    target_version_no integer NOT NULL,
    note              text,
    PRIMARY KEY (fix_task_id, target_task_id, target_version_no),
    FOREIGN KEY (target_task_id, target_version_no) REFERENCES delivery_version
);

CREATE TABLE version_event (                      -- weak entity of delivery_version
    task_id        uuid NOT NULL,
    version_no     integer NOT NULL,
    event_no       integer NOT NULL CHECK (event_no >= 1),
    event_type     text NOT NULL CHECK (event_type IN ('superseded','overturned','reverted','withdrawn')),
    occurred_at    timestamptz NOT NULL,
    reason         text,
    actor_id       uuid REFERENCES participant,   -- 操作 (partial)
    PRIMARY KEY (task_id, version_no, event_no),
    FOREIGN KEY (task_id, version_no) REFERENCES delivery_version
);

-- ---------------------------------------------------------------------
-- 5. Quality and acceptance (Figure 4)
-- ---------------------------------------------------------------------
CREATE TABLE test_run (                           -- weak entity of delivery_version
    task_id       uuid NOT NULL,
    version_no    integer NOT NULL,
    test_no       integer NOT NULL CHECK (test_no >= 1),
    suite         text NOT NULL,
    result        text NOT NULL CHECK (result IN ('pass','fail','partial')),
    run_at        timestamptz NOT NULL,
    baseline_note text,
    log_object_id uuid REFERENCES lake_object,    -- test output kept in the lake
    PRIMARY KEY (task_id, version_no, test_no),
    FOREIGN KEY (task_id, version_no) REFERENCES delivery_version
);

CREATE TABLE review (
    review_id     uuid PRIMARY KEY,
    kind          text NOT NULL CHECK (kind IN ('technical','user')),
    reviewer_id   uuid NOT NULL REFERENCES participant,      -- 审阅人
    reviewed_at   timestamptz NOT NULL,
    summary       text,
    record_doc_id uuid,                                      -- 记录于 (partial)
    record_rev_no integer,
    UNIQUE (review_id, kind),
    FOREIGN KEY (record_doc_id, record_rev_no) REFERENCES document_revision,
    CHECK ((record_doc_id IS NULL) = (record_rev_no IS NULL))
);
CREATE INDEX review_reviewer_idx ON review (reviewer_id);

-- associative entity ReviewCoverage (覆盖记录)
-- kind is copied from review (controlled redundancy, pinned by FK) so that
-- supersession can require "same kind" declaratively.
CREATE TABLE review_coverage (
    review_id  uuid NOT NULL,
    kind       text NOT NULL,
    task_id    uuid NOT NULL,
    version_no integer NOT NULL,
    verdict    text NOT NULL CHECK (verdict IN ('accepted','rejected','needs_rework','withdrawn')),
    PRIMARY KEY (review_id, task_id, version_no),
    UNIQUE (review_id, task_id, version_no, kind),
    FOREIGN KEY (review_id, kind)     REFERENCES review (review_id, kind),
    FOREIGN KEY (task_id, version_no) REFERENCES delivery_version
);
CREATE INDEX review_coverage_version_idx ON review_coverage (task_id, version_no, kind);

-- self relationship on ReviewCoverage (替代)
CREATE TABLE coverage_supersession (
    old_review_id     uuid NOT NULL,
    new_review_id     uuid NOT NULL,
    task_id           uuid NOT NULL,
    version_no        integer NOT NULL,
    kind              text NOT NULL,
    supersession_type text NOT NULL CHECK (supersession_type IN ('overturn','withdraw')),
    -- each old coverage is superseded at most once
    PRIMARY KEY (old_review_id, task_id, version_no),
    CHECK (old_review_id <> new_review_id),
    -- both ends must be coverages of the SAME version with the SAME kind (constraint 12)
    FOREIGN KEY (old_review_id, task_id, version_no, kind)
        REFERENCES review_coverage (review_id, task_id, version_no, kind),
    FOREIGN KEY (new_review_id, task_id, version_no, kind)
        REFERENCES review_coverage (review_id, task_id, version_no, kind)
);

CREATE TABLE finding (                            -- weak entity of review
    review_id         uuid NOT NULL REFERENCES review,
    finding_no        integer NOT NULL CHECK (finding_no >= 1),
    severity          text NOT NULL CHECK (severity IN ('blocking','non_blocking')),
    category          text NOT NULL,
    description       text NOT NULL,
    trigger_condition text,
    PRIMARY KEY (review_id, finding_no)
);

-- M:N  Finding — DeliveryVersion  (影响)
-- referencing review_coverage enforces constraint 11 (affected version was covered by that review)
CREATE TABLE finding_impact (
    review_id  uuid NOT NULL,
    finding_no integer NOT NULL,
    task_id    uuid NOT NULL,
    version_no integer NOT NULL,
    PRIMARY KEY (review_id, finding_no, task_id, version_no),
    FOREIGN KEY (review_id, finding_no)          REFERENCES finding,
    FOREIGN KEY (review_id, task_id, version_no) REFERENCES review_coverage (review_id, task_id, version_no)
);

-- M:N  Human — DeliveryVersion  (评分); PK = one rating per person per version
CREATE TABLE rating (
    participant_id uuid NOT NULL REFERENCES human,
    task_id        uuid NOT NULL,
    version_no     integer NOT NULL,
    clarity        smallint CHECK (clarity BETWEEN 1 AND 5),
    satisfaction   smallint CHECK (satisfaction BETWEEN 1 AND 5),
    comment        text,
    rated_at       timestamptz NOT NULL,
    PRIMARY KEY (participant_id, task_id, version_no),
    FOREIGN KEY (task_id, version_no) REFERENCES delivery_version
);

-- ---------------------------------------------------------------------
-- 6. Provenance columns on fact tables (who recorded it, from where, how sure)
-- ---------------------------------------------------------------------
DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY['execution','delivery_version','version_event','test_run',
                           'review','review_coverage','coverage_supersession','finding','rating']
  LOOP
    EXECUTE format('ALTER TABLE %I
        ADD COLUMN recorded_by  uuid REFERENCES participant,
        ADD COLUMN source_host  uuid REFERENCES host,
        ADD COLUMN recorded_at  timestamptz NOT NULL DEFAULT now(),
        ADD COLUMN source_class text NOT NULL DEFAULT ''unknown''
            CHECK (source_class IN (''author_record'',''local_observation'',''unknown''))', t);
  END LOOP;
END $$;

-- ---------------------------------------------------------------------
-- 9. Multi-row business rules (triggers)
-- ---------------------------------------------------------------------

-- constraint 6 + 7: independent review; user acceptance needs a human
CREATE FUNCTION check_review_coverage() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE r_reviewer uuid; r_kind text; holder uuid;
BEGIN
  SELECT reviewer_id, kind INTO r_reviewer, r_kind FROM review WHERE review_id = NEW.review_id;

  IF r_kind = 'user' AND NOT EXISTS (SELECT 1 FROM human WHERE participant_id = r_reviewer) THEN
    RAISE EXCEPTION 'user acceptance review % must be performed by a human', NEW.review_id;
  END IF;

  IF EXISTS (SELECT 1 FROM contribution c
             WHERE c.task_id = NEW.task_id AND c.version_no = NEW.version_no
               AND c.participant_id = r_reviewer AND c.role = 'implementer') THEN
    RAISE EXCEPTION 'reviewer % implemented version (%,%)', r_reviewer, NEW.task_id, NEW.version_no;
  END IF;

  SELECT s.participant_id INTO holder
  FROM delivery_version dv
  JOIN execution e ON e.task_id = dv.task_id AND e.exec_no = dv.exec_no
  JOIN session   s ON s.session_id = e.session_id
  WHERE dv.task_id = NEW.task_id AND dv.version_no = NEW.version_no;
  IF holder = r_reviewer THEN
    RAISE EXCEPTION 'reviewer % holds the session that produced version (%,%)', r_reviewer, NEW.task_id, NEW.version_no;
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER review_coverage_independent BEFORE INSERT ON review_coverage
  FOR EACH ROW EXECUTE FUNCTION check_review_coverage();

-- constraint 4: dependency graph projected to tasks must stay acyclic
CREATE FUNCTION check_dependency_acyclic() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF EXISTS (
    WITH RECURSIVE up(task_id) AS (
      SELECT NEW.up_task_id
      UNION
      SELECT d.up_task_id FROM scope_dependency d JOIN up ON d.down_task_id = up.task_id
    )
    SELECT 1 FROM up WHERE task_id = NEW.down_task_id
  ) THEN
    RAISE EXCEPTION 'dependency (%) -> (%) would create a cycle', NEW.down_task_id, NEW.up_task_id;
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER scope_dependency_acyclic BEFORE INSERT ON scope_dependency
  FOR EACH ROW EXECUTE FUNCTION check_dependency_acyclic();

-- constraint 10: an execution may only build on a version of a scope its own scope depends on
CREATE FUNCTION check_execution_basis() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM execution e
    JOIN delivery_version up ON up.task_id = NEW.up_task_id AND up.version_no = NEW.up_version_no
    JOIN scope_dependency d  ON d.down_task_id = e.task_id AND d.down_scope_rev_no = e.scope_rev_no
                            AND d.up_task_id = up.task_id AND d.up_scope_rev_no = up.scope_rev_no
    WHERE e.task_id = NEW.task_id AND e.exec_no = NEW.exec_no
  ) THEN
    RAISE EXCEPTION 'execution (%,%) does not depend on the scope of version (%,%)',
      NEW.task_id, NEW.exec_no, NEW.up_task_id, NEW.up_version_no;
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER execution_basis_scope BEFORE INSERT ON execution_basis
  FOR EACH ROW EXECUTE FUNCTION check_execution_basis();

-- "at least one" participation rules, checked at COMMIT (deferred constraint triggers)
CREATE FUNCTION check_scope_complete() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM scope_acceptance_kind k
                 WHERE k.task_id = NEW.task_id AND k.scope_rev_no = NEW.scope_rev_no) THEN
    RAISE EXCEPTION 'scope (%,%) has no acceptance kind', NEW.task_id, NEW.scope_rev_no;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM scope_authorization a
                 WHERE a.task_id = NEW.task_id AND a.scope_rev_no = NEW.scope_rev_no) THEN
    RAISE EXCEPTION 'scope (%,%) has no authorizing document revision', NEW.task_id, NEW.scope_rev_no;
  END IF;
  RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER scope_revision_complete AFTER INSERT ON scope_revision
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_scope_complete();

CREATE FUNCTION check_task_complete() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM scope_revision s WHERE s.task_id = NEW.task_id) THEN
    RAISE EXCEPTION 'task % has no scope revision', NEW.task_id;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM task_module m WHERE m.task_id = NEW.task_id AND m.role = 'primary') THEN
    RAISE EXCEPTION 'task % has no primary module', NEW.task_id;
  END IF;
  RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER task_complete AFTER INSERT ON task
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_task_complete();

CREATE FUNCTION check_participant_specialised() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM human WHERE participant_id = NEW.participant_id)
     AND NOT EXISTS (SELECT 1 FROM agent WHERE participant_id = NEW.participant_id) THEN
    RAISE EXCEPTION 'participant % is neither human nor agent (total specialisation)', NEW.participant_id;
  END IF;
  RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER participant_total AFTER INSERT ON participant
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_participant_specialised();

CREATE FUNCTION check_delivery_has_contributor() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM contribution c
                 WHERE c.task_id = NEW.task_id AND c.version_no = NEW.version_no) THEN
    RAISE EXCEPTION 'delivery version (%,%) has no contributor', NEW.task_id, NEW.version_no;
  END IF;
  RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER delivery_version_contributed AFTER INSERT ON delivery_version
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_delivery_has_contributor();

-- ---------------------------------------------------------------------
-- 10. Append-only fact tables (constraint 1)
-- ---------------------------------------------------------------------
CREATE FUNCTION forbid_rewrite() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION '% is append-only; record a new event / review instead', TG_TABLE_NAME;
END $$;
DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY['delivery_version','version_event','test_run','review',
                           'review_coverage','coverage_supersession','finding','finding_impact']
  LOOP
    EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE OR DELETE ON %I
                    FOR EACH ROW EXECUTE FUNCTION forbid_rewrite()', t || '_append_only', t);
  END LOOP;
END $$;

-- ---------------------------------------------------------------------
-- 11. Derived values as views (never stored)
-- ---------------------------------------------------------------------
CREATE VIEW v_version_invalid AS
SELECT DISTINCT task_id, version_no
FROM version_event
WHERE event_type IN ('overturned','reverted','withdrawn');

-- current verdict per (version, acceptance kind): coverages not superseded
CREATE VIEW v_current_verdict AS
SELECT rc.task_id, rc.version_no, rc.kind,
       CASE WHEN count(DISTINCT rc.verdict) > 1 THEN 'conflict'
            ELSE min(rc.verdict) END AS verdict
FROM review_coverage rc
WHERE NOT EXISTS (SELECT 1 FROM coverage_supersession s
                  WHERE s.old_review_id = rc.review_id
                    AND s.task_id = rc.task_id AND s.version_no = rc.version_no)
GROUP BY rc.task_id, rc.version_no, rc.kind;

-- accepted version of each scope revision: latest valid version whose every required kind is accepted
CREATE VIEW v_accepted_version AS
SELECT DISTINCT ON (dv.task_id, dv.scope_rev_no)
       dv.task_id, dv.scope_rev_no, dv.version_no, dv.commit_sha
FROM delivery_version dv
WHERE NOT EXISTS (SELECT 1 FROM v_version_invalid i
                  WHERE i.task_id = dv.task_id AND i.version_no = dv.version_no)
  AND NOT EXISTS (
        SELECT 1 FROM scope_acceptance_kind k
        WHERE k.task_id = dv.task_id AND k.scope_rev_no = dv.scope_rev_no
          AND NOT EXISTS (SELECT 1 FROM v_current_verdict v
                          WHERE v.task_id = dv.task_id AND v.version_no = dv.version_no
                            AND v.kind = k.kind AND v.verdict = 'accepted'))
ORDER BY dv.task_id, dv.scope_rev_no, dv.version_no DESC;

CREATE VIEW v_latest_candidate AS
SELECT DISTINCT ON (dv.task_id) dv.task_id, dv.version_no, dv.scope_rev_no
FROM delivery_version dv
WHERE NOT EXISTS (SELECT 1 FROM v_version_invalid i
                  WHERE i.task_id = dv.task_id AND i.version_no = dv.version_no)
ORDER BY dv.task_id, dv.version_no DESC;

CREATE VIEW v_current_scope AS
SELECT DISTINCT ON (task_id) task_id, scope_rev_no
FROM scope_revision
ORDER BY task_id, scope_rev_no DESC;

-- a task is ready when every upstream scope its current scope depends on has an accepted version
CREATE VIEW v_task_ready AS
SELECT cs.task_id, cs.scope_rev_no,
       NOT EXISTS (
         SELECT 1 FROM scope_dependency d
         WHERE d.down_task_id = cs.task_id AND d.down_scope_rev_no = cs.scope_rev_no
           AND NOT EXISTS (SELECT 1 FROM v_accepted_version a
                           WHERE a.task_id = d.up_task_id AND a.scope_rev_no = d.up_scope_rev_no)
       ) AS ready
FROM v_current_scope cs;

CREATE VIEW v_tested_not_accepted AS
SELECT lc.task_id, lc.version_no
FROM v_latest_candidate lc
WHERE EXISTS (SELECT 1 FROM test_run t
              WHERE t.task_id = lc.task_id AND t.version_no = lc.version_no AND t.result = 'pass')
  AND NOT EXISTS (SELECT 1 FROM v_accepted_version a
                  WHERE a.task_id = lc.task_id AND a.version_no = lc.version_no);

-- working time = execution duration minus waits
CREATE VIEW v_execution_active_time AS
SELECT e.task_id, e.exec_no,
       (e.ended_at - e.started_at)
       - coalesce((SELECT sum(w.ended_at - w.started_at) FROM wait_period w
                   WHERE w.task_id = e.task_id AND w.exec_no = e.exec_no), interval '0') AS active_time
FROM execution e
WHERE e.ended_at IS NOT NULL;
