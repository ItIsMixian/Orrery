# Validation: W8.2 Graph Currentness and Primary Visibility

Status: Pending

Date: 2026-09-02

Task code: `W8.2`

Workstream ID: `W8.2-graph-currentness-primary-visibility`

Product code baseline: `dc21ef74a8f2b4b479ba40f810ad880eeade1b04`

Plan: [Internal Coordination Efficiency scope revision 6](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

Current execution gate: W8.2 remains clean with zero Graph product/test/document writes at exact W8.2-G1
`6159b06438cce16fe7fe65b23e2c93e9b43cb7f1`. Plan scope revision 10 forbids another task and preserves one
sequential recovery path through the existing W8.2-INT, W8.2-G2 and primary W8.2 tasks. Graph implementation may
resume only after the exact G2 correction is clean and consumed, followed by one exact-workstream/current-local-
revision L2 confirmation that reports `local_work_allowed=true`, no Direct/exclusive L3 and explicit review blocking
for every incomplete Unknown finding.

## Current reproduced finding

- the live `/api/v1/workstreams/graph` envelope remained generation 2 with capture
  `2026-09-02T21:26:16Z` and refresh `21:26:43Z` after newer bounded Git-private session/relation inputs existed;
- health still reported `ready / atomic-refresh-complete`;
- `invalidate_workstream_graph_cache` had no production caller, while the live watcher observed only invalidation
  generation and not bounded manifest fingerprint drift;
- cached W8.1 was current, blocked and implementing with zero incident relations and `is_active_tip=false`; its payload
  existed but the default presentation excluded it from the rendered model.

These are Local-only diagnostic findings, not proof that any accepted relation, lifecycle or classification should be
changed.

## Cache-currentness acceptance

- start from a current cache and mutate one bounded Git-private session/relation input without calling explicit
  invalidation; the watcher detects source-fingerprint drift within a bounded debounce window;
- health stops claiming ready while the observed source and delivered projection differ;
- one stable drift advances the local delivery generation exactly once, invokes the provider exactly once and
  atomically publishes a projection whose fingerprint matches a post-build manifest;
- multiple writes inside the debounce window coalesce to the latest stable input;
- an input change during provider execution cannot publish `ready`; it produces stale/refreshing state and one
  bounded latest-state reconciliation;
- unchanged inputs over at least two watcher intervals do not advance generation or run the provider;
- malformed, oversized or unsafe manifest input fails closed as stale/Unknown and never reuses
  `atomic-refresh-complete` as a currentness claim;
- close/stop terminates the watcher without a later refresh or cache publication.

## Current-attention visibility acceptance

- a W8.1-shaped current blocked/implementing node with no edge and `is_active_tip=false` appears in the default full
  succession canvas and semantic ledger;
- current paused, waiting, failed and Unknown fixtures remain visible with their real labels when they match the
  selected scope/filter;
- admission creates no edge, active-tip ring, program/phase/series membership, evidence upgrade or execution action;
- historical/closed identity-only nodes do not become visible merely because current-attention admission exists;
- dependency and conflict lenses continue to use their real endpoints and preserve their existing empty-state rules;
- until W8.3 supplies explicit auxiliary binding, current unclassified sessions remain visible and labeled
  unclassified rather than inferred from names or silently hidden.

## Focused execution evidence

- `python -m unittest tests.test_unified_observatory tests.test_workstream_relation_graph_observatory` passes;
- `git diff --check` passes;
- one bounded loopback self-host fixture proves the post-ready drift, honest non-ready transition, single atomic
  latest-state refresh, updated Graph API/presentation and unchanged-idle zero rerun;
- no external network, author-document mutation by runtime, relation/session mutation, task message, integration,
  push, release or cleanup occurs.

## Lifecycle and routing evidence

- the implementation task acknowledges the exact task-description SHA and registers an allowed Git-private scope
  before product writes;
- Candidate Freeze records one clean immutable SHA with validation pending and runs no tests;
- independent focused validation binds PASS/FAIL to that SHA; unchanged failures are not retried;
- an in-scope failed assertion returns to the same task, while path/schema/semantic/acceptance/safety expansion becomes
  one authority attention item;
- every Worker/Validator blocker, milestone and completion returns to the dispatch-supplied Execution Coordination
  task; none is sent directly to Product/Decision;
- PASS produces only an integration request. It does not claim integration, closure, cleanup eligibility, protected
  main, release or public/default support.

## Explicit non-claims

W8.2 does not validate W8.1, model or retire W8.1-INT, add a platform binding, implement the event inbox/focus lease,
repair the separate final-page startup behavior, change relation/history facts, start W8.3/W8.4/S1, or authorize any
integration, push, release or cleanup.

## 2026-09-02 pre-write scope gate — L3 resolution pending

- W8.2 task: `01a0642e-eaaf-7141-8979-f148cb8a27aa`;
- registered task-description/HEAD: `ccbd12edc9403bba681d8e8d88ac80d16dabe6bd`;
- worktree/branch: clean `codex/w8-2-graph-currentness-primary-visibility`;
- product writes/tests: zero;
- hard-gate findings: `finding-a235ee57471273c1354c` for the shared Plan,
  `finding-307107437e7673aed6f5` for the shared Internal Coordination Validation, and
  `finding-b62b18466938f4a797d3` for the W3.1-shared Graph test owner;
- related authority/semantic L2 and unavailable-peer Unknown findings remain unacknowledged and unwaived.

Resolution evidence is limited to W8.1's exact freeze receipt and W3.1's exact clean ancestry into `dc21ef74...`.
Pending acceptance requires a unique integrator to release only their active Git-private write claims, preserving
Candidates, receipts, branches, worktrees and history. W8.2 then imports the new task-description version and refreshes
its unchanged expected-write set. No W8.2 write is allowed until a new mechanical result omits the three L3 findings
and returns allowed; any remaining blocker is reported rather than acknowledged.

## 2026-09-02 residual committed-provenance gate

The bounded ownership release removed `finding-b62b18466938f4a797d3`, but the Plan/Validation direct L3 findings remain
because the current guard reconstructs W8.1's committed Candidate paths after active `expected_writes` were cleared.
This is now owned by independent integrator task `W8.2-G1`; see
[W8.2 Active-ownership Guard](2026-09-02-w8-2-active-ownership-guard.md). W8.2 stays read-only until it imports the
exact guard commit and a fresh scope refresh returns `local_work_allowed=true`. No existing L2/Unknown finding is
waived, and incomplete Unknown remains a freeze/review/integration blocker.

## 2026-09-02 recursive-helper stop and consolidation

The maintainer rejected W8.2-family task proliferation after W8.2-INT, W8.2-G1 and W8.2-G2 appeared beside the
primary task. Scope revision 10 permits no fifth task or successor. W8.2 primary is the only continuing product
Workstream; existing auxiliaries are used sequentially only to preserve/reconcile already-created evidence and are
retired from active execution after exact consumption.

At the stop point, W8.2 primary and W8.2-G1 both resolve to exact `6159b064...`; W8.2-INT has no product delta; and
W8.2-G2 retains a two-path dirty correction with two identical 37-test fixture errors and no commit. None of those
facts is Graph implementation evidence. The primary acceptance matrix above remains unchanged and may run only after
the revision-10 recovery gate succeeds.

## 2026-09-03 revision-22 recovery and pre-freeze evidence

- imported the exact integrated task-description/code baseline
  `40be96334763f2652c274dbd979c2fec36eab128` after preserving only the four registered dirty product/test paths in
  bounded stash `ff1d49222158df133f3ab08bea8f725a220cd24a`;
- the four preserved byte hashes were identical before and after the fast-forward/restore:
  `5cfa69486e5da77c3d576025fca2e7225f29f2068dfc140fb7cdf5a95022fae0`,
  `5f89bd023298e7aa772a6f0525c7ad23314c4ede959773edfef67a0761a0b1ee`,
  `21618e236c947686485db966f1b548c6b31c662af39891f66660e07a3fda5a86`, and
  `64129fbc32853af6b811e653e3b3afdefe6e14881827f73232e2e9d84464aac3`;
- the participation-aware scope refresh retired the legacy role finding. One authorized L2 confirmation bound the
  exact six-path revision-3 surface and those restored hashes without transferring authority. Resulting scope revision
  4 has fingerprint `d8c89cc25a05c04309ad6c083fede1112a3f69358564876c781fd5cfd8d0ec09`,
  `local_work_allowed=true`, zero findings and `review_ready_blocked=false`;
- the cache manifest now treats Git-private `worktree-participation-v1` JSON events as bounded Graph inputs and ignores
  non-JSON atomic-write temporaries. The latter rule was added after the first development matrix reproduced a real
  transient-fingerprint race and remained stuck honestly at stale/refreshing rather than publishing a false ready;
- auxiliary sessions remain absent from top-level DAG nodes and synthetic edges. The presentation folds their count into
  the parent node and semantic ledger, and exposes lifecycle/claim/source-link detail only in the parent inspector;
- the isolated race regression passed in 25.591 seconds. The complete focused command
  `python -m unittest tests.test_unified_observatory tests.test_workstream_relation_graph_observatory` then passed all
  30 tests in 49.732 seconds;
- `git diff --check` passed. The only dirty paths before Candidate Freeze are the two registered Graph implementation
  files, two registered focused test files, and this Validation file; `scripts/docsite/serve_orrery.py` was not needed;
- no network, relation/session mutation, task creation, integration, push, release, cleanup, worktree removal or stash
  deletion occurred. The preservation stash remains intact until the coordinating/integration authority decides its
  disposition.

Candidate identity and the one independent immutable-SHA focused validation receipt are intentionally pending until
Candidate Freeze. This section records development evidence only and does not claim integration or validation of a
mutable worktree.

## 2026-09-03 first Candidate and immutable registry refusal

- the first clean Candidate was `917ff765d9764dd8fc8afd81249b99583ee260df`. Freeze receipt
  `candidate-freeze-receipt-c66216ee8ad150a9b7178475` independently hashes to
  `5b4b66be331ba2a94024aee30830830efa06bfd055affef3a8d9d75f6aa181e6`;
- its one immutable focused-validation request stopped before loading tests because exact discovery found 495 methods
  while `scripts/ci/change-mapping.json` registered 467. Failed receipt
  `candidate-validation-receipt-9be8d5215bdc83b11adf9af5` independently hashes to
  `ca6f762a2aa607357ebaaa2dfec1c6b0a5b527483c313f9eca7b631924c7e467` and records `runner-error`, zero
  passed/failed tests, one registry-consistency error, Candidate unchanged and no retry;
- read-only set comparison identified exactly 28 unregistered IDs and zero stale IDs. The failed receipt and its
  no-retry history remain immutable; this Candidate is never retried or rewritten.

## 2026-09-03 corrected registry and participation-refresh evidence

- clean CI7 commit `ce16688bbacbb4eb58218178780b62adb471a49e` contains the exact registry correction and CI7
  Validation only. Its combined tree reports 495 discovered / 495 registered IDs, zero unregistered/stale IDs,
  `tests.test_ci_validation` 25/25 PASS in 21.085 seconds, `scripts/ci/validate_ci.py --all` PASS and
  `git diff --check` PASS;
- W8.3 corrected Candidate `aef91335e70e0a5e559d8db93866082e9fb42a84` fixed bounded participation-aware refresh. Its
  immutable 9/9 PASS is recorded by Freeze receipt `candidate-freeze-receipt-9276e44c17b1842b72b8e15e` and
  validation receipt `candidate-validation-receipt-06d81bc58c35c8ab5efade7e`; the corrected integration is
  `5471d7319a492814652ea63388a79a9a0cd98f7c`;
- W8.2 merged that exact integration into its clean code baseline. The resulting pre-freeze HEAD is
  `5bc50e772905e5e8a5f649b57e4fde7be0e15ca7`, with both
  `a051dbc4a87a860050561e2e15bd557316418c5c` and `5471d7319a492814652ea63388a79a9a0cd98f7c` as
  ancestors;
- the four W8.2 product/test Git blobs remain byte-identical to `a051dbc4...`: Graph cache
  `c8fbae69c4107e6ba97f1cd112db722d70e13e49`, presentation
  `c487d7bc35c649c14e545214d71f7878d2dd1f60`, unified test
  `cfd1bd82a2205c632d556f12de273b056e047916`, and relation-Graph test
  `4dbc6ee69c23a808a935348c4930b18c58e9cecf`. The corrected registry blob is likewise unchanged at
  `134ee322fe52879c5ec05b9a6701428f40c114fc`;
- one corrected scope refresh captured exact HEAD `5bc50e77...`, integration `5471d731...`, scope-observation
  revision 4/fingerprint `6882cf088ac7bb0c230c49ed607d87128d3cfb772090a434996afd4390c327e9` and zero findings. Its
  only stop was the already-authorized W8.2/CI7 Validation-path L2 member-local confirmation;
- the one authorized `--confirm-l2` refresh bound Plan scope revisions 22 and 28 plus those exact identities. It
  returned `local_work_allowed=true`, zero findings, no review-ready block and no network; the Git-private session is
  active/current at scope revision 5 with fingerprint
  `fae252a1b73942f9054c73b6cf188f7e7c6e811890eb63acd68c225c81ce7f71`.

Only this existing W8.2 Validation is changed after the combined clean pre-freeze HEAD. A new Candidate and its one
immutable focused-validation receipt remain pending below; nothing here claims integration, cleanup, protected-main
status, release or public/default support.

## 2026-09-03 revision-29 routing correction and second failed Candidate preservation

- the next clean Candidate was `b845e3c6a97bd5e95f6ff20921acc80b92afb702`. Freeze receipt
  `candidate-freeze-receipt-58763226aefdc3c5117d39a4` independently hashes to
  `3764b52aa73df11db5efe3e75d8c34bf65939173df76879074591558130fcbf5`;
- its only immutable focused validation stopped before test selection in 2.736089 seconds because
  `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_cache.py` was absent from the
  existing generic `observatory-graph` path mapping. Failed receipt
  `candidate-validation-receipt-ec555bb9b715f0f66db8fdec` independently hashes to
  `39ee0d36ed625b099331f31eeba617da808d8a7ad10c53d0d6eca0acafd4911d`; it records `runner-error`, zero
  selected/executed IDs, Candidate unchanged and no retry. This is routing-metadata incompleteness, not a product-test
  result, and `b845e3c6...` is never retried, rewritten or amended;
- clean CI7 correction `fbdece9fc7f69f2e3a2f18f5c141b5a0a6fd7a54` adds only that cache-module path to the
  existing mapping and changes exactly `scripts/ci/change-mapping.json` plus the existing CI7 Validation. Its
  combined-tree evidence is 495 discovered / 495 registered, zero missing/stale IDs,
  `tests.test_ci_validation` 25/25 PASS in 20.188 seconds, `scripts/ci/validate_ci.py --all` PASS, focused router
  dry-run for the exact W8.2 cache surface with `unknown_paths=[]` and timing allowed, and `git diff --check` PASS;
- importing exact `fbdece9...` changed no W8.2 product/test byte. Their Git blob OIDs remain cache
  `c8fbae69c4107e6ba97f1cd112db722d70e13e49`, presentation
  `c487d7bc35c649c14e545214d71f7878d2dd1f60`, unified test
  `cfd1bd82a2205c632d556f12de273b056e047916`, and relation-Graph test
  `4dbc6ee69c23a808a935348c4930b18c58e9cecf`; the imported registry blob is
  `d4b4c1939560614b317cbb11f4fb159d003194a0`;
- the first post-import scope refresh captured exact observation fingerprint
  `d5dd464f0138eeef00f528ad1a5f4a5844401c3b1858cfe4a3e9110e2120023c`, zero findings and only the
  revision-29-authorized ancestry/Validation L2 confirmation gate. The one explicitly authorized member-local
  confirmation then returned `local_work_allowed=true`, zero findings and an active Git-private session at exact HEAD
  `fbdece9...`, integration `398e5f70742e6a0ced1d8aee5416b7eec0a15857`, scope revision 6 and fingerprint
  `8f495423140c375f6874ef8ed0ffb838bef04a66cf3b2bb8b597a833bb60e602`.

A new descendant Candidate and exactly one immutable focused validation are pending. No prior failed SHA is eligible
for retry, and this evidence grants no integration, push, release, cleanup, stash disposal or W8.4 authority.

## 2026-09-03 revisions 30–31 immutable owner-runner gate

- revision-29 produced clean Candidate `8bbf5ae4ab9047ef0412bbac809b2a2f2f3f4955`, directly parented by
  `fbdece9...`. Freeze receipt `candidate-freeze-receipt-d4f00e9f0fdbfce2040f1421` independently hashes to
  `60f0847c4285d1c92957bcd75ecad1e5fe4ed695fe5b047e2175dde63cecb582`;
- its only immutable attempt stopped before executing tests because `validate_change.py --stage focused
  --task-phase candidate` is contract-invalid: formal CI7 focused leases require the iterating phase. Failed receipt
  `candidate-validation-receipt-ab41c7c3eabbbd8b9c19a2fc` independently hashes to
  `c379d4cbd94422a1171cb91690cf1e17a52e0c4b736ccf3529229511d1929e34`; it records `runner-error`, zero
  executed tests, Candidate unchanged and no retry. `8bbf5ae4...` is never retried, rewritten or amended;
- revision 30 preserves the immutable Candidate lifecycle and binds the single focused validation to the existing
  owner runner command `python -m unittest tests.test_unified_observatory
  tests.test_workstream_relation_graph_observatory`, with exact 30/30 required before one SHA-bound
  `orrery-test-shard-result-v2` may be recorded;
- exact authority `5f3015a4532654305ad56404078d1c3346348b37` was merged with `9058b3ad...` into clean pre-freeze
  HEAD `9ebbe841a2f5d801e8a6be2ff99e533b242ee53a`. The merge retained exact product/test blobs
  `c8fbae69c4107e6ba97f1cd112db722d70e13e49`, `c487d7bc35c649c14e545214d71f7878d2dd1f60`,
  `cfd1bd82a2205c632d556f12de273b056e047916` and `4dbc6ee69c23a808a935348c4930b18c58e9cecf`, plus
  registry blob `d4b4c1939560614b317cbb11f4fb159d003194a0`;
- the refreshed sole logical finding remained exact `finding-2e348075fd0dc6933f80`, authority/L2, on only this
  Validation and only the consumed CI7/W8.2 Workstreams. CI7 was current, paused, with empty active expected writes
  and zero findings. The revision-31-authorized member-local confirmation preserved that history, transferred no
  claim and changed the record to acknowledged/non-blocking 1/1;
- the resulting Git-private W8.2 session is active at exact HEAD `9ebbe841...`, integration `5f3015a...`, scope
  revision 7 and fingerprint `89b4eb4195e497ecb2e3fa1da85423dc3454c4c7483bc2e23216571ba631ce9d`, with
  `local_work_allowed=true` and no network.

A new descendant Candidate and its one exact owner-runner validation remain pending. This evidence does not authorize
any formal tier, failed-SHA retry, product/test/registry edit, W8.4, integration, push, release, cleanup or stash
disposal.

## 2026-09-03 revision-32 deterministic drift-refresh development evidence

- the failed immutable Candidate `a0aacfc37e2b9fc5449ff4afe8058faeedf11031` remains unchanged and was not
  retried. Its two-path close-lifecycle correction was preserved in exact path-bounded stash
  `0f287e21660eccb1f4b187807f8491398d09e16b`, then restored with `stash apply` after importing exact authority
  `a994f38168fb8914bfb2de74d426da6596b04373` into pre-Candidate HEAD
  `a6188c01728566231a09c6a4505445791b417056`;
- restored working-file SHA-256 values exactly matched the authorized values: `serve_orrery.py`
  `63cb669fcdeec411c7089f05466a1d050e8a1737bf08a1174b52b0186927d419` and
  `test_unified_observatory.py` `0f4690c0cb0a7b2f7a2c459bb830d035d01b266c5922b6b403e993d042b9e77a`.
  The earlier preservation stash `ff1d49222158df133f3ab08bea8f725a220cd24a` and the new stash both remain
  intact and unconsumed;
- the six-path scope refresh returned only exact logical finding `finding-2e348075fd0dc6933f80`, authority/L2, on
  this Validation and exactly the consumed CI7/W8.2 Workstreams. CI7 was current, paused, with zero active expected
  writes and zero findings. The single revisions 30–32 member-local confirmation returned
  `local_work_allowed=true`, runtime active, scope revision 8 and fingerprint
  `52629306c3663cf626242582915c94bd827c9bfe2b2ea8c32eaccd5d9b3ca102`; the finding remains acknowledged,
  non-blocking and 1/1 with no claim transfer;
- `UnifiedState.close` now waits at most five seconds for its owned Graph activation worker and raises instead of
  claiming ownership release if that worker remains alive. The existing close lifecycle test starts and verifies
  reclamation of that worker without adding a test ID or changing the Graph readiness timeout;
- after a stable external drift completes its existing two-observation debounce, a successful local invalidation-
  generation advance rebuilds one current manifest and starts the same bounded refresh directly. A failed or Unknown
  rebuilt manifest remains failed; the existing post-build, post-provider and post-publication currentness/parity
  checks and later-input reconciliation are unchanged;
- the exact deterministic command `python -m unittest
  tests.test_unified_observatory.UnifiedLifecycleAndLauncherTests
  tests.test_unified_observatory.UnifiedRuntimeTests.test_graph_delivery_detects_manifest_drift_and_reconciles_latest_state`
  ran once and passed 8/8 in 33.355 seconds. Only after that PASS, the original exact owner command
  `python -m unittest tests.test_unified_observatory tests.test_workstream_relation_graph_observatory` ran once and
  passed exactly 30/30 in 52.120 seconds with zero failures/errors.

This is mutable-worktree development evidence only. A clean descendant Candidate, one revision-30 immutable exact-
owner run, one SHA-bound focused `orrery-test-shard-result-v2` and one Candidate Validation receipt remain pending.
No failed-SHA retry, formal tier, registry change, W8.4, push, main, release, cleanup, worktree removal or stash
disposal occurred.

The clean pre-Freeze implementation/evidence commit is `6babe23895074df05e730e7626d003b1d64fadb4`; the structural
Freeze below commits only this exact-identity note from the already authorized Validation path.

## 2026-09-03 revision-33 serialized manifest-scan development evidence

- failed immutable Candidate `20460466c45bb66f0c950e72dcaf1c54b7f051c8` remains unchanged and was not
  retried. Freeze receipt `candidate-freeze-receipt-0388da083cffb74fbe0f4c39` hashes to
  `252e4345c88cbfd909ec9091125c077c6ef7933b7a831a4b1e43986d37d5eb84`; its SHA-bound owner-result-v2 hashes to
  `e830f105ed0618f9e3fbdfe34e847b137a92172355b6be53803e07fa334df79f`, and failed Candidate Validation receipt
  `candidate-validation-receipt-878d2aa1242d7a02b46e40bb` hashes to
  `e602c91506a9cf0d21b5c2f845e100ac6e0e40bfe4ccac0d0e3c31eb6dc745d9`. The only failed assertion was the
  immutable 29/30 result `refreshing / cached-stale / generation=0 / source-fingerprint-changed /
  provider_runs_since_start=2`;
- exact revision-33 authority `ccde4c19f2980c735b9d76f2be5a76d55a61d632` was merged without altering the
  accepted revision-32 implementation into pre-Freeze HEAD `e34e06b9c1ce93d488e4ee2665e8a57817769c8d`. The
  preserved blobs were Graph cache `accd3643460397b40107ec338be47b8c8b317b09`, bounded-five-second close
  lifecycle `4c153c68e2986f7d7856d2f4ea291d0d4a90152d`, unified test
  `e682884279b60f6e5c70b0fac5982d7038ce2da9`, relation test
  `4dbc6ee69c23a808a935348c4930b18c58e9cecf` and registry
  `d4b4c1939560614b317cbb11f4fb159d003194a0`;
- the refreshed scope gate returned only `finding-2e348075fd0dc6933f80`, authority/L2, on this Validation and
  exactly CI7/W8.2. CI7 was current, paused and clean with zero expected writes and zero findings. The one authorized
  revisions 30–33 confirmation bound observation fingerprint
  `099812dd3c3e78bd038072c37e627ddc0698386629c2828f51553ad986af247d`, returned
  `local_work_allowed=true`, and left that sole finding acknowledged/non-blocking 1/1 at scope revision 9 with
  fingerprint `93e5d472da0d18030b8de5bea4e844f48bcfd5e5a4f1245d047b28767f5b42cd`;
- the invalidation watcher now takes the delivery lock before manifest construction and skips only cycles for which
  this delivery's owned refresh worker is still alive. Revision-32's immediate post-generation refresh path,
  post-build reconciliation and bounded-five-second close behavior remain unchanged;
- the existing drift test instruments watcher and refresh manifest construction by owned thread identity and asserts
  that both execute but never overlap. It adds no test ID, wait or timeout and changes no registry entry;
- the exact drift ID passed 1/1 in 25.592 seconds; the lifecycle class plus that drift ID then passed 8/8 in 31.720
  seconds; only afterward the original owner command `python -m unittest tests.test_unified_observatory
  tests.test_workstream_relation_graph_observatory` passed exactly 30/30 in 48.873 seconds with zero failures/errors.

This remains mutable-worktree development evidence. Candidate Freeze and one immutable revision-30 owner run are
pending. Both preservation stashes remain intact; no failed-SHA retry, formal tier, registry change, W8.4,
integration, push, main, release, cleanup, worktree removal or stash disposal occurred.

## 2026-09-03 revision-33 immutable validation and local integration — PASS

The serialized watcher/refresh correction produced clean Candidate
`c789d106ba7d0a995704b297d0858a90243e70c0`. Its Freeze receipt SHA-256 is `dd8a1494...3e188`. The exact owner
command ran once against the immutable SHA and passed 30/30 in 48.371 seconds; the SHA-bound v2 result hashes to
`3613ff9b...6ac82`. Candidate Validation receipt `candidate-validation-receipt-bc91ab0c6c4abd2720552276` hashes
to `8470170d...8ed9`, records `validated`, Candidate unchanged and no retry.

The unique integration branch fast-forwarded to the exact Candidate. The same 30 tests passed in 50.473 seconds,
`scripts/ci/validate_ci.py --all` passed, and diff/clean-tree checks passed. The integrated behavior keeps external
drift debounce, serializes same-delivery watcher/refresh manifest scans, immediately consumes Orrery's own generation
advance, preserves post-publication currentness checks and makes close reclaim its owned activation worker. This is
local integration evidence only; no push, main, Promotion, release, closure, cleanup or stash disposal occurred.
