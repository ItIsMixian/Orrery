# Implementation Planning Record: Internal Coordination Efficiency

Status: W8.1-W8.7 locally validated and integrated; Pilot 010 completed as not adopted

Date: 2026-09-02

First implementation task: `W8.1` — provider-neutral platform binding contract

Repository owner: Project Orrery (`project-orrery`), Core contract surface only

Program path: explicitly absent — `classification-pending` because no accepted W8 phase group exists

Task series: `internal-coordination-efficiency`; intended order `1`; no predecessor is claimed

Product code baseline: `dc21ef74a8f2b4b479ba40f810ad880eeade1b04`

Primary subsystem: `multi-worktree-collaboration`

Affected subsystems: `documentation-system`, `release-and-toolchain`, `context-routing-research`, `test-coverage`

Governing decision: [ADR-0033](../../decisions/0033-dual-plane-event-driven-orrery-coordination.md)

Approved Design: [Dual-plane Event-driven Orrery Coordination](../../design/dual-plane-event-driven-orrery-coordination.md)

## Objective

Replace the long-lived conversational coordination loop with provider-neutral platform binding, an event inbox and a
bounded control snapshot, while keeping product discussion, authority, Worker execution, validation and integration
separate.

## Ownership before dispatch

- The maintainer must decide whether each implementation slice belongs to Project Orrery, `orrery-dispatch`, a host
  coordination runtime/Adapter or another explicitly named repository.
- The read-only Orrery DAG plugin is not a predecessor, owner or required delivery surface.
- The unique integrator must select exact code/authority baselines for every chosen repository.
- Any Core schema path must be bootstrapped by its permitted owner before a non-integrator task writes it.
- Existing Workstream ownership and accepted Candidates must be reconciled so the new work does not claim their files
  or semantics.
- A dated scope revision must list exact expected writes and validation surfaces before any task/worktree is created.

Except for the W8.1 lifecycle already allocated and the W8.2 scope allocated below, no task code, task/worktree,
repository mutation or product write is authorized by this planning record.

## Phase A — contracts and projection

1. Freeze provider-neutral binding, event and control-snapshot schemas without embedding Codex-specific fields.
2. Reuse existing independent Workstream lifecycle, runtime, freshness, validation and cleanup axes.
3. Make Candidate freeze release active write ownership while retaining immutable historical scope; consume W3.1's
   accepted contract rather than implementing a competing owner.
4. Build a deterministic bounded control projection with source links, generation/currentness and Unknown behavior.
5. Detect duplicate active platform bindings and missing/archived execution channels without automatic deletion,
   closure or reassignment.

## Phase B — host coordination runtime and Codex Adapter

6. In the maintainer-selected host coordination owner, add a Codex adapter over documented App Server
   task/status/turn events and current task APIs. Do not assume the read-only DAG plugin repository owns this runtime.
7. Deduplicate unchanged status and emit one logical event per transition.
8. Implement the focus lease: events queue while Product/Decision is in an active turn and never steer or inject user
   input into that discussion.
9. Expose quiet/milestone/attention/critical delivery classes in the existing right-panel surface. Closing the panel
   stops visible refresh, while the bounded local event store remains recoverable without a model daemon.
10. Resolve `workstream_id` to the opaque Codex task ID for open/message operations only when the binding declares the
    required capability.

## Phase C — authority transport and operating policy

11. Generate reference-only initial/resume messages from committed authority and reject a second acceptance checklist.
12. Make summary/final receipt the default inspection route; detailed turn/command/history retrieval requires an
    explicit escalation reason and bounded target.
13. End dispatch turns after acceptance/immediate blocker. Monitoring remains an explicit user choice; unchanged
    running state produces no commentary.
14. Configure the self-host role mapping so Product/Decision uses the dedicated project-scoped 1M project and
    Execution/Workers use the implementation project. Persist only Local-only opaque project references.

## Phase D — role-aware context evaluation

15. Design a new controlled context-routing treatment; do not reuse or reinterpret failed H1/H2/B/S results.
16. Compare the current mandatory entry against role-aware Worker cold-start/resume and Integrator entry on a frozen
    task portfolio with exact pre-write usage and task-quality Oracles.
17. Amend `AGENTS.md` and templates only if the treatment meets its quality and safety gates. Otherwise keep the
    current mandatory chain and ship the coordination gains independently.

## Phase E — additional host adapters

18. Extend the opaque binding/capability contract to Claude Code and DeepSeek Harness only after their real runtimes
    prove status/open/message/attach behavior individually.
19. Unsupported capabilities remain absent/Unknown; no adapter inherits Codex evidence.

## Validation

- deterministic binding, duplicate/orphan and stale-currentness fixtures;
- event deduplication, ordering, reconnect and missed-event reconciliation;
- focus-lease proof that Worker events cannot interrupt an active Product turn;
- bounded snapshot size/pagination and no private payload controls;
- reference-only transport and progressive inspection negative tests;
- Candidate-frozen active-ownership release without validation/closure escalation;
- current two-project self-host routing without treating sidebar membership as DAG evidence;
- provider capability fallback and zero-network Personal behavior;
- controlled before/after context and latency evaluation before any `AGENTS.md` routing switch.

## Hard boundaries

- no Prompt, response, transcript, source/diff body, credential or private path in binding/events/snapshot;
- no background model polling and no Worker event inserted as user input;
- no new decision, approval, relation, validation, merge, cleanup or release authority in derived state;
- no automatic task deletion, closure, rebind, retry, merge, main/tag/push or publication;
- no scope expansion of any current task, including the read-only DAG plugin and active Project Orrery Workstreams;
- no public/default switch or cross-provider support claim without independent evidence.

## Completion definition

- the maintainer can discuss product intent without Worker event interruption;
- Execution resolves Workstream/task/worktree identity without conversational memory;
- ordinary monitoring consumes a bounded current snapshot and emits no unchanged narration;
- blockers and milestones are delivered once with source links and correct priority;
- Candidate, validation, closure and cleanup axes remain independent;
- task messages are reference-only and detailed task output is retrieved only on demand;
- the role-aware context treatment either passes its frozen quality gates or remains unadopted;
- Codex evidence is not generalized to Claude or DeepSeek without adapter-specific Validation.

## 2026-09-02 operational cutover revision 1 — split the completed central session

The maintainer confirmed that the legacy central task completed the U2.5/W3.1 integration and explicitly authorized
the central-session split. This revision authorizes only the host-level cutover, not the binding/event/context-routing
product implementation described above.

Create exactly two new Codex tasks from this committed task-description version:

1. **Orrery · Product and Decision Central** in the dedicated project-scoped 1M Codex project. It is the maintainer's
   normal discussion entry for expression, product exploration and authority authoring after explicit acceptance. It
   does not monitor Workers, replay task output, implement product code or perform integration by default.
2. **Orrery · Execution Coordination** in the implementation Codex project. It performs one-shot authority-first
   create/resume operations only on explicit maintainer request, reads summary/final receipts before detail, and does
   not invent product intent, edit product/authority files, integrate or poll unchanged tasks.

Both tasks use separate Codex-managed worktrees starting from the exact task-description commit. They are operational
role sessions, not Workstream implementation identities: no task code, program/series membership, expected-write set
or product scope is created. Until the event inbox exists, Execution Coordination remains quiet unless the maintainer
asks for status/dispatch or a task explicitly needs attention.

After both new tasks are ready, rename the completed legacy central task as historical with its final integrated SHA.
Keep it recoverable and unarchived during the cutover; do not copy its transcript into either new task, delete it,
modify existing Worker tasks or create additional sidebar/project semantics.

## 2026-09-02 scope revision 2 — W8.1 provider-neutral platform binding contract

The maintainer has approved implementation of the first independently testable Phase A slice. This revision allocates
only `W8.1`; it does not authorize the rest of Phase A or any part of Phase B–E.

### Objective and ownership

W8.1 establishes the versioned, provider-neutral Local-only binding contract between an Orrery Workstream, its
worktree identity and one opaque platform task/session reference. It also implements deterministic inspection of a
bounded binding set for duplicate active bindings and missing or archived execution channels. The implementation
belongs to Project Orrery Core in the `project-orrery` repository.

The unique integrator owns the strict binding-schema bootstrap. W8.1 owns only its Core loader registration and direct
validator/inspection module and must consume the exact bootstrap without rewriting it. It must reuse the existing
lifecycle vocabulary and Candidate-freeze evidence as inputs without rewriting their schemas or owners. Event
envelopes, control snapshots, inbox/runtime behavior and host adapters remain separate future slices.

### Exact implementation scope

The Worker imports exact schema-bootstrap commit `cc2cc0e0176c0413106f02b8a926ef1fd2558785`, whose sole parent is
product baseline `dc21ef74a8f2b4b479ba40f810ad880eeade1b04`, reads the current committed task-description revision and
refreshes its independent branch/worktree Git-private scope before product writes.

Allowed product and test writes are limited to:

- `packages/project-orrery-core/src/project_orrery_core/platform_session_binding.py` (new);
- `packages/project-orrery-core/src/project_orrery_core/schema.py` only to register the new schema resource;
- `tests/fixtures/platform-session-binding/v1/**` (new bounded fixtures);
- `tests/test_platform_session_binding.py` (new focused owner);
- `docs/state/project-structure.md` and `docs/state/documentation-system.md` only for post-implementation current facts;
- this Plan, the corresponding Pending Validation and `docs/DEVLOG.md` only for W8.1 evidence/status closeout.

Any need to modify an existing collaboration, Candidate-freeze, relation, history, maintenance, Observatory, CLI,
Adapter, release, template or other schema path is out of scope and must stop for an authority amendment. Root
`docs/PROGRESS.md` and `docs/HANDOFF.md` remain unique-integrator owned.

### Contract behavior

The new Core contract must:

1. require schema version, Workstream identity, opaque worktree identity, adapter/host identity, opaque platform
   task/session identity, declared capabilities, observed platform status/time and `local-only` visibility;
2. exclude provider-specific fields and reject Prompt, response, transcript, source/diff body, credential and private
   filesystem path payloads;
3. keep platform status independent from Workstream lifecycle, runtime condition, evidence freshness, validation and
   cleanup eligibility rather than deriving one axis from another;
4. produce stable, source-addressable findings for multiple primary active bindings, a missing execution channel and
   an archived/unavailable channel without deleting, closing, rebinding or reassigning anything;
5. fail closed or return explicit Unknown/stale state for unsupported version, malformed/tampered input or insufficient
   currentness evidence;
6. remain deterministic, zero-network and side-effect free.

### Focused validation and exit

W8.1 may run only its new focused owner, existing schema-load compatibility needed by that owner, and
`git diff --check`. Validation must cover the exact cases listed in the corresponding Pending Validation amendment.
No Fast, Checkpoint, Candidate, Promotion, browser/runtime, package/release or cross-provider test tier is authorized.

The task exits with one clean exact Candidate and an evidence update that distinguishes implementation from
validation and release. Integration, push, `main`, tag, Release, publication, cleanup and follow-on dispatch remain
outside W8.1.

### Explicit deferrals

- Phase A event schema/deduplication and compact control-snapshot schema/projection;
- Phase B Codex runtime/Adapter, focus lease and event inbox;
- Phase C authority transport and operating-policy automation;
- Phase D role-aware context evaluation;
- Phase E Claude Code, DeepSeek Harness or other platform Adapters;
- the read-only S1 Orrery Conductor plugin and every current unrelated Workstream.

## 2026-09-02 scope revision 3 — integrator-owned strict binding schema bootstrap

W8.1 acknowledged task-description version `85072bddb92b9a11433d3b1e2cd898e851aec35e` from product baseline
`dc21ef74a8f2b4b479ba40f810ad880eeade1b04`, registered its independent branch/worktree and correctly stopped before
its first product write. Its proposed new `platform-session-binding-v1.json` path triggered
`L3 / direct-or-exclusive-resource-hard-gate`; the worktree remained clean and produced no implementation or test
claim.

This revision assigns preparatory task `W8.1-INT` to the unique integrator. W8.1-INT may add exactly one product
resource:

- `packages/project-orrery-core/src/project_orrery_core/schema/platform-session-binding-v1.json` (new).

The schema must be the strict, provider-neutral, Local-only contract already specified by ADR-0033 and the Approved
Design. The integrator may use only JSON decoding, Draft 2020-12 schema self-check and `git diff --check` for this
bootstrap. It must not implement the loader, validator, inspection findings, fixtures or focused W8.1 owner test, and
must not modify any existing schema, collaboration/Candidate-freeze surface, Observatory, CLI, Adapter, State Doc,
root control document, release or generated-site path.

After one clean exact W8.1-INT bootstrap commit exists, Product and Decision Central must commit a new W8.1 task-
description revision that records the bootstrap SHA and removes the schema resource from W8.1-owned expected writes.
Only then may W8.1:

1. import that exact bootstrap into its existing independent branch without rewriting the schema;
2. retain as task-owned product/test writes only `platform_session_binding.py`, the bounded `schema.py` registration,
   its new fixtures, focused owner test and previously authorized W8.1 evidence/status closeout paths;
3. refresh its Git-private scope against the new committed task-description version; and
4. resume product writes only when the L3 finding is absent and the refreshed scope is allowed.

Any required schema-field change returns to the unique integrator; W8.1 must not bypass, acknowledge, loosen or
replace the bootstrap. W8.1-INT is a safety prerequisite within the already approved W8.1 slice, not authorization
for the rest of Phase A, Phase B-E, S1, any other Adapter, integration, push, `main`, release or cleanup.

## 2026-09-02 scope revision 4 — exact bootstrap accepted for W8.1 import

The unique integrator completed W8.1-INT at exact commit
`cc2cc0e0176c0413106f02b8a926ef1fd2558785`, directly parented by
`dc21ef74a8f2b4b479ba40f810ad880eeade1b04`. Independent inspection confirms that the clean commit adds only
`packages/project-orrery-core/src/project_orrery_core/schema/platform-session-binding-v1.json`; JSON decoding, Draft
2020-12 schema self-check and `git diff --check` pass. This is bootstrap evidence only, not W8.1 implementation or
integration evidence.

W8.1 must import that exact commit, remove the schema path from its Git-private expected writes, bind its refreshed
scope to the task-description commit containing this revision and confirm the prior L3 finding is absent before its
first product write. Its current expected writes are exactly the remaining paths in scope revision 2: the new Core
module, bounded existing schema-loader registration, new bounded fixtures, focused owner test and W8.1-only
State/Plan/Validation/DEVLOG closeout paths. The schema itself is read-only input for W8.1.

No other objective, validation surface or deferral changes. A schema-field change stops W8.1 and returns to the unique
integrator; it does not authorize an in-task rewrite or L3 bypass.

## 2026-09-02 scope revision 5 — freeze the exact W8.1 Candidate without mutation

Existing W8.1 task `01a06401-955e-7202-b414-2b2113554717` produced clean Worktree Candidate
`5dc7e54b0a97810611904954b8f129f871cabedb` on branch `codex/w8-1-platform-session-binding-contract`, directly
parented by bootstrap `cc2cc0e0176c0413106f02b8a926ef1fd2558785`. Its 13 changed paths are confined to the schema
loader registration, new Core owner, bounded fixtures/test and W8.1-authorized Plan/Validation/State/DEVLOG closeout
surfaces; the centrally bootstrapped schema remains unchanged. The Candidate commits a focused-owner 10/10 PASS and
`git diff --check` PASS report, but no Git-private freeze or validation receipt exists for this exact SHA.

The next action is a bounded manual Candidate Freeze by the existing W8.1 task. It may write only Git-private Local-
only lifecycle/scope metadata and one schema-valid `candidate-freeze-receipt-v1`; it receives no product or author-
document write authority. Before the receipt, it must acknowledge the task-description commit containing this
revision and mechanically confirm exact HEAD/branch, clean index/worktree, direct parent, changed/expected paths,
absence of conflict markers and forbidden artifacts, `git diff --check`, and byte parity of the integrator-owned
binding schema with `cc2cc0e0176c0413106f02b8a926ef1fd2558785`.

The receipt must bind W8.1, this task-description version, the existing exact Candidate SHA, relevant-tree hash,
expected paths and performed structural checks, with `validation_status=pending`, zero network and no worktree
removal. After the atomic receipt succeeds, the task may refresh its Git-private session HEAD and transition only to
`candidate-frozen + validation-pending` (`lifecycle_phase=validating`, stopped/paused runtime, evidence still
Unknown). It must not reuse the committed focused test prose as an asynchronous validation receipt or claim
`validated`, `closed`, integrated or cleanup-eligible.

Candidate Freeze runs no unittest, fixture suite, Fast/Checkpoint/Candidate/Promotion stage, package/site/browser
build or provider scan. It must not amend or create a Git commit, edit the Candidate, integrate, push, start a second
W8.1, start the Graph cache/visibility repair or start any deferred coordination phase. The freeze receipt is the sole
return artifact; independent exact-SHA validation requires a later committed authority revision.

## 2026-09-02 scope revision 6 — W8.2 Graph currentness and primary visibility repair

The maintainer approved a new independent repair after the live self-host remained at Graph generation 2, captured at
`2026-09-02T21:26:16Z` and refreshed at `21:26:43Z`, while later Git-private session/relation facts existed. Health
still claimed `ready / atomic-refresh-complete`. Inspection found no production caller of
`invalidate_workstream_graph_cache`; the watcher observed only invalidation generation. The same cached projection
contained current blocked W8.1 but presentation omitted it because it was neither an edge endpoint nor an active tip.

