# W8.4 Event-driven Execution Coordination

Status: Worktree implementation verified; immutable Candidate validation pending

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

## Worktree development evidence

- the initial confirmation and the single revision-39 exact-path rebind acknowledged exactly the same four revision-36
  Authority L2 IDs; the current scope is revision 3 with `local_work_allowed=true`, while W8.1 remains current/paused
  with zero expected writes;
- `tests.test_platform_session_binding.PlatformSessionBindingTests` passed 10/10 after the bounded implementation;
- affected Core/CLI/Codex Python modules compiled, the schema passed Draft 2020-12 self-check, CLI coordination help
  loaded from the source checkout, and `git diff --check` passed;
- final discovery/registry inventory remains exactly 495 unique unittest IDs, 27 shards and 10 lanes;
- the committed canonical `coordination-event-v1.json` Git blob remains SHA-256
  `f68cd03eed312cd04d3d9591c9e0ae66ae8d372eadd740e196490359cd223eb6`.

Revision 38 clarifies that the unchanged 17-file set uses case-sensitive Unicode-code-point path ordering. Its exact
UTF-8/LF aggregate is `e9d9bd7d843415d07a28fc7bd7d5d76031b20ccfc34dfb337910f0f06ea91ef7`; the prior differing
aggregate was an ordering-locale ambiguity, not byte drift. No stash, merge or product write occurred in the refused
dispatch.

Revision 39 replaces only the non-portable mixed-EOL adapter-manifest working hash. The canonical stash/Git blob is
LF SHA-256 `edbe93f70b0f5dc844cbabf96bd730ef652ef7fff355aaba34864eb6562232c9`; the current CRLF checkout
normalizes to the same JSON/canonical bytes. Candidate evidence must bind that Git blob and prove checkout EOL-only
variance. All fields, paths, fixture hashes and behavior remain unchanged.

These are Worktree development results, not immutable-SHA acceptance. The next and only authorized validation step is
one clean Candidate Freeze followed by one exact-owner immutable run in this same task. Live Codex desktop deployment,
integration, push, Promotion, release, closure and cleanup remain unclaimed.

## Exact-path recovery evidence

The first Freeze dry-run failed before staging with `expected write is not one exact repository path` for the
registered `tests/fixtures/coordination-events/v1/**` entry. The current Freeze contract accepts exact repository
paths only. Revisions 37–39 resolved that historical blocker without changing behavior: recovery stash
`41a1cf53e7c69da1d886361bf62a5c70b0fb0c1c` and preservation stash
`e4a2fd1a0208fb001592fb5513ebeb95ab3aa65f` remain retained; the session now carries the two exact fixture paths; and
the only repeated confirmation covered the same four logical findings at current HEAD/integration `ebd49a2d...`.

The post-recovery development run passed 10/10 in 2.384 seconds. Compile, Draft 2020-12 schema validation, canonical
schema blob `f68cd03e...23eb6`, CLI help, adapter JSON/EOL parity, canonical manifest blob `edbe93f7...2c9`, exact 495-ID
inventory and `git diff --check` all passed. Candidate Freeze and immutable exact-owner validation remain pending at
this pre-commit evidence point.

## Local integration schema-parity failure

Candidate `ac0f4d3220d08aeaaa43b245e84e4239d6d25e09` passed immutable 10/10, but the local integration run
failed one owner method because four historical schemas were hashed from checkout bytes. Root and W8.4 resolve every
schema to identical Git blob OIDs; the new coordination schema already uses canonical Git bytes. Plan revision 40
routes only the four-path test/evidence correction to the same W8.4 task. Product and schema bytes remain immutable;
no integration PASS is claimed yet.

## Revision 40 portability correction development evidence

The same W8.4 task imported exact task-description/integration `2dee5d7fcf1092c4b2f103dc4f72b61f13d0e905`.
A fresh scope refresh exposed exactly the four authorized W8.1/W8.4 Authority L2 IDs, each with empty
validation/resource surfaces; W8.1 remained current, review-ready, paused and had zero expected writes. The single
revision-40 confirmation produced scope revision 4, fingerprint
`aed09942a21585b1cad2074d606c3b2aa323879cbcc221020855c3ce93bc9b35` and
`local_work_allowed=true` without transferring claims.

The existing parity owner now hashes all five schemas from canonical `HEAD:<path>` Git blobs. Development evidence is
the unchanged 10 owner IDs PASS in 1.112 seconds, affected-test compile PASS, exact 495-ID／27-shard／10-lane inventory,
and `git diff --check` PASS. Canonical SHA-256 values are `15584da9...4f66`, `0a3182ed...b05`,
`1bf13631...176a`, `7ec9373f...a51` and `f68cd03e...23eb6` in the Plan's listed order. No schema, product,
fixture, manifest, `.gitattributes`, test ID, registry or acceptance changed. A new clean Candidate Freeze and exactly
one immutable exact-owner run remain pending at this development-evidence point.

## Revision 40 immutable validation and local integration — PASS

Clean portability Candidate `bf88b34ca7eea7333c7135798ca994c5879a9d00` passed immutable 10/10. Freeze and
Validation receipt SHA-256 values are `9c9d32ce...13c8` and `bb5bab2a...1c38`; Candidate remained unchanged and
was not retried. The local integration branch fast-forwarded to the exact Candidate and repeated 10/10 in 0.984
seconds. Affected compile, canonical schema blobs, 495-ID CI contract, diff hygiene and clean-tree checks passed.

W8.4 is locally integrated. The implementation provides provider-neutral event/CAS inbox, deduplication, focus-safe
delivery, Execution-first lifecycle routing and a bounded stable-notification Codex translator. It remains
fixture-compatible/unreleased, not live desktop activation; no real task operation, full-history read, push, main,
Promotion, release, cleanup or stash disposal occurred.
