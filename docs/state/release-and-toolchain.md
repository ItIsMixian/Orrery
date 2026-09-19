# 发布与工具链 State

当前本机工作流修订：bf346af已本地整合并对orrery-orchestrate、orrery-execute及review/integration参考三文件核旧hash、备份、窄安装；三安装文件与整合源一致，格式通过。19安装兼容PASS/1symlink SKIP、中央七场景文本自审通过，不是独立/宿主自动行为验收。明确任务批准、运行检查、宿主审批分离及验收后继续已授权收尾，不改Core或自动获得后台能力。详见[验证](../validation/2026-09-15-four-workflow-skills.md)，未公开发布；旧会话不保证自动重载。

2026-09-16：决策分流窄修订a435723已本地整合cd8d3db并安装project-orrery/orrery-orchestrate；两安装态格式检查通过，原自定义正文与备份已核对保留。独立三场景文本评估通过，不是运行时强制保证；未公开发布，旧会话不自动重载。

2026-09-16：三工作流入口防漏反馈/责任/命名修订cd7cbb2已本地整合并定向备份安装。中央19兼容PASS/1symlink SKIP、三安装态格式PASS，project入口既存正文保全；旧安装器未修改、未公开发布。旧运行会话不自动重载，本次不实现正式验收权限或全Graph收尾。

2026-09-15最新：四入口候选26a34ef已本地合入并安装project-orrery／orrery-orchestrate／orrery-execute／orrery-review。19项回归PASS、1项真实symlink SKIP、四份安装后格式PASS；实际原文字节与Dispatch备份核对通过。旧Dispatch已移出本机发现位置，原正文和viewer工具保留；无公开发布。全仓测试登记465项缺口及旧schema夹具失败原基线已存在，不冒称全仓CI通过。宿主真实自动触发、subAgent写回和安静通知验收仍独立，详见[本次验证](../validation/2026-09-15-four-workflow-skills.md)。

2026-09-15：ADR-0056四入口与Dispatch迁移已接受，实施权威9447eec和SKILL-WORKFLOWS计划登记已提交。独立执行工作树已建立，但正常Scope检查被旧peer Unknown阻止；新Skill未实现／安装，公开版本不变。见[四入口验收](../validation/2026-09-15-four-workflow-skills.md)。

2026-09-12：GitHub Pages双语静态演示已上线 https://itismixian.github.io/Orrery/ ，独立gh-pages分支e0b7210只有四个静态文件；两语言HTTP200，英文公开页章节切换已浏览器验证。main f366597仅补三个Markdown在线入口，双平台检查通过；不部署真实观测台/功能后台，不创建产品Release或收费资源。

2026-09-12：GitHub main已发布中英README门面与展示素材，SHA5944d64e282302ad3e4807578edb38d677b25885；仅14个文档/展示路径，功能源码、测试、CI及产品版本不变。原生promotion双平台smoke-test通过后正常快进，保护未改；离线双语演示下载已核200。此门面发布不代表当前本地Graph/自动记录代码进入公开main或新Release。

2026-09-08后续：本机/发布源的description已恢复“文档系统使用维护”优先，已采用项目的讨论续接为补充；路由表顺序同步。仅措辞/结构验证，未公开发布，自动选择行为仍未验证；保持两个Skill和现有权限边界。

2026-09-08：本机开发Skill与仓库发布源已定向补充“已采用Orrery项目的讨论续接”描述/入口，复用上下文、缺失才补读，保留其余差异。两份结构检查通过，行为验证Pending，尚未打包或公开发布。见[指令审计](../validation/2026-09-08-skill-guidance-audit.md)。

Updated: 2026-09-07

2026-09-07本地Dispatch指令补丁：仓库及当前本机Skill采用ADR-0044完整交付授权/实质修订边界，quick_validate通过。保留各自既有能力差异，未整体升级安装、未修改Core独占门或公开发布。[证据](../validation/2026-09-07-outcome-scoped-dispatch.md)。