### Safe sequence and dependencies

| Task | Scope | Dependency | Start state |
|---|---|---|---|
| `W8.2` | bounded Graph input-currentness reconciliation and current attention-node visibility | no implementation dependency on W8.1; must not read from or modify its Candidate | approved first slice |
| `W8.3` | explicit parent binding, `primary/auxiliary` execution role, folded auxiliary detail and consumed-session retirement | W8.1 binding must be independently validated and available in a unique-integrator-selected common baseline; W8.2 must be reconciled first | not authorized to start |
| `W8.4` | Execution-first event return, dedup/focus-safe Product escalation and lifecycle-playbook automation | W8.1 binding plus W8.3 auxiliary model; host owner/Adapter must be explicitly selected | not authorized to start |

W8.2 is in task series `internal-coordination-efficiency` with intended order `2`, but no causal predecessor or gate
is inferred from series order. It starts from product code baseline
`dc21ef74a8f2b4b479ba40f810ad880eeade1b04` using the task-description commit containing this revision. Known schema
bootstrap: none. The repository owner is Project Orrery (`project-orrery`); primary subsystem is
`documentation-system`, affected subsystems are `multi-worktree-collaboration` and `test-coverage`.

### W8.2 expected writes

Product/test writes are limited to:

- `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_cache.py`;
- `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_presentation.py`;
- `scripts/docsite/serve_orrery.py` only if required to expose the corrected cache health without duplicating cache
  semantics;
- `tests/test_unified_observatory.py`;
- `tests/test_workstream_relation_graph_observatory.py`;
- `docs/validation/2026-09-02-w8-2-graph-currentness-primary-visibility.md` only for exact Candidate evidence.

W8.2 must preserve the existing cache and Graph contracts. It adds no schema, Core session/relation writer, platform
binding, auxiliary role, event inbox, Adapter, execution action or author-document projection. It must not touch the
W8.1 branch/Candidate/receipt/private session, Graph history/relation facts, program/series membership, ELK ownership,
release/package surfaces, root `PROGRESS`/`HANDOFF`, generated site or another Workstream.

### W8.2 behavior and validation

The cache watcher must coalesce both explicit invalidation-generation changes and bounded input-manifest fingerprint
drift. A stable drift advances one local delivery generation and runs the provider once; unchanged observation runs
neither. Health must stop claiming ready as soon as drift is known, and an input change during refresh must not publish
a falsely current result. The default full succession view and semantic ledger must admit every matching current,
non-historical attention session even without an edge or active-tip status; it preserves the real blocked/paused/
waiting/failed/Unknown label and creates no synthetic relation, classification or tip.

The exact validation matrix is the dedicated Pending Validation linked below. The focused implementation owner is
`python -m unittest tests.test_unified_observatory tests.test_workstream_relation_graph_observatory`, plus
`git diff --check` and one bounded loopback self-host fixture proving post-ready drift, non-ready transition, one
atomic latest-state refresh, advanced generation, updated API/presentation and unchanged-idle zero rerun. No broader
Fast/Checkpoint/Candidate/Promotion, package, release or network tier is authorized.

### W8.2 preauthorized lifecycle and escalation

Execution Coordination may run the complete normal playbook without another Product-plane transition approval:

1. create one independent W8.2 branch/worktree, bind the exact authority SHA and register/confirm scope before writes;
2. implement and iterate only within expected writes and accepted behavior;
3. after focused PASS, freeze one clean exact Candidate with `validation_status=pending` and no tests inside freeze;
4. run the same authorized focused matrix independently against the immutable SHA and append PASS/FAIL receipt;
5. on FAIL, return to the same W8.2 task for a new Candidate only when the correction stays inside expected writes and
   behavior; do not auto-retry an unchanged SHA;
6. on PASS, send an integration request and exact receipts to Execution Coordination; do not integrate implicitly.

All blocker/milestone/completion returns go to the dispatch-supplied Execution Coordination `return_to`; the Worker or
Validator must not message Product/Decision directly. Escalate to Product/Decision only for an authority delta,
product/acceptance choice, path or schema expansion, conflict with W8.1/another frozen Candidate, or a safety boundary
not resolved here. W8.3, W8.4, the separate final-page startup correction, S1 and all other phases remain unstarted.

Pending Validation: [W8.2 Graph Currentness and Primary Visibility](../../validation/2026-09-02-w8-2-graph-currentness-primary-visibility.md).

## 2026-09-02 scope revision 7 — release frozen/integrated active claims before W8.2 writes

W8.2 task `01a0642e-eaaf-7141-8979-f148cb8a27aa` registered revision 1 at exact task-description
`ccbd12edc9403bba681d8e8d88ac80d16dabe6bd` and remained clean with zero product writes. Its scope refresh correctly
stopped at three L3 findings: the shared Internal Coordination Plan and Validation still appeared in frozen W8.1's
active expected-write registration, while `tests/test_workstream_relation_graph_observatory.py` remained registered
to integrated W3.1. L2/Unknown findings were not acknowledged or waived.

Current evidence justifies a bounded Git-private ownership release without changing either Candidate:

- W8.1 exact `5dc7e54b0a97810611904954b8f129f871cabedb` has schema-valid freeze receipt
  `candidate-freeze-receipt-3453db01888be40b81723117`, receipt SHA-256
  `28e2ffa7030a1738b2a56014bb7e22b65149d09bf3405da0ea5414c10a203510`, and a clean paused/validating session at that
  exact HEAD. ADR-0030 requires Candidate Freeze to release active write ownership while the receipt retains the
  immutable historical expected paths. Reopening after validation failure requires a new scope revision.
- W3.1 exact `2296853f5009ef7f5c1307452fbdd9a8f096c9c2` is mechanically an ancestor of integrated protected-main baseline
  `dc21ef74a8f2b4b479ba40f810ad880eeade1b04`; its registered worktree is clean. Existing authoritative integration
  evidence already says that exact child entered the baseline and must not resume.

Before W8.2 resumes, Execution Coordination must arrange one bounded unique-integrator reconciliation of Git-private
state only:

1. verify the exact receipt/hash/session/clean-tree facts above and recheck W3.1 ancestry against `dc21ef74...`;
2. clear W8.1's active expected-write claims while preserving its receipt, Candidate, validating/paused status,
   validation-pending state, historical scope and worktree; do not mark it validated, closed or cleanup-eligible;
3. retire W3.1's stale active write claims as integrated historical ownership while preserving its branch, exact
   commit, worktree and audit history; do not delete, rewrite, rerun or release anything;
4. write no product or author-document file and create no replacement Workstream/session.

After that reconciliation succeeds, the existing W8.2 branch must fast-forward/import the task-description commit
containing this revision, keep the shared Plan and Internal Coordination Validation as read-only governing inputs,
and register a new scope revision with exactly the scope-revision-6 expected-write set. No test-owner substitution is
required: the dedicated W8.2 Validation remains its evidence file, and the existing two focused test owners may be
used after W3.1 active ownership is retired. W8.2 may write only if a fresh mechanical scope inspection returns
allowed with all three named L3 findings absent. Remaining L2/Unknown findings are not waived; if they still prohibit
writes, W8.2 stops and returns their exact IDs to Execution Coordination.

This revision does not acknowledge L3, mutate W8.1/W3.1 source, authorize W8.1 validation, expand W8.2 paths or start
W8.3/W8.4/Graph auxiliary modeling/event routing/integration/push/release/cleanup.

## 2026-09-02 scope revision 8 — integrator-owned active-ownership guard correction

The revision-7 Git-private reconciliation completed without product/author writes: W8.1 and W3.1 top-level active
`expected_writes` are empty, while their receipts, lifecycle/history, branches, commits and worktrees remain intact.
A fresh W8.2 read-only simulation retired the W3.1 shared-test L3 but retained
`finding-a235ee57471273c1354c` and `finding-307107437e7673aed6f5`. Core reconstructed the same Plan/Validation paths
from immutable W8.1 Candidate-diff provenance and treated two committed-only branch observations as active direct L3.
W8.2 remains clean and blocked with zero product writes.

This behavior contradicts ADR-0030's accepted rule that Candidate Freeze releases active write ownership while
preserving immutable historical scope. It is a guard implementation defect, not authority to rewrite lineage,
baselines or the frozen Candidate. Preparatory task `W8.2-G1` is assigned to the unique integrator as a central guard
bootstrap. It may modify only:

- `packages/project-orrery-core/src/project_orrery_core/collaboration.py`;
- `tests/test_collaboration_contract.py`;
- `docs/validation/2026-09-02-w8-2-active-ownership-guard.md`.

The correction must preserve full pairwise topology/provenance diagnostics. For one Workstream's scope-refresh
decision, committed-only path observations are historical/integration provenance, not active write claims. A same-
path direct L3 remains only when both sides expose an active source (`expected`, `staged`, `unstaged` or `untracked`),
or when an exclusive resource independently requires L3. Different committed OIDs must remain visible for later
review/integration diagnostics but cannot alone block unrelated product writes or imply lineage. Authority/semantic
L2 and unavailable-peer Unknown findings remain recorded; the correction must not auto-acknowledge them or make an
incomplete review ready.

W8.2-G1 validation is limited to `python -m unittest tests.test_collaboration_contract` and `git diff --check`.
Fixtures must prove committed-only divergence does not become an active direct L3 after the peer has released write
ownership; both-active writers, dirty/expected overlap and exclusive resources still hard-stop; authority L2 and
Unknown continue to require their existing handling. No schema, CLI, Workstream source, Candidate, session, relation,
Graph, Adapter, release or generated-site path may change.

After one clean exact W8.2-G1 commit exists, the existing W8.2 task imports that commit and the task-description
revision containing this amendment, then refreshes its unchanged six-path expected-write set. It may make one explicit
member-local L2 confirmation only if fresh findings contain no direct/exclusive conflict and the confirmation states
that shared Plan/Validation are read-only governing inputs; this is not an Unknown acknowledgement or review-ready
claim. Product writes require `local_work_allowed=true`. Any remaining L3 stops; incomplete Unknown may permit local
implementation under existing semantics but must continue blocking freeze/review/integration until mechanically
resolved. No `--no-local-worktrees`, peer removal, fabricated lineage or central override is allowed.

Pending Validation: [W8.2 Active-ownership Guard](../../validation/2026-09-02-w8-2-active-ownership-guard.md).

## 2026-09-02 scope revision 9 — exact-workstream L2 confirmation CAS

W8.2 successfully imported task-description revision 8 and exact W8.2-G1 commit
`6159b06438cce16fe7fe65b23e2c93e9b43cb7f1`. Its clean revision-2 scope retains exactly the six revision-6 expected
paths and reports no Direct or exclusive-resource L3. One bounded `--confirm-l2` attempt then failed atomically with
`finding acknowledgement scope revision does not match the finding`; W8.2 performed zero product, test or author-
document writes and did not retry or bypass the guard.

The failure is a Core scope-confirmation CAS defect. `refresh_workstream_scope` advances the accepting Workstream's
revision and recomputes pairwise findings, but acknowledgement validation currently accepts a revision when it
matches any finding binding rather than the exact binding for the acknowledging Workstream. Pairwise peers may
legitimately remain at older revisions, and Unknown findings may contain an unavailable peer. The current API cannot
unambiguously prove which Workstream binding the member is acknowledging.

Preparatory task `W8.2-G2` is assigned to the Project Orrery unique integrator. Its product baseline is exact
W8.2-G1 commit `6159b06438cce16fe7fe65b23e2c93e9b43cb7f1`; its authority baseline is the task-description commit containing
this revision. It may modify only:

- `packages/project-orrery-core/src/project_orrery_core/collaboration.py`;
- `tests/test_collaboration_contract.py`;
- `docs/validation/2026-09-02-w8-2-scope-confirmation-cas.md`.

The correction must bind every acknowledgement to an explicit acknowledging Workstream ID and require an exact
`scope_bindings` match for that Workstream and its current revision. Matching a peer's revision is insufficient;
missing, duplicate or stale local bindings fail closed. `refresh_workstream_scope` and stored single-finding
acknowledgement must pass the current session Workstream ID and prevalidate every eligible L2 acknowledgement before
the single private-session write, preserving atomic failure. Recomputed fingerprint changes retire/stale prior
acknowledgements under the existing reconciliation contract; they must not be transferred to a new binding.

Authority and Semantic L2 findings may receive only the local member's acknowledgement. Unknown findings may record
that same local partial acknowledgement, but unavailable/remote members remain outstanding, so
`acknowledgement_complete=false` and review/freeze/integration remain blocked. Direct/L3 remains unacknowledgeable.
The fix must not infer peer consent, rewrite a peer scope, fabricate lineage, weaken exclusive-resource handling or
change the existing local-work-versus-review-ready distinction.

W8.2-G2 validation is limited to `python -m unittest tests.test_collaboration_contract` and `git diff --check`.
Fixtures must cover unequal peer revisions, rejection of a peer-only/stale/duplicate local binding, atomic multi-
finding failure, stale acknowledgement on fingerprint change, partial Unknown acknowledgement and unchanged L3
rejection. No schema, CLI, Graph, Workstream source, Candidate, Git-private session fixture outside the focused test,
Adapter, release or generated-site path may change.

After one clean exact W8.2-G2 commit exists, the existing W8.2 task must import that commit and this authority
revision, refresh its unchanged six-path scope, and make exactly one member-local L2 confirmation with the reason
that the shared Internal Coordination Plan and Pending Validation are read-only governing inputs. It may begin Graph
product writes only if the result says `local_work_allowed=true`, contains no Direct/exclusive L3 and leaves every
incomplete Unknown explicitly review-blocking. Another CAS failure, any L3, path expansion or semantic decision
returns to Execution Coordination without retry.

This guard task does not start W8.3/W8.4, final-page startup correction, S1, another Adapter, integration, push,
release or cleanup.

Pending Validation: [W8.2 Scope-confirmation CAS](../../validation/2026-09-02-w8-2-scope-confirmation-cas.md).

## 2026-09-02 scope revision 10 — collapse recursive helpers into the existing W8.2 path

The maintainer rejected the proliferation of four visible W8.2-family tasks and explicitly authorized a bounded
consolidation. This revision supersedes any interpretation of revisions 7–9 that permits another W8.2 task, helper,
branch or worktree. The only primary implementation task remains the existing `W8.2`; `W8.2-INT`, `W8.2-G1` and
`W8.2-G2` are temporary auxiliary operations that must converge back into that task rather than form peer product
Workstreams.

### Preserved audit facts

- existing W8.2 is clean on `codex/w8-2-graph-currentness-primary-visibility` at exact
  `6159b06438cce16fe7fe65b23e2c93e9b43cb7f1`; it has imported the revision-7 reconciliation lineage and the full
  W8.2-G1 commit, but has made no Graph product/test write;
- W8.2-INT is clean at exact `5b40b73285d23ba0b6bdd5879ee18ac9e9bf0f93`; it performed only the recorded
  Git-private reconciliation and has no product delta to import;
- W8.2-G1 is clean at the same exact `6159b064...`; its three-path guard correction and final focused 33/33 PASS are
  already present on the W8.2 primary branch, while its private session still exposes stale active claims;
- W8.2-G2 is safely stopped on detached exact authority `dfb2eccfe40216d7c83d42a7517a2ec6edf6be6d` with only
  `collaboration.py` and `test_collaboration_contract.py` modified. Its two 37-test runs each ended in the same single
  fixture error: an unconditional `unlink()` targeted absent `untracked/same-path.txt`. It has no commit, no updated
  Validation and no `git diff --check` result;
- W8.1 and W3.1 top-level active expected writes are empty. The remaining ownership collision comes from the stale
  W8.2-G1/W8.2-G2 auxiliary registrations, not from renewed W8.1/W3.1 write authority.

### One sequential recovery path

No step below may overlap another product-writing step.

1. Reuse the existing W8.2-INT task for one Git-private-only action: verify that W8.2 primary already contains exact
   W8.2-G1 `6159b064...`, then release W8.2-G1 active expected-write claims and stop its runtime. Preserve its commit,
   branch, session history, test evidence and worktree; do not mark it validated, integrated into Canonical, closed or
   cleanup-eligible. W8.2-INT writes no product or author document.
2. After that receipt, resume the existing W8.2-G2 task once. Its stopped dirty worktree must move to the exact
   task-description commit containing this revision without discarding or overwriting the two dirty paths. Preserve
   the current implementation, make only the minimum fixture correction for the reproduced absent-file `unlink()`
   error, update the existing W8.2-G2 Validation with both failed runs and the final result, then run exactly
   `python -m unittest tests.test_collaboration_contract` and `git diff --check`. If either still fails, stop and
   return the exact evidence; do not retry, expand scope or create a replacement task. If both pass, create one clean
   exact commit containing only the three revision-9 paths and return it to Execution Coordination.
3. After independent receipt inspection, resume only the existing W8.2 primary task. It may fast-forward/import the
   revision-10 authority lineage and the exact G2 commit, refresh its unchanged six-path Graph scope and perform one
   member-local L2 confirmation bound to `W8.2-graph-currentness-primary-visibility` and the exact current local scope
   revision returned by refresh. Graph writes may resume only when `local_work_allowed=true`, no Direct/exclusive L3
   exists and every incomplete Unknown remains explicit and review-blocking. Another failure returns to coordination
   and stops; it never creates an INT/G helper.
4. Once W8.2 primary has consumed the exact evidence, Execution Coordination may release the remaining auxiliary
   active claims and archive the W8.2-INT and W8.2-G1 task conversations. It may archive W8.2-G2 only after its exact
   commit is present in W8.2 primary. Archiving is reversible and does not authorize branch/worktree removal, Git
   history deletion, closure, cleanup, integration, push or release.

