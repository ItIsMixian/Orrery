# Architecture Decision Records

ADRs record what was decided and why. Accepted ADRs are immutable history; later ADRs may amend or supersede them.

- [ADR-0064: 已有交付记录准入与无关工作环境解耦](0064-existing-delivery-recording-admission.md) — Accepted；仅修订 ADR-0053 的已有交付后续记录 prepare 要求，新交付及源码准入保持。

Required metadata:

- `Status`: Proposed, Accepted, Deprecated, or Superseded by ADR-NNNN
- `Date`: YYYY-MM-DD
- `Amends` or `Supersedes` when applicable

Use `0000-template.md` as the starting point.

## Current local authoring standard

The maintainer accepted single-decision authoring and authorized formal integration on 2026-09-06. [ADR-0042](0042-focused-adr-authoring-and-formalization.md) governs focus, review and timely formalization; the root template includes writing/review prompts. This local rule is not a released or mechanically enforced cross-host contract.

For new drafts, ensure the current authoring guidance is available in context: read it on first use; reuse it when already read, still available in context, and unchanged. Do not reread the template for every edit or ADR. If the version changes, read the relevant changes with necessary context; after compaction or a session change, reacquire only missing guidance. State one decision question, describe alternatives/reasons/consequences, and move execution details to Design/Plan/Validation. Before handoff, review thematic focus separately from metadata/link checks. Do not rewrite Accepted history or create one ADR per small implementation detail.

## Project Orrery decisions

- [ADR-0062: 中央授权会话负责技术验收，Solo如实自验](0062-central-and-solo-technical-acceptance.md) — Accepted 2026-09-17；明确旧Q4技术范围迁移及后续责任，保留体验/发布/删除边界；待实现与真实验收。

- [ADR-0061: 按既定验收责任正式收尾](0061-explicit-acceptance-responsibility-and-closeout.md) — Accepted 2026-09-16；技术/用户/混合按原范围分别核，旧数据不自动降级，尚未实现。
- [ADR-0060: 同项目多包独立读源](0060-explicit-multi-package-read-sources.md) — Accepted 2026-09-16；保留Q4原权限/历史，独立授权显式组合，不赋写权，尚未实现。

- [ADR-0059: 核实交付的本机待处理与查询降级](0059-verified-delivery-query-only-pending-items.md) — Deprecated：重复立项，当前依据回归ADR-0040；编号、原接受历史及Q3实施限制保留，不撤销已有授权。
- [ADR-0058: 已授权操作边界的自身同步](0058-native-sync-at-authorized-operation-boundaries.md) — Accepted；普通Hook/讨论/查询不获得写权限，原E精确调用点待收拢。

- [ADR-0057: 封存父项用于只读冲突观察](0057-archived-parent-conflict-observation.md) — Accepted 2026-09-15；具体证据组合已确认并要求实施，原E续接，未完成产品验证。

- [ADR-0056: 四个完整工作入口](0056-four-outcome-workflow-skills.md) — Accepted 2026-09-15；四入口及Dispatch迁移已获维护者批准，本地实现／安装待验证，不公开发布。

- [ADR-0055: 项目本机持续只读订阅](0055-project-local-persistent-read-subscription.md) — Accepted；原范围自动核验恢复，停用/撤销即停止，实现Pending。

- [ADR-0054: 已登记范围的消费者完整性判断](0054-bounded-consumer-completeness.md) — Accepted；经维护者逐项讨论确认，仅补否定判断的证据边界，引用既有收尾/历史保留原则。

- [ADR-0053: 按操作区分当前性](0053-operation-scoped-currentness.md) — Accepted；记录权限不等于源码准入，保留相关证据/授权失效，普通记录不新增全体源码监测。

- [ADR-0052: 独立操作作者来源](0052-independent-operation-authority-source.md) — Accepted；显式本机来源、与候选/审阅目标分离、撤销和回退检查；本轮仅临时项目实现。

- [ADR-0051: 明确验收反馈的Agent代录](0051-agent-transcribed-user-acceptance.md) — Accepted；项目授权、确定交付范围、明确代录来源，不冒充宿主认证或其它安全批准。

- [ADR-0050: 收尾与清理前可恢复历史保全](0050-recoverable-history-preservation-before-cleanup.md) — Accepted；独立保全协议、partial恢复与删除前失败关闭，隔离实现先行。

- [ADR-0049: 未核实的归档父引用](0049-unresolved-archived-parent-references.md) — Accepted；仅目标确实缺失时保留有界只读来源声明，不生成确认关系或执行权。

- [ADR-0048: 统一观测台与完整计划工作](0048-integrated-observatory-and-complete-planned-work.md) — Accepted；新工作图在观测台内，具体待安排工作可见而不伪造Worker，纠正ADR-0046外层替换解释。

