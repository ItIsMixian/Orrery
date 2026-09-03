# ADR-0036: Codex Hooks for Desktop Coordination Events

Status: Accepted

Date: 2026-09-03

Amends: [ADR-0035](0035-console-managed-local-coordination-runtime.md)

Preserves: [ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md)

## Context

Live W8.8 host inspection proved that a second `codex app-server` can initialize, but `thread/resume` for a task open
in Codex Desktop fails with `already has an active writer`. A successful resume of an idle task also activates its MCP
environment and can request deprecated full-history hydration. It is therefore the wrong default observation channel
for existing desktop tasks.

Current Codex officially supports project/plugin lifecycle Hooks. `UserPromptSubmit`, `Stop`, `Interrupt`,
`SessionStart` and `SessionEnd` receive stable session/turn identifiers through stdin while Desktop remains the sole
writer. Project hooks require explicit trust of their exact definition.

## Decision

1. Desktop coordination uses project/plugin Hooks as its primary delivery channel. App Server remains optional only
   when Orrery itself owns the session writer; it is not used to resume an active Desktop task for monitoring.
2. The managed hook handler extracts only `hook_event_name`, `session_id` and `turn_id`. It ignores and never reads or
   persists `prompt`, `transcript_path`, `last_assistant_message`, tool input/output, diff or source bodies.
3. `UserPromptSubmit` acquires Product focus; `Stop` releases it and emits a bounded completion/idle transition;
   `Interrupt` emits interrupted status; session start/end map to bounded platform status.
4. Hooks append directly to the existing Local-only CAS inbox and return no model context, warning or continuation
   instruction. No event invokes a model.
5. Source and managed project template include `.codex/hooks.json`. Codex's hash-bound trust review is preserved:
   Orrery does not bypass, pre-approve or edit user-global trust state.
6. The Console-managed helper remains responsible for health, binding discovery and inbox presentation, not for
   taking a second writer lease.

## Consequences

- Existing Desktop tasks remain owned by Desktop and avoid full-history hydration.
- A user approves the project hook once after install or hook changes.
- Hook-disabled or untrusted environments remain visibly degraded rather than falling back to transcript polling.

## Mapping

- Approved Design: [Console-managed Local Coordination Runtime](../design/console-managed-local-coordination-runtime.md)
- Plan: [Managed Local Coordination Runtime](../implementation/plans/2026-09-03-managed-local-coordination-runtime.md)
- Validation: [Managed Local Coordination Runtime](../validation/2026-09-03-managed-local-coordination-runtime.md)
- Official reference: [Codex Hooks](https://learn.chatgpt.com/docs/hooks)
