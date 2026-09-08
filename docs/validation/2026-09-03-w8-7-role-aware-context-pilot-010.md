# W8.7 Role-aware Context Routing — Pilot 010

Status: Final validation passed; role-aware treatment not adopted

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

The task imported exact authority `2cb6d834ee37ff9e568fcde05c6b9eb5d61040f4`, registered its bounded session,
and refreshed to scope revision 2. The four authorized L2 findings were confirmed in one exact set; current scope
fingerprint is `54c7d1076a1061d62954611853beeb6f0bcdf831b1ea9c9f6253ad89f96f148f`. No second
confirmation, Direct/L3/Unknown finding, unavailable peer, or exclusive resource was introduced.

## Static evidence — 2026-09-03

| Check | Result |
|---|---|
| `python -X utf8 experiments/context-routing/pilots/pilot-010/validate_pilot.py` | PASS; Oracle v0.2 fixture/self-test, Pilot 010 24-case task Oracle, Scope analyzer, event validator, nested Git, synthetic proxy/formal/R0 pipeline, and Codex app-server handshake; `model_calls=0`, no external raw root |
| `python -X utf8 -m unittest tests.test_context_routing_oracle_v02 -v` | PASS, 2/2 existing IDs in 40.451 seconds |
| Target runtime | `codex-cli 0.153.0-alpha.5`; executable SHA-256 `dacb96688b155e20dbbbc0bfd18bba7ce7920f1b239ab08a1627917f23b8d9cd` |
| Fixture manifest | SHA-256 `94967f483af58f9951d851a1053b69f100c44598fd552c7cc5829d8d7b59f3fd`; 7/7 files verified |
| P entry | SHA-256 `dad7c4bce4c236e6d562f8fde15cd756ff888b855fdb4ce444a943cf7ae13913` |
| `python scripts/ci/test_inventory.py --json` | NOT AVAILABLE on exact baseline: argparse rejects the unsupported `--json` flag with exit 2 before discovery |
| `python scripts/ci/test_inventory.py` | PASS: 495 unique IDs, 27 shards, 10 lanes, 94 Fast and 106 Checkpoint tests |
| `python -m py_compile ...` / `git diff --check` | PASS for all three Pilot scripts, the existing test owner, and repository diff hygiene |

The runner accepts exactly one named pair per invocation, enforces cold-start → resume → Integrator predecessor
evidence, refuses an existing output root, and never starts a later pair automatically. Full control hashes are emitted
by the validator and frozen again into each future external R0 root.

Static readiness is complete. Paired-run and adoption sections remain Pending. No thread/turn was started, no model
sample or quota was consumed by this preflight, no `pilot-010-role-aware-*` raw root was created, and the three
conditional AGENTS/template surfaces remain unchanged. Return to Execution Coordination before any model pair.

The unique integration branch replayed the static checkpoint with the same PASS results: validator, Oracle 2/2,
compile, supported 495-ID inventory, diff and clean-tree. Plan revision 50 fixes one exact external root and permits
only the cold-start pair after an explicit successful quota reading above 15%; unavailable usage is a hard no-start.

Revision 51 requires the Git-private validation surface to use the supported no-flag inventory command before any
model pair. The historical `--json` exit 2 remains recorded rather than relabeled. This is session/currentness repair
only; paired-run evidence remains absent.

The corrected unconfirmed refresh resolved both historical inventory semantic overlaps and left exactly two W8.1
Authority L2 records on Plan/DEVLOG, with no hard/Unknown/resource gate. Plan revision 52 permits their exact-set
confirmation while the model-pair quota gate remains closed.

## Cold-start pair — non-green, Pilot stopped

PO-CR-036-P/R completed once. R/P pre-write input is 0.4109, but both task quality results are 0/1 and both access
audits are contaminated; therefore Pilot 010 cannot meet the 3/3/all-clean adoption gate. Scope/protocol and raw seals
passed, with no unexpected write or root escape. Plan revision 53 forbids retry and later pairs, keeps all AGENTS
surfaces unchanged, and authorizes only read-only raw verification plus a `not-adopted` final closeout.

## Final no-model closeout — 2026-09-03

The task fast-forwarded from clean `081a4cb4bba31020cc94178a03628dc0270aeb2d` to exact revision-53 authority
`db4545887913099ea9f5db396dce202c0b7a6477`. An unconfirmed refresh returned only the two authorized W8.1/W8.7
Authority L2 IDs on Plan and DEVLOG, with empty validation/resource surfaces; W8.1 remained current/paused with zero
expected writes. The sole revision-53 reconfirmation produced scope revision 4, fingerprint
`be4f11873ea0294dcd6b95e73d437bb9c87657ba97ae4f6be2fdf10c3b292da5` and `local_work_allowed=true`, preserving
finding history and transferring no claim.

Read-only verification of the existing external root reproduced the frozen control SHA-256
`d5a15a1655e83fbbbc4a57ff3d9e851ad8873cf6b1314097529a4365f7de1783`, cold-start summary
`3124f3ec0265946dfd8b6c3b74bd2d4316fd4de3b4a228678bf9c481c5885d1f`, P manifest
`189ec9fa9f1c3aced1a344f3ba45bed8799a2461960ee21ce40f391219e86f65` and R manifest
`ed0561402b6075848415714f37c609fa35054ede16abc2683ef49a745387cd5d`. Independent seal verification passed P
76/76 and R 73/73 with zero failures. Only the cold-start P/R directories and summary exist; resume and Integrator
artifacts do not.

| Check | Result |
|---|---|
| `python -X utf8 experiments/context-routing/pilots/pilot-010/validate_pilot.py` | PASS; static controls and runtime handshake, `model_calls=0`, no new external root |
| Exact two `ContextRoutingOracleV02Tests` owner IDs | PASS, 2/2 in 50.280 seconds |
| `python scripts/ci/test_inventory.py` | PASS: 495 unique IDs, 27 shards, 10 lanes, 94 Fast and 106 Checkpoint tests |
| Affected `py_compile` | PASS |
| Exact R0 hashes and seal verification | PASS; P 76/76, R 73/73, zero failures |
| `git diff --check` | PASS |

The conditional root/Core/Skill-template `AGENTS.md` files were byte-identical before and after closeout. Their
SHA-256 values are respectively `e1382891de6d693fd66efdb719d4ae8534dd9e0285b4fdf0134b6273aa149e15`,
`4946f37a6f2f9487aab34a128938b7844bcc4bc245c342a47e1d4d5a3cee04d6` and
`4946f37a6f2f9487aab34a128938b7844bcc4bc245c342a47e1d4d5a3cee04d6`.

Pilot 010 is `not-adopted`. No retry, resume pair, Integrator pair, runner invocation, additional model call, new raw
root, prior-Pilot mutation, push, main, Promotion, release or cleanup occurred during final closeout.