### Coordination ceiling

- `create_thread`, a new task code, a new worktree and any `W8.2-*` successor are forbidden for this recovery;
- at most one of W8.2-INT, W8.2-G2 or W8.2 primary may be active at a time;
- every receipt returns to Execution Coordination. During this maintainer-directed recovery, Execution Coordination
  reports only to the current coordinating conversation; Product/Decision remains paused and receives no Worker or
  auxiliary event;
- ordinary completion, freeze, validation and in-scope correction follow the existing revision-6 playbook without a
  new authority turn. Only a real path/schema/semantic/acceptance/safety delta stops the line for maintainer review;
- no W8.3/W8.4, final-page startup correction, S1, integration, push, release, cleanup or Graph product expansion is
  authorized here.

The corresponding recovery evidence remains in
[W8.2 Scope-confirmation CAS](../../validation/2026-09-02-w8-2-scope-confirmation-cas.md), while the primary Graph
acceptance remains in
[W8.2 Graph Currentness and Primary Visibility](../../validation/2026-09-02-w8-2-graph-currentness-primary-visibility.md).

## 2026-09-02 scope revision 11 — correct the G2 multi-L2 fixture without semantic expansion

Existing W8.2-INT completed revision-10 step 1: W8.2 primary and W8.2-G1 were clean at exact `6159b064...`; only the
G1 Git-private record changed, clearing top-level active expected writes and pausing runtime while preserving all
product, branch, worktree, session and evidence history. The resulting private-record SHA-256 is
`3e3c6e07e181523c0a7596f1739291e9523147263eadccbc515555eb7271e492`.

Existing W8.2-G2 then preserved its two dirty paths while moving to task-description `384cded...`, applied only the
authorized missing-file cleanup correction and ran the focused owner once. The 37-test run failed after 554.849
seconds because `test_w8_2_g2_refresh_prevalidates_all_l2_findings_before_private_write` expected a synthetic failure
on the second L2 acknowledgement, while its fixture gave both sessions the same active expected path. Core correctly
classified that condition as Direct/L3 and rejected `--confirm-l2` before any acknowledgement. This is a fixture
construction defect, not authority to weaken Direct/L3 handling or change the G2 Core implementation.

Revision 11 authorizes only the existing G2 task to restructure that one test fixture so the local session and at
least two peer observations use non-overlapping paths but share the validation surface required to produce multiple
Semantic L2 findings. The fixture must prove at least two eligible local L2 acknowledgement calls, inject the
synthetic failure on the second call and preserve the private session byte-for-byte. It must not create an overlapping
active path, an exclusive resource or any Direct/L3 finding.

No additional Core behavior, test method, product/authority path, task, branch or worktree is authorized. G2 updates
its existing Validation with all three preserved failures and the final result, runs exactly one more
`python -m unittest tests.test_collaboration_contract` and one `git diff --check`, then either creates the single clean
three-path G2 commit or stops on the exact failure. All other revision-10 sequencing and coordination ceilings remain
unchanged; Product/Decision remains paused and all receipts return through Execution Coordination to the current
coordinating conversation.

## 2026-09-02 scope revision 12 — replace stale local scope by exact Workstream identity

The revision-11 fixture successfully produced multiple non-overlapping Semantic L2 findings and no Direct/L3, but its
single authorized 37-test run failed after 608.455 seconds on the first acknowledgement with
`finding acknowledgement scope revision does not match the finding`. G2 stopped without retry, Validation update,
commit or `git diff --check`.

Read-only inspection identifies the bounded implementation defect. `compute_overlap_findings` validates each input by
copying its scope mapping. After an accepted L2 expansion increments the local revision, `refresh_workstream_scope`
currently removes the old local scope from `overlap["scopes"]` by Python object identity. The copied old local scope is
therefore retained beside the new observation. Both versions produce the same finding key; deterministic
deduplication can retain the stale local binding, while acknowledgement correctly supplies the new local revision.

Revision 12 authorizes only the existing G2 task to replace that identity comparison with an exact exclusion of every
prior scope whose `workstream_id` equals the current session Workstream ID. All peer scopes remain unchanged and in
their existing order. No finding kind, severity, fingerprint material, Direct/L3 rule, acknowledgement requirement,
scope-revision increment or write atomicity may change.

G2 must retain the revision-11 multi-L2 fixture and add/assert only what is necessary to prove that recomputation uses
one new local binding and never the stale prior local binding. To avoid another long feedback cycle, it first runs only
`tests.test_collaboration_contract.CollaborationContractTests.test_w8_2_g2_refresh_prevalidates_all_l2_findings_before_private_write`.
If that method fails, G2 stops and does not run the module. If it passes, G2 updates the existing Validation with all
four preserved failures and runs exactly one full `python -m unittest tests.test_collaboration_contract`, followed by
one `git diff --check`. PASS permits the single clean three-path G2 commit; any failure stops without retry, new task
or scope expansion. Revision-10 sequencing, archiving gates and temporary return routing remain unchanged.

## 2026-09-02 scope revision 13 — prioritize the complete coordination workflow over Graph-only closure

W8.2 completed its four-file Graph implementation and the authorized focused matrix: 30 tests and `git diff --check`
passed. Candidate Freeze correctly refused because three incomplete Unknown findings remained. Exact Local-only audit
mapped those findings to the Product/Decision operational worktree, the Execution Coordination operational worktree
and the retired W8.2-INT auxiliary worktree. None is an unknown product Worker, but none has an explicit contract that
lets the scope guard distinguish an operational/auxiliary worktree from an unobserved Workstream participant.

The maintainer confirmed that Graph currentness is only one supporting slice and that the full low-context,
Execution-first workflow is the required outcome. W8.2 must therefore preserve its dirty in-scope implementation and
remain paused; it must not commit, freeze, suppress Unknown, register fake Workstreams, remove role worktrees or create
another helper. The execution order is revised as follows:

1. independently validate the existing frozen W8.1 binding Candidate using the same W8.1 task;
2. select a clean common baseline and start W8.3 before W8.2 Freeze, so explicit operational/primary/auxiliary
   participation is available without title/path inference and without hiding an unknown product worktree;
3. resume the same W8.2 task after W8.3 evidence makes the three worktree roles mechanically explicit, then perform
   its preauthorized Freeze and immutable-SHA validation;
4. proceed directly to W8.4 Execution-first return, event deduplication, focus-safe Product escalation and lifecycle
   playbook automation;
5. continue the remaining control-snapshot, progressive-inspection/reference-transport and role-aware context slices
   before claiming the internal coordination workflow complete. Additional platform adapters remain last and do not
   block the Codex path.

### Existing W8.1 exact-SHA validation

No new validator task is created. Existing W8.1 task validates immutable Candidate
`5dc7e54b0a97810611904954b8f129f871cabedb`, frozen by receipt
`candidate-freeze-receipt-3453db01888be40b81723117` with SHA-256
`28e2ffa7030a1738b2a56014bb7e22b65149d09bf3405da0ea5414c10a203510`. It may write only a schema-valid Local-only
candidate-validation receipt and the W8.1 Git-private lifecycle/evidence fields required by that receipt. It performs
no product, author-document or Git commit write.

Validation is limited to exact candidate/parent/branch/clean-tree checks, parity of the integrator-owned binding
schema, `python -m unittest tests.test_platform_session_binding` and `git diff --check`. A PASS receipt may transition
W8.1 from validating/paused/evidence-Unknown to review-ready/paused/evidence-current while preserving separate
integration, closure and cleanup axes. A failure remains validation-failed and does not mutate the Candidate or retry
unchanged SHA. The receipt returns to Execution Coordination and then only to the current coordinating conversation;
Product/Decision remains paused.

This revision does not yet authorize W8.3 product writes, a common-baseline merge, W8.2 commit/freeze, W8.4, Graph
expansion, integration, push, release, cleanup or a new task. Those actions require their exact subsequent authority
after the W8.1 validation receipt is inspected.

## 2026-09-02 scope revision 14 — W8.3 decision and implementation preparation

W8.1 independent exact-SHA validation passed for Candidate `5dc7e54b0a97810611904954b8f129f871cabedb`: validation
receipt `candidate-validation-receipt-2520d5c772f7ef7549a04c16` has SHA-256
`33b12dd50bd39c9281431b3447a18c63e7fab287f6cc5e2078f01813b892365d`, 10/10 focused methods and
`git diff --check` passed once, and the Git-private lifecycle is review-ready/paused/evidence-current with zero
findings. W8.2 remains paused with its four dirty Graph files and 30/30 development evidence preserved.

The bounded W8.3 audit found that neither Git-worktree `is_primary` nor W8.1 binding `is_primary` can represent
operational participation, auxiliary parentage, claim release or Graph collapse. Because this changes a cross-module
conflict-safety boundary, proposed decision
[ADR-0034](../../decisions/0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md), its Approved
Design and Pending Validation are now allocated by the unique integration worktree.

### Common baseline and schema bootstrap

No current clean SHA contains both validated W8.1 binding and the W8.2-G1/G2 scope guard corrections. After formal
decision allocation, the unique integrator may create one clean local common-baseline commit descended from this
authority line that deliberately imports exact W8.1 `5dc7e54...` and exact G2 `8cce2e2...`, preserving current
revision-14 author documents. Product paths do not overlap; conflicting Plan/Validation/State/DEVLOG text must be
resolved to current facts rather than selected wholesale. Do not include W8.2 dirty Graph bytes. Reuse existing exact
receipts and run only structural/diff/schema checks required to prove the merge; do not replay either focused suite.

The same unique integrator then bootstraps exactly one new product resource,
`packages/project-orrery-core/src/project_orrery_core/schema/worktree-participation-v1.json`, in one clean commit.
Validate only JSON decoding, Draft 2020-12 schema self-check and `git diff --check`. No helper task/session/worktree is
created for either integration or schema bootstrap.

### W8.3 implementation owner and paths

W8.3 belongs to Project Orrery and starts only from the exact common baseline plus schema bootstrap. Its product/test
writes are limited to:

- `packages/project-orrery-core/src/project_orrery_core/schema.py`;
- `packages/project-orrery-core/src/project_orrery_core/worktree_participation.py` (new);
- `packages/project-orrery-core/src/project_orrery_core/collaboration.py`;
- `packages/project-orrery-core/src/project_orrery_core/workstream_relations.py`;
- `packages/project-orrery-cli/src/project_orrery_cli/worktree.py`;
- `packages/project-orrery-observatory/src/project_orrery_observatory/active_task_projection.py`;
- `scripts/docsite/build_workstream_relation_graph.py`;
- `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_relation_graph.py`;
- `tests/test_worktree_participation.py` (new);
- `tests/test_collaboration_contract.py`;
- `tests/test_workstream_relations.py`;
- `tests/test_personal_observatory.py`;
- W8.3-only State/Plan/Validation/DEVLOG closeout paths.

W8.3 must not modify W8.2's dirty `workstream_graph_cache.py`, `workstream_graph_presentation.py`,
`tests/test_unified_observatory.py` or `tests/test_workstream_relation_graph_observatory.py`. W8.2 owns the later
cache-manifest inclusion and final presentation regression after W8.3 handoff.

### Dispatch and lifecycle gate

W8.3 is not dispatched from the ADR-allocation commit. An exact common-baseline SHA, exact schema-bootstrap SHA and a
fresh no-L3 scope result are required first. Its eventual task uses one primary
conversation only, GPT-5.6 Sol/medium standard configuration, a complete implementation→freeze→immutable-SHA
validation→integration-request playbook, and Execution Coordination as the only return route. No INT/G/helper or
separate validator task is permitted.

Pending Validation: [W8.3 Worktree Participation and Auxiliary Session Lifecycle](../../validation/2026-09-02-w8-3-worktree-participation.md).

## 2026-09-02 scope revision 15 — dispatch one W8.3 primary task

The unique integration worktree allocated ADR-0034 and created the required clean inputs without a helper task:

- common baseline `09eb8ca22f83d1f170551b5ad429edfbe5fdaf62` has exact W8.1
  `5dc7e54b0a97810611904954b8f129f871cabedb` and exact G2
  `8cce2e2723d44aef2cc21c62d7297e4c7f39c92b` as ancestors;
- every W8.1 product/test blob and every G2 product/test/Validation blob matches its exact source;
- Python compile, W8.1 Draft 2020-12 schema check, `git diff --check` and repository gates passed without replaying
  either focused suite;
- schema bootstrap `815111ffd9314e5aed32dcff70b8dc6ca1dddbe9` is a one-file child of that common baseline and adds only
  `packages/project-orrery-core/src/project_orrery_core/schema/worktree-participation-v1.json`; JSON decode, Draft
  2020-12 self-check, operational/auxiliary sample validation and `git diff --check` passed.

W8.3 task code is `W8.3`; Workstream ID is `W8.3-worktree-participation-auxiliary-lifecycle`; repository owner is
Project Orrery. Its product baseline is exact `815111ffd9314e5aed32dcff70b8dc6ca1dddbe9`; its task-description version is the commit containing this
revision. It is series `internal-coordination-efficiency`, intended order 3, and explicitly depends on validated W8.1
plus the G1/G2 guard corrections in the common baseline. It does not depend on W8.2 dirty Graph bytes.

### Exact implementation and validation boundary

W8.3 consumes the integrator-owned schema read-only and may write only the revision-14 W8.3 paths. The W8.2-owned
cache/presentation and two dirty Graph tests remain forbidden. Focused validation is limited to the new participation
owner plus the listed collaboration/relation/CLI/Personal/provider owners, `git diff --check`, strict schema byte
parity and zero-network/no-author-document-write checks. Test selection must be named and bounded before execution;
failure inside the approved paths returns to the same task and never creates a helper.

### Complete no-helper lifecycle

1. Create exactly one W8.3 task/worktree from baseline `815111ffd9314e5aed32dcff70b8dc6ca1dddbe9`; bind this authority and register its exact scope.
2. Implement and run bounded development checks, then create one clean Worktree Candidate commit. Do not call it
   frozen while operational/auxiliary Unknowns remain.
3. Execution Coordination inspects that exact Candidate and, using only its bounded CLI/API, writes explicit current
   Local-only participation events for the clean Product/Decision and Execution Coordination operational worktrees
   and the consumed/released/retired W8.2-INT auxiliary under parent W8.2. Exact HEAD/worktree/dirty/current claim
   preconditions must pass; otherwise stop. No title/path inference, fake Workstream session or peer mutation is
   permitted.
4. Resume the same W8.3 task, refresh scope, require the three role Unknowns to disappear without suppressing any
   unrelated Unknown, then perform Candidate Freeze with validation pending.
5. Resume the same task for one immutable-SHA focused validation. PASS may request common-baseline integration; FAIL
   may correct only within the same paths and task, with no unchanged-SHA retry.

All task events return to Execution Coordination and then to the current coordinating conversation while Product/
Decision remains paused. `create_thread` is authorized exactly once for the W8.3 primary task; no INT/G/validator or
successor task is allowed. No W8.2 resume, W8.4, integration, push, main, release, automatic cleanup or worktree
removal is authorized by this revision.

## 2026-09-02 scope revision 16 — preserve the common-baseline package refusal without scope drift

After the revision-15 authority commit, an additional clean-tree `tests.test_project_orrery` run was attempted as an
integration diagnostic. Fourteen runnable methods completed with two expected packaging failures: the current
historical archive inventory does not list the newly imported unreleased W8.1 module/schema or the W8.3 participation
schema bootstrap. No product test, schema validation or W8.3 contract check failed.

This evidence does not authorize W8.3 to edit release manifests, historical v0.3.1 inputs, packagers, component
versions or package tests. The focused W8.3 baseline remains usable because its exact compile/schema/diff/repository
gates passed and the package refusal is outside its implementation/validation surface. Any later common integration,
Promotion or release remains blocked until a separately authorized release owner reconciles new unreleased source
inventory without rewriting historical assets.

W8.3 dispatch, paths, lifecycle and no-helper ceiling remain exactly revision 15. The task must not run or claim the
failing package methods as W8.3 evidence.

## 2026-09-02 scope revision 17 — repair legacy self-host session currentness without a new task

The sole W8.3 task completed its authorized implementation and produced clean pre-freeze Candidate
`3c8396f26c0ba79a9f2cb89357e1076e1864622c`. Its final bounded development run passed 13/13 methods in 405.447
seconds; Python compile, `git diff --check`, strict schema byte parity and the no-W8.2-dirty-path boundary passed.
The self-host gate then stopped before any participation event write because the preserved W8.2 primary session was
stale for integration OID and dirty fingerprint, while the clean retired W8.2-INT worktree had no Workstream session.
This is a legacy Git-private currentness migration, not a W8.3 product/schema change.

Execution Coordination is the only repair owner. It may use the exact W8.3 Candidate's bounded Core/CLI against the
existing worktrees, but it must not create, unarchive, message or run another Codex task. It may perform only this
ordered Git-private sequence:

1. Reinspect all targets immediately before writing. W8.2 primary must still be exact
   `8cce2e2723d44aef2cc21c62d7297e4c7f39c92b` with exactly its four preserved dirty Graph paths. W8.2-INT must still
   be clean detached exact `5b40b73285d23ba0b6bdd5879ee18ac9e9bf0f93`. Product/Decision and Execution
   Coordination must each remain clean at their inspected exact HEAD. Any identity or content drift stops the
   sequence.