- [ADR-0047: 版本化反馈覆盖](0047-version-bound-feedback-coverage-records.md) — Accepted；记录/来源/接受/生命周期分离，K3隔离实现先行，不自动批准真实反馈。

- [ADR-0046: 新工作图与旧UI归档](0046-preview-aligned-workgraph-and-legacy-ui-archive.md) — Accepted；新执行/历史结构作为默认工作入口，保留聚焦与全部事实，旧UI退出默认界面。

- [ADR-0045: 本机独占写入通路](0045-opt-in-local-exclusive-write-gateway.md) — Accepted for isolated implementation/testing; JSON、默认关闭、旧门保持，真实项目需另行本机确认。

- [ADR-0044: 完整交付授权与实质修订](0044-outcome-scoped-dispatch-and-material-amendments.md) — Accepted; ordinary in-scope implementation does not require repeated author amendments; exclusive-resource gates remain unchanged.

- [ADR-0043: 版本化交付条件与阶段就绪](0043-versioned-delivery-conditions-and-stage-readiness.md) — Accepted; read-only evidence-bound conditions, explicit same-stage AND, preserved legacy execution gates and confirmation authority; implementation pending.

- [ADR-0042: ADR单主题写作与及时正式化](0042-focused-adr-authoring-and-formalization.md) — Accepted; one independent decision per record, explicit trade-offs, unchanged-context reuse and formalization by the authorized sole integrator without indefinite PO staging.
- [ADR-0041: 按需更新相关项目上下文](0041-on-demand-current-context.md) — Accepted; deterministic version/evidence checks and bounded relevant reading, not full-history replay.
- [ADR-0040: 安静通知与交付路由](0040-quiet-notification-and-delivery-routing.md) — Accepted; fixed user entry, durable pending items, capability-aware quiet delivery and separate acceptance.
- [ADR-0039: 同源规划与增量执行复核](0039-unified-planning-and-incremental-execution-preflight.md) — Accepted; central planning and execution preflight share facts without duplicating planning.
- [ADR-0038: 任务身份独立于执行环境持久保留](0038-durable-task-identity-and-resumption.md) — Accepted; durable task identity, bounded evidence retention and explicit resumption bindings.