Governing ADRs: [ADR-0004](../decisions/0004-platform-neutral-core-and-adapter-boundaries.md), [ADR-0007](../decisions/0007-multi-worktree-collaboration-and-branch-fact-scopes.md), [ADR-0008](../decisions/0008-local-first-team-coordination-and-cross-machine-metadata.md), [ADR-0009](../decisions/0009-authority-meta-model-and-semantic-conformance.md), [ADR-0011](../decisions/0011-authority-model-version-and-compatibility.md), [ADR-0013](../decisions/0013-claude-code-and-deepseek-harness-adapters.md), [ADR-0014](../decisions/0014-dynamic-workstream-succession-contract.md), [ADR-0015](../decisions/0015-orrery-brand-and-compatibility-contract.md), [ADR-0016](../decisions/0016-unified-observatory-shell-and-single-local-entry.md), [ADR-0017](../decisions/0017-workstream-relation-capture-and-confirmation-authority.md), [ADR-0018](../decisions/0018-authority-first-workstream-dispatch.md), [ADR-0019](../decisions/0019-portable-operating-rules-and-authority-route-preflight.md), [ADR-0021](../decisions/0021-v0-3-0-release-scope-default-matrix.md), [ADR-0022](../decisions/0022-elkjs-workstream-graph-layout-engine.md), [ADR-0023](../decisions/0023-explicit-legacy-graph-layout-fallback.md), [ADR-0024](../decisions/0024-v0-3-1-emergency-launcher-hotfix-release.md), [ADR-0025](../decisions/0025-two-explicit-windows-launchers.md), [ADR-0028](../decisions/0028-shell-first-observatory-and-incremental-graph-cache.md), [ADR-0029](../decisions/0029-explicit-workstream-classification-and-dispatch-registration.md), [ADR-0031](../decisions/0031-read-only-codex-plugin-surface-for-orrery-conductor.md), [ADR-0032](../decisions/0032-codex-right-panel-primary-surface-for-orrery-conductor.md), [ADR-0033](../decisions/0033-dual-plane-event-driven-orrery-coordination.md)

## 当前公开发布

- v0.3.1 修复了 Windows console-child 闪窗与重复 supervisor，但公开资产的 self-host 冷启动仍在完整 Unified
  render 后才绑定/打开页面。2026-08-31 实测约 95 秒无可见反馈；服务最终 HTTP 200。U2.4 exact
  `00b2eb4...` 已进入当前本地 integration branch，实现同 PID/port 的 starting page、后台原子 ready/failed
  与三态 stop，真实首个 HTTP 为 701 ms；它尚未进入 protected main、patch 版本或公开资产。
- Orrery v0.3.1 是当前 Latest Release。protected `main`、annotated tag `v0.3.1` 与公开 Release source 都绑定
  exact `1d9223cb07b94674b58471e0c19addf748b16221`。ZIP SHA-256 为
  `2970fc208d529022b0ac33c2b6a35e9874ef87fa90d67bd0dafb52fc5d2b6445`；checksum 文件 SHA-256 为
  `1650f51f76b8f24362aeb6929eb0ebac6166b7e20239d400c085d9bd3b440e78`。
- v0.3.1 修复 Windows 默认 headless 启动链的 Git console child 闪窗，并在正常重复启动时复用健康
  runtime。显式 `--console`、Personal 默认 zero-network、Team opt-in/request-only、schema 与协作语义不变。
- v0.3.0 annotated tag 仍指向 exact `a0a728b1f096650e475a1327d29973f2a1f9e267`；历史 ZIP SHA-256 仍为
  `12a7061227cd2f9137dc2923716523059fbc8b528df8b1c7a8cdd8283d7d2385`。其两个资产未替换，Release 正文顶部
  已增加 Windows 升级警告并链接 v0.3.1。v0.2.0 tag、资产与历史 manifest 同样保持不变。
- 默认安装继续 create-only；`--upgrade-tools` 只处理白名单托管工具并先备份。作者文档、凭据、缓存、
  Git-private state、生成站点和本机 benchmark 不进入发布包。