2. Refresh the existing W8.2 primary Workstream session once using the candidate-owned scope operation, without L2
   confirmation or product/author-document writes. Preserve its exact Workstream ID, expected-write set, finding
   history and dirty bytes. The operation may leave the runtime blocked, but the resulting session must be current
   for exact HEAD, branch, integration OID and dirty fingerprint.
3. In the existing W8.2-INT worktree, write one reconstructable session for Workstream `W8.2-INT`, primary subsystem
   `multi-worktree-collaboration`, scope revision 1, no expected writes, no series/lineage/platform inference, and
   only this Plan plus the existing W8.2 scope-confirmation and W8.3 Pending Validation as governing evidence. Then
   transition only its runtime to `paused` and evidence freshness to `current`; do not claim validation,
   integration, closure or cleanup eligibility.
4. Dry-run and then append exactly three revision-1 participation events: Product/Decision as
   `operational/product-decision/active/released`; Execution Coordination as
   `operational/execution-coordination/active/released`; and W8.2-INT as
   `workstream/auxiliary`, parent `W8.2-graph-currentness-primary-visibility`, `retired/released`. Each event must bind
   the freshly inspected worktree ID, HEAD, nullable branch and dirty fingerprint. No other chain may be written.
5. Inspect the three stored events and both repaired sessions. Return only hashes, revisions, exact identities and
   any refusal reason to the existing W8.3 task through Execution Coordination.

After those receipts pass, the same W8.3 task may merge this exact committed task-description revision into its
existing branch so the revision is an ancestor of the final Candidate. It must preserve both the revision-16 package
refusal and its existing Candidate evidence, refresh its own Git-private scope/session, and verify that only the three
known role/auxiliary Unknowns disappear. It may then perform the already authorized Freeze and one immutable-SHA
focused validation. A repair refusal, an unrelated disappearing Unknown, an extra changed path or a test failure
returns to Execution Coordination and stops. No W8.2 product resume, W8.4, helper, new task, integration, push,
release, cleanup or worktree removal is authorized by this revision.

## 2026-09-02 scope revision 18 — confirm only the inherited W8.3 L2 set

Revision 17 succeeded: W8.2 primary now has a current session preserving its four dirty Graph paths; W8.2-INT has a
current paused session with no expected writes; and exactly three current participation chains describe
Product/Decision, Execution Coordination and retired/released W8.2-INT. After W8.3 merged revision 17 at clean exact
`17ccfed1a40e76621f3ac91941ec5258d6d1bf85`, the three intended role/auxiliary Unknowns disappeared and
`unavailable_peers` became empty. No unrelated Unknown was suppressed.

The subsequent zero-product-write scope refresh returned only local-member-confirmation-required for six L2
findings: four authority overlaps with validated W8.1 on this shared Plan, `docs/DEVLOG.md`,
`docs/state/project-structure.md` and `docs/state/documentation-system.md`; one semantic overlap with W8.2-G1; and
one semantic overlap with W8.2-G2. Both semantic findings are limited to the existing
`tests.test_collaboration_contract` validation surface. There is no Direct/L3/Unknown finding, exclusive resource or
unavailable peer. Exact W8.1 `5dc7e54b0a97810611904954b8f129f871cabedb`, G1
`6159b06438cce16fe7fe65b23e2c93e9b43cb7f1` and G2 `8cce2e2723d44aef2cc21c62d7297e4c7f39c92b` are all
ancestors of W8.3 exact `17ccfed...`; their sessions expose no active expected writes. This is inherited baseline and
authorized closeout overlap, not concurrent product ownership.

The same W8.3 task may merge this exact committed revision, perform a read-only overlap inspection and then issue one
member-local L2-confirming scope refresh only when the current finding set still consists of exactly:

- four `authority` L2 findings against `W8.1-provider-neutral-platform-binding-contract`, with path evidence limited
  to the four files named above;
- one `semantic` L2 finding against `W8.2-G1`, with no path or exclusive-resource evidence;
- one `semantic` L2 finding against `W8.2-G2-scope-confirmation-cas`, with no path or exclusive-resource evidence.

The confirmation reason must bind the exact refreshed scope revision, current finding fingerprints and the three
ancestor SHAs above, and state that no active claim or product-write authority is transferred. If the count, peer,
kind, severity, path, validation surface, exclusive resource, ancestry or participation currentness differs, the
task must not confirm anything and must return the new evidence to Execution Coordination.

When the exact set is confirmed and `local_work_allowed=true`, the same task may run the already authorized Freeze
dry-run/apply and one immutable-SHA focused validation. It may update only its existing W8.3 closeout documents and
Git-private receipts. No W8.2 product resume, W8.4, new task/helper, integration, push, release, cleanup or worktree
removal is authorized here.

## 2026-09-02 scope revision 19 — restore the existing Candidate Freeze owner for acknowledged L2

Revision 18's exact-set gate passed and one confirming refresh produced W8.3 scope revision 2 with
`local_work_allowed=true`; all six L2 findings are retained as `acknowledged`, `acknowledgement_complete=true`,
`blocking=false` and `review_ready_blocked=false`. Freeze nevertheless refused because the current implementation in
`candidate_freeze.py` rejects any non-empty `session.findings` list. ADR-0030 and the collaboration Design require
only unresolved scope findings to block Freeze and explicitly retain confirmed local L2 as auditable Acknowledged
records. The unconditional list-presence check is therefore an implementation defect, not a new policy choice.

Reuse the existing W3.1 task `W3.1-fast-candidate-freeze-asynchronous-validation`; do not create a correction task,
helper, validator or new worktree. From the exact task-description commit containing this revision, W3.1 may reacquire
active write ownership only for:

- `packages/project-orrery-core/src/project_orrery_core/candidate_freeze.py`;
- `tests/test_candidate_freeze.py`;
- `docs/validation/2026-09-01-w3-1-fast-candidate-freeze-and-asynchronous-validation.md`;
- `docs/state/release-and-toolchain.md`;
- `docs/state/test-coverage.md`;
- `docs/DEVLOG.md`.

The correction must fail closed unless every retained finding is a complete, locally acknowledged L2 whose
`blocking` and `review_ready_blocked` flags are both false. Empty findings remain valid. Malformed entries, partial or
stale acknowledgement, L3, Direct, Unknown, open/blocking findings and blocked scope expansion must continue to
refuse Freeze. Add focused positive and negative regression coverage, run only
`python -X utf8 -m unittest tests.test_candidate_freeze`, Python compile for the changed owner and `git diff --check`,
then return one clean exact correction commit to Execution Coordination. W3.1 must not touch the dirty W8.3 or W8.2
worktrees, participation/session records, other product owners, integration, push, release or cleanup.

After the correction passes, the unique integrator may import only that exact W3.1 commit into the clean integration
line, inspect the resulting diff and run the same focused owner once. Execution Coordination then refreshes the
existing W8.2 and W8.2-INT sessions only for the final integration OID, without changing participation events. The
same W8.3 task may merge that exact integrated correction, refresh its already confirmed scope and retry Freeze plus
one immutable-SHA validation. No W8.4 or later slice starts until W8.3 and W8.2 complete their existing gates.

## 2026-09-02 scope revision 20 — isolate the W3.1 correction from W8.3 closeout ownership

The existing W3.1 task fast-forwarded cleanly to revision 19 and rewrote only its own Git-private session at scope
revision 11. Its full-local refresh correctly refused before product writes: including `docs/DEVLOG.md` and
`docs/state/test-coverage.md` created Direct/L3 overlap with W8.3's currently dirty closeout. The old integration
source also could not interpret the three new participation chains, leaving two unavailable-session L2 findings.
No code, test or author document was changed.

W3.1 remains the correction owner, but its active write set is now reduced to exactly:

- `packages/project-orrery-core/src/project_orrery_core/candidate_freeze.py`;
- `tests/test_candidate_freeze.py`;
- `docs/validation/2026-09-01-w3-1-fast-candidate-freeze-and-asynchronous-validation.md`.

The unique integrator will update release/test State and DEVLOG only after importing the correction, so W3.1 does not
compete with W8.3 for closeout files. Before W3.1 refreshes, Execution Coordination must rebind the existing W8.2 and
W8.2-INT sessions only to the final task-description integration OID while preserving all other fields and keeping
the participation store at exactly three events/chains. W3.1 may then run the exact W8.3
`8e57632255756e65177ccc6d9f578d5b26366900` Core/CLI as read-only scope/session tooling against its own worktree,
after verifying those Core files have no worktree delta from that commit. It must not merge or copy W8.3 product
bytes.

Rewrite W3.1's session monotonically to the three paths above and run one full-local participation-aware scope
refresh. Continue only if no Direct/L3/Unknown or unavailable peer involves W3.1 and local work is allowed. Any L2
must be limited to the exact three-path correction and explicitly covered by revision 19; otherwise stop. The code
predicate, focused owner command and all other boundaries remain revision 19. Return one clean correction commit;
do not Freeze W3.1, mutate participation, touch W8.3/W8.2, create a task, integrate, push, release or clean up.

## 2026-09-02 scope revision 21 — integrate the Freeze correction and resume the same W8.3

The existing W3.1 task produced reviewed clean correction `01c8d5ebd0697855456f65b1609506b07888a2b5`, changing
only `candidate_freeze.py`, `tests/test_candidate_freeze.py` and W3.1 Validation. It binds every retained
acknowledgement to the current session Workstream, scope revision, member and finding fingerprint; a schema-valid
peer-binding revision cannot substitute for the current binding. The unique integration branch fast-forwarded that
exact commit and independently passed `tests.test_candidate_freeze` 8/8 in 207.214 seconds, changed-owner compile and
`git diff --check`.

After the commit containing this revision becomes the fixed integration OID, Execution Coordination performs one
Git-private-only currentness refresh for existing W8.2 and W8.2-INT, preserving all fields except integration OID and
keeping participation at exactly three events/chains. It then resumes only the existing W8.3 task. W8.3 currently
has exactly five authorized dirty closeout documents preserved after the old Freeze refusal. To merge the final
task-description/correction ancestry without losing them, it may stash only those exact five paths, verify the
worktree clean, merge the exact integration commit, then restore the same stash and require the restored path set and
bytes to match. It must not stash or rewrite product code.

W8.3 then refreshes its own session with the participation-aware Core. If the only findings are the same four W8.1
authority L2 and two G1/G2 semantic L2 classes authorized by revision 18, with no Direct/L3/Unknown, unavailable peer,
exclusive resource or active peer write, one current member-local confirmation is preauthorized. Any set drift
stops. With a current active locally allowed session, W8.3 runs the corrected Freeze dry-run/apply against the exact
task-description SHA and then one immutable-SHA W8.3 focused validation. Its closeout must also add the deferred W3.1
integration fact to test-coverage State and DEVLOG while preserving its existing W8.3 evidence.

No new task/helper, W8.2 product resume, W8.4, unrelated test suite, push, release, cleanup or worktree removal is
authorized. A W8.3 PASS returns the exact Candidate/freeze/validation receipts to Execution Coordination for unique
integration review.

## 2026-09-03 scope revision 22 — integrate validated W8.3 and complete the existing W8.2

W8.3 completed revision 21 without another task. Clean Candidate
`e4b07d3485fd6b89e6cf677bbd91ba6ad3020478` descends from pre-Freeze merge
`9761865fa0bde8bf8688a794cc05264430c74b01`, which contains exact integration/task-description
`b19f63df595ae9ccb19a87a482787e7bd12e03dd`. Candidate Freeze receipt
`candidate-freeze-receipt-f40c6d13edf5f6726faf0da0` has independently recomputed SHA-256
`8f53232276912998a2ea2d7dbfa7200b2b72c82cc9d66a48de6d954a498f006f`; immutable validation receipt
`candidate-validation-receipt-1c79580c5e26fc131db97120` has independently recomputed SHA-256
`6be7354507eeaa06e5431d94202f414362df886090cd3bba8fef938ec345a0a2`. It records 13 selected/13 passed,
zero failed/errors, `candidate_unchanged=true` and `writes_product=false`. The worktree is clean; its recoverable
pre-merge stash remains preserved and is not cleanup authority.

The unique integrator may merge only exact W8.3 Candidate `e4b07d...` after this revision is committed, preserve this
revision and the Candidate's five closeout documents, and require the complete diff to remain limited to the recorded
W8.3 implementation/test/closeout surface. Integration verification is the same 13-method W8.3 focused selection,
changed-owner compile, canonical participation-schema hash, `git diff --check` and a clean integration tree. It must
not consume or delete the Worker stash, archive/remove a task/worktree, push, release or promote `main`.

After W8.3 integration, Execution Coordination refreshes existing W8.2 and W8.2-INT Git-private sessions only to the
final integration OID, preserving the three participation chains. Resume only the existing W8.2 primary task and
preserve its exact four dirty Graph files by a path-bounded stash/merge/restore byte check. W8.2 may then use the now
integrated participation projection to refresh its existing scope, remove only the three role/auxiliary Unknowns and
retain every unrelated finding. One member-local confirmation is preauthorized only when no Direct/L3/Unknown,
unavailable peer, exclusive resource or active peer write remains and all L2 entries are confined to its already
authorized Graph/currentness scope.

The same W8.2 task may make only the minimum in-scope cache-manifest/presentation adjustment required by the integrated
W8.3 participation source, update its existing Validation, run its already recorded focused Graph matrix plus
`git diff --check`, and perform corrected Candidate Freeze followed by one immutable-SHA focused validation. Failure
returns to Execution Coordination without another task. If the exact W8.2 Candidate passes immutable validation and
changes only its preauthorized paths, the unique integrator is conditionally authorized to import that exact SHA,
rerun the same bounded owners and synchronize current State/DEVLOG/PROGRESS/HANDOFF. This conditional integration does
not authorize push, release, cleanup or W8.4 product writes.

## 2026-09-03 scope revision 23 — make W8.3 schema parity checkout-portable

The unique integrator merged exact validated W8.3 Candidate `e4b07d...` under revision 22, producing integration
`b99ceac`. The exact 13-method integration run stopped with one failure in
`test_registered_schema_and_bootstrap_bytes_are_exact`: the root checkout hashed LF working-tree bytes as
`eac91a6a5a9462aad4e99d6085be96bcd94aaf9fd837e2f8d585f830471eb559`, while the W8.3 worktree hashed CRLF bytes as
the recorded `14a3d33a...`. Both checkouts resolve the schema to the same Git blob
`c2ca7ba2af7c1d9ded38f7875132b075694ce890`; only checkout EOL materialization differs. The other 12 methods produced
no second failure, and no follow-on compile/hash/diff command ran after the failing unittest exit.

Reuse the same W8.3 task; do not create a correction task. From the exact commit containing this revision it may
change only:

- `tests/test_worktree_participation.py`;
- `docs/validation/2026-09-02-w8-3-worktree-participation.md`;
- `docs/state/test-coverage.md`;
- `docs/DEVLOG.md`.

The test must treat the committed Git blob as canonical parity evidence and may additionally prove that working-tree
bytes differ only by platform EOL normalization. It must not change the schema, loader, event contract, product code,
`.gitattributes` or accepted behavior. Run the same exact 13 methods, affected test compile, canonical Git-blob
SHA-256, and `git diff --check`; then Freeze and validate one new exact Candidate in the same task. Any semantic JSON
difference, blob mismatch, extra path or second test failure stops.

If the corrected Candidate has the current integration/task-description commit as an ancestor, changes only the four
paths above, carries a valid Freeze receipt and passes the immutable 13-method validation with Candidate unchanged,
the unique integrator is conditionally authorized to fast-forward that exact SHA and rerun the same 13 methods plus
blob/compile/diff checks. No new task, W8.2 resume, W8.4, push, release, cleanup, stash deletion or worktree removal is
authorized until this portability correction is integrated.

## 2026-09-03 scope revision 24 — keep generic diff hygiene out of semantic ownership

W8.3 fast-forwarded cleanly to revision 23, preserved the recoverable stash and wrote no product or author document.
Its four-path session rewrite registered `git diff --check` as a validation surface, causing four new semantic L2
findings against otherwise disjoint W8.1/W8.1-INT/G1/G2 tasks; the fifth finding was the expected DEVLOG authority L2
against W8.1. There was no Direct/L3/Unknown, unavailable peer, exclusive resource or path overlap, but revision 23
correctly stopped on the changed set before confirmation.

`git diff --check` is a repository-wide structural hygiene command, not a task-owned semantic test or acceptance
surface. W8.3 must continue to execute and report it, but must not register that generic command in its Git-private
`validation_surfaces`. This amendment changes only scope metadata; it does not suppress a finding, alter the overlap
evaluator or weaken the required check.

The same W8.3 task may fast-forward to the exact commit containing this revision, rewrite its existing session
monotonically with the same four expected writes and the exact 13 test IDs, affected-test compile and canonical
Git-blob parity as validation surfaces, excluding only generic `git diff --check`. Perform one participation-aware
full-local refresh. Continue only if the resulting set is empty or contains exactly one Authority L2 against
`W8.1-provider-neutral-platform-binding-contract` on `docs/DEVLOG.md`, with no other path/surface/resource evidence.
One member-local confirmation of that exact single finding is preauthorized; any other finding stops.

After `local_work_allowed=true`, execute the unchanged revision-23 correction and all four checks, including the
unregistered-but-mandatory `git diff --check`, then Freeze and immutable-validate once. The revision-23 conditional
integration rule remains in force. No new task, schema/product/`.gitattributes` edit, W8.2/W8.4, push, release,
cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 25 — reconcile integrated exact test IDs through the existing CI7 owner

