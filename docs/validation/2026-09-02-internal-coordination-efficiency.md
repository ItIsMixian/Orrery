# Validation: Internal Coordination Efficiency

Status: W8.1-W8.7 local validation and integration PASS; Pilot 010 not adopted

Date: 2026-09-02

Planning record: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

Snapshot: [Central Coordination Context and Latency Audit](../snapshots/2026-09-02-central-coordination-context-audit.md)

## Accepted documentation baseline

- The maintainer accepted separation of Product/Decision discussion from Execution coordination.
- Dispatch should end promptly, unchanged running state should stay silent and task detail should be retrieved
  progressively rather than replayed by default.
- Worker events must queue outside an active Product turn and use priority-aware delivery.
- Platform task/worktree/Workstream binding must be provider-neutral, Local-only and capability-declared.
- Candidate-frozen historical scope remains auditable while active write ownership is released.
- A compact control snapshot is derived and regenerable, not a manually maintained author truth source.
- The self-host intentionally retains separate Product/Decision and implementation Codex projects because the current
  desktop workflow applies the 1M setting at project scope. This host profile is not a public default.
- The read-only Workstream DAG plugin is unrelated to this implementation scope and receives no new authority.
- W8.1 is allocated to Project Orrery Core; ownership of later slices remains pending explicit allocation.

## Pending contract evidence

- schema/version/tamper/Unknown tests for platform binding, transition events and control snapshots;
- independent task-status and Workstream-lifecycle axes;
- duplicate-task and missing/archived-task findings without automatic mutation;
- exact source linkage and stale-generation behavior;
- ordinary four-to-eight-task snapshot near the 1–2 KiB target, with bounded pagination for larger sets;
- payload inspection proving absence of Prompt/transcript/source/diff bodies, credentials and private paths.

## Pending event and UX evidence

- no model call or conversational turn while all observed task states are unchanged;
- exactly one logical event for each state revision despite reconnect/replay;
- active Product turn remains uninterrupted when informational, milestone and attention events arrive;
- queued attention appears after the focus lease ends or when the maintainer opens the inbox;
- critical safety alert remains non-executing and does not impersonate user input;
- missed-event reconciliation repairs the projection without replaying Worker conversation history.

## Pending dispatch and inspection evidence

- generated task notices contain only identity, exact code/authority revisions, required paths, execution configuration
  and hard boundary;
- a material acceptance change without an authority amendment is refused;
- monitoring defaults to summary/status/final receipt with tool outputs excluded;
- one named failure can expand to its turn/command without loading unrelated history;
- full-history retrieval is explicit, bounded and auditable;
- dispatch/resume returns without repeated waiting unless the maintainer explicitly enables monitoring.

## Pending lifecycle and routing evidence

- Candidate freeze clears active write claims and preserves immutable historical scope;
- validation pending/passed/failed, closed and cleanup-eligible remain distinct;
- the self-host routes Product/Decision and Execution/Worker task creation to their intended saved Codex projects;
- project/sidebar membership never creates a Workstream edge;
- Codex binding evidence does not enable unsupported Claude/DeepSeek capabilities or make the DAG plugin an owner.

## Pending context evaluation

- a new Pilot ID and frozen task portfolio compare current and role-aware entrances;
- exact pre-write usage, output/task quality, safety facts and apparatus contamination are evaluated independently;
- `AGENTS.md`/template routing changes only after the treatment meets the predeclared quality gate;
- failure leaves the current mandatory entry intact and does not block the event/binding improvements.

## Current result

The host-level role-session cutover is complete. W8.1 is now allocated to Project Orrery Core but has not yet produced
implementation evidence. No binding schema/module, runtime, adapter, inbox, control snapshot, role-aware document
entrance, release or public support is claimed.

## 2026-09-02 operational cutover revision 1

Pre-dispatch evidence:

- the legacy central task is idle and its final response reports exact integrated SHA
  `dc21ef74a8f2b4b479ba40f810ad880eeade1b04`;
- `origin/main` and `origin/promotion/u2-5-w3-1-integration` resolve to that exact SHA;
- the current integration branch resolves to that SHA and the worktree is clean;
- U2.5 and W3.1 already have clean immutable Candidates, so their tasks need not be recreated or copied.

Cutover evidence — PASS:

- one Product/Decision task was created in the dedicated 1M project and one Execution Coordination task in the
  implementation project;
