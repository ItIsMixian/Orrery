# Orrery：Agent 状态索引

这是新会话或上下文重置后的强制入口。Orrery 正在用自身权威模型管理发布 Skill、文档观测台和上下文路由研究。

## 接触文件前必须阅读

1. `AGENTS.md`
2. `docs/HANDOFF.md`
3. `docs/PROGRESS.md`
4. `docs/core/principles.md`
5. 与任务相关的 `docs/state/*.md`
6. State 链接的有效 ADR（只在需要理解理由时）
7. PROGRESS 指向的活动 Implementation Plan
8. 最后读取真实代码、配置、资产、实验报告或外部运行状态

## 权威规则

- State Docs 只写当前事实；ADR 保存决定与原因；Plan 只写准备怎样做。
- `accepted` 不等于 `implemented`；工作树实现不等于已提交，已提交不等于已发布。
- `docs/library/`、`docs/backlog.md` 和 `experiments/` 没有决策权。实验通过质量门并经用户接受后才可形成 ADR。
- 每次完成实现或验证，同步 State、Validation、DEVLOG；由唯一整合者按当前线路同步 PROGRESS，停止点或风险变化时同步 HANDOFF。当前入口只保留当前控制信息，历史通过链接进入 DEVLOG／Validation。
- `docs/_site/index.html` 是生成物，禁止手工编辑。

## 硬边界

- 默认安装不能覆盖现有作者文档；`--upgrade-tools` 只能操作白名单工具并先备份。
- API Key、`ai-config.json`、keyring、缓存、`.port`、生成站点和本机原始 benchmark 不能进入发布包。
- 仪表盘、AI 问答、摘要、RAG 和趋势雷达只能投影权威文档，不能产生项目事实。
- Git 只证明写入；Agent 回执只属于自述。没有 Harness／工具边界证据时，不得宣称已精确审计模型读取内容。
- 大型原始实验根 `D:\coding warehouse\project-orrery-benchmark` 不自动进入 Git；可发布结论必须提炼到 `experiments/context-routing/results/`。
- 修改发布契约、文档架构或跨模块安全边界时必须新增 ADR，不得只改 README。
- ADR写作与正式化遵守[ADR-0042](docs/decisions/0042-focused-adr-authoring-and-formalization.md)：一篇聚焦一个独立决定；已接受且当前Agent有唯一整合授权、无相关并发竞争时，完成编号/引用检查后正常提交正式ADR，不长期停留PO。并发、未接受或无整合权限时仍使用PO；正式化不授予产品写入或发布权。
- 创建 Workstream 任务或追加实质范围前，唯一协调者必须先提交对应 ADR／Approved Design／Plan（含 dated scope amendment）与 Pending Validation；任务消息只传 exact authority SHA、路径、执行配置与安全边界。Agent 在首次或恢复产品写入前必须读取并登记该 scope revision；Prompt／transcript 不得成为需求、批准或验证事实。
- Graph登记是计划交付的必经检查（ADR-0048）：每次确定新的实施计划或实质范围修订，唯一协调者必须同步全局执行登记索引、可定位的Plan范围引用及必要的包进度/输入来源，随权威文档提交；未派发的工作也须可见，不能等有会话才登记。已有包内修订更新原范围引用，不为每份Plan重复创建任务。派发前核对登记覆盖；完成/阻塞/验收变化须核对图的实际消费来源，自动链未接通时维护明确标注的作者观察，不伪造正式操作或批准。只有确认用户服务已消费对应版本，才能声称“图已更新”；代码或隔离测试通过不能称为真实自动更新已启用。
- 分发粒度遵守[ADR-0044](docs/decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)：按完整可验收结果授权；已批准边界内的实现/排错/测试和普通恢复不自动要求新作者修订，运行登记与产品授权分开。仅实质范围变化修订；现有精确白名单、并发/独占安全门与人工检查点不得绕过。
- 并发 Workstream 必须各自使用独立分支和 linked worktree／clone；主 worktree 只用于集成。不得让两个 Agent 共享同一工作目录或把 Candidate／Worktree State 表述为 canonical。
- 普通功能分支不持续改写根 `docs/PROGRESS.md` 与 `docs/HANDOFF.md`；受影响的 subsystem State、实现和验证在分支同行，由唯一整合者在干净 integration worktree 中同步全局入口。
- 推广到 `main` 前，必须先把 exact Candidate SHA 推到非 main 分支，并取得 GitHub `smoke-test (windows-latest)` 与 `smoke-test (ubuntu-latest)` 双 PASS；main 保护规则必须拒绝未经这两个检查的 SHA。该规则不强制 PR，但禁止先推 main 再等待验证。
- 协作功能默认必须保持 zero-network Personal Mode；Team Mode 只能由用户按项目显式开启。中央视图只读且只能发送请求，任何执行必须由成员本机确认。
- Team Mode 不得同步完整 Prompt／回答／transcript、源码正文、未 push diff 或成员执行凭据；Local-only telemetry 必须标注来源，证据不足的语义关系保持 Unknown。

