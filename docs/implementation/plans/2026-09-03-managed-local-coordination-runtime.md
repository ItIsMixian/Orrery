# Implementation Plan: Managed Local Coordination Runtime

Status: Authorized for one W8.8 implementation task

Date: 2026-09-03

Task code: `W8.8`

Workstream ID: `W8.8-console-managed-local-coordination-runtime`

Governing ADR: [ADR-0035](../../decisions/0035-console-managed-local-coordination-runtime.md)

Approved Design: [Console-managed Local Coordination Runtime](../../design/console-managed-local-coordination-runtime.md)

Pending Validation: [Managed Local Coordination Runtime](../../validation/2026-09-03-managed-local-coordination-runtime.md)

## Scope

Use one primary branch/worktree and no INT/helper/validator task. Implement the complete local consumer path:

1. reproduce and fix the Graph provider hang so an old cache becomes bounded `degraded`, owned stuck work is stopped,
   a retry is single-flight, and a successful refresh includes W8.2-W8.7 primary registrations;
2. release the stale active claims for integrated W8.3 and retired W8.1-INT without deleting their scope/history;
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
- managed project-template/runtime assets and packaging allowlists needed for parity;
- existing focused tests in `tests/test_unified_observatory.py`, `tests/test_platform_session_binding.py`,
  `tests/test_workstream_relation_graph_observatory.py` and bounded new fixtures without adding a new test module;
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
