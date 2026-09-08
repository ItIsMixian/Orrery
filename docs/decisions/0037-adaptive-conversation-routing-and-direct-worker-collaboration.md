# ADR-0037: Adaptive Conversation Routing and Direct Worker Collaboration

Status: Proposed

Date: 2026-09-03

Maintainer priority: High. The maintainer requested that this gap be recorded before further implementation work.

Would amend: [ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md)

## Context

ADR-0033 separates Product/Decision and Execution Coordination so routine Worker traffic does not consume or interrupt
the maintainer's product discussion. W8.1-W8.8 implement and locally validate that split operating path. Two common
user paths remain unspecified:

1. Some work requires a high-bandwidth feedback loop between the user and the Worker that already holds the relevant
   implementation context. UI tuning is one example, but the same need appears in game feel, copy editing, media
   timing, parameter tuning, local reproduction, device/account-specific diagnosis and intermediate acceptance.
2. A new user may reasonably keep all discussion and implementation in one conversation. Requiring that user to
   understand Product/Decision, Execution Coordination and Worker sessions before Orrery can function would make the
   coordination architecture an onboarding burden. Conversely, deriving Graph nodes from conversation count or
   uncommitted prose would make the Graph noisy and non-authoritative.

The missing rule is not "UI bypasses coordination." It is a general boundary between direct task-local feedback and
cross-task or durable decisions, plus a solo-compatible way to materialize Workstreams independently of chat layout.

## Proposed decision

1. **Roles are always distinct; conversations are separated only when useful.** Product decision, execution
   coordination and task execution remain different responsibilities, but one conversation may perform them
   sequentially in Solo Mode. Conversation count is not an authority or correctness condition.
2. A user may communicate directly with the active Worker when all of the following remain true:
   - the request stays inside one registered Workstream and its accepted outcome;
   - no write scope, shared-resource claim, dependency or safety boundary changes;
   - the action is local, reversible and does not publish, delete, migrate or grant authority;
   - rapid access to implementation context, human perception or user-only environment evidence materially improves
     the feedback loop.
3. Direct Worker dialogue is conversational execution input, not durable project authority. The Worker emits bounded
   milestone or acceptance results instead of forwarding every iteration. A durable product choice, acceptance
   change, cross-Workstream effect, scope expansion, irreversible operation or safety decision escalates to the
   appropriate Product/Decision or Execution authority before action.
4. The Workstream Graph represents independently schedulable and independently acceptable delivery units. Platform
   conversations, Workers, worktrees, validators and temporary integration sessions are bindings or participation
   evidence, not Graph nodes merely because they exist.
5. Solo Mode does not create a formal Workstream while the user is only exploring an idea. At the transition from
   discussion to implementation, Orrery asks whether to register a Workstream and whether execution should remain in
   the current conversation or move to a separate Worker.
6. Orrery may detect signals that a conversation would benefit from becoming a project entry or from splitting an
   Execution Coordination session, but it only proposes the change. Designating the current conversation as a central
   entry, registering durable work or creating/dispatching platform tasks requires explicit, bounded user consent.
7. The intended user modes are:
   - **Solo:** one visible conversation, with explicit internal role transitions;
   - **Adaptive:** Solo by default, with evidence-based suggestions to formalize or split;
   - **Coordinated:** explicit Product/Decision, Execution Coordination and Worker surfaces.
   Whether Adaptive becomes the product default remains subject to Design acceptance and compatibility evidence.
8. Host adapters must keep conversation identity, role assignment, Workstream identity, worktree identity and active
   execution lease conceptually separate. Core semantics remain provider-neutral, and no adapter may infer product
   approval from a prompt or thread title.

## Consequences

- High-frequency task-local collaboration can use the shortest feedback path without turning the coordinator into a
  message relay.
- Simple users keep a familiar one-conversation workflow and can adopt coordination progressively.
- Graph correctness no longer depends on how many chats the host exposes.
- The system needs explicit role-transition, formalization and consent UX, plus temporal/many-to-many binding rules
  for a conversation that participates in multiple Workstreams over time.
- W8.1-W8.8 remain valid infrastructure but do not prove this proposal implemented. No new task, Workstream or release
  authority follows from this Proposed ADR.

## Open decisions before acceptance

- the exact evidence threshold and wording for suggesting formalization or session separation;
- the minimum properties that make a unit independently schedulable/acceptable enough to become a Graph node;
- whether consent applies once, to a named batch, or per platform-task creation, and how it expires or is revoked;
- how one conversation's historical role/Workstream assignments are represented without permitting two active
  writers for one worktree;
- what the user can see and change about Solo/Adaptive/Coordinated mode without learning internal protocol jargon.

## Mapping

- Draft Design: [Adaptive Conversation Routing and Direct Worker Collaboration](../design/adaptive-conversation-routing-and-direct-worker-collaboration.md)
- Existing infrastructure: [ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md),
  [ADR-0034](0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md),
  [ADR-0035](0035-console-managed-local-coordination-runtime.md)