## project structure

**ID**: `project-structure`

**What**: 管理发布 Skill、根文档、实验控制面、自托管观测台和外部原始运行之间的边界。
**Truth**: 当前仓库树、`.project-orrery.json`、`docs/PROGRESS.md`。
**Dig**: [项目结构 State](docs/state/project-structure.md) | [ADR-0001](docs/decisions/0001-project-orrery-self-hosting.md) | [ADR-0007](docs/decisions/0007-multi-worktree-collaboration-and-branch-fact-scopes.md) | [ADR-0008](docs/decisions/0008-local-first-team-coordination-and-cross-machine-metadata.md)。

## documentation system

**ID**: `documentation-system`

**What**: 管理权威链、人类／Agent 阅读入口、作者文档生命周期、同步义务和观测台投影。
**Truth**: `AGENTS.md`, `docs/`, 根 `scripts/docsite/`。
**Dig**: [文档系统 State](docs/state/documentation-system.md) | [自托管 Design](docs/design/self-hosting-documentation-system.md) | [治理 ADR-0012](docs/decisions/0012-document-governance-and-information-lifecycle.md) | [权威优先分发 ADR-0018](docs/decisions/0018-authority-first-workstream-dispatch.md) | [权威优先分发 Design](docs/design/authority-first-workstream-dispatch.md) | [统一入口 ADR-0016](docs/decisions/0016-unified-observatory-shell-and-single-local-entry.md) | [Shell-first ADR-0028](docs/decisions/0028-shell-first-observatory-and-incremental-graph-cache.md) | [统一入口 Design](docs/design/unified-observatory-architecture-and-shell.md) | [Shell-first Design](docs/design/unified-observatory-shell-first-graph-activation.md) | [活动 Plan](docs/implementation/plans/2026-08-21-document-governance-and-audit.md)。

## authority semantics

**ID**: `authority-meta-model`

**What**: 定义 Orrery 解释项目权威体系的 Meta Model：authority roles、各对象 lifecycle、独立 claim dimensions、fact scopes、evidence categories、derived-view constraints 和 conformance 输入边界。
**Truth**: [Authority Meta Model State](docs/state/authority-meta-model.md)；本地 Canonical baseline 已有 versioned fixture、experimental Core evaluator、完整内部 CLI claim bundle、root-only opt-in Observatory projection 和本地 release-candidate gate；仍无稳定公共 domain API、默认 production switch 或公开模型 1 release。
**Dig**: [ADR-0009](docs/decisions/0009-authority-meta-model-and-semantic-conformance.md) | [ADR-0010](docs/decisions/0010-core-owned-authority-evaluator.md) | [ADR-0011](docs/decisions/0011-authority-model-version-and-compatibility.md) | [Approved Design](docs/design/authority-meta-model.md) | [来源讨论](docs/library/2026-08-20-authority-semantics-and-product-complexity-discussion.zh-CN.md)。

## released skill and compatibility

**ID**: `release-and-toolchain`

