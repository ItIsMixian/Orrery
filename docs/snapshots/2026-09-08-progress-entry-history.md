# PROGRESS.md 历史归档

Date: 2026-09-08

这是入口精简前的完整历史副本，不是当前指令或运行事实。最新控制信息请读[当前进度](../PROGRESS.md)和[当前交接](../HANDOFF.md)。旧相对链接已按归档位置调整；未删除历史内容。

---

# 当前进度

Updated: 2026-09-07

## 当前阶段

K3缺失契约已按ADR-0047准备为完整独立writer/归约/隔离验证范围，排在Graph稳定候选后的实施槽，可与Q2并行；当前尚未派发K3。协调台及活动Graph/Q2已在Codex侧置顶（仅UI整理，不唤醒模型）。

EXCL隔离候选f0c8f84已本地收录并补CLI总入口/可选依赖声明，轻量接线检查通过，真实启用仍unsupported/default-off、平台/发布验证未完成。空闲实施槽已由Q2原W8.4接替，协调台报告Scope6允许，Graph继续整页替换。K3契约由中央准备，不重做接口调查。

维护者要求默认工作界面完整对齐持续演化预览，旧UI入口归档但事实保留，特别保留聚焦；ADR-0046与整页替换范围已准备，原W7.4复用3af3ae0底层候选重做默认页面，不再只补旧面板。EXCL服务写入面独立，继续原任务。

Q2/K3的8文件接口核对已返回：Q2现有入箱积木可复用但真实投递状态未齐，K3多范围反馈writer尚不存在。中央已明确分离两者状态、共享不可变引用和统一共享文件owner，继续准备契约/完整派发；目前未声称新产品任务已开工。

Q2/K3已由中央安排按接口就绪并行，而非等待B整包：先一次有界核对现有事件/交付/验收入口，中央冻结共享契约和写入归属后完整派发。此时未启动Q2/K3产品写入，原Graph/EXCL继续各自交付。[安排](../implementation/plans/2026-09-08-q2-k3-parallel-delivery.md)。

EXCL正式schema资源e169e3e已由中央bootstrap并完成结构自检，原Worker可在移除所有schema草案/资源写入后续接完整非独占实现。不存在真实权限授予，隔离功能测试仍Pending；Graph继续原真实来源切片。

重启后已获用户明确恢复：两工作树及W7.4六文件dirty均在，EXCL clean。按原完整授权接续，必要登记检查串行；不新建工作树、不重做设计，不把暂停前测试或PID当当前证据。

用户明确暂停全部推进以重启释放内存；自动跟进PAUSED，两个Worker及协调台已收到停工通知，保留dirty不做强制clean/清理。只有用户明确恢复后才定向核对现场和接续，不因下方旧实施状态自动唤醒。

独占授权后续已进入明确的隔离实现安排（ADR-0045）：原EXCL任务复用，JSON+本机确认+受控apply+恢复/负面测试一次交付，实际项目默认关闭。schema仍整合者bootstrap，Graph写入面独立；尚无新产品完成声明。

当前主线：恢复条件候选d0363b2已交付，进入一次完整授权的真实来源→Graph联调切片；两组历史交付映射已准备，未知/提议强度保留。原Worker在外部locked恢复树继续，不再等待EXCL设计（该设计交付已收口）。

最新：恢复登记与未知peer处理已完成，协调台报告Scope2允许并续接原W7.4，owner确认宿主任务正在运行；等待其最终测试和clean候选，随后继续真实source/Graph接线。EXCL设计文档交付已中央收口，不再作为待处理交接或Graph前置；未来安全机制未批准实施。

EXCL-DESIGN设计交付已中央收口：三文件候选收录，当前选择既有bootstrap分工；未来独占授权平台仍Proposed，未开始产品实现。恢复任务Unknown已定位为该新设计树缺session，协调台获828078b授权如实登记三文件写集后复核，不忽略Unknown。

恢复成果已落到外部locked工作树w7-4-20260908，snapshot四文件校验一致；待原任务受支持重绑定/登记与最终验证。当前18个有效linked登记中无integrated/closed session，closure目录/清理队列无可用条目，未删除工作树。旧预览服务已停止，自动跟进保持暂停。

当前实施暂停：1192目录被宿主清理期间变空；已找到Codex startup-cleanup快照0bfb7bb4，原Worker新模块/测试可见，尚未验证完整或恢复。先保护恢复现场，不继续派发/创建工作树。见[事故证据](../validation/2026-09-08-codex-worktree-cleanup-incident.md)。