- both tasks started in independent Codex-managed worktrees at exact cutover authority
  `7e1be0ab99d0bd515fa62f035851e67376107735` and were clean when they acknowledged readiness;
- their initial messages contained role identity, exact authority revision/paths and hard boundaries, not the legacy
  transcript or a second acceptance checklist;
- Product/Decision acknowledged discussion/authority-only operation, while Execution Coordination acknowledged
  explicit one-shot dispatch, summary-first inspection and no unchanged-state polling; neither claimed product
  implementation;
- the legacy task was renamed `历史 · Project-Orrery中央调度 · 截止 dc21ef7` and remains idle,
  recoverable and unarchived;
- opaque task IDs and worktree paths remain Local-only platform state rather than author-document truth;
- no Worker task, Workstream relation, saved-project configuration, `main`, release or product source changed during
  the cutover.

## 2026-09-02 pending W8.1 validation — provider-neutral platform binding contract

Task identity: `W8.1`

Repository: Project Orrery (`project-orrery`)

W8.1 resume code baseline: `cc2cc0e0176c0413106f02b8a926ef1fd2558785` (sole parent/product baseline
`dc21ef74a8f2b4b479ba40f810ad880eeade1b04`)

Evidence remains Pending until one exact W8.1 Candidate satisfies every applicable item below.

### W8.1-INT schema-bootstrap evidence — PASS

- W8.1 reported `L3 / direct-or-exclusive-resource-hard-gate` for the new
  `packages/project-orrery-core/src/project_orrery_core/schema/platform-session-binding-v1.json` path before its first
  product write;
- its registered worktree was clean, with zero product writes and zero test claim at the stop;
- the unique integrator produced exact commit `cc2cc0e0176c0413106f02b8a926ef1fd2558785`, directly parented by the
  declared product baseline, and independent inspection confirms it adds only the new strict schema resource;
- JSON decoding, Draft 2020-12 schema self-check and `git diff --check` pass as the complete bootstrap validation
  surface;
- the current committed task-description revision records the exact bootstrap and removes the schema path from
  W8.1-owned expected writes; W8.1 must still import it and refresh Git-private scope before product writes;
- this gate does not validate or start loader/validator behavior, inspection findings, fixtures, the focused owner,
  any later Phase A slice, Phase B-E, S1, another Adapter, integration or release.

### Schema and validation fixtures

- a minimal valid `platform-session-binding-v1` fixture loads the integrator-owned schema through the Core schema
  registry without modifying that schema;
- unsupported schema version, unknown top-level fields, missing required identity/currentness fields and malformed
  opaque identifiers fail closed;
- capabilities are explicit provider-neutral values; a Codex-only field or undeclared capability is rejected rather
  than guessed;
- visibility is exactly `local-only` and payload inspection proves no Prompt/response/transcript, source/diff body,
  credential, secret-bearing value or private filesystem path is retained;
- stable serialization or normalization produces the same result for equivalent bounded inputs.

### Independent-axis and finding fixtures

- platform `active`, `idle`, `failed`, `archived` and `unavailable` observations do not alter supplied Workstream
  lifecycle, runtime, freshness, validation or cleanup facts;
- Candidate-frozen input remains historically bound while no active write ownership is inferred or reacquired;
- two primary active bindings for one Workstream produce one stable ambiguity finding and no mutation;
- no binding produces `execution-channel-missing`; archived/unavailable input produces the corresponding explicit
  channel finding while preserving the Workstream/worktree identity;
- stale observation time, absent source evidence and malformed/tampered records become stale/Unknown or fail closed as
  predeclared by the contract, never current by inference;
- finding order, identifiers and source references are deterministic across repeated runs.

### Side-effect and regression evidence

- the focused owner proves no file mutation, subprocess launch, network access, task creation/message, deletion,
  closure, rebind, relation decision, integration or release action;
- existing collaboration and Candidate-freeze schemas remain byte-identical to the product baseline;
- `python -m unittest tests.test_platform_session_binding` passes against the exact Candidate;
- `git diff --check` passes and the task branch is clean after the evidence commit.

### Non-claims

W8.1 evidence cannot validate event envelopes/deduplication, control snapshots, Codex App Server behavior, focus-safe
delivery, right-panel UX, authority-transport automation, role-aware context routing, any non-Codex Adapter, S1,
integration, release or public/default support. Those remain Pending and unstarted.

## 2026-09-02 W8.1 Worktree Candidate milestone — freeze pending

