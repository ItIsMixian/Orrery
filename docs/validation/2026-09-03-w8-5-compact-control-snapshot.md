# W8.5 Compact Control Snapshot

Status: Pending

Date: 2026-09-03

Governing ADR: [ADR-0033](../decisions/0033-dual-plane-event-driven-orrery-coordination.md)

Approved Design: [Dual-plane Event-driven Orrery Coordination](../design/dual-plane-event-driven-orrery-coordination.md)

Implementation Plan: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

## Projection evidence

- deterministic input produces deterministic generation/currentness and item order;
- every item includes Workstream/task/worktree identity, exact authority/head/candidate revisions, independent platform,
  lifecycle, runtime, freshness, validation and cleanup axes, highest blocker, attention flag and next event;
- every expandable fact has a bounded source link; missing or stale inputs remain Unknown;
- four-to-eight ordinary active tasks serialize near the 1–2 KiB target without Prompt, transcript, source/diff body,
  command output, credentials or private paths;
- larger sets paginate with stable cursor/counts and never silently drop an attention item.

## Safety and lifecycle evidence

- the snapshot is derived/read-only, zero-network and makes no model/task/file mutation;
- platform idle/archived does not close a Workstream; Candidate frozen does not imply validation, integration or cleanup;
- duplicate/missing binding findings remain explicit and no task is deleted, closed, reassigned or rebound;
- W8.4 event inbox supplies only bounded current tips; snapshot generation never replays event, turn or item history.

## Exit and non-claims

- existing owner IDs, compile, size/privacy fixtures and `git diff --check` pass on one clean Candidate;
- no new test ID/registry entry, host adapter, event-routing change, UI, live task action, public/default switch, push,
  main, Promotion, release, cleanup or worktree removal occurs.

## Pre-write scope correction

The first W8.5 refresh produced exactly four W8.1 Authority L2 records and one W8.4 semantic owner-surface L2, with
both peers current/paused/zero-write and no Direct/L3/Unknown. The Worker confirmed before committed authorization and
created two uncommitted product files; it then stopped before tests or commit. Plan revision 43 preserves those exact
bytes, treats the premature acknowledgement as non-authoritative provenance, and permits one fresh exact-set
confirmation after authority import. Status remains Pending.