- 当前展示品牌为 Orrery；`project-orrery` Skill／distribution／CLI、`project_orrery_*` imports、
  `.project-orrery.json`、v1 protocol IDs 与 backup/keyring/cache namespaces 保持稳定。

## 当前 Canonical source

- W8.8 Candidate template parity includes `.codex/hooks.json`, the coordination bridge, translator and Console. A
  fresh source scaffold reproduced all four byte-for-byte, and local Adapter 0.1.1 packaging contains its client and
  translator. The trusted source checkout also passed one real Hook turn with automatic Git-private task binding.
  This is local package evidence, not a public release or default switch.

- protected `origin/main` 的 v0.3.1 产品 source baseline 为 exact `1d9223c...`；本 closeout 合并同时保留
  exact authority revision `1776629...` 的原始提交历史。
- 当前发布组件声明 Core 0.1.20、CLI 0.1.22、Observatory 0.1.20；内部 relation capture schema 2、Graph
  projection schema 2 与 Core API／CLI 顶层 JSON schema 1 不变。Observatory 随包携带固定 `elkjs@0.11.0`
  bundle、EPL-2.0 license、package metadata 与 hash-bound provenance，运行时保持 zero-network。
- Codex、Claude Code 与 DeepSeek Harness Adapter source 保持 0.1.1；Harness JSON 因新增有界 relation `suggest`／`inspect` 请求推进到 0.1.2。各 Adapter 的 runtime evidence 继续不能互相外推，Harness 不获得 confirmation 权限。
- Codex verified evidence 只覆盖记录的 Windows 11 build 26200、`codex-cli 0.148.0-alpha.21`、Adapter/Core/CLI 0.1.0、模型和审批范围。
- DeepSeek verified evidence 只覆盖记录的 rc.8、Windows、Adapter 0.1.0、Core 0.1.0、CLI 0.1.1 wheel、`deepseek-official`／`deepseek-v4-flash` 与生命周期范围。
- Claude Code 2.1.87 只完成 Plugin／Skill 发现与认证前失败关闭；没有成功模型路由。Harness JSON 证明 subprocess JSON 合约，不证明第三方 Agent runtime 兼容。
- Authority Model 1 fixture/evaluator、内部 CLI bundle、migration／restore、root-only projection 与 managed
  Observatory 已进入 v0.3.1 public archive；它们仍不构成稳定公共 domain API 或独立组件发行。
- Broker-only docsite、W1–W7 collaboration、Personal／Team／Maintenance／Graph root-only consumers 已进入
  v0.3.1 Skill template 与 managed-tool inventory；旧项目仍需显式升级/迁移，Team 默认不启用。
- Unified Observatory 的单一连续中文导航、规则帮助、轻量活动任务、关系待确认、全局 stop、Maintenance
  与 pinned-ELK/explicit-legacy Graph 已公开包含在 v0.3.1；完整英文模式、scheduler 与自动删除仍不存在。
- S0 新增未发布 `skills/orrery-dispatch/` source Candidate，只包含 `SKILL.md` 与 `agents/openai.yaml`。它把 ADR-0018 的 authority handoff 投影为 Codex Skill 指令，面向用户称“任务说明版本”；没有 script／asset／reference／service／schema／network，也未进入当前 `project-orrery` Skill、installer、release manifest 或 v0.3.0 范围。
- W8.6 Worktree 在该 source Skill 中优先使用 Core/CLI 的 strict reference notice 与 progressive inspection plan，
  同时保留命令/host capability unavailable 时的手工 fallback。Skill inventory 仍精确为 `SKILL.md` 与
  `agents/openai.yaml`；exact `a46892e...` 已本地 immutable/integration PASS，本机已安装副本、adapter manifest、
  组件版本、installer 与 release manifest 均未改变。