维护者授权新增独立设计任务：按[独占资源授权设计Plan](../implementation/plans/2026-09-07-exclusive-resource-ownership-design.md)准备完整安全方案与Pending矩阵，与原Graph实现分离；仅文档，尚未改变Core授权。

中央小改完成：ADR-0044及Dispatch Design/仓库和本机Skill已统一按完整交付授权、实质变化才修订。当前Worker不因此重开或扩大范围；Core独占检查原样，未来授权机制改造未实施。[验证](../validation/2026-09-07-outcome-scoped-dispatch.md)。

最新修订7：schema由唯一整合者bootstrap26e3b821完成自检，原Worker只读导入、移除独占schema写入后按四路径恢复。之前Scope35 L3未豁免，必须新目标门允许才写。契约fixture与真实源接线仍未完成。

当前修订5：允许原43871一次必要运行更新，原W7.4顺序实施ADR-0043只读交付条件Core/schema/fixture；新契约不替换执行门。A已clean、B核对已收到；完成后owner续接真实来源适配与关系恢复，不在纯fixture处宣称体验完成。

当前续接修订4：原W7.4修正已有关系字段显示与relation-only执行准入；协调台只读准备阶段交付契约，owner接续正式化。修订3已定位映射/投影缺口，尚无完整关系补全；不再单独邀请用户接受稀疏图。

最新：维护者未接受43871首段执行图，原因是关系信息不足、不能理解推进，已授权[修订3](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md)补全。先由原协调台有界核对证据与断点，再由owner正式续接最小产品范围；不再以本轮标签修正视为阶段验收通过。

最新首段停点：1192 clean Candidate `664eb43028f9b98631159e6324c470eeb2318bb7`已完成两项标签返工技术审阅，可供43871阶段体验；未合流、人工接受/UI suite仍Pending。全局计划、真实阶段AND/阻塞及完整演化仍是未完成项，最终以真实运行达到预览标准为准。[审阅依据](../validation/2026-09-07-task-model-graph-and-coordination.md)。下方记录保留先前安排。

2026-09-07首段产品安排：[启动修订2](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md)授权原W7.4的K1a只读数据整理与K2真实Graph接线，当前结果仍Pending。现有ADR-0038/0039/0022等只读边界沿用，团队权限/多线持久schema等待独立决定，不把全局手工图当调度权威。收到新候选并技术审阅后才到人工体验点。

2026-09-07最新启动：备份完成后，维护者授权[任务模型/Graph计划K0有界准备](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md)。本段只读映射与首段范围建议，不是产品实现；优先复用原协调台/W7.4，禁止重扫与新增helper。需以实际派发回执区分发送和完成。

2026-09-07最新方案写作：[任务模型、Graph与低打扰协调](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md)已形成Draft实施安排，包含团队身份/共享决定/冲突协商、复用清单和并行约束；[产品验证](../validation/2026-09-07-task-model-graph-and-coordination.md)仍Pending。当前没有新派发、产品写入或Git提交，不能把下列早期运行证据当成本轮刚核验的现场。

2026-09-07文档补充：维护者授权整理[任务模型、图形体验与低打扰协调共识](../design/task-model-and-execution-experience.md)，并把[ER图及源资产](../design/task-model-er.md)纳入仓库阅读索引。仅Draft设计输入和局部文档检查完成，未Git提交/派发，未改变产品实现或执行权限；下面夜间运行信息仍为原阶段证据，不是本次重新核验的现场。

2026-09-07夜间可验收预览已准备：候选 `3a0a56f3e0d0920eae006f1eed280b69f6f3e8ea` 已完成有界技术审阅；最终fresh waiting-for-user经原120秒门正常发布为generation24，采集至发布约95.096秒。主owner独立HTTP/DOM确认两页同源50身份，Personal自动显示等待确认、Graph关联任务等待人工确认且两图layout-ready。普通CLI/guard与manifest不启用缓存，未丢来源或放宽超时。用户体验与更广产品/自动验证尚未接受或完成。

