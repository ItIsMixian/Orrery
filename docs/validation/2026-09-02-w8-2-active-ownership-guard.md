# Validation: W8.2 Active-ownership Guard

Status: Focused validation passed; integration pending

Date: 2026-09-02

Task code: `W8.2-G1`

Owner: Project Orrery unique integrator

Product baseline: `dc21ef74a8f2b4b479ba40f810ad880eeade1b04`

Plan: [Internal Coordination Efficiency scope revision 8](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

## Reproduced defect

After exact evidence released W8.1 and W3.1 top-level active `expected_writes`, W8.2's read-only scope simulation
retired the W3.1 shared-test L3. Direct L3 findings for the shared Internal Coordination Plan and Validation remained
because both branches had committed different versions of those paths. W8.1 had no remaining active claim, and W8.2
did not include either path in expected writes or dirty state.

## Required guard semantics

- full `inspect_worktree_overlap` topology retains bounded committed provenance and differing OIDs for audit;
- one Workstream's scope-refresh decision treats `expected`, `staged`, `unstaged` and `untracked` as active sources;
- a same-path direct L3 requires active sources on both sides, unless an exclusive resource independently requires L3;
- committed-only versus committed-only, and one active writer versus a released committed-only peer, do not become
  direct L3 merely because branch OIDs differ;
- two expected writers, dirty versus expected, and two dirty writers remain direct L3;
- schema/release or configured exclusive resources remain L3 regardless of committed-provenance handling;
- authority/semantic L2 and unavailable-peer Unknown remain visible, unacknowledged by default and capable of blocking
  review readiness; no lineage or baseline is fabricated.

## Focused evidence

- Core now distinguishes `expected`/`staged`/`unstaged`/`untracked` active sources from committed-only provenance
  before creating a Direct finding, while Authority and exclusive-resource evaluation remains independent;
- focused fixtures retain both divergent committed OIDs in the topology, keep their Authority finding at L2, allow
  one active writer beside a released committed-only peer, and preserve dirty-versus-expected Direct L3;
- first full focused run: `Ran 33 tests in 344.848s`, non-green with one test error after an over-broad new assertion
  attempted a second L2 scope refresh; no product defect was hidden, the assertion was narrowed to the required
  unacknowledged-L2 boundary before rerun;
- final `python -m unittest tests.test_collaboration_contract`: PASS — `Ran 33 tests in 369.593s`, `OK`;
- `git diff --check`: PASS;
- changed paths are exactly the Core owner, its existing focused test and this Validation record;
- no W8.1/W3.1/W8.2 Candidate, Git-private session, receipt, relation, branch or worktree is mutated by the product
  correction;
- no network, CLI/Adapter/Graph implementation, integration, push, release, cleanup or other phase occurs.

## Consumption gate

W8.2 may resume only after it imports one clean exact W8.2-G1 commit and the current task-description revision, then
refreshes the unchanged revision-6 expected-write set. `local_work_allowed=true` is required. A member-local L2
confirmation may describe the two shared authority documents as read-only inputs only when no direct/exclusive
finding remains; it does not acknowledge Unknown or grant review/freeze/integration readiness.
