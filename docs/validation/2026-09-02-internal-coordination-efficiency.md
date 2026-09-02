# Validation: Internal Coordination Efficiency

Status: Operational cutover passed; product implementation pending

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
- A future task identity and repository ownership remain pending explicit maintainer allocation.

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

The host-level role-session cutover is complete. ADR-0033 product capabilities remain pending: no implementation
Workstream identity, repository owner, schema, runtime, adapter, inbox, binding, control snapshot, role-aware document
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
