# Implementation

- [Q2/K3并行交付安排](plans/2026-09-08-q2-k3-parallel-delivery.md) — 中央判断并行与接口边界；只读接口核对获准，产品派发等待具体前置。

- [独占资源授权并行设计](plans/2026-09-07-exclusive-resource-ownership-design.md) — Design-only authorized；独立文档任务，不改变Core门或阻塞Graph实现。

Plans live under `docs/implementation/plans/` and describe how an approved design will be implemented.

- [2026-09-07 任务模型、Graph与低打扰协调](plans/2026-09-07-task-model-graph-and-coordination.md) — Draft；复用/缺口、工作包、并行与人工体验门已列出，当前仅写作，不是产品派发授权。

Every active plan should map:

1. Applicable effective ADRs
2. Approved Design sections
3. Concrete implementation targets
4. Validation commands or review criteria
5. State Docs that must change

A completed checklist is not evidence by itself; implementation, validation, and State Docs take over after delivery.

## Work-package authoring block

Write the purpose once in the Implementation Plan. Task registration and graph cards should reference this block,
not maintain another independently edited summary. Apply the same convention in single-session and multi-agent work.

For each concrete work package, retain a stable ID and section anchor:

```markdown
<a id="package-example"></a>
### Package EXAMPLE: Human-readable work name

Package ID: EXAMPLE
Purpose: One or two sentences explaining the problem solved and intended result, not current progress.
Primary module: Existing project module ID, or explicitly unassigned
Related decisions: Links to the applicable ADR sections

Scope: Included changes and exclusions
Deliverables: Concrete outputs and their expected references
Acceptance: Observable completion criteria and required review
Dependencies: Specific inputs and the stage at which each is needed
```

Replace the example and write project-specific content; do not create a task from template placeholders.
The plan path, package ID, anchor and actual committed authority revision form the registration reference.
Capture the revision after commit; do not put the document's own future commit SHA inside itself.
Record delivery/progress separately from Purpose. A material goal change updates the Plan and its referenced version.

Older plans remain readable. Add a missing purpose when that work is next maintained; do not bulk rewrite history.
A graph source reader should open the task's referenced Plan version/section first, related ADRs second, with
latest-version viewing explicitly distinguished. These authoring conventions do not by themselves implement
registration, automatic status updates or a source-document viewer.

## Plans

- [2026-09-02 Internal Coordination Efficiency](plans/2026-09-02-internal-coordination-efficiency.md) — W8.1 is candidate-frozen/validation-pending; W8.2 Graph currentness/current-attention visibility is the only newly authorized slice, while W8.3 auxiliary modeling and W8.4 event routing remain unstarted.

- [v0.3.0 Release Notes](v0.3.0-release-notes.md), [Onboarding](v0.3.0-onboarding.md) and
  [Upgrade/Rollback](v0.3.0-upgrade-rollback.md) — local central Candidate guidance; publication remains pending.