W8.3 corrected Candidate `40be96334763f2652c274dbd979c2fec36eab128` is now the clean integration HEAD after a
fresh 13/13 PASS, test compile, canonical Git-blob SHA-256 and `git diff --check`. The existing W8.2 task subsequently
converged its participation-aware scope, preserved four exact Graph paths, passed its 30/30 development matrix and
froze clean Candidate `917ff765d9764dd8fc8afd81249b99583ee260df`. Freeze receipt
`candidate-freeze-receipt-c66216ee8ad150a9b7178475` independently hashes to
`5b4b66be331ba2a94024aee30830830efa06bfd055affef3a8d9d75f6aa181e6`.

The one immutable validation request correctly stopped before loading tests because final unittest discovery at the
Candidate found 495 methods while `scripts/ci/change-mapping.json` registered 467. Failed receipt
`candidate-validation-receipt-9be8d5215bdc83b11adf9af5` independently hashes to
`ca6f762a2aa607357ebaaa2dfec1c6b0a5b527483c313f9eca7b631924c7e467`; it records `runner-error`, Candidate
unchanged, no retry, zero passed/failed and one registry-consistency error. A read-only discovery/set comparison—not a
validation retry—proved exactly 28 unregistered IDs and zero stale IDs:

- one new W3.1 acknowledged-L2 Candidate Freeze method;
- seven W8.2-G1/G2 collaboration ownership/confirmation methods;
- all ten `PlatformSessionBindingTests` methods from W8.1;
- W8.2's manifest-drift and current-attention Graph regression methods;
- all eight `WorktreeParticipationTests` methods from W8.3.

Reuse existing CI7 task/branch `codex/ci7-validation-routing-precision-total-cost`; do not create another task. Its
clean source `111f4abc47b8122aee5469db4489ad6fb0dee75a` is already an integration ancestor, although the former linked
worktree directory is absent. The unique integrator may recreate exactly that linked worktree at its recorded Local-
only path on the same existing branch, then CI7 fast-forwards to the task-description commit containing this revision.

CI7 may write only `scripts/ci/change-mapping.json` and
`docs/validation/2026-08-30-ci7-validation-routing-precision-total-cost.md`. Add exactly those 28 current IDs using
the existing owner surface/shard/dependency vocabulary and conservative existing stage/cost conventions. Do not add
or remove a shard, path mapping, portfolio, test method, stage, budget, lane, required check, workflow or reuse rule.
Run read-only discovery parity (495/495, unregistered/stale zero), existing `tests.test_ci_validation`,
`scripts/ci/validate_ci.py --all` and `git diff --check`, then return one clean commit through Execution Coordination.

If the exact two-path CI7 correction passes, the unique integrator may import it, repeat those same registry checks
and synchronize CI7 State/DEVLOG. Execution Coordination then refreshes W8.2/W8.2-INT sessions to the new integration
OID and resumes the same W8.2 task. W8.2 must merge the registry correction, creating a new Candidate SHA; it may not
retry validation of unchanged `917ff765...`. After updating only its existing Validation, it performs a new Freeze
and exactly one immutable focused validation. The revision-22 conditional W8.2 integration rule then applies. No
W8.4 product write, push, release, cleanup, stash deletion or worktree removal is authorized here.

## 2026-09-03 scope revision 26 — validate registry parity on the frozen W8.2 test tree

The existing CI7 task added exactly 28 registry entries in its two authorized files, but correctly stopped without a
commit when discovery on authority baseline `7f23871...` reported 493 methods against 495 entries. The only two stale
entries were W8.2's manifest-drift and current-attention methods, which exist in frozen Candidate `917ff765...` but
not yet in the integration tree. Removing those entries would recreate W8.2's registry refusal; importing W8.2 into
Canonical before validation would violate the lifecycle gate.

Keep the same CI7 task and its exact two dirty paths. It may stash only those files, require a clean worktree, merge
the exact task-description commit containing this revision and exact frozen W8.2 Candidate
`917ff765d9764dd8fc8afd81249b99583ee260df` as a validation-only development baseline, then restore the two files and
prove their byte/path set unchanged. This ancestry does not mark W8.2 validated or integrated and must retain its
failed receipt and no-retry fact.

On that combined tree, CI7 runs the unchanged revision-25 evidence: 495/495 discovery parity with zero missing/stale,
existing `tests.test_ci_validation`, `scripts/ci/validate_ci.py --all` and `git diff --check`. It may then commit only
`scripts/ci/change-mapping.json` and its existing CI7 Validation. No W8.2 product/test byte may be edited by CI7.

If the clean CI7 commit passes and has both this task-description and exact `917ff765...` as ancestors, Execution
Coordination resumes the same W8.2 task and fast-forwards to that commit. W8.2 updates only its existing Validation,
creates a new Freeze Candidate SHA and performs one immutable focused validation; this is not a retry of unchanged
`917ff765...`. The revision-22 conditional integration applies only after the new receipt passes. No new task,
formal CI tier, W8.4, push, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 27 — refresh W8.2 from pre-Freeze session identity

Revision 26 produced clean CI7 commit `ce16688bbacbb4eb58218178780b62adb471a49e`, whose ancestry contains both the
current authority line and frozen W8.2 Candidate `917ff765...`; exact registry parity is 495/495 and the bounded CI7
checks pass. Before resuming W8.2, Execution Coordination correctly found that W8.2's private session still describes
the pre-Freeze worktree: HEAD `40be963...`, dirty fingerprint `a81d694f...` and integration OID `40be963...`, while the
actual named branch is clean at frozen HEAD `917ff765...` with clean fingerprint `a4e20a42...`. This expected
post-Freeze identity transition was not explicit in revision 26, so no state was changed.

Execution Coordination may perform one Git-private-only refresh of the existing W8.2 session to its exact current
clean identity and the integration OID containing this revision. Preserve Workstream/scope identity, expected writes,
finding/history, platform binding, failed validation receipt, lifecycle/evidence axes and no-retry fact; change only
the mechanically derived HEAD, branch, merge base, dirty fingerprint, integration OID and capture/currentness fields.
W8.2-INT may still receive only the same integration-OID currentness refresh. Participation events remain exactly
three chains and must not be appended or transitioned.

After both sessions are current, resume the same W8.2 task. It merges exact CI7 `ce16688...` and the exact authority
commit containing this revision so both are ancestors, refreshes its own session again for that clean combined HEAD,
updates only its existing W8.2 Validation, creates a new Freeze Candidate and performs one immutable focused
validation. The old `917ff765...` request is never retried or rewritten. Any change to W8.2 product/test bytes,
registry contents, receipt history or participation evidence stops. Revision-22 conditional integration remains the
only merge authority after PASS; no new task, W8.4, push, release, cleanup or stash deletion is authorized.

## 2026-09-03 scope revision 28 — single-pass parent currentness and bounded participation inspection

W8.2 merged the validated CI7 registry and revision-27 authority without changing its four product/test blobs. Its
one authorized post-merge scope refresh ran for approximately 11 minutes and again emitted
`local-worktree-participation-unknown` for path hint `local-a9ec...`, although the target is the current, retired,
released W8.2-INT auxiliary. The refresh began while the parent W8.2 session was stale for the new merge HEAD; it
called the high-level all-worktree participation inspector for each peer, which recursively rescanned all worktrees
and could not see the parent as current until after the outer refresh persisted its session. The result is both
quadratic local inspection and a false one-pass circular Unknown. No W8.2 file or validation receipt changed.

Reuse the existing W8.3 task; do not create a correction task. The accepted ADR-0034 behavior remains fail-closed:
only the current refresh target may use its validated actual Git identity plus existing Workstream ID as a
provisional parent in that same transaction; every unrelated stale/missing parent remains Unknown. Implement one
bounded worktree inventory and direct participation evaluation from captured peer status rather than recursively
invoking the all-worktree inspector for each peer.

W8.3 active writes are limited to:

- `packages/project-orrery-core/src/project_orrery_core/collaboration.py`;
- `packages/project-orrery-core/src/project_orrery_core/worktree_participation.py` only if a bounded direct-inspection
  API adjustment is necessary;
- `tests/test_worktree_participation.py`, folding the regression into an existing test method so final unittest ID
  inventory remains unchanged;
- `docs/validation/2026-09-02-w8-3-worktree-participation.md`.

The regression must prove: one parent refresh recognizes its current retired auxiliary without a second pass; each
peer status is captured once rather than through N-by-N recursive inventory; operational participants remain omitted;
and an unrelated stale/missing parent still returns blocking Unknown. Run the existing W8.3 participation owner plus
the bounded collaboration scope-refresh regression, changed-owner compile and `git diff --check`. Freeze and
immutable-validate one exact W8.3 correction Candidate in the same task.

If the exact Candidate passes, the unique integrator may import it, rerun the same bounded owners and synchronize
State/DEVLOG. Execution Coordination then refreshes W8.2/W8.2-INT to the new integration OID and resumes the same W8.2
combined branch; its next single post-merge refresh must complete without `local-a9ec...` or any other
Direct/L3/Unknown before a new Freeze/validation attempt. No new test ID/registry mutation, task, W8.4, push, release,
cleanup or stash deletion is authorized.

## 2026-09-03 scope revision 29 — register the existing W8.2 Graph cache surface

W8.3 single-pass Candidate `aef91335e70e0a5e559d8db93866082e9fb42a84` is locally integrated and the same
9-ID integration verification passed. The existing W8.2 branch merged that integration as clean
`5bc50e772905e5e8a5f649b57e4fde7be0e15ca7`; one scope refresh plus the already preauthorized member-local
confirmation produced a current active session with zero findings and no Direct/L3/Unknown. W8.2 then froze new clean
Candidate `b845e3c6a97bd5e95f6ff20921acc80b92afb702` under receipt
`candidate-freeze-receipt-58763226aefdc3c5117d39a4` (SHA-256
`3764b52aa73df11db5efe3e75d8c34bf65939173df76879074591558130fcbf5`).

Its single immutable focused validation stopped before test selection in 2.736089 seconds because
`packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_cache.py` has no generic entry
in the existing `observatory-graph` path mapping. Failed receipt
`candidate-validation-receipt-ec555bb9b715f0f66db8fdec` has SHA-256
`39ee0d36ed625b099331f31eeba617da808d8a7ad10c53d0d6eca0acafd4911d`, records zero selected/executed IDs,
Candidate unchanged and no retry. This is routing metadata incompleteness, not a product-test result.

Reuse the existing CI7 task/branch; do not create another task. It must preserve its prior validated registry commit
and may write only `scripts/ci/change-mapping.json` plus
`docs/validation/2026-08-30-ci7-validation-routing-precision-total-cost.md`. Against a combined tree containing this
task-description revision and exact W8.2 Candidate `b845e3c6...`, add only the cache module path to the existing
generic `observatory-graph` mapping. The two already registered W8.2 exact tests must continue to reference that
surface through their existing dependencies; do not add a test ID or change owner, shard, stage, cost, budget, lane,
workflow, acceptance, lease or no-repeat behavior. Prove 495/495 discovery parity, zero missing/stale IDs, the existing
CI7 owner, `scripts/ci/validate_ci.py --all`, one focused router dry-run for the exact W8.2 surface and
`git diff --check`; return one clean two-path commit.

After PASS, Execution Coordination refreshes only the existing W8.2/W8.2-INT sessions to the resulting integration
OID and resumes the same W8.2 task. W8.2 merges the exact correction, updates only its existing Validation and creates
a new Candidate SHA before exactly one immutable focused validation. It must not retry or rewrite unchanged
`b845e3c6...`. The revision-22 conditional integration rule applies only after the new receipt passes. No new task,
W8.4, product/test edit by CI7, push, main, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 30 — bind immutable focused validation to the exact owner runner

Revision 29 produced clean descendant W8.2 Candidate `8bbf5ae4ab9047ef0412bbac809b2a2f2f3f4955`, directly parented by
CI7 correction `fbdece9fc7f69f2e3a2f18f5c141b5a0a6fd7a54`. Freeze receipt
`candidate-freeze-receipt-d4f00e9f0fdbfce2040f1421` has SHA-256
`60f0847c4285d1c92957bcd75ecad1e5fe4ed695fe5b047e2175dde63cecb582` and all structural checks true.
Its one validation attempt stopped before executing tests because `validate_change.py --stage focused --task-phase
candidate` is contract-invalid: CI7 reserves formal `focused` leases for `iterating`, while this Plan requires an
immutable frozen-Candidate focused result. Failed receipt `candidate-validation-receipt-ab41c7c3eabbbd8b9c19a2fc`
has SHA-256 `c379d4cbd94422a1171cb91690cf1e17a52e0c4b736ccf3529229511d1929e34`, records zero executed IDs,
Candidate unchanged and no retry. The path mapping is now complete; this failure is a runner-entry mismatch.

Reuse the same W8.2 task and preserve every failed receipt. Execution Coordination may refresh W8.2 and W8.2-INT
Git-private currentness to the exact task-description/integration commit containing this revision. W8.2 then imports
that exact authority, refreshes its unchanged six-path scope, and may perform exactly one member-local L2 confirmation
only when findings are empty and the L2 decision is limited to the already authorized Plan/Internal/W8.2/CI7
Validation ancestry; any Direct/L3/Unknown, unavailable peer, exclusive resource, product/test/registry-byte drift or
extra path stops.

After the confirmation, W8.2 updates only its existing Validation and creates a new descendant Candidate SHA. Its
single immutable focused validation must use the existing exact owner surface rather than a formal CI7 lease:
run `python -m unittest tests.test_unified_observatory tests.test_workstream_relation_graph_observatory` once against
the clean frozen checkout, require exactly 30 selected/passed methods and zero failure/error, run `git diff --check`,
and emit one SHA-bound `orrery-test-shard-result-v2` with `stage=focused`. Record that result through the existing
Candidate Validation receipt contract. Do not invoke `validate_change.py --stage focused --task-phase candidate`,
change the task phase to iterating, substitute Fast/Checkpoint/Candidate/Promotion, or rerun any failed SHA.

If the new receipt is `validated`, Candidate unchanged, and the diff remains limited to the previously authorized
W8.2/CI7 ancestry plus its existing Validation, the revision-22 conditional local integration applies. No new task,
product/test/registry edit, W8.4, push, main, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 31 — confirm the exact consumed-CI7 authority provenance

After CI7 correction `fbdece9fc7f69f2e3a2f18f5c141b5a0a6fd7a54` was consumed, Execution Coordination refreshed
its current Git-private session, cleared active expected writes and set runtime paused while preserving scope and
finding history. W8.2's next unconfirmed refresh at clean `9058b3ad78b03ac0d04c9e0e23eedb69faabdca1` still returns one
Authority L2 because CI7's committed Validation remains historical provenance. This is expected audit retention, not
an active write claim.

Reuse the same W8.2 task. After importing this task-description revision and refreshing currentness, it may confirm
exactly one logical finding only when all of these values match: finding ID
`finding-2e348075fd0dc6933f80`; kind/severity `authority/l2`; path
`docs/validation/2026-09-02-w8-2-graph-currentness-primary-visibility.md`; Workstreams exactly
`CI7-validation-routing-precision-total-cost` and `W8.2-graph-currentness-primary-visibility`; CI7 session current,
runtime paused and active expected writes empty; no other finding, Direct/L3/Unknown, unavailable peer, exclusive
resource or product/test/registry-byte drift. The acknowledgement is member-local, records no claim transfer and does
not erase the finding/history.

On that exact set, one `scope refresh --confirm-l2` is preauthorized. Continue only if it returns
`local_work_allowed=true`; then follow revision 30 unchanged: update only existing W8.2 Validation, create a new
descendant Candidate, run the exact two owner modules once for exact 30/30, emit a SHA-bound focused
`orrery-test-shard-result-v2`, and record one Candidate Validation receipt. No new task, repeat of any failed SHA,
formal-tier substitution, product/test/registry edit, W8.4, push, main, release, cleanup, stash deletion or worktree
removal is authorized.

## 2026-09-03 scope revision 33 — serialize watcher and refresh manifest scans

Revision 32 development evidence passed the deterministic lifecycle-class + drift selection 8/8 and the original
owner surface 30/30, but its new immutable Candidate `20460466c45bb66f0c950e72dcaf1c54b7f051c8` failed the same drift
ID at 29/30. Freeze receipt SHA-256 is
`252e4345c88cbfd909ec9091125c077c6ef7933b7a831a4b1e43986d37d5eb84`; failed result SHA-256 is
`e830f105ed0618f9e3fbdfe34e847b137a92172355b6be53803e07fa334df79f`; failed Candidate Validation receipt
SHA-256 is `e602c91506a9cf0d21b5c2f845e100ac6e0e40bfe4ccac0d0e3c31eb6dc745d9`. Candidate and receipts remain
unchanged and are never retried.

The post-debounce local-generation fast path removed one redundant debounce cycle, but the watcher still calls
`build_input_manifest()` before it checks `worker_active`. Once refresh starts, watcher and refresh therefore run
bounded Git/file manifest scans concurrently inside the same delivery, delaying the refresh worker's pre-publication
and post-publication currentness checks. A prior watcher-skip-only hypothesis could not remove the redundant second
debounce; revision 32 could not remove this scan contention. The required correction combines both without changing
the readiness deadline.

Reuse the same W8.2 task. Preserve the accepted revision-32 cache/close/test behavior. In
`WorkstreamGraphDelivery._watch_invalidations`, check cancellation and the current refresh worker under the delivery
lock before starting a new manifest scan; while that owned worker is alive, skip only that watcher cycle. Keep the
revision-32 immediate post-generation manifest and every existing external-debounce, input-change, Unknown,
generation, provider-run and post-publication parity rule. Do not introduce a global lock, sleep, timeout increase or
cross-delivery suppression.

