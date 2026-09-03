# Validation: W8.3 Worktree Participation and Auxiliary Session Lifecycle

Status: Pending formal decision allocation and schema bootstrap

Date: 2026-09-02

Decision proposal: [PO-DEC-W8-3](../decisions/proposals/PO-DEC-W8-3-worktree-participation-contract.md)

Design: [Worktree Participation and Auxiliary Session Lifecycle](../design/worktree-participation-and-auxiliary-session-lifecycle.md)

Plan: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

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