- PO1 在同一 `SKILL.md` 内补充 ADR-0007 PO allocation；仍无新 Skill 文件或发布资产。local integration `8b73f26` 后，两文件已按 SHA-256 一致性校验复制到当前本机 `C:\Users\1\.codex\skills\orrery-dispatch`，但没有进入 release manifest 或公共分发。
- ADR-0031/0032 的 S1 仍是独立、未发布的只读 Codex panel compatibility layer。ADR-0033 的 W8.4 Worktree 已
  实现 provider-neutral event/inbox/focus/lifecycle Core/CLI 与首个 Codex bounded notification translator；Codex
  manifest 仅登记 experimental/source-only capability，Adapter 版本仍为 0.1.1。exact `bf88b34...` 已本地
  immutable validation 与 integration 10/10；仍没有 live host acceptance、公开 support/default 或 release，
  DAG plugin 不拥有该实现。
- v0.3.1 release manifest、tag、ZIP、checksum 与 phase fixture 已同步；Git-private session、cache、凭据与
  生成站点继续排除。U2.3/CI7 的测试路由策略没有因 launcher patch 改变。
- U2.4 exact `00b2eb4...` 已本地整合；其 Observatory adapter 仅省略 graph node set 外的显式 program membership；node set
  内 duplicate／坏 path／未解析 group 继续失败关闭。self-host projection 为 ready 33 nodes/20 edges 且未创建
  W5D placeholder；Core relation/program store、Team/Authority 权限、组件版本和发布契约均未改变。
- U2.5 Phase A clean Candidate `6596a9f...` 已实现 Shell/Graph readiness 解耦和 unchanged restart 的
  Git-private validated cache reuse；它尚未合入当前 integration branch。维护者已授权 Phase B 消费 accepted
  frozen W7.4 exact `fe75fc2...`，但 hydration preview、组件版本、manifest、protected-main/Promotion/publication
  均未发生。
- ADR-0029/W7.5 已获授权但尚未分发。后续 source `orrery-dispatch` 只负责传递完整 classification envelope
  并拒绝遗漏，不拥有分类推断/确认；本地已安装副本、公开 Skill、manifest 与版本均未改变。
- U2.4 revision 3 本地整合内容已将 active retired-session archive 收口为 37 份 bounded
  `worktree.json`；13 份 metadata subtree 和一份 126,892-byte oversized session 原字节保留在分离的
  Git-private extras namespace。当前 self-host Graph 从 7-node/5-edge Core provider 完整投影为 ready
  7 nodes/7 edges，缺失 endpoint 仍是 Unknown，不生成 placeholder 或 relation fact。
- 同一本地整合内容的 root/template 只暴露 `Start Orrery.vbs` 和 `Start Orrery Console.bat`；
  两者共用 Unified supervisor 并在已运行时复用 exact PID/port/instance。旧的模糊 batch、Maintenance-only
  batch 与 root legacy batch 不再是 source/template 公开入口；exact-hash upgrade removal 与 next release
  manifest 仍属于独立 patch-release 任务。

## CI 与推广门

- Fast workflow 为普通 push／PR 提供 `non-promotion-feedback`；Promotion 只接受冻结 candidate ref／exact SHA，并在 Windows／Ubuntu 执行完整 inventory。
- main branch protection 要求 `smoke-test (windows-latest)` 与 `smoke-test (ubuntu-latest)`，strict 且对管理员生效；PR 非必需，force-push 与 deletion 禁止。
- CI5 manifest schema 3 保留 27 个逻辑 shard，并映射为每 OS 十个物理 lane。每个 logical shard 仍在独立 Python 子进程中执行；aggregate 验证 lane receipt、exact SHA、OS、manifest、顺序与每个 final test ID 恰好一次。
- exact `9ee831f` 的 Fast run `33235942078` 与 Promotion run `33235992711` 已通过；Promotion 为 25/25 jobs、Windows／Ubuntu 各 390 tests／27 shards、required checks 双 PASS。十 lane 共 23.9 job-min，测试步骤 14.352 分钟，派生 overhead 约 40%。同一 SHA 随后 fast-forward 到 main，main Fast run `33236225082` 通过。
- CI5 不改变 branch protection、组件版本、发布 manifest、tag、Release 或测试覆盖范围；墙钟时间仍是 queue-dependent advisory 指标。
- CI7 Phase 0 current fingerprint `0eea7f...` 在 source `f41b659...` 上用 fresh one-run lease 完成 Fast 3/3
  与 Checkpoint 4/4 PASS，均 zero rerun；旧 fingerprint 的 Checkpoint failure 保留。此证据不等于 Candidate、
  Promotion 或 public release。