- exact Worktree Candidate: `5dc7e54b0a97810611904954b8f129f871cabedb`;
- direct parent/bootstrap: `cc2cc0e0176c0413106f02b8a926ef1fd2558785`;
- branch: `codex/w8-1-platform-session-binding-contract`;
- independent authority inspection confirms one clean commit and 13 changed paths within the authorized W8.1
  implementation/evidence set, with the centrally bootstrapped schema absent from its diff;
- the Candidate's committed Validation reports focused owner 10/10 PASS and `git diff --check` PASS; no broader tier,
  integration, push or release is reported;
- Git-private state still lacks a freeze receipt for this exact SHA and therefore remains implementation-state
  evidence, not `candidate-frozen`, asynchronous `validated`, Canonical, closed or cleanup-eligible evidence.

The structural Candidate Freeze completed in 2944 ms with receipt
`candidate-freeze-receipt-3453db01888be40b81723117`, bound to authority
`2603a84a8ffca7a16699639d9930a5247cb4bcd6` and exact Candidate
`5dc7e54b0a97810611904954b8f129f871cabedb`. Independent local hashing confirms receipt SHA-256
`28e2ffa7030a1738b2a56014bb7e22b65149d09bf3405da0ea5414c10a203510`; it records zero network, no worktree removal
and `validation_status=pending`. The Git-private session now points to the exact Candidate with scope revision 6,
zero findings, `lifecycle_phase=validating`, `runtime_condition=paused`, evidence Unknown and no closure reason.

W8.1 is therefore candidate-frozen but not independently validated, integrated, closed or cleanup-eligible. No W8.1
validation or integration is authorized by the W8.2 repair scope.

### W8.1 independent validation gate — authorized

Plan scope revision 13 authorizes the existing W8.1 task, not a new validator conversation, to validate immutable
Candidate `5dc7e54b0a97810611904954b8f129f871cabedb` against its exact freeze receipt. Required evidence is exact
candidate/parent/branch/clean-tree and schema-parity inspection, one
`python -m unittest tests.test_platform_session_binding`, and one `git diff --check`. Only a Local-only validation
receipt and corresponding Git-private lifecycle/evidence transition may be written. No product, author document,
commit, integration, closure, cleanup, release or unchanged-SHA retry is permitted.

The exact validation completed under authority `5105309...`: receipt
`candidate-validation-receipt-2520d5c772f7ef7549a04c16` has SHA-256
`33b12dd50bd39c9281431b3447a18c63e7fab287f6cc5e2078f01813b892365d`; 10/10 focused methods and
`git diff --check` passed once. W8.1 is review-ready/paused/evidence-current with zero findings and remains separate
from integration, closure and cleanup.

## 2026-09-02 W8.2 Graph repair — Pending

The maintainer approved W8.2 as an independent first repair slice. Its exact acceptance matrix is recorded in
[W8.2 Graph Currentness and Primary Visibility](2026-09-02-w8-2-graph-currentness-primary-visibility.md). W8.2 has no
implementation dependency on W8.1 and must not modify its frozen Candidate. W8.3 auxiliary-session modeling and W8.4
event routing remain unstarted behind the dependencies in Plan scope revision 6.

W8.2 later completed its four authorized implementation/test files with 30/30 focused tests and `git diff --check`
PASS, but produced no commit or Candidate because Freeze remained blocked by three incomplete Unknown worktree peers.
Local-only inspection mapped them to two operational role worktrees and one retired auxiliary worktree, not product
Workers. Plan scope revision 13 therefore preserves the dirty W8.2 implementation and advances W8.3 participation
modeling before W8.2 Freeze. This does not waive Unknown or count the W8.2 implementation as Candidate evidence.

## 2026-09-03 W8.3 immutable Candidate — PASS, integration pending

- Candidate: `e4b07d3485fd6b89e6cf677bbd91ba6ad3020478`; parent
  `9761865fa0bde8bf8688a794cc05264430c74b01`; clean named branch.
- Freeze receipt `candidate-freeze-receipt-f40c6d13edf5f6726faf0da0` independently hashes to
  `8f53232276912998a2ea2d7dbfa7200b2b72c82cc9d66a48de6d954a498f006f`, binds task-description
  `b19f63df595ae9ccb19a87a482787e7bd12e03dd`, records all structural checks true, zero network and no worktree
  removal.
