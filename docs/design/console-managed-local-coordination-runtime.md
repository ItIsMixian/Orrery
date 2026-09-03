# Console-managed Local Coordination Runtime

Status: Approved

Governing ADR: [ADR-0035](../decisions/0035-console-managed-local-coordination-runtime.md)

## 1. User contract

The user starts `Start Orrery.vbs` or `Start Orrery Console.bat`. The single supervisor starts or reuses one runtime
and reports independent `observatory`, `graph` and `codex_coordination` component states. No additional terminal,
manual `codex app-server` command or copied task transcript is required.

## 2. Managed components

- The Observatory HTTP shell remains responsive independently of heavy providers.
- Graph refresh executes as one owned, timeout-bounded child operation with last-good cache publication.
- The Codex bridge runs as one owned local client. It uses stdio by default, performs `initialize`/`initialized`, and
  resumes/subscribes only to task IDs present in valid Local-only bindings.
- Owned process identity, start time and bounded diagnostic reason are stored under Git-common-private runtime state.
  Secrets, Prompt, transcript, source/diff bodies and raw command output are forbidden.

## 3. Graph recovery

`cached-current`, `cached-stale`, `refreshing`, `degraded` and `ready` remain distinct. A refresh deadline converts an
indefinite `refreshing` state to `degraded`, records a sanitized reason, stops only the owned provider process and
allows exactly one new single-flight attempt. GET polling never starts duplicate providers.

The projection consumes current Workstream session and participation records. Primary Workstreams remain visible when
they have attention or current registration even without a relation. Auxiliary and operational sessions do not become
peer DAG nodes.

## 4. Coordination bridge

The bridge maps documented `thread/status/changed`, `turn/started` and `turn/completed` notifications plus explicit
Orrery lifecycle receipts into strict Core events. It never forwards item deltas. Binding mismatch, unsupported
runtime, lost transport or malformed event fails closed and appears as component health, not as a fabricated task
state.

Execution Coordination owns routine events. Product/Decision receives only authority delta, product choice,
acceptance change or safety-boundary attention. A Product focus lease queues ordinary events until the active turn
ends.

### Desktop hook transport amendment

For an existing Codex Desktop task, the bridge does not call `thread/resume` because Desktop holds the active writer.
Trusted project/plugin Hooks deliver `UserPromptSubmit`, `Stop`, `Interrupt`, `SessionStart` and `SessionEnd` to the
same strict translator. The handler extracts only opaque session/turn/event identity and discards all message,
transcript, tool and source fields. App Server subscription is reserved for a session Orrery owns.

## 5. Packaging and lifecycle

Repository source, installed project template and offline package carry the same runtime assets. The launcher starts
the supervisor; the supervisor starts/reuses its owned children; stop joins or terminates them within bounded limits.
Repeated launcher use reuses the same runtime and never creates duplicate bridges.

## 6. Acceptance

Automated tests cover process ownership, timeout/degraded/retry, duplicate-launch reuse, strict event filtering,
zero-model idle behavior, package parity and clean stop. Current-host acceptance additionally proves fresh W8 Graph
visibility and one real bound task transition without full-history or output retrieval.
