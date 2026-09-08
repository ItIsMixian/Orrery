# ADR-0034: Explicit Worktree Participation and Auxiliary Session Lifecycle

Status: Accepted

Date: 2026-09-02

Origin: integrated from provisional decision `PO-DEC-W8-3-worktree-participation-contract`

Amends: [ADR-0007](0007-multi-worktree-collaboration-and-branch-fact-scopes.md),
[ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md)

Design: [Worktree Participation and Auxiliary Session Lifecycle](../design/worktree-participation-and-auxiliary-session-lifecycle.md)

## Context

Orrery currently treats every registered Git worktree without a valid Workstream session as an unavailable product
peer. That fail-closed rule is safe for an unknown implementation checkout, but it cannot distinguish three explicit
Local-only cases now used by the accepted dual-plane workflow:

- Product/Decision and Execution Coordination worktrees are operational roles, not product Workstreams;
- a short-lived Worker/Integrator may be an auxiliary execution unit owned by one parent Workstream;
- a consumed auxiliary can retain its task, worktree, commit and audit history after active write claims are released.

The missing distinction caused operational/retired worktrees to block W8.2 Candidate Freeze as incomplete Unknown
peers. Earlier attempts also registered one-file helpers as peer Workstreams, producing sidebar and DAG proliferation.
Names, branch suffixes and inferred Git lineage cannot safely repair this ambiguity.

## Decision

1. Add a strict, append-only, Git-private `worktree-participation-event-v1` contract. It is separate from the existing
   Workstream session and W8.1 platform-session binding contracts.
2. Bind every event to exact worktree identity, HEAD, nullable branch, dirty fingerprint, prior-event hash and Local-
   only revision. A stale or malformed chain is Unknown, never a permission grant.
3. Distinguish `workstream` from `operational` participants. A Workstream participant is explicitly `primary` or
   `auxiliary`; an auxiliary has exactly one parent Workstream. An operational participant declares a provider-neutral
   role such as Product/Decision, Execution Coordination or integration and has no Workstream identity.
4. Keep scope safety independent from graph visibility. An operational worktree is excluded from unknown-product-peer
   findings only while its declaration is current, its identity matches and its active write claims are explicitly
   released. Dirty drift or an active/undeclared write surface remains blocking Unknown.
5. Keep auxiliary Workstream scope real while active. `consumed` or `retired` requires released claims, empty active
   expected writes and non-active runtime. The audit trail is preserved.
6. Project a current auxiliary under its parent as bounded source-linked detail instead of a top-level primary DAG
   node. Missing/stale parent evidence remains Unknown; grouping never fabricates a semantic relation.
7. No task name, title suffix, branch name, creation order, sidebar group or inferred ancestry assigns participation.
   All changes require an explicit Local-only event and CAS.

## Consequences

- scope inspection can remain fail-closed without treating known clean operational worktrees as product peers;
- helper task/worktree/commit isolation remains available without permanent sidebar/DAG growth;
- Product/Decision and Execution Coordination can stay in separate Codex worktrees while their clean inactive state is
  mechanically distinguishable;
- W8.2 can later consume this contract, include participation events in Graph currentness and freeze without waiving
  unrelated Unknown facts;
- W8.4 gains a stable parent/return identity for event routing but is not implemented by this decision.

## Non-goals

- no automatic task creation, archive, deletion, worktree removal, merge, push or release;
- no relaxation of Direct/L3, dirty-worktree or unsupported-capability failure behavior;
- no change to W8.1 validated schema bytes, `collaboration-v1`, accepted Workstream relations or sidebar semantics;
- no Team network transport, remote role inference, S1 plugin ownership or public/default switch.

