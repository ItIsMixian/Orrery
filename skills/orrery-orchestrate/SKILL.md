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
Read [task-scope.md](../project-orrery/references/task-scope.md) when scope or adjacent
responsibility needs clarification.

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

For a new or materially amended handoff, use [dispatch.md](references/dispatch.md).
Do not repeat this handoff procedure for every ordinary in-scope implementation step.

## Process results and advance

Start with compact current records and the relevant result. Expand to a named source or
output only to resolve a concrete gap; do not reload full worker transcripts.
When available, use coordination inspection-plan to bound that inspection.

- Routine progress: retain execution-side records, no acknowledgement ping or central relay.
- In-scope failure: return a precise finding to the original executor; advance unrelated,
  already-authorized ready work while waiting.
- Candidate requiring review or authorized integration: select the matching mode of
  orrery-review, with exact candidate and evidence references. Review is not merge permission.
- Human acceptance or a genuinely new scope/authority decision: surface one actionable,
  deduplicated item with the result location, version, affected scope and question.
- After review, integration or a cleared dependency: check the remaining approved outcomes
  again and actually continue what is ready. A delivered receipt is not the end of the Plan.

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