- [2026-08-30 Orrery v0.3.0 Final RC and Promotion](plans/2026-08-30-v0-3-0-release-candidate-and-promotion.md) — Phase 0 complete; isolated Final RC is registered and scope revision 2 authorizes the accepted 162-entry inventory plus three self-contained release blockers. Candidate, Promotion and publication remain Pending.
- [2026-08-30 GX1 Fireworks Tech Graph Evaluation](plans/2026-08-30-gx1-fireworks-graph-skill-evaluation.md) — isolated Candidate `f5fd5af` scored 8/12; accepted only as W7.3 design/geometry assistance and selective reimplementation evidence.
- [2026-08-30 PO1 Provisional Decision Allocation Enforcement](plans/2026-08-30-po-decision-allocation-enforcement.md) — complete locally: dispatch-level ADR-0007 PO enforcement, duplicate numeric ADR repository refusal and A4 normalization to ADR-0019.
- [2026-08-30 S0 Orrery Dispatch Skill](plans/2026-08-30-s0-orrery-dispatch-skill.md) — implemented two-file source Candidate for authority-first task creation and rescoping; not installed/released and not the future Conductor.
- [2026-08-30 Authority-first Workstream Dispatch](plans/2026-08-30-authority-first-workstream-dispatch.md) — manual authority-before-dispatch process is active under ADR-0018; versioned Git-private receipt and first-write product enforcement remain planned.
- [2026-08-30 A4 Portable Operating Rules & Authority Route Preflight](plans/2026-08-30-a4-portable-operating-rules-and-authority-route-preflight.md) — locally integrated under ADR-0019 with Core inventory/route contracts, Skill/CLI/Harness/Ask Docs wiring and the existing Authority projection; public/default/release transition remains separate.
- [2026-08-30 U2.3 Navigation, Help Surface & Live Task Visibility](plans/2026-08-30-u2-3-navigation-live-task-visibility.md) — locally integrated final navigation/help shell and lightweight all-active-task projection; central Fast/Checkpoint/mobile replay pass while Promotion remains separate.
- [2026-08-29 U2.2 Unified Navigation & Workspace Maintenance UX](plans/2026-08-29-u2-2-unified-navigation-workspace-maintenance-ux.md) — implemented and integrated into the local acceptance Candidate: one continuous rail and dense, safe Maintenance presentation; no Core eligibility or deletion semantics changed.
- [2026-08-29 W7.2 Workstream Graph Readability & Progressive Disclosure](plans/2026-08-29-w7-2-workstream-graph-readability-progressive-disclosure.md) — W7.2.1–3 implementation integrated into the local acceptance Candidate; readable ranks, engineering routes, chain-local disclosure, canvas interaction and themed scrollbars remain read-only presentation.
- [2026-08-29 W7.3 Workstream Relation Capture & Confirmation](plans/2026-08-29-w7-3-workstream-relation-capture.md) — clean `44ea200` and central routed integration implement relation capture/confirmation, program/series presentation metadata and the pinned local ELK read-only Graph; public/default/release transitions remain Final RC work.
- [2026-08-29 CI7 Validation Routing Precision, Acceptance Gates & Total-Cost Diagnostics](plans/2026-08-29-ci7-validation-routing-precision-and-cost-diagnostics.md) — clean `111f4ab` plus fresh central Fast/Checkpoint validate provider-neutral routing/cost diagnostics, composable gates, surface freshness, one-run leases, no-repeat blocking and predictive headroom without changing stage authority or budgets.
- [2026-08-29 U2 Unified Observatory Production Integration](plans/2026-08-29-u2-unified-observatory-production-integration.md) — root-only/default-off production Candidate complete and integrated for maintainer experience; public/default transition remains separate.
- [2026-08-29 W7.1 Archived Session Relation Projection](plans/2026-08-29-w7-1-archived-session-relation-projection.md) — bounded read-only retired-session resolver restores referenced closed Workstream axes without creating discovery or execution authority.
- [2026-08-29 SH1 Real Self-host Collaboration Acceptance](plans/2026-08-29-sh1-real-self-host-collaboration-acceptance.md) — read-only self-host evidence that motivated W7.1; no real relation apply or destructive action.
- [2026-08-29 U1 Unified Observatory Architecture & Shell](plans/2026-08-29-u1-unified-observatory-architecture.md) — architecture phase complete under Accepted ADR-0016 and Approved Design; production U2 implementation, default transition and release remain separate work.
- [2026-08-29 CI6 Local Validation Router & Tier Enforcement](plans/2026-08-29-ci6-local-validation-router-tier-enforcement.md) — adds the repo-local change router, exact test registry, tier receipts and W6.1 cost separation without weakening Promotion coverage.
- [2026-08-29 W6.1 Incremental Maintenance & Quick Remove](plans/2026-08-29-w6-1-incremental-maintenance-quick-remove.md) — committed maintenance-v2 cache, background refresh and target-scoped Quick Remove Candidate consumed by the U2 integration baseline.
- [2026-08-29 A3 Authority Managed Consumer Contract](plans/2026-08-29-a3-authority-managed-consumer-contract.md) — versioned deterministic Authority consumer selection/readiness/rollback contract; no production consumer switch.
- [2026-08-29 SC1 Canonical State Closeout](plans/2026-08-29-sc1-canonical-state-closeout.md) — completed docs-only reconciliation; exact `a9369dd` passed Fast/Promotion and entered protected main without product, release or physical cleanup changes.
- [2026-08-29 CI5 Promotion Throughput Optimization](plans/2026-08-29-ci5-promotion-throughput-optimization.md) — completed no-coverage-loss CI optimization; exact `9ee831f` passed 25/25 hosted jobs and entered Canonical main while preserving 27 logical shards and required checks.
- [2026-08-28 Orrery Rename and Compatibility R3–R5](plans/2026-08-28-orrery-rename-and-compatibility.md) — active under Accepted ADR-0015; R3 is complete in Canonical main, while R4/R5 remain future independent Workstreams preserving Python identity and frozen v0.2.0 evidence.
- [2026-08-28 CI3 Fast Validation Dependency Fix](plans/2026-08-28-ci3-fast-validation-dependency-fix.md) — completed and contained in Canonical main; protects fresh-runner dependency order and conditional timing artifact upload without changing Fast or Promotion authority.
- [2026-08-28 W7D W7 Integration Candidate](plans/2026-08-28-w7d-w7-integration-candidate.md) — completed; CI2/W7B and W7C-B entered Canonical descendants with tiered budgets, read-only graph authority and separate execution boundaries intact.
- [2026-08-28 CI2 tiered test performance](plans/2026-08-28-ci2-tiered-test-performance.md) — completed and contained in Canonical descendants; preserves W7B coverage while reducing full-topology construction and adding explicit Fast／Checkpoint／W7B budgets.
- [2026-08-28 W7B Succession Apply／Undo／Legacy Inference](plans/2026-08-28-w7b-succession-apply-undo-legacy-inference.md) — completed and contained in Canonical descendants; provides exact local discovery, confirmation-bound transaction／recovery, append-only receipt/undo and self-host read-only diagnostics.
- [2026-08-28 W7C-B Production Workstream Relation Graph Observatory](plans/2026-08-28-w7c-b-production-workstream-relation-graph.md) — completed and contained in Canonical descendants; provides the root-only/default-off Core v1 graph consumer and three read-only lenses without a graphic execution surface.
- [2026-08-28 W7A Dynamic Workstream Succession Contract](plans/2026-08-28-dynamic-workstream-succession-contract.md) — completed and contained in Canonical descendants; defines the v1 relation record/graph/plan schema, Git-common-private boundary and read-only graph/succession CLI.
- [2026-08-27 W5E Team Observatory UI closeout](plans/2026-08-27-w5e-team-observatory-ui-closeout.md) — completed and contained in Canonical descendants; removes redundant Team summaries and moves low-frequency diagnostics into a secondary dialog without changing authority.
- [2026-08-27 Workspace Maintenance and scheduled cleanup](plans/2026-08-27-workspace-maintenance-and-scheduled-cleanup.md) — Phase 0–2 are contained in Canonical main; opt-in automatic worktree removal and cross-platform scheduler Adapters remain future phases.
- [2026-08-27 W5C Team Observatory information architecture](plans/2026-08-27-w5c-team-observatory-ux.md) — completed and contained in Canonical descendants; turns the W5B protocol surface into a human-readable Team view without changing Team authority.
- [2026-08-21 documentation governance and read-only audit](plans/2026-08-21-document-governance-and-audit.md) — active under ADR-0012; Phase 0 self-host governance and D1 internal finding contract／synthetic fixtures are complete as Candidate work, while scanner／CLI, Observatory and release adoption remain future phases.
- [2026-08-21 M2.2 Observatory Authority Candidate projection](plans/2026-08-21-m2-2-observatory-authority-projection.md) — completed and locally integrated; consumes the M2.1 bundle under an explicit root-only opt-in while preserving the legacy default and independent rollback.
- [2026-08-21 M2.3 Authority Model 1 release/installer candidate gate](plans/2026-08-21-m2-3-authority-release-candidate-gate.md) — completed and locally integrated; validates maintainer-supplied release inputs without selecting a public SemVer, changing v0.2.0 history or claiming release readiness.
- [2026-08-21 M2.1 complete CLI Authority observations/claims](plans/2026-08-21-m2-1-authority-cli-claims.md) — completed and locally integrated; provides deterministic lifecycle, relation, role and evidence-provenance claims while leaving legacy CLI behavior unchanged.
- [2026-08-21 Authority Meta Model conformance and gradual extraction](plans/2026-08-21-authority-meta-model-conformance-and-extraction.md) — active Plan under ADR-0009/0010/0011; fixture、Core evaluator、consumer shadow、compatibility、receipt-gated migration/restore 与 root-only projection 已进入 source，实际 release 和 production switch 仍待后续验证。
- [2026-08-19 multi-worktree collaboration protocol](plans/2026-08-19-multi-worktree-collaboration-protocol.md) — active under ADR-0007 and ADR-0008; Personal foundation precedes review/cleanup and opt-in Team Mode.
- [2026-08-18 self-hosting completion](plans/2026-08-18-self-hosting-completion.md) — completed migration plan; see its linked State and Validation records for current facts.
- [2026-08-18 v0.2.0 first public release](plans/2026-08-18-v0.2.0-first-public-release.md) — completed; records product, research, self-hosting, CI correction, tag, and release-state boundaries.
- [2026-08-19 docsite credential hardening](plans/2026-08-19-docsite-credential-hardening.md) — completed; implements ADR-0003 provider binding, fail-closed activation, local HTTP hardening, and an optional deterministic broker.
- [2026-08-19 platform-neutral Core and Agent/Harness Adapters](plans/2026-08-19-platform-neutral-core-and-adapters.md) — active; phases the Core/CLI extraction, Codex reference Adapter, non-Codex Harness sample, and later evidence-gated second-platform work.
- [2026-08-19 Pilot 008 Skill Entry Router](plans/2026-08-19-skill-entry-router-pilot-008.md) — preparation completed; freezes the compact Skill-entry candidate, real-development fixture, independent Oracle and nested preflight without running formal model samples.
- [2026-08-19 Broker-first docsite gateway](plans/2026-08-19-broker-first-docsite-gateway.md) — completed; removes direct Provider runtime paths and makes the managed or external Broker the only docsite model gateway.
- [2026-08-19 Pilot 008 Scope Acquisition reframe](plans/2026-08-19-scope-acquisition-pilot-008.md) — stopped after its first formal pair exposed an external Skill read and shared Oracle false negatives; its sealed samples are not adoption evidence.
- [2026-08-19 Pilot 009 corrected Scope Acquisition comparison](plans/2026-08-19-scope-acquisition-pilot-009.md) — completed; six valid runs passed all cost guards, while corrected quality stayed at 2/3 on both sides and S was not adopted.