- Validation receipt `candidate-validation-receipt-1c79580c5e26fc131db97120` independently hashes to
  `6be7354507eeaa06e5431d94202f414362df886090cd3bba8fef938ec345a0a2`: focused 13/13 PASS, zero failures/errors,
  Candidate unchanged, no retry and no product write.
- Git inspection confirms the integration baseline is an ancestor and the Candidate diff is limited to the recorded
  W8.3 Core/CLI/Observatory/test and five closeout paths. The Worker worktree is clean. The recoverable closeout stash
  remains present and is not cleanup evidence.

Plan revision 22 authorizes unique local integration review of this exact Candidate and then same-task W8.2
stash/merge/restore, participation-aware scope refresh, bounded Graph adjustment, Freeze and immutable validation.
W8.3 is validated but not yet integrated; W8.2 remains dirty implementation evidence until that sequence completes.

### W8.3 integration EOL portability failure — correction authorized

Integration `b99ceac` ran the exact 13 selected methods once. Twelve produced no failure; the schema-parity method
failed because its expected SHA-256 described the W8.3 checkout's CRLF materialization, while the integration
checkout contained LF bytes. Git inspection proves both paths reference the same exact blob
`c2ca7ba2af7c1d9ded38f7875132b075694ce890`; no schema or loaded JSON difference was found. The unittest command
exited nonzero, so the chained compile/hash/diff checks did not run and no integration PASS is claimed.

Plan revision 23 authorizes only a same-task test/evidence correction that hashes canonical Git blob bytes and retains
an EOL-only working-tree comparison. Product code, schema and `.gitattributes` remain immutable. A new frozen and
independently validated W8.3 Candidate plus a fresh integration 13/13 PASS are required before W8.2 resumes.

### Revision-23 scope registration refusal

W8.3 reached clean exact `f0a93a8...`, preserved its recovery stash and rewrote only its own four-path Git-private
scope. The first refresh stopped with five local L2 records and no product edit: four semantic records existed solely
because generic `git diff --check` was registered by W8.3 and peers as a validation surface; one Authority record was
the expected shared DEVLOG path. No Direct/L3/Unknown, unavailable peer, exclusive resource or actual product-path
overlap appeared. Participation remained exactly three events/chains.

Revision 24 removes only the generic structural command from semantic surface registration while retaining it as a
mandatory executed check. The refreshed finding set must be empty or exactly the single named DEVLOG Authority L2
before one local confirmation and the revision-23 correction may proceed.

## W8.3 integration complete; W8.2 registry refusal

Corrected W8.3 exact `40be96334763f2652c274dbd979c2fec36eab128` completed immutable 13/13 validation and a fresh
integration 13/13 run. The integration tree also passed affected compile, canonical schema Git-blob SHA-256
`eac91a6a5a9462aad4e99d6085be96bcd94aaf9fd837e2f8d585f830471eb559`, `git diff --check` and clean-tree checks.
W8.3 is locally integrated; its preserved stash is not cleanup authority.

W8.2 then produced clean frozen Candidate `917ff765d9764dd8fc8afd81249b99583ee260df` after 30/30 development
tests. Its sole immutable validation request loaded no tests: exact registry parity refused 495 discovered versus 467
registered methods. Freeze/failed-validation receipt hashes are `5b4b66be...` and `ca6f762a...`; Candidate remained
unchanged and was not retried. Read-only discovery found exactly 28 unregistered IDs and no stale entry.

Plan revision 25 routes only the data registry correction to the existing CI7 task. Acceptance requires exact 495/495
parity, zero unregistered/stale IDs, unchanged shard/stage/budget/lane/check/workflow contracts, existing CI7 owner
PASS and a clean two-path commit. W8.2 remains frozen/validation-failed until a new Candidate descends from the
integrated registry correction.

### CI7 authority-tree parity stop

CI7 added exactly 28 entries within its two authorized dirty paths and changed no registry contract. Read-only
discovery on authority baseline `7f23871...` then returned 493 discovered versus 495 registered: the only stale IDs
were the two W8.2 Graph methods present in frozen `917ff765...`. CI7 stopped without commit and did not run W8.2
validation or a formal tier.

Revision 26 permits the same CI7 task to preserve its two files and use exact `917ff765...` only as the test-tree
baseline. Acceptance requires 495/495, zero missing/stale, unchanged non-test registry structure, existing CI owner
PASS and a clean two-path commit whose ancestry retains both authority and the frozen W8.2 Candidate. This remains
development evidence until W8.2 creates and validates a new SHA.

