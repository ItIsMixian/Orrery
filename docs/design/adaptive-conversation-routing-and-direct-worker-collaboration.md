# Adaptive Conversation Routing and Direct Worker Collaboration

Status: Draft

Date: 2026-09-03

Governing proposal: [ADR-0037](../decisions/0037-adaptive-conversation-routing-and-direct-worker-collaboration.md)

## 2026-09-10 discussion status

The maintainer explicitly prioritized implementing Solo/Adaptive in the current design effort, not leaving it as an indefinite proposal. The approved 2026-09-08 addition in [quiet coordination](quiet-coordination-and-current-context.md) already confirms single-agent/single-conversation operation for authorized binding, delivery and feedback; do not reclassify that subset as unaccepted. Full adaptive triggers, consent duration and conversation splitting remain open. The current [Skill workflow draft](orrery-skill-workflow-boundaries.md) carries the consolidated review and low-interruption scenarios. This priority update does not accept every clause below or authorize a host mode switch, new conversations or implementation writes.

## Design goal

Keep Orrery simple for a user who wants one conversation, while allowing complex projects to separate product
discussion, execution coordination and Workers. Give the user a direct path to the actor holding the freshest local
context without allowing conversational feedback to silently change durable authority or affect peer tasks.

## General direct-feedback rule

Direct user-to-Worker collaboration is allowed only inside a **task-local feedback envelope**:

| Dimension | Remains direct | Escalates |
|---|---|---|
| Delivery unit | Same Workstream | New or ambiguous Workstream |
| Outcome | Refines the accepted outcome | Changes product intent or acceptance |
| Scope | Existing paths/resources | Adds paths, resources or dependencies |
| Coordination | No peer effect | Conflicts with or blocks another task |
| Risk | Reversible local action | Publish, delete, migrate, permission or safety action |
| Feedback value | Worker context or human perception matters | Durable cross-project judgment matters |

The rule covers, but is not limited to:

- visual, interaction, game-feel, wording, media-timing and parameter iteration;
- local reproduction and diagnosis where the user controls the device, account or environment;
- bounded implementation clarification and comparison of intermediate variants;
- hands-on acceptance of an in-progress result;
- focused explanation of a failure by the Worker that already holds the relevant evidence.

The Worker reports transitions such as `preview-ready`, `user-accepted`, `scope-attention`, `candidate-frozen` or
`validation-failed`. It does not mirror every user message or intermediate edit into the central context.

## Conversation and Workstream identities

The model must not collapse these objects:

| Object | Meaning | Graph node? |
|---|---|---|
| Conversation/session | A host communication surface | No |
| Role assignment | What that surface may currently do | No |
| Worker/agent process | An executor | No |
| Worktree | An isolated Git execution location | No |
| Workstream | An independently schedulable and acceptable delivery unit | Yes |
| Auxiliary/validation/integration participation | Support for a parent Workstream | Folded evidence, not a peer by default |

A conversation may hold different roles sequentially and may participate in several Workstreams over time. One
worktree still has at most one active writer. Historical bindings remain auditable after the active execution lease is
released.

## Solo and adaptive flow

```text
User explores an idea
  -> discussion only; no Graph node

User indicates implementation intent
  -> Orrery proposes formalization
  -> user confirms or declines

Confirmed
  -> create one logical Workstream node
  -> choose inline execution or separate Worker
  -> bind the active executor/worktree
  -> publish bounded lifecycle events

Complexity grows
  -> Orrery explains the concrete pressure
  -> asks whether to designate this conversation as project entry
     and/or create an Execution Coordination surface
  -> changes mode only after explicit consent
```

Candidate split signals include multiple independent deliverables, parallel execution, cross-scope conflict, a long
mixed product/execution context, repeated multi-task status queries or Worker events interrupting product discussion.
Signals create a recommendation, never authority.

## Consent boundary

The user-facing confirmation must separate:

1. designating the current conversation as a project/Product entry;
2. registering and maintaining formal Workstreams/Graph facts;
3. creating or dispatching separate platform tasks.

Consent should be bounded to a named project and either a named task set or an explicit creation policy. It must be
inspectable and revocable. A role label does not imply task-creation, publication, destructive-action or remote-access
permission.

## Compatibility behavior

- Existing single-conversation users continue to work without learning Orrery's internal role names.
- Declining formalization leaves the request conversational and out of the formal Graph.
- Declining a split preserves Solo Mode and should explain only the concrete efficiency tradeoff.
- Existing explicit Product/Decision and Execution Coordination installations remain valid.
- Missing host capabilities remain Unknown; Core must not simulate multiple sessions or task creation.

## Acceptance questions

Before approval, a user-facing prototype or scenario test must demonstrate:

- a small one-conversation task that creates at most one formal node;
- a direct high-frequency Worker feedback loop with no central message flood;
- an actual scope-changing request that stops and escalates;
- one conversation moving between two sequential Workstreams without duplicate active ownership;
- an adaptive split suggestion that creates nothing until the user explicitly confirms;
- a user declining the split while Graph and task state remain correct.

No implementation task or release is allocated by this Draft Design.