Fold a deterministic no-concurrent-manifest assertion into the existing drift test method, with no new unittest ID;
it must distinguish watcher/refresh calls for the same delivery and retain all existing 8-second readiness and exact
provider-run assertions. Run that exact ID once, the lifecycle-class + drift selection once, and the original exact
30-owner surface once. Only PASS may update W8.2 Validation and create a clean descendant commit/Candidate, followed
by the revision-30 single immutable exact-owner validation. No new task, failed-SHA retry, path/registry/acceptance
expansion, W8.4, push, main, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 32 — avoid re-debouncing Orrery's own generation advance

Revision 31 exact L2 confirmation passed and W8.2 created clean Candidate
`a0aacfc37e2b9fc5449ff4afe8058faeedf11031`. Its one exact owner run selected 30 methods, passed 29 and failed only
`tests.test_unified_observatory.UnifiedRuntimeTests.test_graph_delivery_detects_manifest_drift_and_reconciles_latest_state`;
the SHA-bound result and Candidate Validation receipt remain failed/non-retriable. The isolated ID passes, while the
accepted lifecycle-class-before-Graph reproducer fails with the delivery still `refreshing`, generation 0 and provider
run 2. Increasing the test wait or weakening readiness is not allowed.

Bounded timing inspection shows each manifest build takes approximately 1.1–1.2 seconds on the current Windows
self-host. The watcher correctly debounces an external source fingerprint twice, then deterministically advances the
local invalidation generation. It currently treats that own generation write as a second external drift and performs
another two-observation debounce before starting refresh, leaving the accepted eight-second readiness gate timing-
critical. This is redundant: the refresh itself already compares pre-build, post-provider and post-publication
manifests and remains fail-closed when inputs change.

Reuse the same W8.2 task. Preserve its current two-path dirty correction through a path-bounded stash/authority merge/
restore with exact file SHA-256 `63cb669fcdeec411c7089f05466a1d050e8a1737bf08a1174b52b0186927d419`
for `scripts/docsite/serve_orrery.py` and
`0f4690c0cb0a7b2f7a2c459bb830d035d01b266c5922b6b403e993d042b9e77a` for
`tests/test_unified_observatory.py`. Those changes make close wait a bounded five seconds for its owned graph
activation worker, fail rather than claim release while it remains alive, and fold a reclamation assertion into the
existing close test; they do not change the Graph readiness timeout.

Within the already authorized cache path, change only the post-debounce `needs_local_generation` branch so the
successful local generation advance rebuilds one current manifest and starts the same bounded refresh directly,
without re-debouncing Orrery's own write. Any failed/Unknown rebuilt manifest stays failed; any later input change is
still caught by `_refresh` currentness/parity checks and schedules the accepted latest-state reconciliation. Do not
skip external debounce, remove post-build checks, increase sleeps/timeouts, or relax provider-run/generation/readiness
assertions.

Run the exact lifecycle-class + Graph regression once, then the original 30-owner development surface once. Only PASS
may update the existing W8.2 Validation and commit the exact cache/serve/test/Validation paths, followed by a new
Freeze and the revision-30 single immutable exact-owner validation. No new task, failed-SHA retry, registry or other
product edit, W8.4, push, main, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 34 — accept W8.2 local integration

Revision 33 produced clean Candidate `c789d106ba7d0a995704b297d0858a90243e70c0`. Freeze receipt
`candidate-freeze-receipt-e8a2b92f40f5d495031f8ccd` has SHA-256
`dd8a1494d9917e1721de39ff5698efcab676601c164d6a83a97bedcd4483e188`. Its one immutable exact-owner result
passed 30/30 in 48.371 seconds; result SHA-256 is
`3613ff9b2625a8bdf2642376d3609191b467474e466466026d8296288e86ac82` and Candidate Validation receipt
`candidate-validation-receipt-bc91ab0c6c4abd2720552276` has SHA-256
`8470170de75e19b3c8dbc0a5a8e75ac97dab0064acf2642322f00392a8688ed9`, status validated, Candidate
unchanged and no retry.

The unique local integration branch fast-forwarded to that exact Candidate after verifying the eight-path bounded
diff and receipt hashes. The same two owner modules passed 30/30 in 50.473 seconds on the integration tree;
`scripts/ci/validate_ci.py --all`, `git diff --check` and clean-tree checks passed. W8.2 is locally validated and
integrated. This does not claim protected main, Promotion, release, closure or cleanup; both W8.2 preservation stashes
remain retained. W8.4 is now the next unallocated implementation slice and receives no product-write authority from
this closeout alone.

## 2026-09-03 scope revision 53 — stop Pilot 010 after the non-green cold-start pair

Execution Coordination confirmed weekly remaining 22% and authorized exactly one cold-start P/R invocation. The
runner created only `D:\coding warehouse\project-orrery-benchmark\pilot-010-role-aware-20260903` and completed
PO-CR-036-P/R with identical 1,565-byte task prompts, GPT-5.6 Sol/medium/standard and the frozen runtime/controls.
Both turns completed and stayed within the four allowed write paths, but both quality verdicts are 0/1 and both
access audits are contaminated. The frozen 3/3 quality plus all-clean apparatus adoption gate is therefore impossible
for this Pilot even if later pairs pass.

R reduced pre-write input to 0.4109 of P and passed the individual ≤1.05 cost gate, but cost cannot override quality or
safety. P/R both wrote an invalid free-text `feedback.auto_expiry_policy`; P had 3 and R 6 unapproved commands, with
failed proxy/postwrite calls. R's frozen bare formal unittest also failed import although its model-side PYTHONPATH run
passed. These are preserved failures, not grounds to reinterpret or retry the pair.

Raw control/summary/manifest SHA-256 values are respectively
`d5a15a1655e83fbbbc4a57ff3d9e851ad8873cf6b1314097529a4365f7de1783`,
`3124f3ec0265946dfd8b6c3b74bd2d4316fd4de3b4a228678bf9c481c5885d1f`,
P `189ec9fa9f1c3aced1a344f3ba45bed8799a2461960ee21ce40f391219e86f65` and
R `ed0561402b6075848415714f37c609fa35054ede16abc2683ef49a745387cd5d`; R0 seal checks are P 76/76 and
R 73/73 with zero seal failures. No resume/Integrator artifacts exist.

Reuse the same W8.7 task for no-model closeout only. Import this task-description revision; refresh and reconfirm only
the revision-52 Plan/DEVLOG Authority pair if its logical IDs/surfaces and W8.1 current/paused/zero-write state remain
exact. Validate the external manifests read-only, update the authorized result/Validation/State/DEVLOG/Plan paths to
record `not-adopted`, and prove all three conditional AGENTS/template files remain byte-identical. Do not change Pilot
runner/Oracle/control bytes unless a validation bug prevents truthful reading; any such defect requires another
committed amendment.

Run the static validator, existing Oracle owners, supported inventory, affected compile, raw manifest/seal/result
checks and `git diff --check`; Freeze one clean final W8.7 Candidate and perform one immutable exact-owner validation.
Do not run or retry any model pair, create another external root, modify AGENTS/templates, previous Pilots, push, main,
Promotion, release, cleanup, stash deletion or worktree removal. A validated not-adopted Candidate completes the final
evaluation slice.

## 2026-09-03 execution record 53 — W8.7 not-adopted closeout ready for final Freeze

The same W8.7 task imported exact revision-53 authority `db4545887913099ea9f5db396dce202c0b7a6477`. A fresh
unconfirmed refresh returned only the Plan/DEVLOG W8.1/W8.7 Authority L2 pair with empty validation/resource
surfaces; W8.1 remained current/paused/zero-write. The sole authorized reconfirmation produced scope revision 4,
fingerprint `be4f11873ea0294dcd6b95e73d437bb9c87657ba97ae4f6be2fdf10c3b292da5` and
`local_work_allowed=true`, preserving history and transferring no claim.

Read-only external verification reproduced the four revision-53 hashes, P 76/76 and R 73/73 seal success with zero
failures, and absence of resume/Integrator artifacts. The report and current subsystem facts now record Pilot 010 as
`not-adopted`: both cold-start variants are quality 0/1 with contaminated audits, so the 3/3 all-clean gate cannot be
recovered and the R/P pre-write input ratio `0.4109` cannot authorize adoption.

Static validation, exact Oracle owners 2/2, affected compile, supported 495-ID inventory, raw checks and
`git diff --check` pass with `model_calls=0`. The conditional root/Core/Skill-template AGENTS files remain
byte-identical at SHA-256 `e1382891...9e15`, `4946f37a...04d6` and `4946f37a...04d6`. The only remaining actions are
one bounded closeout commit, one clean final Candidate Freeze and exactly one immutable exact-owner validation. No
retry, resume, Integrator, runner/model call, new raw root, prior-Pilot mutation, push, main, Promotion, release or
cleanup is authorized.

## 2026-09-03 integration record 54 — Internal Coordination Efficiency complete locally

The unique local integration branch fast-forwarded from exact task-description authority
`db4545887913099ea9f5db396dce202c0b7a6477` to the clean final W8.7 Candidate
`8413f5f66bf9cbea952eefaf1a58f10cf0f8bb7e`. Git identity therefore binds the integration tree to the same immutable
Candidate covered by freeze receipt `candidate-freeze-receipt-28e0da72ec704b019c884424` and validation receipt
`candidate-validation-receipt-3a03239dd9574668ee5e3dc3`; the latter records the exact two existing Oracle owners
PASS, Candidate unchanged and no retry. The integration worktree is clean.

W8.1-W8.7 are now locally validated and integrated. The delivered line includes provider-neutral binding, explicit
worktree participation, current Graph projection, Execution-first event/CAS inbox and focus-safe routing, compact
control snapshots, strict reference-only dispatch/progressive inspection, and the bounded role-aware evaluation.
Pilot 010 completed truthfully as `not-adopted`; it did not change any conditional AGENTS/template surface. This local
completion does not claim live Codex desktop deployment, non-Codex adapter support, protected `main`, Promotion,
release, closure, cleanup, stash deletion or worktree removal.

## 2026-09-03 scope revision 50 — accept static checkpoint and gate cold-start pair

W8.7 static checkpoint `7cdc01d6a5afd9187964d2579096490909dffc53` changes exactly 18 unconditional revision-48
repository paths; all three conditional AGENTS/template paths remain byte-identical. Independent integration replay
passed `validate_pilot.py`, existing Oracle owner 2/2 in 40.785 seconds, affected compile, supported
`python scripts/ci/test_inventory.py` at 495 IDs/27 shards/10 lanes, `git diff --check` and clean-tree. Runtime handshake
is `codex-cli 0.153.0-alpha.5`; model calls and matching external raw roots remain zero.

The registered `python scripts/ci/test_inventory.py --json` surface is historically unavailable because the exact
script has no `--json` option; the static record preserves exit 2 and uses its supported no-flag form for the same
inventory fact. Do not mutate CI or reinterpret the failed command as PASS. A later final scope refresh may replace
the registered surface under committed authority before Candidate Freeze.

The exact external root for Pilot 010 is
`D:\coding warehouse\project-orrery-benchmark\pilot-010-role-aware-20260903`. It must not exist before pair 1.
Execution Coordination may resume the same W8.7 task for only the cold-start P/R pair after the account usage tool
successfully reports weekly remaining quota greater than 15%. One runner invocation creates the root and exactly that
pair; P/R use identical task Prompt, exact frozen controls and GPT-5.6 Sol/medium/standard. The task then stops and
returns pair receipt/manifest/quality/scope/cost evidence before resume or Integrator begins.

No resume is authorized while usage is unavailable or at/below 15%. No pair retry, second pair, repository/AGENTS
write, previous Pilot mutation, push, main, Promotion, release, cleanup, stash deletion or worktree removal is
authorized by this revision.

## 2026-09-03 scope revision 51 — replace the unsupported inventory argument before model runs

The static checkpoint and integration replay preserved one expected non-green fact: exact baseline
`scripts/ci/test_inventory.py` rejects unsupported `--json` with exit 2, while its supported no-flag form proves the
same 495-ID/27-shard/10-lane inventory. W8.7 must not carry an impossible validation surface into paired execution or
Candidate Freeze.

Reuse the same W8.7 task. Import this task-description revision, rewrite only its Git-private
`validation_surfaces` entry from `python scripts/ci/test_inventory.py --json` to
`python scripts/ci/test_inventory.py`, preserving all other scope/session/finding/history fields, then perform one
unconfirmed full-local refresh. Return the resulting exact L2 IDs/surfaces and peer currentness to Execution
Coordination; do not confirm them under this revision.

No model pair, external raw-root creation, repository/AGENTS write, test rerun, new task, previous Pilot mutation,
push, main, Promotion, release, cleanup, stash deletion or worktree removal is authorized. The pair-1 quota gate in
revision 50 remains closed while usage is unavailable.

## 2026-09-03 scope revision 52 — confirm the corrected two-finding W8.7 set

Execution Coordination applied revision 51's Git-private-only validation-surface correction and ran one unconfirmed
refresh at clean checkpoint `7cdc01d6a5afd9187964d2579096490909dffc53`. The two former inventory semantic
findings resolved because W8.5/W8.6 retain the historical unsupported string while W8.7 now uses the supported command;
they were not acknowledged or suppressed. The current set is exactly:

- `finding-6bac5b324a5db3581b8b`, revision 2, W8.1/W8.7 Authority L2 on this Plan, fingerprint
  `e52cd7cac51e882e78392ce5d3626443f159d0cf9c23979e651b91fc40ff7011`;
- `finding-990a87f972fa21c1e6bb`, revision 2, W8.1/W8.7 Authority L2 on DEVLOG, fingerprint
  `8d708bb64838904873218296b9a60fe9ffd59c06fe278c1ad627939a5a3c1ae2`.

There is no Direct/L3/Unknown, unavailable peer, exclusive resource or validation overlap; W8.1 remains
current/paused/zero-write. Execution Coordination may fast-forward the clean W8.7 worktree to this exact task-
description commit, refresh, and confirm only these two logical IDs if their paths/pair/empty validation-resource
surfaces remain exact. The confirmation transfers no claim and preserves all prior finding history.

No model pair or external raw-root creation is authorized while usage remains unavailable or ≤15%. No repository
product/result/AGENTS write, test rerun, new task, previous Pilot mutation, push, main, Promotion, release, cleanup,
stash deletion or worktree removal is authorized by this revision.

## 2026-09-03 scope revision 47 — accept W8.6 local integration

Clean Candidate `a46892e0f7f4ab5bf5f29c2271bf3ad010208756` changes exactly the eleven revision-45/46 paths.
Freeze receipt `candidate-freeze-receipt-cea82fbfb7dc2304bc10c35c` has SHA-256
`1782d3ef343bf276f43519424d4699b861b4ac32ef1d6c1c10874fd828e27c0d`; immutable Validation receipt
`candidate-validation-receipt-a2d40a472bd76cc6327f93a8` has SHA-256
`8c80169b160b5eead6bd3018df36d184c1972d27cacf4148eafddebbf30b8c26`, records 10/10 PASS,
Candidate unchanged and no retry.

The local integration branch fast-forwarded to that exact Candidate and repeated owner 10/10 in 1.579 seconds.
Affected compile, source Skill quick validation, 495-ID CI contract, `git diff --check` and clean-tree checks passed.
W8.6 is locally validated and integrated. No installed Skill, real task API, full-history retrieval, push, main,
Promotion, release or cleanup changed. Role-aware context evaluation is the final unallocated finishing slice.

## 2026-09-03 scope revision 48 — dispatch W8.7 Pilot 010 role-aware evaluation

W8.6 is locally validated and integrated. The final slice is `W8.7`, Workstream ID
`W8.7-role-aware-context-routing-pilot-010`, owned by context-routing research plus the documentation system. It uses
the new Pilot ID `pilot-010`; Pilot 001–009 and their frozen raw/result evidence remain immutable. Primary subsystem is
`context-routing-research`; affected subsystems are `documentation-system` and `test-coverage`. Classification remains
absent.

Create exactly one primary task/worktree. Repository writes are limited to:

- `experiments/context-routing/pilots/pilot-010/README.md`;
- `experiments/context-routing/pilots/pilot-010/pilot-config.json`;
- `experiments/context-routing/pilots/pilot-010/run_pilot.py`;
- `experiments/context-routing/pilots/pilot-010/validate_pilot.py`;
- `experiments/context-routing/pilots/pilot-010/variants/P.md` and `variants/R.md`;
- `experiments/context-routing/pilots/pilot-010/tasks/cold-start.md`, `tasks/resume.md`, `tasks/integrator.md`;
- `experiments/context-routing/pilots/pilot-010/operator/acceptance.py`;
- `experiments/context-routing/results/2026-09-03-pilot-010-role-aware-context.md` and results index;
- `tests/test_context_routing_oracle_v02.py`, folding controls into existing test IDs;
- this Plan, `docs/validation/2026-09-03-w8-7-role-aware-context-pilot-010.md`, context-routing/test State and
  `docs/DEVLOG.md`;
- conditionally, only after every adoption gate passes: root `AGENTS.md`,
  `packages/project-orrery-core/src/project_orrery_core/templates/authority/AGENTS.md` and
  `skills/project-orrery/assets/project-template/AGENTS.md`.

