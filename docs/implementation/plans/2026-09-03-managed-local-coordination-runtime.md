# Implementation Plan: Managed Local Coordination Runtime

Status: W8.8 implementation and trusted current-host acceptance complete; final Candidate validation pending

Date: 2026-09-03

Task code: `W8.8`

Workstream ID: `W8.8-console-managed-local-coordination-runtime`

Governing ADR: [ADR-0035](../../decisions/0035-console-managed-local-coordination-runtime.md)

Host transport amendment: [ADR-0036](../../decisions/0036-codex-hooks-for-desktop-coordination-events.md)

Approved Design: [Console-managed Local Coordination Runtime](../../design/console-managed-local-coordination-runtime.md)

Pending Validation: [Managed Local Coordination Runtime](../../validation/2026-09-03-managed-local-coordination-runtime.md)

## Scope

Use one primary branch/worktree and no INT/helper/validator task. Implement the complete local consumer path:

1. reproduce and fix the Graph provider hang so an old cache becomes bounded `degraded`, owned stuck work is stopped,
   a retry is single-flight, and a successful refresh includes W8.2-W8.7 primary registrations;
2. release the stale active claims for integrated W8.3 and retired W8.1-INT without deleting their scope/history, and
   keep an evidence-complete retired/released W8.2-INT auxiliary folded when only its historical session is stale
   because the integration ref advanced;
3. add an owned Codex App Server client/bridge to the Unified supervisor with strict notification opt-out, binding-
   only subscription, focus-safe inbox routing, zero-model idle behavior, bounded restart and clean stop;
4. expose compact component health in the existing HTTP/status surface;
5. include the bridge and required runtime assets in source Skill/Adapter, installed-project and offline package paths;
6. run one real current-host acceptance after deterministic tests pass.

## Expected writes

- `scripts/docsite/serve_orrery.py` and narrowly required launcher/runtime helpers under `scripts/docsite/`;
- Graph delivery/cache implementation under `packages/project-orrery-observatory/src/project_orrery_observatory/`;
- Codex bridge code under `adapters/codex/scripts/` and its manifest/README;
- only narrowly required Core/CLI coordination modules under `packages/project-orrery-core/src/project_orrery_core/`
  and `packages/project-orrery-cli/src/project_orrery_cli/`;
- `packages/project-orrery-core/src/project_orrery_core/collaboration.py` for bounded parent-session currentness during
  participation inspection;
- `packages/project-orrery-core/src/project_orrery_core/worktree_participation.py` for the exact retired/released
  auxiliary currentness rule;
- `packages/project-orrery-core/src/project_orrery_core/workstream_relations.py` for the exact single-pass legacy
  session/participation projection used by Graph;
- exact managed template runtime files
  `skills/project-orrery/assets/project-template/scripts/docsite/serve_orrery.py` and
  `skills/project-orrery/assets/project-template/scripts/docsite/codex_coordination_bridge.py` plus the exact copied
  `skills/project-orrery/assets/project-template/scripts/docsite/coordination_runtime.py` translator, and packaging
  allowlists only if a focused package test proves they are required;
- `.codex/hooks.json` and `skills/project-orrery/assets/project-template/.codex/hooks.json` for the exact trusted
  project lifecycle delivery configuration;
- existing focused tests in `tests/test_unified_observatory.py`, `tests/test_platform_session_binding.py`,
  `tests/test_workstream_relation_graph_observatory.py`, `tests/test_worktree_participation.py` and bounded new fixtures
  without adding a new test module;
- this Plan, Pending Validation, affected State Docs, `docs/DEVLOG.md`, `docs/PROGRESS.md` and `docs/HANDOFF.md`.

## Gates

- Before product write, register this exact committed task-description version and refresh the declared scope.
- Preserve unrelated dirty work, all W8 history, external Pilot data and existing stashes/worktrees.
- Run focused owners first; run repository/package/installed-project gates only after the focused surface is green.
- Real host acceptance may read only bounded status/final receipts. It must not load full task history or command output.
- Check account usage before any model-consuming canary; do not start one at or below approximately 10% weekly
  remaining. Prefer an existing bound task transition that needs no new model call.
- No push, protected `main`, tag, GitHub Release, destructive cleanup, stash deletion or worktree removal.

## Completion

One clean Candidate, immutable focused validation, local integration, current-host acceptance receipt, fresh Graph
evidence and install/package parity are required. Passing unit tests without the real host and installed-user path is
not completion.

## 2026-09-03 scope amendment 1 — stale retired auxiliary must not block W8.8

