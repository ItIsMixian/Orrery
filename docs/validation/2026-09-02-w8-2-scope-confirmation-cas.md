# Validation: W8.2 Scope-confirmation CAS

Status: Pending unique-integrator bootstrap

Date: 2026-09-02

Task code: `W8.2-G2`

Owner: Project Orrery unique integrator

Product baseline: `6159b06438cce16fe7fe65b23e2c93e9b43cb7f1`

Plan: [Internal Coordination Efficiency scope revision 9](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

## Reproduced defect

The existing W8.2 task imported W8.2-G1, refreshed a clean six-path revision-2 scope and observed no Direct or
exclusive-resource L3. Its single authorized member-local L2 confirmation failed atomically with
`finding acknowledgement scope revision does not match the finding`. The refresh advanced W8.2's accepted revision
before acknowledgement, while pairwise findings legitimately retained different peer revisions. The generic guard
checked whether the requested revision matched any binding instead of binding the acknowledgement to W8.2's exact
scope entry.

## Required evidence

- acknowledgement names the acknowledging Workstream and requires exactly one matching binding at the supplied
  current revision;
- a revision that matches only the peer, or a missing, duplicate or stale local binding, fails closed;
- refresh and stored-finding acknowledgement use the current private session's Workstream ID;
- all eligible L2 acknowledgements are prevalidated and one failure leaves the private session byte-for-byte
  unchanged;
- changed scope fingerprints stale prior acknowledgements rather than carrying them forward;
- Authority and Semantic L2 accept only the local member acknowledgement;
- Unknown permits only local partial progress and remains incomplete/review-blocking without the unavailable member;
- Direct/L3 and exclusive-resource findings remain unacknowledgeable;
- successful local acknowledgement can permit local work under the existing policy without claiming review,
  validation, freeze or integration readiness;
- `python -m unittest tests.test_collaboration_contract`: Pending;
- `git diff --check`: Pending;
- changed paths are exactly the Core owner, its focused test and this Validation record;
- no network, Graph implementation, W8.2 product write, peer mutation, lineage inference, integration, push, release
  or cleanup occurs.

## Consumption gate

Execution Coordination may return the clean exact W8.2-G2 commit to existing W8.2. W8.2 then imports the correction
and current authority, refreshes its unchanged six expected paths and performs exactly one member-local L2
confirmation describing the shared Plan and Pending Validation as read-only governing inputs. Product work requires
`local_work_allowed=true`, no Direct/exclusive L3 and preserved review blocking for every incomplete Unknown.