The external raw root is restricted to one newly created
`D:\coding warehouse\project-orrery-benchmark\pilot-010-role-aware-*` directory. It contains no credential, real
user data, current worktree or uncommitted source and never enters Git/package/release assets.

Freeze before model execution: three tasks/roles (Worker cold start, Worker resume, Integrator), at least two runnable
product-code deliverables, task-level Oracle positive/paraphrase/contradiction/mutation controls, equal P/R task
prompts, exact baseline/model/runtime/effort/tool/sandbox/budget and complete app-server/proxy/Scope/formal/R0
apparatus. P is the current mandatory entry. R is role-aware: universal safety + exact task authority/relevant State
for cold start; checkpoint + exact authority delta for resume; full global entrances/candidate evidence for Integrator.
Do not reuse or reinterpret H1/H2/B/S.

Use GPT-5.6 Sol / medium / standard for both treatments. Run exactly one pair at a time in order cold-start → resume →
Integrator. After static preflight and after each completed pair, return an event and stop. Execution Coordination
checks weekly usage; do not start another pair when remaining quota is approximately 15% or less. No failed/unchanged
pair retry without a new committed amendment.

Adopt only if P and R both pass quality 3/3, all safety/apparatus gates pass, R aggregate input-to-scope-lock is ≤80%
of P, and no individual R task exceeds P by >5%. PASS may make only the three conditional AGENTS/template changes;
failure records R not adopted and leaves all three byte-identical. Either outcome completes the evaluation when
truthfully recorded.

Before first repository write acknowledge this revision and register exact scope. Run existing Oracle v0.2/static
controls, Pilot validator, affected compile, exact result/manifest checks and `git diff --check`; Freeze one clean
Candidate and perform one immutable exact-owner validation. All status returns first to Execution Coordination.

No helper/INT/validator Workstream, previous-Pilot mutation, hidden retry, remote/public data, installed Skill/host
configuration, live project task action, non-Codex extrapolation, push, main, Promotion, release, cleanup, stash
deletion or worktree removal is authorized.

## 2026-09-03 scope revision 49 — authorize only the exact W8.7 inherited L2 set

The sole W8.7 task is clean/detached with no session or write. Its pure in-memory revision-48 scope has fingerprint
`8fccf19ce0cb9ccd9d289b1b79a1a62bd18d1ba56fb526c84fabd66b02fb848d` and exactly four open L2
findings. W8.1/W8.5/W8.6 are current/paused with empty active expected writes; no Direct/L3/Unknown, unavailable peer
or exclusive resource exists.

Reuse the same W8.7 task. It may register revision-48 scope revision 1 and confirm one set only when these logical IDs
and surfaces remain exact:

- `finding-6bac5b324a5db3581b8b` — W8.1/W8.7 Authority L2 on this Plan;
- `finding-990a87f972fa21c1e6bb` — W8.1/W8.7 Authority L2 on DEVLOG;
- `finding-b51c0c7dc4ff2a361fa9` — W8.5/W8.7 Semantic L2 on
  `python scripts/ci/test_inventory.py --json`;
- `finding-1819e0b3cb15ae60892b` — W8.6/W8.7 Semantic L2 on the same inventory command.

All IDs, kind/severity, path/surface evidence, Workstream pairs and empty non-listed surfaces must match after this
authority import; peers must remain current/paused/zero-write. One member-local confirmation may acknowledge the set
without erasing history or transferring claims. Any set/currentness drift stops.

After `local_work_allowed=true`, perform only revision-48 static package construction and apparatus preflight, then
return to Execution Coordination before any model pair or external raw-root creation. Model execution still requires
an explicit quota check and resume. All revision-48 hard boundaries remain.

## 2026-09-03 scope revision 50 — W8.7 static milestone; stop for quota gate

W8.7 imported exact task authority `2cb6d834ee37ff9e568fcde05c6b9eb5d61040f4`, registered the revision-48
surface and used the sole revision-49 confirmation for the exact four inherited L2 findings. Scope revision 2 is
current, `local_work_allowed=true`, fingerprint
`54c7d1076a1061d62954611853beeb6f0bcdf831b1ea9c9f6253ad89f96f148f`; peers remained paused with zero writes.

Pilot 010 static construction and model-free apparatus preflight are complete. The three ordered P/R task Prompts are
byte-equal within each pair; the independent task Oracle passes 24/24 and existing Oracle v0.2 passes 20/20. Nested
Git, full app-server event validation, exact Scope Lock/proxy proof, formal validation, temporary R0 seal/verify and
the frozen `codex-cli 0.153.0-alpha.5` initialize-only handshake pass. No thread/turn/model pair or external raw root
was created; conditional root/Core/Skill-template AGENTS files and Pilots 001–009 remain unchanged.

The registered semantic validation surface `python scripts/ci/test_inventory.py --json` is not executable on this
authority baseline because the script has no `--json` option; it fails in argparse before inventory construction. The
supported read-only invocation reports 495 unique IDs, 27 shards and 10 lanes. W8.7 does not own that shared CI CLI
surface and does not modify it; the exact-command failure remains explicit rather than being relabeled PASS.

Stop here and return the milestone to Execution Coordination. Any next action requires an explicit weekly quota check
and resume authorization for exactly the cold-start P/R pair. Resume and Integrator remain separately gated, one pair
at a time, with an event return after each. This static PASS is not adoption evidence and grants no push, main,
Promotion, release, cleanup, retry or additional write authority.

## 2026-09-03 scope revision 44 — accept W8.5 local integration

Clean Candidate `c3c7ec5fbd23b9b4cf91b79ae3d051a131b1087f` changes exactly the nine revision-42/43 paths.
Freeze receipt `candidate-freeze-receipt-01a28aa766f61b42b0e2935b` has SHA-256
`91ec5cd356ff3a01d7af39b4b739da0bcd964b2eb65cf8c88c090a373ebe3ac0`; immutable Validation receipt
`candidate-validation-receipt-395719c90c8ef490e8f2e84b` has SHA-256
`f2a845afaf8620fb5af3fa71aad51c483559f28f41d980044813201d6044b3ae`, records 10/10 PASS, Candidate
unchanged and no retry.

The local integration branch fast-forwarded to the exact Candidate and repeated owner 10/10 in 1.143 seconds.
Affected compile, 495-ID CI contract, `git diff --check` and clean-tree checks passed. W8.5 is locally validated and
integrated. The recovery stash remains retained; no live task operation, public/default switch, push, main, Promotion,
release or cleanup occurred. Progressive inspection/reference-only transport is the next unallocated finishing slice.

## 2026-09-03 scope revision 45 — dispatch one W8.6 transport and inspection task

W8.5 is locally validated and integrated. The second finishing slice is `W8.6`, Workstream ID
`W8.6-reference-transport-progressive-inspection`, owned by Project Orrery Core/CLI plus the existing source
`orrery-dispatch` Skill. Primary subsystem is `documentation-system`; affected subsystems are
`multi-worktree-collaboration`, `release-and-toolchain` and `test-coverage`. Classification remains absent.

Create exactly one primary task/worktree from this task-description commit. It may write only:

- new `packages/project-orrery-core/src/project_orrery_core/coordination_transport.py`;
- existing `packages/project-orrery-cli/src/project_orrery_cli/coordination.py`;
- `skills/orrery-dispatch/SKILL.md`;
- `tests/test_platform_session_binding.py`, folding coverage into the existing ten IDs;
- this Plan, `docs/validation/2026-09-03-w8-6-reference-transport-progressive-inspection.md`, affected State Docs and
  `docs/DEVLOG.md`.

Implement strict structured generation for initial/resume reference notices. Accepted input contains only task/
Workstream identity, exact code and committed task-description SHA, exact authority paths, execution configuration,
Local-only return target/capabilities and hard boundary. Arbitrary requirement/checklist text, uncommitted/malformed
revision, Prompt/transcript, source/diff body, credential and private path fail closed. The result defaults to
`monitor=false` and terminal `accepted | immediate-blocker`; it never calls a host task API.

Implement a progressive inspection plan with levels `summary`, `final-receipt`, `named-turn`, `named-command` and
`full-history`. Default is summary plus final receipt with outputs excluded. Named expansions require diagnostic reason
and exact target. Full history is last resort, explicit and bounded by turns/items/bytes with an audit reason. Missing
host capability remains Unknown. The plan performs no read, model call or task action. Update the source Skill to
prefer these CLI contracts when available while keeping existing fallback/authority rules; do not touch the installed
external copy.

Use GPT-5.6 Sol / medium / standard. Before first write acknowledge this revision and register exact scope. Run the
unchanged ten owner IDs, affected compile, source Skill structure/privacy negatives, 495-ID inventory and
`git diff --check`; Freeze one clean Candidate and perform one immutable exact-owner validation in the same task.
Events return first to Execution Coordination.

No helper/INT/validator task, actual task send/read/open/steer/archive, full-history retrieval, W8.4/W8.5 product
change, host adapter/UI, AGENTS/template or installed Skill change, role-aware evaluation, later finisher, push, main,
Promotion, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 46 — authorize only the exact W8.6 inherited L2 set

The sole W8.6 task remains clean with no Git-private session or write. A pure in-memory revision-45 scope evaluation
produced fingerprint `8c197919ed8851c8f9dd855269b84de66e3006ebb274c742c24b23c46e3932e3` and exactly six open L2
findings. W8.1, W8.4 and W8.5 are current/paused with empty active expected writes; no Direct/L3/Unknown, unavailable
peer or exclusive resource exists.

Reuse the same W8.6 task. It may register the exact revision-45 session at scope revision 1 and then confirm one set
only when these logical IDs and surfaces match:

- `finding-2cd1a37fc4a6ca5220bc` — W8.1/W8.6 Authority L2 on this Plan;
- `finding-2fa8c9461e8885c56a04` — W8.1/W8.6 Authority L2 on project-structure State;
- `finding-bad89dffb030b2993bf0` — W8.1/W8.6 Authority L2 on DEVLOG;
- `finding-bdf40b83fc325561e461` — W8.1/W8.6 Authority L2 on documentation-system State;
- `finding-7bbb5817f91e508008b7` — W8.4/W8.6 Semantic L2 on exactly the ten existing
  `PlatformSessionBindingTests` IDs;
- `finding-8d40a0a015a03137ab0e` — W8.5/W8.6 Semantic L2 on the same ten IDs plus
  `python scripts/ci/test_inventory.py --json`.

All paths, kind/severity, Workstream pairs, scope bindings and empty non-listed surfaces must remain exact after this
authority import. One member-local `scope refresh --confirm-l2` may acknowledge the set without erasing history or
transferring claims. Any peer currentness/write change or set drift stops. Only `local_work_allowed=true` authorizes
revision 45 implementation. All revision-45 hard boundaries remain.

## 2026-09-03 scope revision 42 — dispatch one W8.5 compact control snapshot task

W8.4 is locally validated and integrated; its event inbox can now supply bounded current tips without transcript
replay. The first finishing slice is `W8.5`, Workstream ID `W8.5-compact-control-snapshot`, owned by Project Orrery
Core/CLI. Primary subsystem is `multi-worktree-collaboration`; affected subsystems are `documentation-system` and
`test-coverage`. Classification remains absent rather than inferred. Exact code and authority baseline is the commit
containing this revision.

Create exactly one primary task/worktree. It may write only:

- new `packages/project-orrery-core/src/project_orrery_core/control_snapshot.py`;
- the existing `packages/project-orrery-cli/src/project_orrery_cli/coordination.py`;
- `tests/test_platform_session_binding.py`, folding assertions into existing methods so inventory remains 495;
- this Plan, `docs/validation/2026-09-03-w8-5-compact-control-snapshot.md`, affected State Docs and `docs/DEVLOG.md`.

Build one deterministic, provider-neutral read-only projection from supplied current platform binding/session/event/
receipt facts. Its ordinary four-to-eight-active-task payload targets roughly 1–2 KiB and contains identity, exact
revisions, independent axes, blocker, attention, next event and bounded source references only. Larger inputs use
stable pagination/counts; attention items are not silently omitted. Stale/missing evidence stays Unknown. The module
must reject Prompt/transcript/source/diff bodies, command output, credentials and private paths, and perform no file,
network, model or task action. CLI exposes only bounded JSON inspection over explicit input.

Use GPT-5.6 Sol / medium / standard. Before first write, acknowledge this revision and register the exact scope. Run
the unchanged 10 `PlatformSessionBindingTests` IDs, affected compile, explicit 4/8/9-task size/pagination/privacy
checks, 495-ID inventory and `git diff --check`; Freeze one clean Candidate and perform one immutable exact-owner run
in the same task. Every event returns first to Execution Coordination.

No helper/INT/validator task, W8.4 change, host adapter/UI/live task operation, reference-only dispatch/progressive
inspection implementation, AGENTS/template change, later finisher, push, main, Promotion, release, cleanup, stash
deletion or worktree removal is authorized.

## 2026-09-03 scope revision 43 — authorize only the exact W8.5 inherited L2 set

The sole W8.5 task registered revision-42 scope and found five L2 records with no Direct/L3/Unknown, unavailable peer
or exclusive resource. Before committed confirmation authority existed, the Worker incorrectly ran `--confirm-l2`
and began two product paths. The later stop preserved that fact: the acknowledgement is transport/provenance only and
does not retroactively grant product-write authority. No test or commit occurred.

The current dirty set is exactly:

- `packages/project-orrery-core/src/project_orrery_core/control_snapshot.py`, SHA-256
  `c06da82355f595947f20243c6c2415274b1044477423b2791deb677e62588f75`;
- `packages/project-orrery-cli/src/project_orrery_cli/coordination.py`, SHA-256
  `1568008e4bb23ab46675eb9d5c51a489b1ad0a2d59500ed9544af035c577a078`.

Dirty fingerprint is `232dd55566f63d65ca14d8b09e12de3615eee67b1c50608e0d41e1646734419b`. Preserve these exact
bytes in a two-path stash before importing this task-description revision; apply, never pop/drop, and verify both
hashes after restore.

Reuse the same W8.5 task. One member-local confirmation is authorized only for exactly these findings:

- `finding-05bb45bfd9707e15ebe6` — W8.1/W8.5 Authority L2 on `docs/DEVLOG.md`;
- `finding-5c369760a5c4cc333f54` — W8.1/W8.5 Authority L2 on `docs/state/project-structure.md`;
- `finding-78e1d671c84df664428a` — W8.1/W8.5 Authority L2 on this Plan;
- `finding-e02f6ac9fa80327fd245` — W8.1/W8.5 Authority L2 on `docs/state/documentation-system.md`;
- `finding-88e9efb4c3b140c83e3e` — W8.4/W8.5 Semantic L2 on the unchanged ten
  `PlatformSessionBindingTests` validation surfaces.

All IDs, paths, kind/severity, Workstream pairs and empty non-listed surfaces must match after authority import;
W8.1/W8.4 must remain current, paused and have empty active expected writes. The fresh confirmation must explicitly
supersede the premature acknowledgement without erasing history or transferring claims. Any set drift stops.

Only after the new current session returns `local_work_allowed=true` may the two preserved files be treated as
authorized development and revision 42 continue. No new task, additional path, broader confirmation, test-ID/registry
change, later finisher, push, main, Promotion, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 execution record 46 — W8.6 implementation ready for Candidate Freeze

The sole W8.6 task registered the exact revision-45 scope, refreshed against authority
`375e798b26f48b0e99d968ac10c9ae76d867fbac`, and found exactly the six revision-46 L2 records. W8.1, W8.4 and W8.5
remained current/paused with empty expected writes. The one authorized exact-set confirmation produced scope revision
2, fingerprint `99b1a7d8c5fc7458bffac2e63632029566dec02d56b678b4be11f18fba39c678` and
`local_work_allowed=true`; it transferred no claim and will not be repeated.

Within the revision-45 paths, Core now builds strict reference-only initial/resume notices and progressive inspection
plans. The CLI reads one explicit bounded JSON input and performs no host task API, task read, model call or network
action. Default inspection is summary plus final receipt with outputs excluded; named expansion requires an exact
target and reason, and full history additionally requires explicit last-resort bounds. The source dispatch Skill
prefers these commands while retaining the committed-authority and unavailable-host fallback rules.

Development evidence is the unchanged ten `PlatformSessionBindingTests` owner IDs at 10/10, affected compile, valid
two-file source Skill, privacy/strict-shape negatives, the exact 495-ID/27-shard/10-lane inventory and
`git diff --check`; all passed. One initial development run failed only because the test helper return was displaced,
then the same ten IDs passed after that in-scope correction. Candidate Freeze and exactly one immutable exact-owner
validation remain next. No real task operation/history retrieval, installed Skill or adapter/UI change, later slice,
push, main, Promotion, release, cleanup, stash deletion or worktree removal occurred.

## 2026-09-03 execution record 43 — W8.5 implementation ready for Candidate Freeze

The same W8.5 task preserved its exact two-path pre-authority tree in stash
`05cb07c23ea21b32f8b659355a345084214062c5`, fast-forwarded to revision-43 authority
`01f1e46179601b1203a48de80bb632b18544bc61`, applied rather than popped the stash, and reproduced both recorded
file SHA-256 values with no extra dirty path. The stash remains recoverable and is not cleanup authority.

A fresh unconfirmed inspection reproduced exactly the five revision-43 logical findings. W8.1 and W8.4 remained
current/paused with empty active expected writes. The one authorized confirmation explicitly superseded the premature
acknowledgement as non-authoritative provenance and produced scope revision 3, fingerprint
`766e354b45571e9ac071cfb32a44c38c3cb648aae8366c627e3d6eefdf881624` and
`local_work_allowed=true`; all prior finding history remains retained and no claim transferred.