**What**: 平台中立 Core／CLI／Observatory、Codex Skill 兼容入口和发布兼容契约。
**Truth**: `packages/`, `adapters/codex/`, `skills/project-orrery/`, `scripts/package_release.py`, `scripts/package_codex_adapter.py`, `.github/workflows/`。
**Dig**: [发布与工具链 State](docs/state/release-and-toolchain.md) | [ADR-0004](docs/decisions/0004-platform-neutral-core-and-adapter-boundaries.md) | [ADR-0013](docs/decisions/0013-claude-code-and-deepseek-harness-adapters.md) | [ADR-0021](docs/decisions/0021-v0-3-0-release-scope-default-matrix.md) | [ADR-0022](docs/decisions/0022-elkjs-workstream-graph-layout-engine.md) | [ADR-0023](docs/decisions/0023-explicit-legacy-graph-layout-fallback.md) | [ADR-0024](docs/decisions/0024-v0-3-1-emergency-launcher-hotfix-release.md) | [ADR-0025](docs/decisions/0025-two-explicit-windows-launchers.md) | [ADR-0028](docs/decisions/0028-shell-first-observatory-and-incremental-graph-cache.md) | [Platform Design](docs/design/platform-neutral-core-and-adapter-architecture.md) | [ELK Graph Design](docs/design/elkjs-workstream-graph-layout-and-rendering.md) | [Shell-first Graph Design](docs/design/unified-observatory-shell-first-graph-activation.md) | [Fallback Design](docs/design/elkjs-cutover-and-explicit-legacy-fallback.md) | [v0.3.0 Release Design](docs/design/v0-3-0-release-scope-default-matrix.md) | [v0.3.1 Hotfix Design](docs/design/v0-3-1-launcher-hotfix-release.md) | [v0.3.1 Hotfix Plan](docs/implementation/plans/2026-08-31-v0-3-1-launcher-hotfix-release.md)。

## multi-worktree collaboration

**ID**: `multi-worktree-collaboration`

**What**: 管理并发 Agent 的分支／worktree 隔离、Canonical／Candidate／Worktree 事实作用域、重叠审阅、干净集成、维护和显式接续关系。
**Truth**: Git branch／HEAD／worktree 与 Git-private 状态、`docs/state/project-structure.md`、`docs/state/documentation-system.md`；W1–W7 已进入 Canonical source，覆盖 session、Scope/finding、review/integration/cleanup、Personal／Team、maintenance、LAN discovery／manual Host switch、relation execution 和只读 Graph。默认 consumer、真实 self-host apply、真实双机、自动选主、云 relay、自动删除和 scheduler 尚未实现或启用。
**Dig**: [项目结构 State](docs/state/project-structure.md) | [协作协议](docs/design/multi-worktree-collaboration-protocol.md) | [快速冻结 Design](docs/design/fast-candidate-freeze-and-asynchronous-validation.md) | [关系捕获 Design](docs/design/workstream-relation-capture-and-confirmation.md) | [Program/Bundle Design](docs/design/workstream-program-hierarchy-and-graph-bundling.md) | [历史与确认 UX Design](docs/design/durable-workstream-history-and-relation-decision-ux.md) | [分类校准 Design](docs/design/workstream-classification-calibration-and-dispatch-registration.md) | [Conductor Codex Design](docs/design/orrery-conductor-codex-plugin-surface.md) | [ELK Graph Design](docs/design/elkjs-workstream-graph-layout-and-rendering.md) | [Fallback Design](docs/design/elkjs-cutover-and-explicit-legacy-fallback.md) | [ADR-0007](docs/decisions/0007-multi-worktree-collaboration-and-branch-fact-scopes.md) | [ADR-0008](docs/decisions/0008-local-first-team-coordination-and-cross-machine-metadata.md) | [ADR-0014](docs/decisions/0014-dynamic-workstream-succession-contract.md) | [ADR-0017](docs/decisions/0017-workstream-relation-capture-and-confirmation-authority.md) | [ADR-0018](docs/decisions/0018-authority-first-workstream-dispatch.md) | [ADR-0020](docs/decisions/0020-workstream-program-and-phase-hierarchy.md) | [ADR-0022](docs/decisions/0022-elkjs-workstream-graph-layout-engine.md) | [ADR-0023](docs/decisions/0023-explicit-legacy-graph-layout-fallback.md) | [ADR-0026](docs/decisions/0026-durable-workstream-history-and-human-readable-relation-decisions.md) | [ADR-0027](docs/decisions/0027-retain-history-without-bulk-ui-and-recover-archived-lineage.md) | [ADR-0029](docs/decisions/0029-explicit-workstream-classification-and-dispatch-registration.md) | [ADR-0030](docs/decisions/0030-fast-candidate-freeze-and-asynchronous-validation.md) | [ADR-0031](docs/decisions/0031-read-only-codex-plugin-surface-for-orrery-conductor.md) | [权威优先分发 Plan](docs/implementation/plans/2026-08-30-authority-first-workstream-dispatch.md) | [活动 Plan](docs/implementation/plans/2026-08-19-multi-worktree-collaboration-protocol.md) | [W3.1 Plan](docs/implementation/plans/2026-09-01-w3-1-fast-candidate-freeze-and-asynchronous-validation.md) | [W7.4 Plan](docs/implementation/plans/2026-09-01-w7-4-workstream-history-and-relation-decision-ux.md) | [W7.5 Plan](docs/implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md) | [S1 Plan](docs/implementation/plans/2026-09-02-s1-orrery-conductor-codex-plugin-surface.md)。