The first W8.8 scope refresh performed no product write. It found three expected W8.1 Authority L2 records and one
blocking Unknown for worktree `D:\tool\Codex\.j-b3194a416d82ed8b\worktrees\a08b\project-orrery`. Exact inspection
identifies it as W8.2-INT: its versioned participation event is current, `auxiliary`, parent-bound to
`W8.2-graph-currentness-primary-visibility`, `retired` and `claim_state=released`; only its historical Workstream
session is stale because the integration ref advanced. Treating that combination as an unknown active safety peer
contradicts ADR-0034 and reproduces the Graph/scope currentness defect this task must close.

W8.8 may change only the participation inspector and existing focused tests needed to preserve fail-closed behavior
for active, missing, unbound or unreleased participants while folding this exact evidence-complete retired/released
case. It may then refresh scope once. The three W8.1 Authority L2 records may be confirmed locally only if they retain
the same paths, pair and fingerprints and no other finding remains. No broader Unknown waiver is authorized.

## 2026-09-03 scope amendment 2 — integration-only stale parent identity

After the exact auxiliary inspector correction passed its focused regression, the next unconfirmed refresh retained
the W8.2-INT Unknown because parent discovery admitted only `session_state=current`. The W8.2 primary session is also
stale solely because the same integration ref advanced; its worktree/head/branch/dirty identity is unchanged, it is
paused and owns zero active writes. Direct inspection proves the corrected W8.2-INT event itself now evaluates
`current / auxiliary-folded` when the exact parent ID is supplied.

W8.8 may update the existing single-pass peer inventory in `collaboration.py` so a parent Workstream ID remains valid
when every session identity field except `integration_oid` is current, runtime is non-active and active expected
writes are empty. Any head, branch, worktree, dirty fingerprint, integration ref, active runtime or write claim drift
remains Unknown. The participation regression must cover both parent and retired auxiliary sessions becoming stale
from the same integration advance. This does not confirm the current three Authority L2 or two W8.3 Direct/L3
findings; W8.3 claims must first be explicitly released because its exact Candidate is already integrated.

## 2026-09-03 scope amendment 3 — bind the corrected three-finding set

The integrator released W8.3's four and W8.1-INT's one stale active expected-write claims while preserving both
worktrees, sessions and history. The parent/auxiliary correction then removed W8.2-INT Unknown and both W8.3 Direct
L3 findings. The refreshed active set is exactly three W8.1/W8.8 Authority L2 records:

- `finding-0a08506bf23149b904c9` on `docs/state/project-structure.md`;
- `finding-767e2efe95981001871b` on `docs/state/documentation-system.md`;
- `finding-c9ecf20a757ee3d6849f` on `docs/DEVLOG.md`.

The current observation fingerprint is `35a20364bfbcd5911f33d70b9fe57f06a199a4ad600fca34c5747206f89701a4`.
The reported L3 decision has no active L3 finding; it comes from the pre-amendment stored observation omitting the two
newly authorized implementation paths. W8.8 may import this revision, rebind its Git-private scope observation to the
complete declared revision-3 path set without erasing finding history, refresh once and confirm only the three logical
IDs above if their paths/pair remain exact and no Direct/L3/Unknown/resource finding exists. The confirmation transfers
no claim and grants no additional path.

## 2026-09-03 scope amendment 4 — remove the broad Skill exclusive glob

The corrected refresh contains only the three recorded Authority L2 findings, but expansion remains L3 because the
W8.8 declaration used `skills/project-orrery/**`. That glob acquires the release-packaging exclusive resource and is
broader than the implementation requires. No Skill file has been modified.

Replace that expected-write glob with the exact template `serve_orrery.py` and new
  `codex_coordination_bridge.py` paths listed above. Remove `scripts/package_release.py` from the declared write scope;
keep `scripts/package_codex_adapter.py` declared but unchanged unless a focused parity test proves an allowlist change
is necessary. Rebind the narrowed scope observation, refresh once and confirm only the three amendment-3 Authority IDs
when no exclusive/Direct/L3/Unknown finding remains.

## 2026-09-03 scope amendment 5 — do not pre-acquire release authority

After the Skill glob was removed, the only exclusive entry was the still-declared `scripts/package_release.py` with
resource `release`. W8.8 neither needs nor has authority to publish a release. Remove that path from the Git-private
write declaration before confirmation. Package parity should first use existing read-only/dry-run surfaces; any
future proven need to change release machinery requires a separate committed amendment.

## 2026-09-03 scope amendment 6 — remove quadratic Graph worktree inspection

A direct current-host provider measurement remained incomplete after five minutes and was interrupted without a
write. The captured stack proves `load_legacy_session_projection` iterates each live worktree and calls
`inspect_worktree_participation`, which enumerates and inspects all worktrees again. The repeated nested Git identity
calls explain the long-lived child `git.exe` and stale Graph delivery.