夜间预览代码仍在原W7.4/1192候选分支，未合流root/main或发布。[Personal](http://127.0.0.1:43871/#personal-observatory)与[Graph](http://127.0.0.1:43871/#workstream-relation-graph)消费同源已发布快照；50观察身份含37已有历史，0新版v2真实登记，10工作包关联1个实际任务。暖态Personal约0.6秒；后台不是瞬时更新，期间显示上次快照。可见页面自动跟随、过期提示与详情失效已有受控观察。见[夜间技术审阅与剩余验收](../validation/2026-09-05-durable-task-retention-and-resumption.md#夜间预览技术审阅2026-09-07)。

当前停点是交付候选预览、等待维护者体验，不是整个持久任务计划已完成。主协调台仍为 `01a06ef1-b5dd-7280-b922-4790dd453b3e`，产品owner仍为本轮唯一整合者；仅按[修订8](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md#2026-09-07-启动修订8可见页面跟随版本与本任务交付登记)收尾原W7.4运行登记，实际revision以本机记录为准。W7.5 dirty、原fe75fc候选继续保护。自动suite/坏源与冷态覆盖、真实历史恢复/迁移、E/Q4一般化登记收尾、通知闭环、集成与发布仍Pending；不默认继续扩大夜间范围。

W8.8 final exact `c55cd23...` 已完成本地 validation、trusted current-host acceptance 与 integration：Graph
generation 6 fresh/ready，W8.1-W8.8 primary 可见，四个 INT/G1/G2 auxiliary folded；Console-managed Hook
helper、source/install/package parity、21 focused tests 与 final correction owner 1/1 均 PASS。维护者已授权
exact hash-bound Hook trust，普通真实 turn 证明自动 Local-only binding 和有界 lifecycle inbox 可用。

上述证据只关闭 W8.8 implementation，不关闭产品可用性。维护者在当前页面拒绝 Personal 的 stale/duplicate
auxiliary task 状态、Relation Inbox 的机器化卡片文案和 Maintenance 长时间等待/空状态；Team 尚无用户验收。
[2026-09-04 consumer usability audit](../snapshots/2026-09-04-current-consumer-usability-audit.md) 将 1–5 固定为当前
优先门，并把完整执行/并行 Graph lens 作为 HANDOFF 第 6 项后续。

维护者已指令立即开始。Gate 1 复用既有 W7.5，不创建新任务家族：当前任务说明只授权一个 primary
Workstream 完成 classification audit/proposal 与真实 Personal 预览；W7.4 `fe75fc2...` 尚待异步验证，因此
preview 前不跑测试，preview 后也不得自动 apply、Phase B 或 integration。

高优先级后续已记录为 Proposed ADR-0037／Draft Design：角色职责保持分离，但不强制用户拆分会话；同一
Workstream 内的低风险高带宽反馈可直达 Worker；Graph 只记录独立可调度/验收的 Workstream，不按聊天数量
建节点；单会话只能在用户明确确认后正式化当前需求、定位为中央或创建/调度其他任务。尚未分配实现任务。

Internal Coordination Efficiency 的 W8.1–W8.7 已完成本地 immutable validation 与 integration。W8.2 exact
`c789d106...` 为 Candidate/integration 30/30；W8.4 event/focus-safe lifecycle、W8.5 compact control snapshot 与
W8.6 reference-only/progressive inspection 分别以 exact `bf88b34...`、`c3c7ec5...`、`a46892e...` 完成
Candidate/integration 10/10。W8.7 final exact `8413f5f...` 已验证并整合；Pilot 010 因 cold-start P/R 质量均
0/1 且审计 contaminated，按冻结门结束为 `not-adopted`，未运行后续 pair 或重试。无 push/main/Promotion/
release/cleanup；W8.4 仍是 fixture-compatible，不冒充 live desktop deployment。

Orrery v0.3.1 已于 2026-09-01 公开发布；protected `main`、annotated tag 与 Release source 均绑定 exact
`1d9223cb07b94674b58471e0c19addf748b16221`。Promotion run `33465321477` 与 tag workflow
`33465760947` 全绿，远端 ZIP/checksum 哈希已复核。v0.3.0 tag 与资产保持 immutable，其 Release 正文已将
Windows 用户引导到 v0.3.1。当前 closeout merge 正在把 exact authority revision `1776629...` 与已发布产品
历史共同纳入 Canonical main；不产生新的产品版本或资产。

U2.5 clean child `f28cf6d...` 与 W3.1 clean child `2296853...` 已完成中央整合。最终 exact
`dc21ef74a8f2b4b479ba40f810ad880eeade1b04` 的 Promotion run `33679714896`、Windows/Ubuntu required
checks 全绿，同 SHA 已进入 protected `main`；没有 tag、Release 或 asset 变化。

维护者已接受 W7.4 最终 full/compact 零重叠预览，并确认组织分类仍是独立缺口。ADR-0029/W7.5 已批准：
当前 provider 42 个节点中 33 无 series、35 无 program/phase、27 两者皆无；W7.5 将以显式证据和人工确认
校准历史分类，并要求未来 dispatch 登记分类或明确缺省原因，禁止名称/编号/lineage 推断。

维护者拒绝多分钟同任务 closeout。ADR-0030 已接受：预览接受后先在 `<30s` 目标内执行零测试的结构化
Candidate Freeze，使实现任务停在 `候选已冻结／验证待执行`；耗时验证对 exact SHA 异步运行，PASS/FAIL、
closure 与 worktree cleanup 保持独立。W7.4 已以 exact `fe75fc2...` 完成首次手工 freeze 并保持 validation
 Pending。W3.1 已登记；首轮 L3 schema gate 由唯一整合者以 exact `c142f32...` 的严格两-schema bootstrap 解除，
 现可在原任务继续自动化实现。

维护者已接受 ADR-0033 双平面与 ADR-0034 worktree participation。W8.1-W8.6 已依次完成 binding、显式
operational/primary/auxiliary participation、Graph currentness、event inbox/focus-safe lifecycle、compact snapshot
和 reference-only/progressive inspection，并全部本地验证/整合。W8.7 已完成 Pilot 010 的有界评测与拒绝收口；
该线路始终与只读 S1 DAG plugin 无关。

| 线路 | 当前状态 | 下一安全动作 |
|---|---|---|
| Release／工具链 | v0.3.1 Latest Release 已验证并发布；Windows launcher 闪窗与健康 runtime 复用缺陷关闭，v0.3.0 历史资产未替换 | 仅完成本次 docs closeout；后续通用 release 简化必须另立 Plan |
| Authority Meta Model | 模型 1、Core evaluator、内部 CLI claims、root-only opt-in projection 与本地 release-candidate gate 已进入 Canonical source；默认 production consumer、稳定公共 API 与公开模型 1 release 尚未发生 | 单独审阅 managed consumer switch／rollback，再由维护者选择真实 SemVer 与 candidate manifest |
| 多 Workstream 协作 | W1–W7 Canonical 基线与 ADR-0017 不变；W7.3 relation capture、program/phase/series projection、pinned ELK 与显式 legacy 后手已进入本地中央 Candidate，Phase 0 exact page 已接受 | Final RC 只消费当前 child receipts；不手工重跑 feature suites |
| 内部协调效率 | W8.1-W8.8 implementation/component evidence 已本地 validated/integrated；当前 Personal/Relation/Maintenance/长期角色端到端体验未获维护者接受 | 先完成 consumer audit gates 1–5；不把 component PASS 外推为可用，也不继续增建 helper |
| 自适应会话路由（高优先级） | Proposed ADR-0037 与 Draft Design 已登记；Solo/Adaptive/Coordinated、任务内直连 Worker 和 conversation-independent Graph 尚未实现 | 维护者审阅开放问题并接受/修订 ADR；之后再建立独立 Plan，不在 W8.8 追加范围 |
| Consumer usability（阻塞可用性） | Personal 状态/辅助折叠、Relation Inbox 文案、Maintenance 刷新体验均未通过；Team 未验收；W7.5 Phase A 已获准 | 先由唯一 W7.5 生成 classification/Personal 预览并停下；其余 gate 1–5 顺序收口，执行/并行 lens 留在第 6 项 |
| Unified Observatory | U2.5 Phase A clean `6596a9f...` 已完成 Shell/cache 基础设施；W7.4 accepted frozen `fe75fc2...` 可作为 Phase B 精确依赖 | 在原 U2.5 任务导入依赖并生成异步 Graph hydration self-host preview；接受前不跑自动测试 |
| Context routing 研究 | C1 Oracle v0.2 controls 保持通过；Pilot 010 仅运行 cold-start P/R 后以 `not-adopted` 结束 | 保留 raw/manifest/Oracle 证据；不得补跑 Pilot 010 的 resume/Integrator 或重试来改写结论 |
| 平台与 Adapter | Codex 精确范围和 DeepSeek rc.8 精确范围已有 runtime evidence；Claude 仍在认证前失败关闭；全部 Adapter 均未独立发布 | Claude 只在认证可用且另行授权时继续；其余工作转向发行设计或新的精确 runtime matrix |
| 文档治理 | D1 已冻结只读 finding contract、规则 registry 与 synthetic fixture；当前没有 `docs audit` 产品入口 | 维护者另行决定是否启动 D2 scanner／CLI；不自动改写 Markdown 或启用长度硬门 |

## 当前结论

- v0.3.1 exact `1d9223c...` 的六个 closure IDs 6/6、双根 deterministic package、installed-project
  start→reuse→stop、双平台 Promotion、tag workflow 与远端资产复核全部 PASS；发布链完成且没有重试 unchanged
  SHA、运行 full local suite 或使用 Computer Use。
- CI5 exact SHA `9ee831f` 已完成 Fast 与 Promotion：Promotion run `33235992711` 为 25/25 jobs PASS，Windows／Ubuntu 均聚合 390 tests／27 logical shards；同一 SHA 已进入受保护 `main`。十 lane 合计 23.9 job-min，测试步骤 14.352 分钟，派生 overhead 约 40%，达到冻结目标。
- self-host branch protection 继续要求 `smoke-test (windows-latest)` 与 `smoke-test (ubuntu-latest)`，并对管理员生效。普通 `main` push 只运行 Fast，不重复 Promotion。
- Authority M2 的 `candidate_ready` 不等于 `release_ready`；公开 v0.2.0 manifest 仍不声明模型 1。
- 协作源码已经 Canonical，但真实 self-host relation store 仍缺正式 native event／closure；Graph 的 legacy session 投影与产品能力不能混写。
- 当前 display brand 为 Orrery；`project-orrery` Skill／distribution／CLI／schema／协议与 v0.2.0 资产继续作为稳定技术或历史标识保留。
- Broker-only docsite 统一模型入口，但同一 OS 用户下的本机 Broker 只提供路由、缓存和预算门，不构成 Provider Key 进程隔离。
- `codex/u1-u2-integration-baseline` 曾在联合 feature merge `0eaad30` 吸收 W7.2.3 `30d44ff` 与 U2.2 `70e6ac9`；该历史节点组件为 Core 0.1.17、CLI 0.1.21、Observatory 0.1.16。联合 Fast 38/38 与真实 1440/390px 浏览器验收通过；44 项 Checkpoint 在既有 Maintenance fixture 上达到固定 90 秒预算，未冒充通过。它仍只作为后续中央 Candidate 的历史 child evidence。
- ADR-0018 已接受 authority-first Workstream dispatch：U2.3 已按两次任务说明版本完成并本地集成，W7.3 也已确认其 scope revision；自动 receipt／first-write enforcement 尚未实现。
- ADR-0033 已接受 Product/Decision 与 Execution Coordination 的职责、上下文和通知隔离；普通 dispatch 不持续
  polling，task detail 按 summary→turn→command→full history 渐进展开。W8.1-W8.6 已提供 binding、participation、
  event/focus-safe inbox、snapshot 与 reference-only/progressive inspection 的本地实现和验证；仍无 live desktop
  deployment、非 Codex Adapter、public/default 或 release 事实。
- ADR-0022 已接受 ELK.js 作为 Workstream Graph 唯一正常 layout/routing engine；它不改变现有 Orrery 前端或
  事实选择。GX2 provenance、W7.3 clean Candidate 与中央接线已完成，维护者接受的产品方向保持不变；
  公开 release/default 仍未发生。
- ADR-0023 保留 frozen、manual、visibly-labelled legacy engine 并禁止静默回退；W7.3 focused closeout 与
  中央 current fingerprint Fast/Checkpoint 已完成，最终整页接受由 v0.3.0 Phase 0 单独持有。
- S0 `orrery-dispatch` 两文件 source 与 PO enforcement 已进入本地 integration line并安装到当前本机 Codex home；标准 Skill 校验、generic routing 与本地门通过。它未发布，也不是 S1 Conductor 或宿主级 first-write enforcement。
- PO1 source Candidate `93ddfb7` 已进入本地 integration line：dispatch Skill 强制非整合任务使用 `PO-DEC-*`，repository gate 拒绝同树重复正式 ADR 编号；A4 已规范化为 ADR-0019。
- A4/U2.3 在合入 W7.3 前的 local integration 为 Core 0.1.18、CLI 0.1.22、Observatory 0.1.18、Harness JSON 0.1.2；其 Fast 84/84、Checkpoint 89/89、Unified/Personal 25/25 和 390px Browser 回执作为 child evidence 保留，仍不等于 public/default/release。
- 当前发布组件为 Core 0.1.20、CLI 0.1.22、Observatory 0.1.20、Harness JSON 0.1.2。W7.3 `44ea200` 与
  CI7 `111f4ab` 已合流；current fingerprint `0eea7f...` 在 `f41b659...` 上一次 Fast 3/3、一次 Checkpoint
  4/4 PASS，均 evidence-eligible、zero rerun。旧 fingerprint 的 Checkpoint failure 保留。
- `V0.3.0-final-rc` 已从任务说明版本 `88d80df...` 注册到独立 Sol-medium worktree。scope revision 1 只读
  inventory 返回 162 条、path-list SHA-256 `26d65705...`，且在任何产品写入／测试前发现 CLI→Core pin、
  offline scaffold runtime projection 与 release-notes path 三个 blocker。中央 scope revision 2 已授权精确
  修复面；public manifest、ZIP、push、main、tag、asset 与 Release 仍未发生。
- REL4 的三个产品提交已选择性落到中央任务说明 `17bb70b...` 之后；中央 product baseline 为
  `ef145180...`，包含 0.3.0 candidate manifest、162-entry exact-Git builder、自包含 runtime/template 和三份
  发布指南。任务分支旧 `56f4aca...` 的重复构建／offline probe 不能作为中央 exact-SHA evidence。CI7 已在
  测试加载前拒绝 Fast 75／Checkpoint 81；Candidate、Promotion 与 publication 仍 Pending。

## 活动计划与待办

- [x] [U2.5 + W3.1 Central Integration and Main Push](../implementation/plans/2026-09-02-u2-5-w3-1-integration-and-main.md)：exact `dc21ef7...` 的 Promotion `33679714896` 与 required Windows/Ubuntu checks 全绿，同 SHA 已进入 protected `main`；无 tag/Release/assets 变化。
- [ ] [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)：
  operational cutover 与 W8.1 validation 已完成；W8.2 dirty implementation 保留，等待 ADR-0034/W8.3 显式
  participation 后 Freeze。W8.4 event/lifecycle、control snapshot 和 role-aware context 仍是后续必做主线。
- [ ] [S1 Orrery Conductor Codex Plugin Surface](../implementation/plans/2026-09-02-s1-orrery-conductor-codex-plugin-surface.md)：长期暂停；clean `4e44d27...`/`3ac32ec...` 保留，等待未来官方 native sidebar/toolbar 扩展点和新的维护者授权，不继续 client/live binding/测试或发布。
- [x] [W3.1 Fast Candidate Freeze and Asynchronous Validation](../implementation/plans/2026-09-01-w3-1-fast-candidate-freeze-and-asynchronous-validation.md)：clean child `2296853...` 已完成并随 central exact `dc21ef7...` 通过 Promotion、进入 protected `main`。
- [ ] [W7.5 Workstream Classification Calibration](../implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md)：已批准，等待 accepted clean W7.4 exact Candidate 后分发；先做只读分类审计和人类可理解预览，确认前不写分类事件或运行自动测试。
- [x] [U2.5 Shell-first Graph Activation and Incremental Cache](../implementation/plans/2026-09-01-u2-5-shell-first-graph-activation-and-cache.md)：clean child `f28cf6d...` 已完成 runtime receipt，并随 central exact `dc21ef7...` 通过 Promotion、进入 protected `main`。
- [ ] [W7.4 Workstream History and Relation Decision UX](../implementation/plans/2026-09-01-w7-4-workstream-history-and-relation-decision-ux.md)：accepted preview 已冻结为 clean exact `fe75fc2...`，状态为 validation-pending；未整合、闭合或授权清理。
- [x] [U2.4 Immediate Launcher Readiness](../implementation/plans/2026-08-31-u2-4-immediate-launcher-readiness.md)：
  exact `00b2eb4...` 已进入当前本地 integration branch，包含即时 starting page、归档边界恢复和两个明确
  Windows 启动入口；产品树与 Candidate 一致，未重跑 unittest。protected main、Promotion 与发布未发生；
  closed-task 完整历史仍由 W7.4 持有。
- [x] [v0.3.1 Windows 启动器紧急发布](../implementation/plans/2026-08-31-v0-3-1-launcher-hotfix-release.md)：
  exact `1d9223c...` 的 package/runtime、Promotion、main/tag/Release、远端哈希复核与 v0.3.0 warning 已完成；
  旧失败 SHA/run 均保留且未重试。
- [x] [Windows 启动器闪窗热修](../implementation/plans/2026-08-31-windows-launcher-console-flash-hotfix.md)：
  Worktree Candidate `8f60fac...`／product `06a277d...` 已通过 focused tests 与 Windows 机械 smoke；中央整合和
  patch publication 由 v0.3.1 Release Plan 持有。
- [x] [Orrery v0.3.0 Final RC and Promotion](../implementation/plans/2026-08-30-v0-3-0-release-candidate-and-promotion.md)：旧三次 FAIL 保留；exact `a0a728b...` Promotion、main Fast、annotated tag、tag workflow、GitHub Release 与远端资产哈希全部 PASS。
- [x] [GX1 Fireworks Tech Graph Evaluation](../implementation/plans/2026-08-30-gx1-fireworks-graph-skill-evaluation.md)：隔离 Candidate `f5fd5af` 得分 8/12；仅接受为 W7.3 设计/几何辅助和选择性重写输入，不采纳第三方 runtime。
- [x] [GX2 ELK Layout Engine Evaluation](../implementation/plans/2026-08-30-gx2-elk-layout-engine-evaluation.md)：维护者接受 ELK 0.11.0、W phase small multiples、typed stubs、独立 context 与现有 Orrery 视觉方向用于产品接线；不等于产品/测试/Release PASS。
- [x] [PO1 Decision Allocation Enforcement](../implementation/plans/2026-08-30-po-decision-allocation-enforcement.md)：dispatch Skill、duplicate-number gate 与 A4→ADR-0019 中央规范化均已完成。
- [x] [S0 Orrery Dispatch Skill](../implementation/plans/2026-08-30-s0-orrery-dispatch-skill.md)：两文件 source Candidate 与 PO enforcement 已本地集成，并只安装到当前本机 Codex home；未进入发布包，S1 Conductor 仍是独立后续事项。
- [ ] [Authority-first Workstream Dispatch](../implementation/plans/2026-08-30-authority-first-workstream-dispatch.md)：人工 authority-before-dispatch 契约生效；先完成 U2.3／W7.3 exact-SHA acknowledgment，再另立自动 receipt／first-write enforcement 产品阶段。
- [x] [U2.3 Navigation & Live Task Visibility](../implementation/plans/2026-08-30-u2-3-navigation-live-task-visibility.md)：导航/help、轻量全活动任务、“问文档”说明和中央移动复验已完成并本地集成；Promotion/public/default 仍未发生。
- [x] [W7.3 Workstream Relation Capture](../implementation/plans/2026-08-29-w7-3-workstream-relation-capture.md)：clean `44ea200`、中央 merge `ae90974`、pinned ELK inventory、focused/browser 与 current central Fast/Checkpoint 已完成；最终全页 acceptance 转由 v0.3.0 Phase 0 持有。
- [x] [CI7 Validation Routing Precision & Total-Cost Diagnostics](../implementation/plans/2026-08-29-ci7-validation-routing-precision-and-cost-diagnostics.md)：clean `111f4ab` 与中央 current fingerprint fresh Fast 3/3、Checkpoint 4/4 已完成；旧 refusal/failure 均保留，Promotion 仍由 Final RC 持有。
- [ ] [U2.2／W7.2 联合验收](../validation/2026-08-29-u2-2-w7-2-unified-observatory-joint-acceptance.md)：本地联合 Candidate 已就绪；等待维护者真实体验，之后再决定 exact-SHA Promotion。
- [ ] [Authority Meta Model Plan](../implementation/plans/2026-08-21-authority-meta-model-conformance-and-extraction.md)：production consumer 与真实 release 选择仍未完成。
- [ ] [U2.1 Unified Observatory UX Acceptance](../implementation/plans/2026-08-29-u2-1-unified-observatory-ux-acceptance-fixes.md)：基础体验返工已进入联合 Candidate；W7.2/U2.2 后的维护者复验、public/default transition 与 Release 尚未完成。
- [ ] [多 Workstream 协作 Plan](../implementation/plans/2026-08-19-multi-worktree-collaboration-protocol.md)：Phase 5 self-host／发布未完成；真实多机、云 relay 与自动选主也不在当前支持范围。
- [ ] [Workspace Maintenance Plan](../implementation/plans/2026-08-27-workspace-maintenance-and-scheduled-cleanup.md)：Phase 0–2 已进入 Canonical source；Phase 3 自动 worktree removal、Phase 4 scheduler 与 Phase 5 显式所有权临时目录生命周期均未开始。W6.2 仅预留且被 W7.4 完整历史验收硬阻塞，没有任务或 worktree。
- [ ] [Context-routing State](../state/context-routing-research.md)：C2／Pilot 010 尚未获批。
- [ ] [平台 Plan](../implementation/plans/2026-08-19-platform-neutral-core-and-adapters.md)：Claude 成功认证／模型路由和所有组件独立发行仍未完成。
- [ ] [文档治理 Plan](../implementation/plans/2026-08-21-document-governance-and-audit.md)：D2 scanner／CLI 尚未批准。
- [ ] [Rename／Compatibility Plan](../implementation/plans/2026-08-28-orrery-rename-and-compatibility.md)：R3 已完成；R4 alias contract 与 R5 optional default transition 尚未启动。
- [ ] 跨平台 byte-for-byte archive 一致性、benchmark R1 自动脱敏导出与 Brownfield Adoption 研究继续延期。

## 最近完成

- [U2.1 Unified Observatory UX Acceptance Fixes](../validation/2026-08-29-u2-1-unified-observatory-ux-acceptance-fixes.md)：单一中文导航、Maintenance历史兼容与Quick Remove可发现性、W7.1真实Graph、Host发现说明、全局关闭服务及Windows stale-PID恢复完成；clean Fast 38/38、Checkpoint 44/44和浏览器验收通过。
- [U2 Unified Observatory Production Integration](../validation/2026-08-29-u2-unified-observatory-production-integration.md)：真实单 URL shell、headless/debug launcher、consumer registry、安全/lifecycle 与桌面/移动浏览器验收完成，现进入本地整合体验。
- [W7.1 Archived Session Relation Projection](../validation/2026-08-29-w7-1-archived-session-relation-projection.md)：有界只读 archive resolver 恢复 W5D closed/offline/current/superseded 轴，不产生执行权。
- [SC1 Closed Worktree Removal](../validation/2026-08-29-sc1-closed-worktree-removal.md)：归档并移除六个 clean／closed worktree，只删除目录且保留 branch／commit；并发创建的无关 worktree 未触碰。
- [CI5 Promotion Throughput Optimization](../validation/2026-08-29-ci5-promotion-throughput-optimization.md)：`9ee831f` 的 Fast、25-job Promotion、双平台 required checks 与 main fast-forward 已完成。
- [CI4 opaque CLI token reliability](../validation/2026-08-29-ci4-opaque-cli-token-argument-reliability.md)：`a4b0ed3` Fast 2/2、Promotion 59/59 双平台通过并进入 main。
- [R3 Orrery brand-only closeout](../validation/2026-08-28-r3-orrery-brand-only-closeout.md)：当前展示面收口为 Orrery，稳定技术 ID 与历史资产保持不变。
- [W7D W7 Integration Candidate](../validation/2026-08-28-w7d-w7-integration-candidate.md)：W7 relation execution 与只读 Graph 经 exact-SHA 双平台门进入后续 Canonical main。
- [CI3 Fast dependency fix](../validation/2026-08-28-ci3-fast-validation-dependency-fix.md)：fresh-runner discovery／aggregate dependency 顺序已由后续 verified SHA 覆盖。

完整演化见 [DEVLOG](../DEVLOG.md)，逐次可复现证据见 [Validation](../validation/README.md)。

## 风险与阻塞

- linked worktree 提供独立 HEAD／index／目录，但没有 OS 级路径沙箱；越界写入仍依赖 guard、工作目录纪律和审查。
- 本机旧 Workstream session 缺少统一的 post-main closure 证据；在 closure／review 不完整时，maintenance 必须继续失败关闭，而不能仅凭 branch 已进入 main 自动删除。
- W7B 的 apply／undo 只在隔离 Git fixture 验证；self-host 真实项目没有 apply 记录，Graph 没有执行按钮，中央 Team 没有执行权。
- v0.2.0 ZIP checksum 有效，但同一 tag 的 Windows／Linux 重建尚非 byte-for-byte 一致。
- 仓库外原始研究证据没有自动 R1 脱敏导出器或异地备份；不得批量复制进 Git。

## 下一里程碑

1. 使用新的 Product/Decision 与 Execution Coordination 入口；ADR-0033 产品实现仍需维护者另行分配 task code/repository owner。
2. S1 只完成 ADR-0032 的 right-panel 修正版 preview；它与内部协调效率产品实现继续保持无依赖。
3. W7.4 exact Candidate 的异步验证、W7.5 分类校准与 W6.2 cleanup 保持各自独立门，不并入当前两任务。
4. 后续发布 U2.4/U2.5 或精简通用发布流程时另立任务；alias、scheduler 与独立组件发行继续延期。

