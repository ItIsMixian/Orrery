# W8.6 Reference-only Transport and Progressive Inspection

Status: Development gates passed; Candidate Freeze and immutable owner validation pending

Date: 2026-09-03

Governing ADR: [ADR-0033](../decisions/0033-dual-plane-event-driven-orrery-coordination.md)

Approved Design: [Dual-plane Event-driven Orrery Coordination](../design/dual-plane-event-driven-orrery-coordination.md)

Implementation Plan: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

## Reference-only transport evidence

- generated initial/resume notices contain only task identity, exact code/task-description revisions, exact authority
  paths, execution configuration, return target and hard safety boundary;
- no arbitrary requirements, acceptance checklist, Prompt/transcript, source/diff body, credential or private path is
  accepted or emitted;
- material acceptance changes without a new committed task-description revision fail closed;
- dispatch returns after accepted/immediate-blocker and defaults to no monitoring.

## Progressive inspection evidence

- default plan requests current summary/status and final structured receipt with outputs excluded;
- named-turn and named-command expansion require an explicit diagnostic reason and exact target;
- full history is explicit last resort with bounded turns/items/bytes and an auditable reason;
- no inspection plan itself reads a task, executes a model call or performs a task action;
- unsupported host capability remains absent/Unknown rather than guessed.

## Skill and regression evidence

- source `orrery-dispatch` prefers the generated reference/inspection contracts when the current CLI supports them,
  while preserving the committed-authority and host fallback rules;
- existing owner IDs, source Skill structure, compile, privacy negatives, 495-ID inventory and `git diff --check` pass;
- no installed Skill copy, task, host adapter, UI, AGENTS/template, later finisher, push, main, Promotion, release,
  cleanup or worktree removal changes.

## Pre-write scope gate

The clean W8.6 worktree has no session or product write. Its pure in-memory proposed scope produced exactly four W8.1
Authority L2 records, one W8.4 semantic ten-owner record and one W8.5 semantic ten-owner-plus-inventory record. All
three peers are current/paused/zero-write; no Direct/L3/Unknown or exclusive resource exists. Plan revision 46 permits
session registration and one exact-set member-local confirmation; any drift remains a refusal.

## Development evidence

- Authority baseline `375e798b26f48b0e99d968ac10c9ae76d867fbac`; session scope revision 2; exact-set fingerprint
  `99b1a7d8c5fc7458bffac2e63632029566dec02d56b678b4be11f18fba39c678`; all six authorized findings are
  acknowledged 1/1 and `local_work_allowed=true`.
- The unchanged `tests.test_platform_session_binding` owner module passed 10/10 after correcting a local test-helper
  return-placement regression found by the first development run. No test ID or registry entry changed.
- affected Python compile, `skill-creator` source validation, strict transport/privacy negatives, the exact
  495-ID/27-shard/10-lane inventory and `git diff --check` pass.
- No host task API, real task send/read/open/steer/archive, full-history retrieval, installed Skill write, network,
  model call or out-of-scope product change occurred. These are development facts, not immutable Candidate evidence.

## Pending acceptance evidence

- Freeze one clean exact Candidate using the current acknowledged scope.
- Run exactly one immutable exact-owner validation and prove the Candidate is unchanged with no retry.
- Return the exact Candidate and receipt identities to Execution Coordination; integration and all release actions
  remain outside this task.

## Immutable validation and local integration — PASS

Candidate `a46892e0f7f4ab5bf5f29c2271bf3ad010208756` passed immutable owner 10/10 in 1.498 seconds.
Freeze/Validation receipt SHA-256 values are `1782d3ef...7c0d` and `8c80169b...8c26`; Candidate stayed unchanged
and was not retried. The local integration branch fast-forwarded to that exact SHA and repeated 10/10 in 1.579
seconds. Affected compile, source Skill validation, 495-ID CI contract, diff hygiene and clean-tree checks passed.

W8.6 is locally integrated. Generated notices remain reference-only and non-executing; progressive plans default to
summary/final receipt without outputs and require bounded explicit escalation for history. The installed Skill and
all live task state remain unchanged.
