# ADR-0035: Console-managed Local Coordination Runtime

Status: Accepted

Date: 2026-09-03

Maintainer acceptance: accepted on 2026-09-03 after the maintainer clarified that an Orrery user expects the
downloaded installation to provide Graph currentness and event-driven coordination without manually assembling a
Codex App Server client.

Amends: [ADR-0016](0016-unified-observatory-shell-and-single-local-entry.md),
[ADR-0028](0028-shell-first-observatory-and-incremental-graph-cache.md),
[ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md)

Preserves: [ADR-0004](0004-platform-neutral-core-and-adapter-boundaries.md),
[ADR-0008](0008-local-first-team-coordination-and-cross-machine-metadata.md),
[ADR-0025](0025-two-explicit-windows-launchers.md)

## Context

W8.1-W8.7 established provider-neutral bindings, participation, Graph currentness rules, coordination events,
focus-safe delivery, compact snapshots and reference-only inspection in local source. They intentionally stopped
before live host activation or consumer packaging. That boundary is technically accurate but not a usable product:
installing a Skill does not itself create a persistent App Server client, and the current Console does not supervise
one.

The self-host also exposed a Graph activation defect. A fresh Console process continued serving a 2026-09-02
`cached-stale` projection while its first provider run remained stuck in a child `git.exe`; the API stayed
`refreshing`, and W8.2-W8.7 were absent even though their Git-private Workstream sessions existed. W8.3 and the
W8.1-INT auxiliary also retained stale active-write claims after integration.

## Decision

1. `Start Orrery` remains the only user-visible entry. Its supervisor owns the Observatory, bounded Graph refresh
   worker and Local-only Codex coordination bridge as managed components.
2. The coordination bridge is an internal child process/client, not an additional user-facing console. It connects
   through documented local Codex App Server transports, initializes explicitly, subscribes only to registered opaque
   task IDs and forwards bounded status/turn/lifecycle events into the existing Core inbox.
3. The bridge opts out of message deltas, diffs and command/file output. No event and no unchanged state may invoke a
   model. Prompt, transcript, source/diff bodies, credentials and private paths are not persisted.
4. Component isolation is mandatory. A blocked Graph provider or bridge cannot block the HTTP shell. The supervisor
   exposes component health, uses bounded startup/stop timeouts, terminates only owned children and applies bounded
   restart/backoff rather than spawning duplicates.
5. Graph delivery may serve the last validated cache while refreshing, but it must expose `degraded` after a bounded
   deadline, terminate the owned stuck provider, and permit a fresh single-flight retry. It must never remain
   indefinitely `refreshing` with an old capture presented as current.
6. The same delivery transaction consumes current Git-private Workstream sessions. Existing W8.2-W8.7 primary tasks
   must appear without a fabricated relation; consumed auxiliary sessions fold under their parent. Historical scope
   remains auditable while stale active-write claims are released explicitly.
7. Source Skill/Adapter packaging and installed-project runtime assets include the managed bridge and health contract.
   A source checkout, installed project and packaged offline artifact must all use the same one-command Console path.
8. Completion requires a real current-host acceptance receipt: fresh Graph includes the registered W8 primary set,
   stale helpers are released/folded, one registered Codex task transition reaches Execution Coordination without
   transcript replay, and Product focus queues ordinary events rather than being interrupted.
9. Public push, protected `main`, tag and Release remain separate publication authority. Local packaging and current-
   host installation evidence do not silently publish a release.

## Consequences

- Users do not configure or launch an App Server client by hand.
- The Console gains a small managed-runtime and health surface, but internal failures become visible and isolated.
- A plain Skill file remains advisory; usable automatic coordination is supplied by the packaged local runtime that
  the Skill installs and invokes.
- Existing W8 evidence remains valid but is no longer described as consumer-ready until this host acceptance passes.

## Mapping

- Approved Design: [Console-managed Local Coordination Runtime](../design/console-managed-local-coordination-runtime.md)
- Implementation Plan: [Managed Local Coordination Runtime](../implementation/plans/2026-09-03-managed-local-coordination-runtime.md)
- Pending Validation: [Managed Local Coordination Runtime](../validation/2026-09-03-managed-local-coordination-runtime.md)
- Official Codex reference: [App Server](https://learn.chatgpt.com/docs/app-server)
