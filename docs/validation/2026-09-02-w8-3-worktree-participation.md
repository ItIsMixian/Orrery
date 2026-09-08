# Validation: W8.3 Worktree Participation and Auxiliary Session Lifecycle

Status: Pre-freeze acceptance evidence complete; exact inherited L2 confirmed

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

## Revision-18 exact-set preflight and confirmation

The task merged exact authority `b0b01fc605fc5a1265a959a3fc0e3dd8c74ae856`; the resulting clean W8.3
HEAD was `8e57632255756e65177ccc6d9f578d5b26366900`. A fresh read-only preflight returned exactly six L2
findings and no unavailable peer, Direct/L3/Unknown finding or exclusive resource. The finding IDs were
`finding-75f651da045114b04f90`, `finding-949836558da683767e48`,
`finding-bd46641347b6443ad06d`, `finding-bf403852ede1b6069f29`,
`finding-c98a803e52b8b6a46eae` and `finding-f0089769d2457ff0aa9a`.

The exact pre-confirmation fingerprint set was
`0ae2e680b80cb2e0d16418ccf5676f5a952c3f01b3dc30e5b7687c5514bd3b89`,
`5f6bdfe8e21cd1173e913e19e3ef27230338512bb5dfb7c43f019e147c53c926`,
`90c13632f0a3febdb6ed85bde7522d3e7674154ab99a61824cbe769ee56acc48`,
`987ce62c8a6c6cdab52511bd62f9a9772340fdfb14b90d17401438548fc4aaaa`,
`be2cec911adb9993f456f870af1c8a3d2b26e9644a4717c86a0b990ecefeb9a8` and
`efde57f2bdb8096624c29e3133d3b434554150a2342cd6f0794d24968975503f`.
Four findings were authority overlaps limited to the shared Plan, DEVLOG, project-structure State and
documentation-system State. G1 and G2 each contributed one semantic overlap limited to
`python -m unittest tests.test_collaboration_contract`. Exact source Candidates
`5dc7e54b0a97810611904954b8f129f871cabedb`, `6159b06438cce16fe7fe65b23e2c93e9b43cb7f1`
and `8cce2e2723d44aef2cc21c62d7297e4c7f39c92b` remained ancestors with empty active expected-write sets.
The participation store and projection both remained exactly 3/3 current chains.

Exactly one member-local `scope refresh --confirm-l2` then bound those six fingerprints, the three
ancestor SHAs and the non-transfer of active claims/product-write authority. It returned allowed L2,
scope revision 2, current session/runtime `active`, `local_work_allowed=true`, all six findings
acknowledged and scope fingerprint
`5ae5c28f68879e7c70b8bf6c76d87fc6f91dfb28d40f99054220b7a263c3c66f`. No helper task, peer
mutation, W8.2 resume, W8.4, integration, push, release or cleanup occurred. Candidate Freeze and the
single immutable-SHA focused validation are the next bounded operations; this pre-freeze record does
not claim either result.

## Revision-24 checkout-portable schema parity correction

Integration validation of the prior Candidate exposed a platform-only test defect: the schema remained the same Git
blob, but the Windows W8.3 checkout presented CRLF bytes while the integration checkout presented LF bytes. Exact
committed blob `c2ca7ba2af7c1d9ded38f7875132b075694ce890` has 4,883 bytes and SHA-256
`eac91a6a5a9462aad4e99d6085be96bcd94aaf9fd837e2f8d585f830471eb559`; the local 5,046-byte checkout normalizes
to those exact bytes by CRLF-to-LF conversion. No schema, loader, event contract or `.gitattributes` change is needed.

The corrected owner test reads `HEAD:<schema-path>` through Git and treats those committed bytes as canonical, while
separately proving that any working-tree byte difference is line-ending-only. Scope revision 6 acknowledges exactly
one inherited W8.1 Authority L2 finding limited to this DEVLOG path; it has no surface/resource evidence and transfers
no active claim or product-write authority. The bounded validation surface remains the exact 13 registered test IDs,
the affected test-file compile and the canonical Git-blob SHA-256 check. `git diff --check` remains a hygiene check,
not a semantic validation surface. Freeze and one immutable-SHA run remain pending at this pre-freeze record.

