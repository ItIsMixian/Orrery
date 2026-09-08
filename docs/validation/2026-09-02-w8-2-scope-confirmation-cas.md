# Validation: W8.2 Scope-confirmation CAS

Status: PASS on revision-12 exact G2 Candidate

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
- `python -m unittest tests.test_collaboration_contract`: PASS, 37 tests in 657.547 seconds;
- `git diff --check`: PASS;
- changed paths are exactly the Core owner, its focused test and this Validation record;
- no network, Graph implementation, W8.2 product write, peer mutation, lineage inference, integration, push, release
  or cleanup occurs.

## Consumption gate

Execution Coordination may return the clean exact W8.2-G2 commit to existing W8.2. W8.2 then imports the correction
and current authority, refreshes its unchanged six expected paths and performs exactly one member-local L2
confirmation describing the shared Plan and Pending Validation as read-only governing inputs. Product work requires
`local_work_allowed=true`, no Direct/exclusive L3 and preserved review blocking for every incomplete Unknown.

## 2026-09-02 preserved G2 stop evidence

- existing W8.2-G2 stopped on detached exact `dfb2eccfe40216d7c83d42a7517a2ec6edf6be6d`;
- uncommitted changes are confined to `packages/project-orrery-core/src/project_orrery_core/collaboration.py` and
  `tests/test_collaboration_contract.py`, totaling 203 insertions and 7 deletions at audit time;
- two focused runs each executed 37 tests and ended in the same single fixture error after approximately 546 and 548
  seconds: cleanup attempted to `unlink()` absent `untracked/same-path.txt`;
- no clean G2 commit, Validation update or `git diff --check` result exists;
- the dirty implementation is preserved for review. It is neither accepted nor discarded by this record.

## Revision-10 recovery gate

No new task may be created. Existing W8.2-INT first releases only W8.2-G1's stale Git-private active claims after
confirming that exact `6159b06438cce16fe7fe65b23e2c93e9b43cb7f1` is already present on W8.2 primary. Existing
W8.2-G2 may then move its dirty worktree to the committed revision-10 authority without dropping the two dirty paths,
make only the reproduced fixture cleanup correction, update this record, and run the two already-authorized checks
once. A remaining failure stops without retry or task expansion.

A clean G2 commit is consumable only when it contains exactly the Core owner, focused test and this Validation,
records both preserved failures plus final evidence, and is returned through Execution Coordination. Existing W8.2
then imports that exact commit, refreshes its unchanged six-path scope and performs one exact-workstream/current-local-
revision L2 confirmation. The result must permit local work without resolving incomplete Unknown or implying review,
freeze, validation, integration or cleanup readiness.

## 2026-09-02 revision-10 step-2 failure

- G1 active expected writes were released and its runtime paused in a schema-valid Git-private record with SHA-256
  `3e3c6e07e181523c0a7596f1739291e9523147263eadccbc515555eb7271e492`;
- existing G2 moved to exact task-description `384cded35205484a522e4bd2d3e661accf7a9a35` without dropping either dirty
  path and changed only the authorized fixture cleanup before the run;
- the single focused run executed 37 tests in 554.849 seconds and failed once: the multi-finding atomicity fixture
  created same-path active expected writes, so Core correctly returned Direct/L3 and rejected `--confirm-l2` before
  reaching the synthetic second-acknowledgement failure;
- G2 stopped without retry, Validation update, commit or `git diff --check`; no other task or product surface ran.

The revision-11 correction changes only that fixture construction. Multiple non-overlapping peer scopes must share
the validation surface so the test receives at least two Semantic L2 findings without any Direct/L3 evidence. The
mocked second acknowledgement must fail before the one private-session write, and the original bytes must remain
unchanged. Core Direct/L3, exact-local-binding and atomic-write semantics are not relaxed. One final focused run and
one `git diff --check` are authorized; another failure stops the line without a new task or retry.

## 2026-09-02 revision-11 failure and revision-12 gate

- the revised fixture produced at least two local Semantic L2 findings and explicitly produced no L3;
- its single full run executed 37 tests in 608.455 seconds and failed because the first acknowledgement retained a
  stale local scope binding and rejected the current revision;
- inspection shows the post-increment recomputation filters the copied prior local scope by object identity rather
  than the current session's exact `workstream_id`, allowing both old and new local observations to participate in
  finding deduplication;
- G2 stopped without retry, Validation write, commit or diff check; its two-path dirty implementation remains
  preserved at exact revision-11 authority.

Revision 12 permits only exact-Workstream replacement of the old local observation during post-increment
recomputation. It must not remove a peer scope or alter CAS, severity, fingerprint, acknowledgement or Direct/L3
semantics. The named failing method runs first; the full module runs once only after that method passes. Final PASS
still requires the full module, `git diff --check`, this Validation update and one clean three-path G2 commit.

## 2026-09-02 revision-12 focused evidence

- the four preserved failures remain: two absent-file fixture errors, the revision-10 Direct/L3 fixture rejection and
  the revision-11 stale-local-binding rejection;
- post-increment recomputation now excludes every prior scope whose exact `workstream_id` equals the current private
  session Workstream, while preserving all peer observations in their existing order;
- the retained revision-11 fixture proves at least two eligible local Semantic L2 findings, no Direct/L3 and exactly
  one revision-2 local binding in each finding reaching acknowledgement;
- `python -m unittest tests.test_collaboration_contract.CollaborationContractTests.test_w8_2_g2_refresh_prevalidates_all_l2_findings_before_private_write`:
  PASS, 1 test in 28.727 seconds;
- `python -m unittest tests.test_collaboration_contract`: PASS, 37 tests in 657.547 seconds;
- `git diff --check`: PASS on the final three-path diff;
- changed paths are exactly `packages/project-orrery-core/src/project_orrery_core/collaboration.py`,
  `tests/test_collaboration_contract.py` and this Validation record;
- this evidence permits only the clean G2 correction commit and return to Execution Coordination. It does not claim
  review, integration, W8.2 primary consumption, cleanup, release or public/default support.
