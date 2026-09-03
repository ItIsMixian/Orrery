# Validation: W8.3 Worktree Participation and Auxiliary Session Lifecycle

Status: Worktree implementation complete; self-host participation gate blocked before event write

Date: 2026-09-02

Governing ADR: [ADR-0034](../decisions/0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md)

Design: [Worktree Participation and Auxiliary Session Lifecycle](../design/worktree-participation-and-auxiliary-session-lifecycle.md)

Plan: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

Product baseline: `815111ffd9314e5aed32dcff70b8dc6ca1dddbe9` (one-file participation-schema bootstrap over common baseline `09eb8ca22f83d1f170551b5ad429edfbe5fdaf62`)

## Baseline and bootstrap evidence — PASS

- common baseline has validated W8.1 and exact G2 as Git ancestors; imported product/test blobs match their sources;
- merge validation used compile/schema/diff/repository structure only and did not replay focused suites;
- bootstrap changes exactly `worktree-participation-v1.json`;
- JSON decode, Draft 2020-12 self-check and valid operational/auxiliary samples pass;
- no task/helper, network, W8.2 dirty-byte import, push, release or cleanup occurred.

An additional common-baseline project test run produced two packaging failures because three newly imported
unreleased source paths are absent from the historical archive inventory. This is preserved as an integration/release
blocker, not counted in W8.3 focused evidence, and grants no release-manifest or packaging write authority.

## Contract and CAS

- strict Draft 2020-12 schema and cross-field rejection matrix;
- append-only revision and prior-event hash CAS; duplicate/stale writes fail atomically;
- exact worktree/HEAD/branch/dirty-fingerprint currentness;
- unsupported version/capability, malformed chain and identity drift become Unknown;
- deterministic bounded projection, zero network and no author/product mutation during inspection.

## Conflict safety

- clean current operational/released worktree does not become an unknown product peer;
- dirty, stale, missing, active-claim or unsupported operational evidence remains blocking Unknown;
- active primary/auxiliary Workstream scope continues to participate normally;
- consumed/retired auxiliary requires released claims, empty active expected writes and non-active runtime;
- no event acknowledges L2/L3, changes another session or grants review/integration readiness.

## Parent and projection

- one auxiliary binds exactly one existing parent Workstream using explicit evidence;
- auxiliary is absent from top-level DAG nodes and appears in a bounded source-linked parent summary;
- operational role is absent from product DAG nodes;
- missing/stale parent prevents collapse and remains Unknown;
- no task/branch/title inference and no fabricated relation, program, phase or series fact.

## CLI and self-host round trip

- declare/transition/inspect round trip uses Git-common-private storage and exact CAS;
- dry-run/no-op behavior is deterministic and write boundaries are explicit;
- three current self-host roles can be declared only after their exact identity/clean/released facts are checked;
- W8.2 refresh removes only the three role/auxiliary Unknowns and preserves unrelated Unknown/review blocking;
- no task creation, auto archive, branch/worktree removal, merge, push, release or network action.

## Focused evidence

- new Core owner tests plus collaboration, relation, CLI and Personal projection regressions pass;
- W8.2-owned dirty Graph presentation/test paths remain untouched until explicit handoff;
- one clean Candidate Freeze and independent immutable-SHA validation bind the exact W8.3 result;
- failure or scope expansion stops without a helper task or unchanged-SHA retry.

## Worktree development evidence

- `tests.test_worktree_participation`: 8/8 PASS in 171.415s. After the sole development failure clarified CAS error
  ordering, the affected append/CAS plus operational and retired-auxiliary subset passed 3/3 in 147.695s.
- Existing exact owners passed 3/3 in 217.762s:
  `test_scope_refresh_ignores_conflicts_between_other_local_workstreams`,
  `test_legacy_task_base_projects_read_only_without_session_rewrite`, and
  `test_projection_reuses_w1_w2_contracts_without_network_or_writes`.
- Graph provider exact methods passed 2/2 in 3.666s; Python compile and Draft 2020-12 schema self-check passed.
- The final combined Worktree-focused run passed all 13/13 owner and regression methods in 405.447s; it remains
  development evidence because no immutable Candidate SHA was available at execution time.
- Bootstrap schema SHA-256 remains
  `14a3d33ac57a0ab5d5e7b5aaaf8cb1c443a61c5a103c1d93c6d83e06e105a849`; its bytes were not edited.
- W8.2 dirty paths remain exactly `workstream_graph_cache.py`, `workstream_graph_presentation.py`,
  `test_unified_observatory.py`, and `test_workstream_relation_graph_observatory.py`; none was modified here.

These are bounded development checks, not immutable-SHA Validation or Candidate Freeze evidence.

## Self-host gate — BLOCKED before writes

Read-only exact identity inspection found Product/Decision (`local-287fe6aa...`) and Execution Coordination
(`local-039b8af0...`) clean with no Workstream sessions, which is compatible with operational/released declarations.
The third required declaration is not currently provable: W8.2-INT exact `5b40b732...` (`local-88d1553a...`) has no
current Workstream session, and parent W8.2's preserved dirty worktree has a session stale for both integration OID
and dirty fingerprint. Consequently released claims, empty active expected writes, non-active runtime and current
parent evidence cannot all be established.

No participation event, fake Workstream session, peer mutation, title/path inference, W8.2 resume, helper task,
archive, cleanup, integration, push, release or network action occurred. The blocker must return to Execution
Coordination. Candidate Freeze and one immutable-SHA focused validation remain pending.

## Self-host participation gate

- one clean W8.3 Worktree Candidate precedes any self-host event write;
- Execution Coordination declares only the two exact clean operational role worktrees and the exact consumed/released
  W8.2-INT auxiliary, using candidate-owned bounded tooling and exact identity/currentness checks;
- the three known no-session Unknown findings disappear after W8.3 refresh, while unrelated Unknown findings remain;
- the same W8.3 task freezes and validates; no bootstrap, validator, G/INT or replacement conversation is created;
- operational/auxiliary events return to Execution Coordination only and do not wake Product/Decision.
