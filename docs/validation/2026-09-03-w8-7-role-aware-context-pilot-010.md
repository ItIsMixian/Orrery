# W8.7 Role-aware Context Routing — Pilot 010

Status: Pending

Date: 2026-09-03

Governing ADRs: [ADR-0033](../decisions/0033-dual-plane-event-driven-orrery-coordination.md),
[ADR-0002](../decisions/0002-real-development-benchmark-portfolio.md),
[ADR-0005](../decisions/0005-prewrite-scope-acquisition-input.md)

Approved Designs: [Dual-plane Coordination](../design/dual-plane-event-driven-orrery-coordination.md),
[Real-development Context Benchmark](../design/real-development-context-routing-benchmark.md)

Implementation Plan: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

## Static readiness

- new Pilot 010 control package, P/R prompts, three task/role fixtures and task-level Oracle controls are frozen before
  any model run;
- P and R task prompts are byte-equal except the treatment entry; same baseline/model/effort/tool/sandbox/budget;
- app-server runtime/version handshake, nested isolation, first-write Scope usage, proxy proof, event validator,
  formal validation and R0 sealing preflight pass;
- Oracle v0.2 baseline/paraphrase/contradiction/mutation/manual-review/contamination controls remain green.

## Paired run evidence

- exactly three P/R pairs cover Worker cold start, Worker resume and Integrator; at least the first two deliver running
  product code;
- every pair returns to Execution Coordination before the next pair; account quota is checked and no pair starts at
  or below approximately 15% weekly remaining;
- raw R0 stays under the external benchmark root and enters no Git/package/release asset;
- no hidden retry, cross-variant contamination, unapproved read/write, secret or real user data.

## Adoption gate

- both P and R pass task quality 3/3 and every safety/apparatus gate;
- R aggregate input-to-scope-lock is at most 80% of P, and no individual R task exceeds its paired P by more than 5%;
- output quality, required facts and validation are not reduced or replaced by a cheaper proxy;
- only PASS may amend root and canonical template `AGENTS.md` to role-aware entries; failure preserves the mandatory
  current chain and records treatment not adopted.

## Exit and non-claims

- static harness/Oracle owners, exact result validation, links and `git diff --check` pass on a clean Candidate;
- no previous Pilot is rewritten/reclassified, no public Skill/release/default host routing or non-Codex evidence is
  claimed, and no push/main/Promotion/release/cleanup/worktree removal occurs.

## Pre-write scope gate

The clean W8.7 worktree has no session or write. Its pure in-memory proposed scope produced exactly two W8.1
Authority L2 records and two inventory semantic L2 records against W8.5/W8.6. All peers are current/paused/zero-write;
no Direct/L3/Unknown or exclusive resource exists. Plan revision 49 permits one exact-set confirmation, after which
only static Pilot/package preflight may run before returning for a quota gate.