**S1 host amendment**: [ADR-0032](docs/decisions/0032-codex-right-panel-primary-surface-for-orrery-conductor.md) | [Codex Right Panel Design](docs/design/orrery-conductor-codex-right-panel.md)。

**internal coordination efficiency**: [ADR-0033](docs/decisions/0033-dual-plane-event-driven-orrery-coordination.md) | [ADR-0034](docs/decisions/0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md) | [Dual-plane Design](docs/design/dual-plane-event-driven-orrery-coordination.md) | [Participation Design](docs/design/worktree-participation-and-auxiliary-session-lifecycle.md) | [Planning Record](docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md) | [Pending Validation](docs/validation/2026-09-02-internal-coordination-efficiency.md) | [Baseline Snapshot](docs/snapshots/2026-09-02-central-coordination-context-audit.md)。W8.1 is independently validated; W8.2 implementation is preserved but freeze-blocked pending W8.3 participation modeling. This line remains unrelated to the read-only S1 DAG plugin.

**managed local coordination runtime**: [ADR-0035](docs/decisions/0035-console-managed-local-coordination-runtime.md) | [Approved Design](docs/design/console-managed-local-coordination-runtime.md) | [Implementation Plan](docs/implementation/plans/2026-09-03-managed-local-coordination-runtime.md) | [Pending Validation](docs/validation/2026-09-03-managed-local-coordination-runtime.md)。W8.8 is the single final delivery task for bounded Graph recovery, Console-managed Codex events and package/install parity; public release remains separate.

**Codex Desktop event transport**: [ADR-0036](docs/decisions/0036-codex-hooks-for-desktop-coordination-events.md)。Desktop-owned tasks use trusted project/plugin Hooks rather than a competing App Server writer; hook prompt/transcript/message fields are never consumed by Orrery.

**adaptive conversation routing — high priority, not implemented**: [Proposed ADR-0037](docs/decisions/0037-adaptive-conversation-routing-and-direct-worker-collaboration.md) | [Draft Design](docs/design/adaptive-conversation-routing-and-direct-worker-collaboration.md)。角色分离不等于强制拆会话；任务内直连 Worker、单会话正式化、Graph 身份与显式调度授权仍待维护者接受和后续 Plan。

## context-routing research

**ID**: `context-routing-research`

**What**: 测量 Agent 文档负担、上下文路由、访问证据与 Harness 验收。
**Truth**: `experiments/context-routing/` 与仓库外封存输出；当前没有任何实验策略进入发布版 Skill。
**Dig**: [研究 State](docs/state/context-routing-research.md) | [研究综述](docs/library/2026-08-17-task-context-provenance-and-documentation-overhead.zh-CN.md) | [ADR-0002](docs/decisions/0002-real-development-benchmark-portfolio.md) | [ADR-0005](docs/decisions/0005-prewrite-scope-acquisition-input.md)。

## test coverage

**ID**: `test-coverage`

**What**: 保护安装、升级、发布、文档站、凭据边界和实验 Harness。
**Truth**: `tests/`, `.github/workflows/`, `docs/validation/`。
**Dig**: [测试覆盖 State](docs/state/test-coverage.md)。