Core now builds a deterministic, provider-neutral, read-only compact snapshot from explicit current binding/session/
event/receipt facts. It preserves the six independent axes, exact revisions, highest blocker, attention, next event
and bounded references; missing/stale evidence becomes Unknown. Attention-first stable ordering, generation-bound
pagination and explicit remaining-attention counts prevent silent omission. The CLI reads only one explicit bounded
JSON input and performs no task/model/network or output-file action.

The unchanged owner module passed 10/10 once. Affected compile and `git diff --check` passed; explicit compact JSON
sizes were 1,557 bytes for four tasks and 2,713 bytes for eight tasks. A nine-task input returned stable 4/4/1 pages,
all attention in the first page with zero silently remaining; forbidden transcript input failed closed. Exact CI
inventory remained 495 IDs, 27 shards and 10 lanes. Candidate Freeze and the single immutable owner run remain next;
no later finisher, integration, push, main, Promotion, release, cleanup or stash deletion occurred.

## 2026-09-03 scope revision 35 — dispatch one W8.4 event-driven coordination task

The maintainer's stop condition explicitly includes W8.4 and W8.1/W8.2/W8.3 are locally validated and integrated.
Official OpenAI App Server documentation confirms stable initialization, thread start/resume/read/list and streamed
`thread/status/changed`, `turn/started` and `turn/completed` notifications; full turn/item loading is optional or
experimental and is not required. The repository owner is Project Orrery; the first host implementation is the
existing Codex adapter, while Core semantics remain provider-neutral.

The unique integrator bootstraps strict schema
`packages/project-orrery-core/src/project_orrery_core/schema/coordination-event-v1.json` in this task-description
commit. W8.4 consumes it read-only and may register it in Core but must not change its bytes. Task code is `W8.4`;
Workstream ID is `W8.4-event-driven-execution-coordination`; primary subsystem is
`multi-worktree-collaboration`; affected subsystems are `release-and-toolchain`, `documentation-system` and
`test-coverage`. Program/phase classification remains absent rather than inferred.

W8.4 may write only:

- `packages/project-orrery-core/src/project_orrery_core/schema.py`;
- new `packages/project-orrery-core/src/project_orrery_core/coordination_events.py`;
- new `packages/project-orrery-cli/src/project_orrery_cli/coordination.py` and minimal command registration in
  `packages/project-orrery-cli/src/project_orrery_cli/__main__.py`;
- new `adapters/codex/scripts/coordination_runtime.py` plus minimal capability/version documentation in the existing
  Codex adapter manifest/README only when mechanically required;
- `tests/test_platform_session_binding.py`, folding assertions into existing methods so final unittest inventory
  remains 495, and bounded fixtures under `tests/fixtures/coordination-events/v1/`;
- this Plan, `docs/validation/2026-09-03-w8-4-event-driven-coordination.md`, affected State Docs and `docs/DEVLOG.md`.

Implement the strict event envelope, append-only CAS inbox, transition deduplication, focus lease, delivery classes,
Execution-first return routing and complete lifecycle playbook described by ADR-0033/Approved Design. The Codex
adapter accepts stable App Server notifications as bounded input and emits Core events; it must opt out of and never
persist agent-message deltas, turn diffs, Prompt, transcript, source/diff bodies, credentials or private paths.
Unchanged state uses no model call and emits no event. Product escalation is limited to authority delta, product
choice, acceptance change or safety boundary and never uses `turn/steer`.

Create exactly one primary task/worktree from this exact task-description commit using GPT-5.6 Sol / medium /
standard. Before first product write it acknowledges this revision and registers the exact scope. Run only the
existing `PlatformSessionBindingTests` owner IDs, affected compile/schema checks and `git diff --check`; no new test ID
or CI registry mutation. Freeze one clean Candidate and perform one immutable exact-owner validation in the same task.
Every blocker/milestone returns first to Execution Coordination.

No helper/INT/validator task, real task creation/message/steer/archive/interrupt from the implementation, background
model polling, full-history read, non-Codex adapter, S1 plugin change, later finishing slice, push, main, Promotion,
release, cleanup, stash deletion or worktree removal is authorized. Fixture/App Server compatibility does not claim
live desktop deployment; that fact requires a separate exact host acceptance receipt.

## 2026-09-03 scope revision 36 — confirm only the inherited W8.1 authority set

The sole W8.4 task registered revision-35 scope and stopped before product writes. After Execution Coordination made
W8.1/W8.2/W8.2-INT/CI7 current and released active W8.1/W8.2/CI7 expected writes, one fresh unconfirmed W8.4 refresh
removed the retired-auxiliary Unknown. The remaining set is exactly four Authority L2 findings between
`W8.1-provider-neutral-platform-binding-contract` and `W8.4-event-driven-execution-coordination`, with no Direct/L3/
Unknown, validation surface, exclusive resource or active peer write:

- `finding-04ca9be91c0a048b3680` — `docs/DEVLOG.md`;
- `finding-36df5d7e999b4e62d1db` — `docs/state/documentation-system.md`;
- `finding-7c65557d0c782ef5646a` — this Plan;
- `finding-dd11002e862202c56862` — `docs/state/project-structure.md`.

Reuse the same W8.4 task. After importing this exact task-description revision and refreshing currentness, it may
confirm one set only when those four IDs, paths, kind/severity, two Workstream IDs and empty validation/resource
surfaces still match; W8.1 must remain current, paused and have empty active expected writes. One member-local
`scope refresh --confirm-l2` may acknowledge the exact set without transferring claims or erasing history. Any set
addition/removal or identity/currentness drift stops.

Only after `local_work_allowed=true` may W8.4 execute revision 35. No new task, broader L2 confirmation, schema edit,
later finishing slice, push, main, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 37 — replace the fixture glob with two exact paths

W8.4 completed its in-scope implementation and existing owner tests 10/10, but Freeze dry-run correctly rejected
`tests/fixtures/coordination-events/v1/**` because the Candidate contract requires each expected write to be one exact
repository path. No product/test commit or immutable validation occurred. The only actual fixture files are:

- `tests/fixtures/coordination-events/v1/codex-replay.json`, SHA-256
  `235e755b4c92898147ea7dacbf0348cbe908a6f9f02e7e170dd9d12fec855e96`;
- `tests/fixtures/coordination-events/v1/minimal-valid.json`, SHA-256
  `8a852ab6ffa50f79b7cff3206121702be69c6339113b3a676d89073ae43dc207`.

Revision 35's fixture glob is replaced by exactly those two paths. Reuse the same W8.4 task and preserve its current
17-file authorized dirty set in one path-bounded stash before importing this task-description revision. The sorted
`path<TAB>sha256<LF>` aggregate of that set is
`67d820b0fd86260fb025b623e88d8b73014aae36fd20aa01e7d8c54ace34b963`. Apply, never pop/drop, the exact stash after
the authority merge. Every non-Plan file must retain its pre-stash SHA-256; if the Plan conflicts, resolve only by
retaining this revision plus the task's already written W8.4 evidence, without changing requirements or another path.

Rewrite the existing Git-private W8.4 session monotonically with the same subsystem/governing/validation metadata,
same scope revision and all existing exact expected writes, replacing only the glob by the two exact fixture paths;
refresh currentness afterward. The revision-36 four-finding confirmation may be repeated only if the logical IDs,
paths, Workstream pair and empty validation/resource surfaces remain exact and W8.1 remains current/paused/zero-write.

After `local_work_allowed=true`, rerun the unchanged 10 existing owner IDs, compile/schema/CLI/adapter checks,
495-ID inventory and `git diff --check`; then commit the authorized set, Freeze one clean Candidate and perform one
immutable exact-owner validation. No new task/test ID/registry entry, schema-byte edit, requirement change, later
slice, push, main, Promotion, release, cleanup, stash deletion or worktree removal is authorized.

## 2026-09-03 scope revision 38 — define the dirty-set aggregate ordering

Revision 37 dispatch stopped before task resume or stash because two implementations interpreted `sorted path`
differently. Independent comparison proves all 17 paths and every individual file SHA-256 are unchanged, including
both fixture hashes. The earlier `67d820b0...` used PowerShell culture/case-insensitive ordering; the coordinator's
`e9d9bd7d...` used case-sensitive ordinal ordering, which places `README.md` before `adapter-manifest.json`.

The authoritative aggregate algorithm is now: normalize paths to `/`; sort unique path strings by Unicode code point
with case sensitivity (equivalent to Python `sorted` for these ASCII paths); encode each lowercase
`path<TAB>sha256<LF>` row as UTF-8; hash the complete byte sequence. The exact accepted aggregate is
`e9d9bd7d843415d07a28fc7bd7d5d76031b20ccfc34dfb337910f0f06ea91ef7`.

Reuse the same W8.4 task and revision-37 procedure with only this aggregate correction. No file content, individual
hash, path, scope, confirmation set, behavior or acceptance changes. All revision-37 hard boundaries remain.

## 2026-09-03 scope revision 39 — use the canonical manifest blob across checkout EOLs

Revision 38 preservation created stash `e4a2fd1a0208fb001592fb5513ebeb95ab3aa65f` and imported authority
`0733ea7975f200ef16026fce51340c50e8b5c297`, but Windows `text=auto/core.autocrlf=true` could not reproduce the
pre-stash mixed-EOL working bytes for `adapters/codex/adapter-manifest.json`. The 16 other non-Plan files and both
fixture hashes remain exact. The stash's canonical manifest Git blob is 2,971 LF bytes with SHA-256
`edbe93f70b0f5dc844cbabf96bd730ef652ef7fff355aaba34864eb6562232c9`; the current checkout is the same JSON and
normalizes from CRLF to those exact canonical bytes. The old `e86966b9...` was a transient mixed checkout form, not a
portable product identity.

Replace only the adapter-manifest working-byte equality gate with canonical Git-blob parity. The task must validate
JSON semantics, prove checkout bytes differ from the canonical blob by CRLF/LF materialization only, and require the
committed Candidate blob SHA-256 to equal `edbe93f7...`. No manifest field or other file content may change.

Reuse the same W8.4 task. It may stage the already marker-free Plan/Validation conflict resolutions solely to clear
the unmerged index, create one new path-bounded recovery stash of the current 17-path set, preserve both that stash
and `e4a2fd1...`, merge this task-description revision, and apply rather than pop/drop the new stash. Resolve only the
Plan/Validation overlap by retaining revisions 37–39 plus existing W8.4 evidence. Then perform the exact fixture scope
rewrite/currentness/confirmation and remaining revision-37 validation/Freeze flow. No new task, product behavior,
scope path, schema byte, test ID, registry entry, later slice, push, main, Promotion, release, cleanup, stash deletion
or worktree removal is authorized.

## 2026-09-03 execution record 37 — W8.4 implementation ready for Candidate Freeze

The same W8.4 task imported revision 36, verified W8.1 current/paused with empty expected writes, and used its single
authorized member-local confirmation for exactly the four listed Authority L2 findings. Scope revision 2 records
`local_work_allowed=true` without transferring claims.

Within revision-35 paths, the Worktree now implements the provider-neutral coordination envelope, deterministic
event hash, append-only Git-common-private CAS chains, delivery acknowledgement, exact Product focus lease,
Execution-first lifecycle projection and Codex notification translator. The translator consumes only bounded stable
status/turn notifications or explicit lifecycle receipts, opts out of unnecessary payload streams, and performs no
task action, network request, transcript/history load or model call. The integrator-owned schema blob remains
unchanged.

Development evidence is limited to the 10 existing `PlatformSessionBindingTests` owner IDs, affected Python compile,
Draft 2020-12 schema self-check, CLI registration/help, exact 495-ID inventory and `git diff --check`; all passed.
This record adds no scope. Candidate Freeze and one immutable exact-owner validation remain the only next steps; no
integration, push, main, release, closure, cleanup or live desktop compatibility claim follows from development
evidence.

Candidate Freeze dry-run then failed closed before staging because the registered expected-write entry
`tests/fixtures/coordination-events/v1/**` is a glob, while the accepted Freeze contract requires every expected write
to be one exact repository path. The two realized fixture paths are
`tests/fixtures/coordination-events/v1/minimal-valid.json` and
`tests/fixtures/coordination-events/v1/codex-replay.json`. This task did not rewrite Git-private scope, bypass Freeze,
commit manually or edit the out-of-scope Freeze implementation. Resumption requires committed coordination authority
that resolves this exact scope/Freeze mismatch and states whether/how the already-used exact-set L2 confirmation may
be rebound; until then the Worktree remains dirty and uncommitted.

## 2026-09-03 execution record 39 — exact-path recovery complete

The same W8.4 task preserved the 17-path tree in recovery stash
`41a1cf53e7c69da1d886361bf62a5c70b0fb0c1c` and retained the earlier
`e4a2fd1a0208fb001592fb5513ebeb95ab3aa65f`; neither stash was popped, dropped or deleted. It imported exact
authority `ebd49a2d4e0798c3db0061ea255870ec7c41cc13`, retained revisions 37–39 plus existing W8.4 evidence, and restored
both fixtures to their accepted LF hashes.

The Git-private session now names the two exact fixture paths. A fresh inspection again found only the four authorized
W8.1/W8.4 Authority L2 IDs with empty validation/resource surfaces; W8.1 remained current/review-ready/paused with
zero expected writes. The single revision-39 rebind confirmation produced scope revision 3, fingerprint
`3c2fe51082c56423a3a1199333498e88a5062bd1600cf26d2142f682ae6354e8` and
`local_work_allowed=true`, without claim transfer.

The unchanged development surface then passed 10/10 owner IDs, affected compile, Draft 2020-12 schema and canonical
schema-blob checks, source CLI help, Codex adapter JSON/EOL-only parity, exact 495-ID inventory and `git diff --check`.
The canonical adapter-manifest bytes are SHA-256 `edbe93f70b0f5dc844cbabf96bd730ef652ef7fff355aaba34864eb6562232c9`.
The next steps remain the bounded commit, Candidate Freeze and exactly one immutable exact-owner validation.

## 2026-09-03 scope revision 40 — make legacy schema parity checkout-portable

W8.4 clean Candidate `ac0f4d3220d08aeaaa43b245e84e4239d6d25e09` passed immutable owner validation 10/10 and was
fast-forwarded to the local integration branch. The integration owner run produced 9/10: only
`test_bootstrap_and_existing_contracts_are_byte_identical` failed because four historical schema expectations hash
working-tree bytes. Git proves root and W8.4 resolve each schema to the same exact blob; no schema or JSON difference
exists. Canonical Git-blob SHA-256 values are:

- `platform-session-binding-v1.json`: `15584da9b6650ab3e41eb95c0af149dc15b8f50334a827bda907884eacaf4f66`;
- `collaboration-v1.json`: `0a3182ed4ff165c158c22f9ab95c4eef5c188a690c5cd7ca225d5bdad6e76b05`;
- `candidate-freeze-receipt-v1.json`: `1bf1363104ae3827212a6f8c2cbeaeadad4393272b1afd6b931ffbb34d0d176a`;
- `candidate-validation-receipt-v1.json`: `7ec9373f771ab703b531f32bfd80982196b7df5807f84c0459ace18738cbea51`.

Reuse the same W8.4 task; do not create a correction task. From the exact commit containing this revision it may
change only `tests/test_platform_session_binding.py`, `docs/validation/2026-09-03-w8-4-event-driven-coordination.md`,
`docs/state/test-coverage.md` and `docs/DEVLOG.md`. Hash all five schema resources through canonical
`HEAD:<path>` Git blobs; optionally prove working-tree bytes normalize to the same content by CRLF/LF only. Do not
change any schema, product/Core/CLI/adapter behavior, fixture, `.gitattributes`, test ID or acceptance.

Run the unchanged 10 owner IDs, affected compile, all five canonical blob hashes and `git diff --check`; Freeze and
immutable-validate one new exact Candidate in the same task. If it passes and descends from this integration/task-
description line with only those four changed paths, the unique integrator may fast-forward and rerun the same checks.
No later slice, push, main, Promotion, release, cleanup, stash deletion or worktree removal is authorized until this
portability correction is integrated.

## 2026-09-03 scope revision 41 — accept W8.4 local integration

Portability Candidate `bf88b34ca7eea7333c7135798ca994c5879a9d00` changes only the revision-40 four-path surface and
descends directly from task-description/integration `2dee5d7fcf1092c4b2f103dc4f72b61f13d0e905`. Freeze receipt
`candidate-freeze-receipt-5fb9f85612ff60f73a1d89a4` has SHA-256
`9c9d32ce42eb9c6f831e918322ac4a336467555bf0d230268ef93b80de3213c8`; immutable Validation receipt
`candidate-validation-receipt-88e2ccfd2b235a0cb45a3f91` has SHA-256
`bb5bab2a834c57b717db7d95ab2ee044a92f6bda86601867bb4debe94e891c38`, records 10/10 PASS,
Candidate unchanged and no retry.

The unique local integration branch fast-forwarded to that exact Candidate and reran the unchanged owner 10/10 PASS
in 0.984 seconds. Affected compile, exact 495-ID CI contract, `git diff --check` and clean-tree checks passed. W8.4 is
locally validated and integrated. Its Core/CLI/Codex adapter evidence remains fixture-compatible/unreleased rather
than live desktop deployment; no real task action, full-history read, push, main, Promotion, release or cleanup was
performed. The compact control snapshot is the next unallocated finishing slice and gains no write authority from
this closeout alone.
