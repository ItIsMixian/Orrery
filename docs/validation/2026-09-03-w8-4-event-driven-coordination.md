# W8.4 Event-driven Execution Coordination

Status: Pending

Date: 2026-09-03

Governing ADR: [ADR-0033](../decisions/0033-dual-plane-event-driven-orrery-coordination.md)

Approved Design: [Dual-plane Event-driven Orrery Coordination](../design/dual-plane-event-driven-orrery-coordination.md)

Implementation Plan: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

## Contract and storage evidence

- the integrator-owned `coordination-event-v1` schema remains byte-identical and is registered by Core;
- normalization rejects invalid delivery/escalation combinations, private paths, secrets, Prompt/response/transcript,
  source/diff bodies and oversized source references;
- append-only event chains use revision/CAS, stable event keys and deterministic hashes;
- replay of the same logical revision creates no duplicate inbox event or delivery;
- Git-private Local-only storage is atomic, bounded and zero-network.

## Focus-safe delivery evidence

- Product `turn/started` acquires a focus lease and `turn/completed` releases only that exact lease;
- informational/milestone events queue while focus is active; attention surfaces once afterward;
- critical events may alert but never become user input, `turn/steer` or execution authority;
- unchanged state creates no event or model call;
- reconciliation repairs a missed revision without loading Worker item, diff or transcript history.

## Execution-first lifecycle evidence

- every Worker/Integrator event routes first to Execution Coordination;
- implementation, Freeze, immutable validation, in-scope correction and integration request follow the committed
  lifecycle playbook without Product traffic;
- only authority delta, product choice, acceptance change or safety boundary creates one Product attention item;
- Validation PASS requests integration but never grants merge, push, closure, cleanup or release;
- platform status remains independent from Workstream lifecycle/runtime/validation/cleanup axes.

## Codex Adapter evidence

- the adapter consumes stable App Server `thread/status/changed`, `turn/started`, `turn/completed` and explicit Orrery
  lifecycle receipts;
- initialization opts out of agent-message deltas, turn diffs and other unneeded payloads;
- opaque Codex IDs remain Local-only and never enter authored facts;
- fixture replay covers reconnect, duplicate notification, interrupted/failed/completed turn and unsupported method;
- tests create, message, steer, archive or interrupt no real Codex task.

## Exit and non-claims

- existing owner tests, compile/schema checks and `git diff --check` pass on one clean Candidate;
- no model daemon, polling conversation, full-history read, Team network, non-Codex claim, S1 plugin change,
  public/default switch, push, main, release, cleanup or worktree removal occurs;
- fixture protocol compatibility is not live desktop deployment without a separate exact host acceptance receipt.

## Pre-write scope gate

The first W8.4 refresh stopped with no product/test write. After parent/operational currentness repair, the target
Unknown disappeared and exactly four W8.1/W8.4 Authority L2 findings remained on this Plan, DEVLOG,
project-structure State and documentation-system State. W8.1 is current, paused and has zero active expected writes;
there is no Direct/L3/Unknown, validation surface or exclusive resource. Plan revision 36 permits one exact-set
member-local confirmation before implementation; any drift remains a refusal.

## Exact-fixture scope correction

Development owner tests passed 10/10 and compile/schema/CLI/adapter/inventory/diff checks passed, but Freeze dry-run
rejected the authorized fixture glob before commit. Plan revision 37 replaces it with the two actual JSON fixture paths
and preserves the current dirty set by aggregate hash. No implementation behavior or acceptance changes; Candidate
Freeze and immutable validation remain Pending.

Revision 38 clarifies that the unchanged 17-file set uses case-sensitive Unicode-code-point path ordering. Its exact
UTF-8/LF aggregate is `e9d9bd7d843415d07a28fc7bd7d5d76031b20ccfc34dfb337910f0f06ea91ef7`; the prior differing
aggregate was an ordering-locale ambiguity, not byte drift. No stash, merge or product write occurred in the refused
dispatch.

Revision 39 replaces only the non-portable mixed-EOL adapter-manifest working hash. The canonical stash/Git blob is
LF SHA-256 `edbe93f70b0f5dc844cbabf96bd730ef652ef7fff355aaba34864eb6562232c9`; the current CRLF checkout
normalizes to the same JSON/canonical bytes. Candidate evidence must bind that Git blob and prove checkout EOL-only
variance. All fields, paths, fixture hashes and behavior remain unchanged.
