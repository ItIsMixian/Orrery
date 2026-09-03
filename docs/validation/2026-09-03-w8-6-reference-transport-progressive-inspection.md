# W8.6 Reference-only Transport and Progressive Inspection

Status: Pending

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