### CI7 PASS and post-Freeze W8.2 session gate

CI7 combined commit `ce16688bbacbb4eb58218178780b62adb471a49e` changes only the registry and CI7 Validation.
Its tree reports 495/495 exact parity, CI7 owner 25/25 PASS in 21.085 seconds, `validate_ci.py --all` PASS and
`git diff --check` PASS. Non-test registry contracts and W8.2 bytes are unchanged.

The first W8.2 continuation preflight made no write because its session remained bound to pre-Freeze dirty HEAD
`40be963...`, while its actual branch is clean at frozen `917ff765...`; stale reasons are exactly head, integration OID
and dirty fingerprint. W8.2-INT differs only by integration OID. Revision 27 permits those exact Git-private
currentness updates while preserving the failed receipt and all lifecycle/scope history. A new W8.2 SHA, Freeze and
single validation PASS remain required.

### W8.2 post-merge circular Unknown — W8.3 correction pending

W8.2 clean merge `a051dbc4a87a860050561e2e15bd557316418c5c` contains CI7 `ce16688...` and authority `55d1d2a...`; its
four Graph product/test blobs match frozen `917ff765...`. The sole post-merge scope refresh was allowed to finish in
approximately 11 minutes and produced one `local-worktree-participation-unknown` for the retired W8.2-INT path hint.
The resulting W8.2 session is current, but local work remains blocked and no Validation edit/Freeze/test occurred.

Targeted evidence shows W8.2-INT's own session/event are current, retired/released and auxiliary-folded once the parent
refresh has persisted. Revision 28 routes the single-pass inventory/current-target transaction correction to the same
W8.3 task. Acceptance requires no new test ID, one-pass removal of the false Unknown, bounded peer inspection and
unchanged fail-closed behavior for unrelated stale parents before W8.2 continues.

### W8.3 single-pass integration PASS; W8.2 route-mapping refusal

W8.3 exact correction `aef91335e70e0a5e559d8db93866082e9fb42a84` completed immutable validation and local
integration with the same 9/9 bounded selection, canonical schema Git-blob hash, compile, diff and clean-tree checks.
W8.2 then merged exact integration/task-description `5471d7319a492814652ea63388a79a9a0cd98f7c`; its first corrected
refresh removed the retired-auxiliary false Unknown, and one preauthorized member-local confirmation left a current
active session with zero findings.

New clean W8.2 Candidate `b845e3c6a97bd5e95f6ff20921acc80b92afb702` froze successfully, but its only immutable
validation stopped before selecting tests because the existing `observatory-graph` mapping omits
`workstream_graph_cache.py`. Freeze receipt SHA-256 is `3764b52a...fcbf5`; failed validation receipt SHA-256 is
`39ee0d36...4911d`. The Candidate stayed unchanged, zero tests ran and no retry occurred. Plan revision 29 routes
only this generic mapping correction to the existing CI7 task; W8.2 remains validation-failed until a new descendant
Candidate passes one immutable validation.

### W8.2 focused-runner entry refusal — correction authorized

CI7 correction `fbdece9fc7f69f2e3a2f18f5c141b5a0a6fd7a54` passed its two-path evidence and the existing W8.2 task
produced new clean Candidate `8bbf5ae4ab9047ef0412bbac809b2a2f2f3f4955`. Freeze receipt SHA-256 is
`60f0847c...cb582`. The only immutable attempt then stopped before test execution because formal CI7 `focused`
leases require `task_phase=iterating`; using `task_phase=candidate` was refused. Failed Candidate Validation receipt
SHA-256 is `c379d4cb...29e34`, with zero executed tests, unchanged Candidate and no retry.

Plan revision 30 preserves the intended bounded acceptance surface and corrects only the runner entry: a new
descendant Candidate runs the existing two owner modules once at exact SHA, requires exact 30/30, emits a focused
`orrery-test-shard-result-v2`, and records it through the existing Candidate Validation contract. It does not lower
the lifecycle to iterating, expand to a formal tier or retry `8bbf5ae4...`.

### Consumed CI7 committed-provenance L2 — exact confirmation pending