## Single-pass parent-currentness correction gate

The integrated implementation currently calls full `inspect_worktree_participation()` from inside each peer loop of
`inspect_worktree_overlap()`. With many linked worktrees this repeats the inventory quadratically. More importantly,
when refreshing a parent whose persisted session is stale for a new HEAD, the nested auxiliary scan cannot observe
that parent as current until the outer refresh completes, so the first pass emits a false circular Unknown and takes
approximately 11 minutes in the current self-host.

Pending correction evidence must use one captured inventory, recognize only the current refresh target's validated
provisional parent identity, and preserve Unknown for every unrelated stale/missing parent. The regression is folded
into an existing W8.3 test method; final test registry count must not change. Product behavior outside participation
inspection, event bytes and all existing three self-host chains remain unchanged.

## Revision-28 implementation evidence pending Freeze

The correction now captures one bounded Git worktree inventory, obtains the refresh target and each peer status once
from that inventory, and evaluates participation directly from those captured status records. The target's validated
actual Git identity plus its existing exact Workstream ID is the only provisional parent input; other parent IDs are
admitted only from current captured peer sessions. No event, schema, loader or participation-store byte changes.

The regression remains inside the existing retired-auxiliary owner method and therefore adds no unittest ID or
registry entry. It covers a stale pre-refresh parent accepting its current retired/released auxiliary in one pass,
one inventory and one status capture per considered worktree, omission of a current operational participant from
scope, and a separate auxiliary whose missing parent remains blocking Unknown.

The first exact 9-ID development run preserved one bounded failure: 8/9 passed in 612.746 seconds, while the new
inventory assertion observed two inventory reads because `collect_scope_observation()` did not yet reuse the target's
captured status. The changed implementation then passed that status through the same direct path. The resulting exact
9-ID run passed 9/9 in 219.577 seconds; the eight `WorktreeParticipationTests` IDs are byte-for-byte identical to the
pre-correction method inventory, and the ninth ID is the existing bounded collaboration scope-refresh regression.
Freeze and the one immutable-SHA correction validation remain pending at this pre-freeze record.

## Revision-28 immutable validation and local integration — PASS

The same W8.3 task froze clean exact Candidate `aef91335e70e0a5e559d8db93866082e9fb42a84`, directly parented by
task-description `91ae873d648b129770a591ea2cb46e8d5f2b4ff5`. Freeze receipt
`candidate-freeze-receipt-9276e44c17b1842b72b8e15e` independently hashes to
`93bb1f70ced3e0dc0c2fd28db490aa71a259cbd4e7c5cd46a7c443cbc3f9ed3e`; immutable validation receipt
`candidate-validation-receipt-06d81bc58c35c8ab5efade7e` independently hashes to
`4cbb23bafdf2533ee9fabc9afcd003bc5ceb1861e259746e7e9d9789fcb461b9`. It records the exact existing 9 IDs
selected and passed, zero failures/errors, `candidate_unchanged=true`, `unchanged_retry_performed=false` and
`writes_product=false`.

The unique local integration branch was clean at the Candidate's exact parent, verified the three-path diff, and
fast-forwarded to that exact Candidate. The same 9 IDs passed 9/9 in 231.439 seconds. Changed-owner compile,
canonical participation-schema Git-blob SHA-256
`eac91a6a5a9462aad4e99d6085be96bcd94aaf9fd837e2f8d585f830471eb559`, `git diff --check` and clean-tree
checks also passed. No stash was consumed or deleted; no task/worktree was created, archived or removed; no push,
main, release, W8.2 Freeze/validation or W8.4 write occurred. W8.3 is locally integrated, and the next authorized step
is the existing W8.2/W8.2-INT currentness refresh followed by resuming the same W8.2 branch.