- `807096d...` 的 full-page build 在接受前发现 lightweight Personal/Relation Inbox composition blocker；
  revision 5 已恢复组合，revision 6 已收口同端点 automatic Unknown proposals，revision 7 正在恢复
  Core-only `derived_from` effective authority。维护者已接受修复预览；取得新 fingerprint 证据前，
  `f41b659...` receipts 仍不授权后续 source。
- revision-7 source 已冻结，但 fresh CI7 dry-run 因 unregistered temporary IDs／unmapped inbox 两次在测试加载
  前拒绝；IDs 已折叠，revision 8 只补 precise generic mapping。那两次 refusal 没有创建 release input。
- revision-8 mapping 已消除 unmapped path；真实产品窗口仍因 Fast 25 和一个 Unknown owner timing 拒绝。
  revision 9 保留真实窗口，以一次 focused owner + Brand 2-fast/4-checkpoint 分层收敛成本，不改变 release 门。
- revision-9 unique Fast 20/20 PASS；Checkpoint 因新增 portfolio 未同步 hardcoded list 而 29/30。修 list 后
  Fast 又因 ci-control 41 项拒绝。revision 10 随后撤回新增 examples/list；这些旧 fingerprint 结果不用于 Final RC。
- revision-10 rollback fingerprint 的 Checkpoint 预测允许，Fast 仅因 setup+actual-path deep check 为 10.300s
  拒绝。revision 11 做单项 tier correction，不改变 release authority。
- revision-11 product/mapping exact `74afb989...` 已通过 Fast 19/19 与 Checkpoint 30/30；下一安全动作仅是
  docs evidence commit + exact-SHA final page acceptance。`a2d7737...` 页面现已接受；Phase 1 Final RC 已从
  `88d80df...` 注册并只读返回 162-entry inventory。scope revision 2 正在修复 CLI/Core pin、offline scaffold
  runtime projection 和 release-notes authority path；Candidate/Promotion/public release 尚未开始。

## 兼容与安全边界

- W3.1 Worktree 已实现显式 `worktree freeze-candidate` 与现有 CI7 路由兼容的异步 request/result adapter；
  freeze 路径不运行测试或发布门，状态投影只读 Git-private receipts。它尚未进入组件版本、release manifest、
  installer、默认 runtime 或公开发行物。
- 旧 Skill wrapper 支持整个 0.3.x；最早到 0.4.0 才具备移除评审资格，且版本到达不自动删除。
- `orrery` PyPI 名称存在无关第三方项目；R4/R5 未授权创建同名 distribution/import。任何 alias 必须路由同一 canonical implementation，并在冲突时失败关闭。
- Authority migration/restore 只操作显式 receipt 绑定的项目 manifest；普通 scaffold／tool upgrade 不替已有项目选择模型。
- dynamic docsite 所有模型调用经过 Broker。Provider Key 只存 OS credential store；同用户本机 Broker 不等于秘密隔离。
- Team／relation／maintenance 的 Git-private state 不进入 wheel、Skill ZIP 或 release manifest。中央 Team 不能执行 shell、Agent、merge、apply 或 delete。

## 2026-09-02 Candidate Freeze acknowledged-L2 correction

- 本地 integration 已包含 `01c8d5ebd0697855456f65b1609506b07888a2b5`：Freeze 允许保留完整、当前、非阻塞的
  Authority／Semantic L2 acknowledgement，但 malformed、partial、stale、L3、Direct、Unknown、open／blocking
  finding 和 blocked expansion 继续在 staging／commit 前失败关闭。
- acknowledgement 必须绑定当前 session 的 Workstream、scope revision、member 和 finding fingerprint；peer
  binding revision 不能替代当前 Workstream binding。原任务与 integration 两次 focused owner 均为 8/8 PASS。