CI7 active expected writes were released and its current session is paused, but W8.2's next refresh correctly retained
one Authority L2 for the committed CI7/W8.2 Validation provenance. It is exact finding
`finding-2e348075fd0dc6933f80` on
`docs/validation/2026-09-02-w8-2-graph-currentness-primary-visibility.md`; there is no second finding,
Direct/L3/Unknown, active CI7 claim or product/test/registry drift. Plan revision 31 permits one member-local
confirmation of only this exact source-bound record before the revision-30 owner-runner path continues.

### W8.2 deterministic drift-refresh correction — Pending

Candidate `a0aacfc37e2b9fc5449ff4afe8058faeedf11031` produced a real exact-owner result: 29/30 PASS and one
manifest-drift readiness failure, with Candidate unchanged and no retry. An initial five-line watcher-skip hypothesis
passed the isolated ID but failed the 30-owner order and was reverted. A bounded close-lifecycle correction then
proved an owned activation worker can outlive the former one-second join, but the deterministic lifecycle-class +
Graph reproducer still fails because the watcher re-debounces its own generation advance.

Plan revision 32 preserves the two current dirty files by exact hash and authorizes only the post-debounce fast path:
external drift remains debounced; the successful local generation write immediately supplies one rebuilt manifest to
the same refresh; post-provider/publication currentness checks remain mandatory. Evidence is the unchanged eight-
second/readiness/provider-run assertions, then the original exact 30-owner surface. Status remains Pending.

### W8.2 serialized manifest-scan correction — Pending

Revision 32 passed both development selections but immutable Candidate `20460466c45bb66f0c950e72dcaf1c54b7f051c8`
failed the same drift method 29/30 with the refresh worker already at provider run 2. The failed SHA/result/receipt are
preserved and not retried. Code inspection shows the watcher still builds a full manifest before checking whether the
same delivery's refresh worker is active, so the revision-32 fast path remains subject to concurrent watcher/refresh
Git and file scans.

Plan revision 33 combines the accepted post-generation fast path with a pre-scan same-delivery worker guard and adds
the concurrency assertion to the existing test method. It retains the original readiness deadline and all currentness,
Unknown, provider-run and publication checks. Status remains Pending until a new exact Candidate passes 30/30 once.

### W8.2 revision-33 immutable validation and local integration — PASS

Clean Candidate `c789d106ba7d0a995704b297d0858a90243e70c0` passed its single immutable exact-owner run 30/30 in
48.371 seconds. Freeze, owner-result and Candidate Validation receipt SHA-256 values are respectively
`dd8a1494...3e188`, `3613ff9b...6ac82` and `8470170d...8ed9`; the receipt is validated, Candidate unchanged and
no retry. Both failed predecessor Candidates and receipts remain immutable.

The unique local integration branch fast-forwarded to the exact Candidate after an eight-path diff/ancestry/receipt
inspection. The same owner modules passed 30/30 in 50.473 seconds; CI registry contract, diff hygiene and clean-tree
checks passed. W8.2 is locally integrated but not pushed, promoted, released, closed or cleanup-eligible.

### W8.4-W8.7 final local integration — PASS

- W8.4 final exact `bf88b34ca7eea7333c7135798ca994c5879a9d00` passed immutable and integration owner runs
  10/10. It proves fixture/App Server contract compatibility, not live desktop deployment.
- W8.5 exact `c3c7ec5fbd23b9b4cf91b79ae3d051a131b1087f` and W8.6 exact
  `a46892e0f7f4ab5bf5f29c2271bf3ad010208756` each passed immutable and integration owner runs 10/10, plus their
  bounded snapshot/reference-transport, privacy, compile, CI inventory and diff gates.
- W8.7 final exact `8413f5f66bf9cbea952eefaf1a58f10cf0f8bb7e` is covered by freeze receipt
  `candidate-freeze-receipt-28e0da72ec704b019c884424` and validated receipt
  `candidate-validation-receipt-3a03239dd9574668ee5e3dc3`. The exact two existing Oracle owners passed 2/2;
  Candidate remained unchanged and was not retried. The local integration branch fast-forwarded to this identical
  clean tree.
- Pilot 010 is `not-adopted`: the sole cold-start P/R pair had quality 0/1 and contaminated access audits on both
  sides, so the frozen 3/3/all-clean gate became impossible. No later pair, retry or AGENTS/template change occurred.

W8.1-W8.7 are therefore locally validated and integrated. This does not prove protected `main`, Promotion, release,
live desktop behavior, another Adapter, closure, cleanup, stash deletion or worktree removal.
