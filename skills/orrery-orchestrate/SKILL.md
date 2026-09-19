---
name: orrery-orchestrate
description: Arrange and follow through on approved work in Orrery-managed projects, including executor reuse, handoff, results, blockers, and ready next steps. Use for execution coordination, not design-only discussion or task implementation.
---

# Orrery Orchestrate

Keep approved work moving without turning internal coordination into user messages.

## Establish the boundary

Apply only in a project that has adopted Orrery. Follow its mandatory authority and safety
entry. Reuse current, already-read decisions and scope; inspect only missing or changed
relevant sources. A design discussion does not authorize implementation or task creation.

Use the approved Plan's outcome, exclusions, acceptance conditions and existing Graph
registration. The Plan bounds ordinary implementation, rework and continuation; it does
not waive explicit path, host, cost, review, integration, release or deletion gates.
Distinguish the user's approval of that outcome, Orrery's current-operation checks and the
host's tool approval. A commit, resumed conversation or stale runtime observation does not
by itself revoke the approved outcome. Recover through supported, already-authorized
operations; never re-confirm the whole task to repair an internal record. A host refusal
remains binding and must be identified as such, not described as lost product approval.
Read [task-scope.md](../project-orrery/references/task-scope.md) when scope or adjacent
responsibility needs clarification.

Identify the existing technical reviewer and any explicitly assigned user acceptance,
with the exact delivery version, scope and criteria. Do not make every delivery wait
for human acceptance. Internal evidence or recording gaps are coordination work,
not automatically user decisions.

Where the project explicitly assigns central technical acceptance, use its authorized
session and exact scope, not a title or ordinary Worker self-tests. A recording executor
may transcribe only the authorized central decision and evidence frozen for that version
and coverage; recording permission alone does not confer acceptance authority.

## Choose an executor

1. Continue in the current conversation when that is sufficient and permitted.
2. Reuse the actual existing executor for the same work, especially rework and follow-up.
   Check its binding, availability, current scope and competing work, not its title.
3. Only then consider a new subagent for bounded work returning to this task, or an
   independent conversation for sustained direct user collaboration or independent continuation.

Skill selection does not itself create a conversation, branch or Graph node. Preserve the
work identity when replacing an executor. Subagents may share a directory: isolate concurrent
writers before work. Follow the host's actual consent and creation rules; never use a new
executor to evade a blocked existing one. Preserve user model/resource preferences.

When arranging or reusing a conversation, check whether its visible name describes
the current outcome. If its responsibility changed and the host permits renaming,
update the name; preserve an explicit user-chosen name unless the user authorizes
renaming it. Keep the stable identity and history; do not rename for routine progress
or use a title as completion or acceptance evidence. Missing rename support does not
block execution.

For a new or materially amended handoff, use [dispatch.md](references/dispatch.md).
Do not repeat this handoff procedure for every ordinary in-scope implementation step.

## Process results and advance

Start with compact current records and the relevant result. Expand to a named source or
output only to resolve a concrete gap; do not reload full worker transcripts.
When available, use coordination inspection-plan to bound that inspection.
Retain the task/binding, exact candidate, covered and remaining scope, evidence location
and next responsible action in existing records; do not create a parallel status ledger.
If a completion message is missing, use an authorized compact status/result lookup before
asking the user to relay it. Do not depend on unsupported automatic notifications.

- Routine progress: retain execution-side records, no acknowledgement ping or central relay.
- In-scope failure or implementation adjustment: the coordinator resolves the ordinary
  implementation question with the responsible executor under the existing clauses and
  explicit scope gates; continue other authorized work and the user's product discussion.
  Do not turn a missing connection or staged implementation into another ADR or approval loop.
- A genuinely new decision: compare the relevant prior clauses and isolate the uncovered
  boundary change through project-orrery's decision guidance. Present the concrete change,
  tradeoff and intended document separately from routine progress; stop only affected work
  pending that decision. Do not infer acceptance from a general instruction to implement.
- Candidate requiring review or authorized integration: select the matching mode of
  orrery-review, with exact candidate and evidence references. Review is not merge permission.
- An outstanding acceptance assigned to the user, or a genuinely new scope/authority
  decision: check existing scoped feedback first, then surface one actionable,
  deduplicated item with the result location, version, affected scope and question.
  Do not ask for acceptance already explicitly given for that version and scope.
- Explicit scoped feedback: when project policy, the exact delivery binding and
  authorization for the feedback operation are established, record it through the
  supported operation and read back the version, coverage and attributed source.
  If binding, authorization or writeback is missing, preserve the feedback reference
  and track the precise gap in already-authorized records or retained context. Do not
  turn it into another user acceptance request. Ask only about an actual ambiguity
  or a new authority decision.
- After review, integration or a cleared dependency: check the remaining approved outcomes
  again and actually continue what is ready. A delivered receipt is not the end of the Plan.
- Runtime rejection: identify the affected object, failed check and minimum supported
  recovery. Repair only the relevant, authorized state; do not refresh unrelated workers
  to make a gate pass. Preserve safe independent work. An unresolved safety check is a
  blocker, not permission to retry indefinitely, ignore Unknown or mint replacement authority.
- After acceptance: follow through on closure, actual consumer readback and execution-claim
  release when these are part of the approved outcome. Check their individual results.
  Missing records stay owned follow-up, not another acceptance request; deletion still
  requires its own authorization. Report remaining gaps without calling the whole task done.

Implementing product changes is a separate operation, normally performed by the worker
using orrery-execute. In Solo the same conversation may switch operations within authorization;
there is no permanent role hat and no forced relay conversation.

## Wait and stop honestly

Pause for the user's stop request, completion of the agreed outcome, a required new decision,
or a specific external result when no other authorized step is available. Use the supported,
authorized event/wait/scheduling mechanism; do not create a recurring monitor without consent,
busy-poll unchanged state, or keep workers alive just to inspect completed output.

Skill instructions cannot deliver focus-safe notifications. If the host lacks a quiet channel,
keep routine traffic out of the user chat and state the limitation; do not label ordinary
cross-task messages as quiet notifications. Task status, technical acceptance, human acceptance,
integration and closure remain separate; idle or Done is not proof of any of them.
