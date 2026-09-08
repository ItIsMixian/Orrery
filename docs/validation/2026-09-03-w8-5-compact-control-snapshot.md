# W8.5 Compact Control Snapshot

Status: Development checks passed; Candidate Freeze pending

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

Development evidence on authority `01f1e46179601b1203a48de80bb632b18544bc61`:

- unchanged `PlatformSessionBindingTests`: 10/10 PASS in 1.077 seconds;
- deterministic compact JSON: four tasks 1,557 bytes; eight tasks 2,713 bytes;
- nine tasks paginate 4/4/1 with two attention items first and `attention_remaining=0` on the first page;
- transcript/private payload negative control was rejected; affected Python compile and `git diff --check` passed;
- inventory remains exactly 495 unittest IDs, 27 shards and 10 lanes.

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
confirmation after authority import. Stash `05cb07c23ea21b32f8b659355a345084214062c5` preserves the exact two-path
tree and was applied without pop/drop. The fresh exact-set confirmation produced scope revision 3 and fingerprint
`766e354b45571e9ac071cfb32a44c38c3cb648aae8366c627e3d6eefdf881624`; prior history remains intact and no claim
transferred.

Candidate Freeze, its receipt and the single immutable exact-owner validation are not claimed by this pre-freeze
record. Integration, public/default behavior, live platform operation and every later finisher remain absent.

## Immutable validation and local integration — PASS

Candidate `c3c7ec5fbd23b9b4cf91b79ae3d051a131b1087f` passed immutable owner 10/10 in 1.060 seconds.
Freeze/Validation receipt SHA-256 values are `91ec5cd3...e3ac0` and `f2a845af...b3ae`; Candidate stayed unchanged
and was not retried. The local integration branch fast-forwarded to that exact SHA and repeated 10/10 in 1.143
seconds. Affected compile, 495-ID CI contract, diff hygiene and clean-tree checks passed.

W8.5 is locally integrated. The projection is compact, deterministic, attention-first and stably paginated, with
explicit missing/duplicate binding blockers and privacy rejection. It remains a read-only Core/CLI capability, not a
live host, public/default, release or task-action fact.