- [ADR-0037: Adaptive Conversation Routing and Direct Worker Collaboration](0037-adaptive-conversation-routing-and-direct-worker-collaboration.md) — Proposed, high priority; keeps role separation independent of chat count, defines a task-local direct-feedback envelope and requires explicit consent before formalization or session creation.
- [ADR-0036: Codex Hooks for Desktop Coordination Events](0036-codex-hooks-for-desktop-coordination-events.md) — Accepted; uses trusted project/plugin Hooks instead of a competing App Server writer for existing Desktop tasks and forbids reading hook transcript/message fields.
- [ADR-0035: Console-managed Local Coordination Runtime](0035-console-managed-local-coordination-runtime.md) — Accepted; makes the single Orrery launcher supervise bounded Graph refresh and a Local-only Codex event bridge, with installed/package parity and real host acceptance required before consumer-ready claims.
- [ADR-0034: Explicit Worktree Participation and Auxiliary Session Lifecycle](0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md) — Accepted; separates operational/primary/auxiliary worktree participation from Workstream/DAG identity, preserves fail-closed conflict safety and folds consumed helpers under their parent without history deletion.
- [ADR-0033: Dual-plane, Event-driven Orrery Coordination](0033-dual-plane-event-driven-orrery-coordination.md) — Accepted; separates Product/Decision discussion from Execution coordination, adds a quiet event inbox, provider-neutral task binding and bounded control snapshots, and records model choice as non-binding Local-only preference; implementation identity remains unallocated.
- [ADR-0032: Codex Right Panel as the Primary Orrery Conductor Surface](0032-codex-right-panel-primary-surface-for-orrery-conductor.md) — Accepted; moves S1's primary DAG from an inline MCP component to Codex's existing right Browser Panel while keeping inline UI as fallback and forbidding Codex chrome patches.
- [ADR-0031: Read-only Codex Plugin Surface for Orrery Conductor](0031-read-only-codex-plugin-surface-for-orrery-conductor.md) — Accepted and amended by ADR-0032; creates S1 as an independent read-only Codex plugin/MCP adapter over existing Orrery Graph facts.
- [ADR-0030: Fast Candidate Freeze and Asynchronous Validation](0030-fast-candidate-freeze-and-asynchronous-validation.md) — Accepted; freezes accepted work into a clean exact Candidate in a short structural step, moves costly checks to immutable-SHA asynchronous validation, and keeps validation, closure and cleanup distinct.
- [ADR-0029: Explicit Workstream Classification and Dispatch Registration](0029-explicit-workstream-classification-and-dispatch-registration.md) — Accepted; separates lifecycle, program/phase, task series and relations, adds evidence-bound human calibration, and requires future dispatch to register explicit classification or an explicit absence reason.
- [ADR-0028: Shell-first Observatory and Incremental Workstream Graph Cache](0028-shell-first-observatory-and-incremental-graph-cache.md) — Accepted; makes the shell/non-Graph consumers usable without waiting for Graph and adds a validated Git-private, event-invalidated Graph cache without changing relation/history authority.
- [ADR-0027: Retain History without Bulk UI and Recover Archived Lineage](0027-retain-history-without-bulk-ui-and-recover-archived-lineage.md) — Accepted; stores all closed identities without a new bulk-history UI and restores only mechanically validated archived lineage/series relationships into the existing Graph.
- [ADR-0026: Durable Workstream History and Human-readable Relation Decisions](0026-durable-workstream-history-and-human-readable-relation-decisions.md) — Accepted and amended by ADR-0027; closed task identity survives worktree removal and actionable relation cards explain consequences, while bulk history display is no longer required.
- [ADR-0025: Two Explicit Windows Launchers](0025-two-explicit-windows-launchers.md) — Accepted; the next Candidate exposes only `Start Orrery.vbs` for hidden-console launch and `Start Orrery Console.bat` for one-console diagnostics, while internalizing redundant control/legacy helpers and preserving historical release assets.
- [ADR-0024: Orrery v0.3.1 Emergency Launcher Hotfix Release](0024-v0-3-1-emergency-launcher-hotfix-release.md) — Accepted; ships only the Windows launcher correction through one short exact-SHA patch gate, preserves v0.3.0 assets and moves alias/scheduler/DSH out of the emergency release.
- [ADR-0023: Explicit Legacy Graph Layout Fallback and Preview-first Cutover](0023-explicit-legacy-graph-layout-fallback.md) — Accepted; preserves the handwritten renderer as a frozen, visibly labeled manual recovery engine, forbids silent fallback and blocks ELK product integration until the maintainer first accepts the isolated GX2 page.
- [ADR-0022: ELK.js as the Workstream Graph Layout Engine](0022-elkjs-workstream-graph-layout-engine.md) — Accepted and amended by ADR-0023; selects pinned local ELK layout-only while Orrery retains fact selection and existing SVG/frontend design.
- [ADR-0021: Orrery v0.3.0 Release Scope, Defaults and Publication Authority](0021-v0-3-0-release-scope-default-matrix.md) — Accepted; selects the 0.3.0 feature/default/distribution matrix, one self-contained ZIP, exact-SHA deterministic Promotion and separate main/tag/Release authority while deferring DSH/alias/scheduler to 0.3.1.
- [ADR-0020: Workstream Program and Phase Hierarchy](0020-workstream-program-and-phase-hierarchy.md) — Accepted; adds explicit human-confirmed program/phase membership separate from series and causal relations, plus presentation-only controlled route bundling without gate or execution effects.
- [ADR-0019: Portable operating rules and Authority Route Preflight](0019-portable-operating-rules-and-authority-route-preflight.md) — Accepted; amends/extends ADR-0009 with a versioned portable-rules inventory, provider-neutral fact-route receipt, four independent claim axes and novelty/absence gate while preserving Core as the sole semantics owner and keeping all consumers read-only/unreleased.
- [ADR-0018: Authority-first Workstream Dispatch](0018-authority-first-workstream-dispatch.md) — Accepted; requires the authority commit to precede task creation or material scope amendment, reduces task messages to exact SHA/path references and makes transcript-only requirements non-authoritative.
- [ADR-0017: Workstream relation capture, stage gates and confirmation authority](0017-workstream-relation-capture-and-confirmation-authority.md) — Accepted; permits future automatic recording of mechanically verified `derived_from`, adds four `depends_on` gates with task-owner/integrator confirmation, restricts `absorbs` to human integrators and makes central Conductor proposal-only; W7.3 is not implemented.
- [ADR-0016: Unified Observatory Shell and single local entry](0016-unified-observatory-shell-and-single-local-entry.md) — Accepted; gives users one visible launcher, URL and navigation shell while allowing supervised hidden helpers, preserving the existing docsite experience and keeping static, Team, Authority and destructive-action boundaries independent.
- [ADR-0015: Orrery brand and compatibility contract](0015-orrery-brand-and-compatibility-contract.md) — Accepted; separates the Orrery display brand from stable technical/protocol identities, fixes the R4 thin-alias and first-new-release asset defaults, preserves v0.2.0 history and the full 0.3.x compatibility window, and blocks Python `orrery` namespace takeover.
- [ADR-0014: Dynamic Workstream Succession Contract](0014-dynamic-workstream-succession-contract.md) — Accepted; adds incremental `derived_from`／`depends_on`／`absorbs` relations, append-only Git-common-private evidence, reversible lifecycle and conservative active-tip conflict semantics without creating a scheduler or deletion authority.
- [ADR-0001: Project Orrery self-hosting](0001-project-orrery-self-hosting.md) — Accepted; establishes this repository's own documentation authority chain.
- [ADR-0002: Real-development benchmark portfolio](0002-real-development-benchmark-portfolio.md) — Accepted; requires future context-routing adoption studies to include isolated application-development tasks, not only documentation maintenance.
- [ADR-0003: Provider-bound credentials and optional local broker](0003-provider-bound-credentials-and-optional-local-broker.md) — Accepted; fails closed on endpoint drift and separates standard keyring storage from optional process-isolated Provider keys.
- [ADR-0004: Platform-neutral Core and Agent/Harness Adapter boundaries](0004-platform-neutral-core-and-adapter-boundaries.md) — Accepted; adopts single-repository component packages, a canonical neutral Agent entrance, independent component versions, and evidence-gated runtime support.
- [ADR-0005: Pre-write scope-acquisition input](0005-prewrite-scope-acquisition-input.md) — Accepted; makes cumulative input before the first product write the primary routing-cost metric and requires passive Harness measurement without Agent manifests or receipts.
- [ADR-0006: Broker-only docsite Provider gateway](0006-broker-only-docsite-provider-gateway.md) — Accepted; makes Broker the only dynamic docsite model-call path while separating default same-user cost control from external OS-identity isolation.
- [ADR-0007: Multi-worktree collaboration and branch fact scopes](0007-multi-worktree-collaboration-and-branch-fact-scopes.md) — Accepted; separates Canonical, Candidate, and Worktree facts and requires one branch plus one isolated worktree or clone per concurrent task.
- [ADR-0008: Local-first Team Mode and cross-machine metadata visibility](0008-local-first-team-coordination-and-cross-machine-metadata.md) — Accepted; amends ADR-0007 so opt-in Local-only telemetry can coordinate unpushed work without becoming code evidence, while Personal Mode remains zero-network by default.
- [ADR-0009: Authority Meta Model and semantic conformance](0009-authority-meta-model-and-semantic-conformance.md) — Accepted; distinguishes protocol meta-rules from project Seed content and defines non-linear claim dimensions, authority scopes, provider-neutral evidence and consumer conformance without authorizing a code refactor.
- [ADR-0010: Core-owned deterministic Authority evaluator](0010-core-owned-authority-evaluator.md) — Accepted; resolves AUTH-4 by assigning deterministic semantics to platform-neutral Core while keeping parsing, projections, AI and Coordinator runtime outside the evaluator and preserving Gate B.
- [ADR-0011: Authority Model public version and compatibility contract](0011-authority-model-version-and-compatibility.md) — Accepted; resolves Gate B with a positive-integer project selector, discrete consumer support sets, fail-closed legacy/unknown behavior and explicit semantic migration separate from ordinary tool upgrades.
- [ADR-0012: Documentation governance and information lifecycle](0012-document-governance-and-information-lifecycle.md) — Accepted; separates current control surfaces from history, adopts event-driven synchronization and soft review budgets, and limits future tooling to non-authoritative read-only findings.
- [ADR-0013: Claude Code and DeepSeek Harness Adapters](0013-claude-code-and-deepseek-harness-adapters.md) — Accepted; selects two independent Phase 4 platform Adapter ranges and requires isolated lifecycle evidence before separately authorized model-call validation.
- [Adoption proposal](0000-orrery-adoption-proposal.md) — Superseded by ADR-0001; retained as migration history.

An accepted ADR constrains later Approved Design and implementation work. It does not prove that code or documents already implement the decision; current State and Validation provide that evidence.

## Pending integration proposals

- No active proposal is awaiting maintainer review; ADR-0018–0036 are Accepted. ADR-0024 carries the maintainer's
  explicit request to proceed through the green v0.3.1 publication sequence without another pause.
- `PO-DEC-AUTH-002` was integrated as ADR-0011.
- `PO-DEC-REL-003` at REL3 exact `ec2b09b` was accepted and normalized into ADR-0021 plus the current Approved Design/blocked Final RC Plan.

Concurrent branches use stable IDs under `docs/decisions/proposals/` until the maintainer accepts a proposal and an integrator allocates the next canonical ADR number.