W8.8 may update `workstream_relations.py` to capture one worktree registry, inspect each worktree status once, derive
the bounded parent ID set once, and call `inspect_participation_identity` against those cached facts. Existing
participation/legacy Graph tests must prove identical fail-closed semantics and no duplicate status inspection. The
provider must complete within the bounded host acceptance deadline; a timeout/degraded child boundary remains required
as defense rather than as a substitute for this performance correction.

## 2026-09-03 scope amendment 8 — use Hooks when Desktop owns the task writer

Current-host App Server initialized successfully, but `thread/resume` for bound W8.4 returned `already has an active
writer`; an earlier resume also emitted MCP startup and full-history deprecation notifications. Default Desktop
monitoring must not compete for the writer or hydrate history.

Implement ADR-0036 in the same bridge: add a `--hook-event` stdin path, exact project/template `hooks.json`, strict
field selection and CAS/focus handling. The long-running Console helper only publishes hook/binding/inbox health and
must not start App Server for a Desktop-owned binding. Existing fake transport tests may keep App Server protocol
coverage, but real-host acceptance uses the trusted hook route. No global Codex config or trust state may be written.

## 2026-09-03 implementation record — ready for Candidate validation

- legacy Graph projection now uses one worktree inventory and one status read per worktree instead of nested scans;
  the real provider fell from more than five minutes to bounded completion;
- self-host generation 6 is `ready / atomic-refresh-complete`, with 36 nodes, W8.1-W8.8 primary nodes present and
  W8.1-INT, W8.2-INT, W8.2-G1 and W8.2-G2 folded as auxiliary sessions;
- provider timeout becomes explicit `degraded / provider-refresh-timeout` and Console stop reclaims owned children;
- Desktop delivery uses project Hooks, consumes only hook/session/turn identity, writes the CAS inbox/focus lease and
  persists no prompt/transcript/assistant-message value;
- three current-host bindings cover Product/Decision, Execution Coordination and W8.4. The bounded hook path wrote one
  W8.4 `platform-idle` event, acquired/released Product focus and reported `model_calls=0`;
- source/template bytes, source Skill validation, fresh scaffold assets and Adapter ZIP client/translator all pass;
- 21 focused tests passed in 189.935 seconds. Scope revision 9 is current with three acknowledged W8.1 Authority L2
  IDs and fingerprint `e4a46c64a581e3eb484b41c8dd409624c0999568a769d639180a783b32cdd535`.

The hash-bound project Hook trust review and one ordinary real task turn are complete. Final Candidate validation and
integration closeout remain.

Local integration fast-forwarded to exact Candidate `eee5b29df5b8f173c7072736a0a0dca2e0a0d600`. The integration
tree is byte-identical to the immutable tested Candidate and remains clean. No push, main, tag, Release or destructive
cleanup occurred.

## 2026-09-03 scope amendment 9 — automatic first-SessionStart binding

The maintainer explicitly authorized the current exact Hook trust set, and Codex now reports all five hooks active.
A real turn still needs a binding before `UserPromptSubmit`/`Stop`; requiring the user to copy a new Codex task ID
would violate the download-and-run product contract.

On a trusted `SessionStart` with no existing binding, the handler may read only the current worktree's Git-private
`orrery/worktree.json`, construct a Local-only execution binding from its existing workstream/worktree/host identity
and the hook-provided opaque session ID, and append it to the private binding registry. It must not use hook `cwd`,
Prompt or transcript fields, must not bind a primary worktree without a Workstream session, and must preserve explicit
Product/Decision and Execution Coordination bindings. Update the existing bridge parity copies and existing platform-
binding owner test only, then run one real W8.8 worktree turn.

The trusted current-host turn completed successfully. Codex invoked `SessionStart`, `UserPromptSubmit` and `Stop`;
the first event created the Local-only W8.8 execution binding from Git-private identity, and the inbox recorded only
bounded lifecycle transitions. Prompt, transcript and assistant-message values were not persisted, and the Orrery
bridge reported `model_calls=0`. The canary model itself consumed 12,052 tokens; that cost is separate from the
zero-model coordination path.

## 2026-09-03 scope amendment 7 — installed-project translator parity

The repository bridge can import `adapters/codex/scripts/coordination_runtime.py`, but a scaffolded user project does
not contain the repository `adapters/` tree. W8.8 may copy that exact validated translator into the managed template
docsite runtime and assert byte parity. No other Skill path or adapter semantic change is authorized by this copy.
