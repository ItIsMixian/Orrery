# Validation: W8.3 Worktree Participation and Auxiliary Session Lifecycle

Status: Pre-freeze Candidate confirmed; blocked by Candidate Freeze acknowledged-L2 guard mismatch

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

## Self-host participation gate

- one clean W8.3 Worktree Candidate precedes any self-host event write;
- Execution Coordination declares only the two exact clean operational role worktrees and the exact consumed/released
  W8.2-INT auxiliary, using candidate-owned bounded tooling and exact identity/currentness checks;
- the three known no-session Unknown findings disappear after W8.3 refresh, while unrelated Unknown findings remain;
- the same W8.3 task freezes and validates; no bootstrap, validator, G/INT or replacement conversation is created;
- operational/auxiliary events return to Execution Coordination only and do not wake Product/Decision.

## Pre-freeze Candidate and self-host refusal evidence

- exact clean Candidate: `3c8396f26c0ba79a9f2cb89357e1076e1864622c`;
- final bounded development run: 13/13 PASS in 405.447 seconds;
- Python compile, `git diff --check`, strict integrator-schema byte parity and forbidden-path inspection: PASS;
- W8.2's four dirty Graph paths and all package/release/W8.4 paths remained untouched;
- no participation event, Freeze, immutable-SHA Validation, integration, push, release, cleanup or helper occurred.

The gate refused before writes because W8.2 primary's preserved session was stale for integration OID and dirty
fingerprint, while clean detached W8.2-INT exact `5b40b73285d23ba0b6bdd5879ee18ac9e9bf0f93` had no current
Workstream session. Scope revision 17 authorizes Execution Coordination to repair only those two Git-private
currentness inputs using the exact Candidate tooling, then append the three already specified participation events.

Acceptance requires exact before/after identity receipts, a current W8.2 parent session that preserves its expected
writes/findings and dirty bytes, a current paused W8.2-INT session with no expected writes, and exactly three valid
revision-1 participation chains. No Codex task may be created, unarchived or run for this repair. The same W8.3 task
must subsequently merge the committed repair authority, refresh, prove only the three intended Unknowns disappear,
Freeze and perform one immutable-SHA focused validation.

## Revision-17 repair result and bounded L2 gate

The Git-private repair passed: W8.2 primary is current with its dirty bytes and expected writes preserved; W8.2-INT
is current/paused with no expected writes; and the participation store has exactly three revision-1 chains for the
two operational roles and the retired auxiliary. W8.3 clean exact `17ccfed1a40e76621f3ac91941ec5258d6d1bf85` has
authority `1968cb5e549fd79f40bfe00ea727574b42e1c04d` as a parent. Its read-only overlap result has no unavailable peer,
and the three intended role Unknowns are absent.

The refresh preserved six open L2 findings and refused Freeze without confirmation. Acceptance of scope revision 18
requires a pre-confirmation exact-set comparison: four W8.1 authority overlaps limited to the shared Plan, DEVLOG and
two State files, plus one G1 and one G2 semantic overlap limited to the existing collaboration regression surface.
All three exact source Candidates must remain ancestors, with no active expected writes, Direct/L3/Unknown finding or
exclusive resource. A single member-local confirming refresh may then bind the exact current fingerprints and scope
revision. Any set drift is a refusal, not permission to acknowledge a broader result.

## Confirmed scope and Freeze guard refusal

Revision 18 passed its exact-set comparison. W8.3 scope revision 2 is current, active and locally allowed; all six
authorized L2 records remain visible and are completely acknowledged with neither blocking flag set. The zero-write
Freeze dry-run then refused before structural inspection because the current W3.1 implementation treats any retained
finding as unresolved. No commit, Freeze receipt or immutable-SHA test run occurred, and the five W8.3 closeout
documents remain preserved in the same worktree.

Internal-coordination scope revision 19 routes the narrow predicate correction to the existing W3.1 owner and requires
negative coverage for every non-acknowledged or non-L2 case. W8.3 remains stopped until that exact correction is
integrated, the final integration-OID-only session refresh succeeds and the same task can retry Freeze without
discarding its acknowledged audit records.

The first W3.1 correction refresh made no product write and refused Direct/L3 overlap with W8.3's dirty closeout
documents. Revision 20 removes those shared documents from W3.1 ownership and leaves all five W8.3 closeout edits
untouched in the original worktree. W8.3 remains paused while the existing W3.1 task produces only the disjoint
Candidate Freeze code/test correction and its own Validation evidence.