- 该事实尚不等于 W8.3 已 Freeze／验证，也不改变 Promotion、main、发布或公开兼容状态。

## 实现证据

- `skills/project-orrery/release-manifest.json`
- `skills/orrery-dispatch/SKILL.md`, `skills/orrery-dispatch/agents/openai.yaml`
- `scripts/package_release.py`, `.github/workflows/release.yml`
- `packages/component-versions.json`, `packages/`
- `adapters/`, `scripts/package_*adapter.py`
- `.github/workflows/fast-validation.yml`, `.github/workflows/validate.yml`
- `scripts/ci/`, `tests/test_ci_validation.py`
- `scripts/docsite/build_unified_observatory.py`, `scripts/docsite/serve_orrery.py`
- `Start Orrery.vbs`, `Start Orrery Console.bat`
- `packages/project-orrery-core/src/project_orrery_core/subprocess_policy.py`
- [Windows launcher console-flash hotfix Validation](../validation/2026-08-31-windows-launcher-console-flash-hotfix.md)
- [U2 Unified Observatory Validation](../validation/2026-08-29-u2-unified-observatory-production-integration.md)
- [U2.1 UX Acceptance Fixes Validation](../validation/2026-08-29-u2-1-unified-observatory-ux-acceptance-fixes.md)
- [U2.2／W7.2 Joint Acceptance](../validation/2026-08-29-u2-2-w7-2-unified-observatory-joint-acceptance.md)
- [U2.3 Navigation & Live Task Visibility](../validation/2026-08-30-u2-3-navigation-live-task-visibility.md)
- [W7.2 Graph Readability Validation](../validation/2026-08-29-w7-2-workstream-graph-readability-progressive-disclosure.md)
- [W7.3 Relation Capture & Confirmation Validation](../validation/2026-08-30-w7-3-workstream-relation-capture-confirmation.md)
- [W3.1 Fast Candidate Freeze and Asynchronous Validation](../validation/2026-09-01-w3-1-fast-candidate-freeze-and-asynchronous-validation.md)
- [CI5 Validation](../validation/2026-08-29-ci5-promotion-throughput-optimization.md)
- [Platform-neutral Plan](../implementation/plans/2026-08-19-platform-neutral-core-and-adapters.md)

## 已知缺口

- 没有 Core／CLI／Observatory 独立公开发行物、多组件 release workflow、manifest v2 或公共支持矩阵。
- SemVer 已由 ADR-0021 固定为 0.3.0，candidate manifest 已在本地中央实现但尚未通过 exact Candidate；
  `released` 仍为 null，Authority/public
  `release_ready` 保持 false。
- Claude 认证后模型路由未完成；其他 Adapter／OS／runtime／模型范围不得继承已有 evidence。
- v0.2.0 archive 在 Windows／Linux 重建尚非 byte-for-byte 一致。
- Unified／Collaboration／Maintenance／Graph／relation inbox 没有默认 consumer 或 public release；真实双机与 scheduler 不受支持。W7.3 只允许本机确认并将 effective relation 交给现有 lifecycle consumer，不提供中央 apply。
- R4 alias、R5 optional default transition 和最早 0.4.0 cleanup review 均未启动。
- `orrery-dispatch` 只在当前本机安装，尚未打包或发布；未来是否进入任何公开版本必须由独立 release Plan/Validation 决定。
- 维护者已明确授权 U2.4 本地整合；exact-hash 旧 launcher migration、protected-main Promotion 与 patch
  publication 仍未发生。公开 v0.3.1 继续包含历史三入口文件与延迟首页行为。
- 当前本地 integrated runtime 仍让 Graph 完整渲染决定全页 ready；U2.5 Phase A 的跨进程 cache 与
  per-consumer readiness 只存在于 `6596a9f...` Worktree。非阻塞 browser hydration 与相关发布证据仍不存在。
- ELK.js vendor asset、license/provenance、package-data mapping 和 failure-to-ledger 已进入未发布本地 source；
  在 final ZIP／runtime／Promotion／publication evidence 完成前不得写成 v0.3.0 已公开包含。
