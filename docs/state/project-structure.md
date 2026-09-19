# 项目结构 State

Updated: 2026-09-07

Governing ADRs: [ADR-0001](../decisions/0001-project-orrery-self-hosting.md), [ADR-0004](../decisions/0004-platform-neutral-core-and-adapter-boundaries.md), [ADR-0007](../decisions/0007-multi-worktree-collaboration-and-branch-fact-scopes.md), [ADR-0008](../decisions/0008-local-first-team-coordination-and-cross-machine-metadata.md), [ADR-0009](../decisions/0009-authority-meta-model-and-semantic-conformance.md), [ADR-0013](../decisions/0013-claude-code-and-deepseek-harness-adapters.md), [ADR-0014](../decisions/0014-dynamic-workstream-succession-contract.md), [ADR-0015](../decisions/0015-orrery-brand-and-compatibility-contract.md), [ADR-0016](../decisions/0016-unified-observatory-shell-and-single-local-entry.md), [ADR-0017](../decisions/0017-workstream-relation-capture-and-confirmation-authority.md), [ADR-0018](../decisions/0018-authority-first-workstream-dispatch.md), [ADR-0019](../decisions/0019-portable-operating-rules-and-authority-route-preflight.md), [ADR-0020](../decisions/0020-workstream-program-and-phase-hierarchy.md), [ADR-0021](../decisions/0021-v0-3-0-release-scope-default-matrix.md), [ADR-0022](../decisions/0022-elkjs-workstream-graph-layout-engine.md), [ADR-0023](../decisions/0023-explicit-legacy-graph-layout-fallback.md), [ADR-0026](../decisions/0026-durable-workstream-history-and-human-readable-relation-decisions.md), [ADR-0027](../decisions/0027-retain-history-without-bulk-ui-and-recover-archived-lineage.md), [ADR-0028](../decisions/0028-shell-first-observatory-and-incremental-graph-cache.md), [ADR-0029](../decisions/0029-explicit-workstream-classification-and-dispatch-registration.md), [ADR-0030](../decisions/0030-fast-candidate-freeze-and-asynchronous-validation.md), [ADR-0031](../decisions/0031-read-only-codex-plugin-surface-for-orrery-conductor.md), [ADR-0033](../decisions/0033-dual-plane-event-driven-orrery-coordination.md)

Additional governing amendment: [ADR-0032](../decisions/0032-codex-right-panel-primary-surface-for-orrery-conductor.md)

Additional coordination decision: [ADR-0034](../decisions/0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md)

## 当前事实

- 当前准入窄修复77a5474已本地整合：retired/released、空expected、非active、clean且仅integration快进的primary进入既有只读peer冲突观察；全部身份/链/实时路径及前后复核保留，generic stale不改current，不授执行权。63纯检查及一个193子进程真实Git正反例通过；当前项目整合再次前进后实际findings为空，未重新维护两退出peer；自身三个路径已释放、Scope90，其余46旧声明保留。同范围L2门仍存在，不是持久L2批准或全部新交付解耦。

- 重启接续：高水位已验签材料复用9108f08已本地整合，恢复后4项整合检查通过；逐次内容/集合/密钥核验与动态权限门保留，不使用mtime或TTL当权限。可见8765 generation165实际reader ready，两来源fresh、Q4与RECORDING-REPAIR均closed/closure valid、pending空。独立修复节点可见，旧8项关闭的3隐藏/5锚点、历史/聚焦保全实测通过；未重放正式关闭事件。冷准备仍有等待，未承诺即时加载或全部协作优化完成。

- 2026-09-18：RECORDING-REPAIR已独立登记，真实操作revision11–14完成绑定、交付、中央Solo技术验收和关闭。旧Q4因无关author_source推进误失效的读回缺口已补，5504ea4本地整合，58项定向/34项整合检查通过；真实只读Q4及RECORDING-REPAIR均closed/valid，旧写context仍拒绝。旧事件/默认订阅保全，新命名来源组合展示；实际Console最终读回待核。源码首次准入和其余协作优化未因此完成。

- 2026-09-18：ADR0064已有交付记录解耦已本地整合927b62a，2ab4357仅补测试隔离。精确历史grant/账本目标通过后，不再依赖无关peer或普通HEAD变动；保留身份/Scope、独立作者撤销、相关证据和原生review条件。92项定向回归及一条真实临时Local验收/关闭/跨进程恢复通过，中央Solo技术自审；新交付和源码完整准入不变，无默认新授权或公开发布。

- 2026-09-16：Q3固定本机角色箱候选f90786f经独立审阅、中央13纯PASS后本地整合32ca286；严格核交付来源再排队，默认预演，无主动通知/验收/关闭。临时原生证据与真实启用分开，当前未在真实项目启用。

- 2026-09-16：E授权接续交付入口4e0f85d已独立审阅并本地整合；新显式resume-local模式组合自身同步、完整prepare和交付读回，普通查询/Hook不新增写入。中央58纯PASS0.629s；Worker临时原生正例与最终纯证据分层。真实项目启用/正式E交付记录及验收未执行，见2026-09-16-e-authorized-operation-sync Validation。

- 2026-09-16：SMALL-CHANGE首段aaa59f2已本地整合，current状态跳过冗余sync但保留完整prepare及额外implementation关系门；独立源码审阅、中央28纯PASS，原生临时258子进程证据分层保留。未实现跨操作准入证明复用，不宣称完整快通道或正式验收。

- 16df906已本地整合：正式记录prepare消费真实collector的有效专用peer观察，保留旧Unknown和不授执行权标记，自己/primary/作者/冲突门保持。独立审阅与中央55纯测试通过，实际registry11签发尚待核。

- 2026-09-15：ADR-0057封存父项观察5579e8d已本地整合。完整历史身份/基点及跨身份catalog用于只读冲突比较，缺证据仍Unknown、不授执行权；独立复审及中央60纯测试通过。旧原生证据不外推最终catalog分支，真实Graph准入尚待核。

- 2026-09-15：E的只读peer冲突观察修复19113a4已本地整合。仅integration前进且身份/参与链有效的primary可供原冲突采集，不授予其执行权；真实变化继续Unknown，Direct/L3保持。中央46纯测试PASS及Worker最小原生195子进程场景已核；真实C/Q4准入待核。见[定向验收](../validation/2026-09-15-peer-conflict-observation.md)。

- 最新候选推进至 `3a0a56f3e0d0920eae006f1eed280b69f6f3e8ea`：新增projection_git_cache仅在一次Observatory provider调用显式启用，默认CLI/guard、status/diff/mutation和退出后的manifest复核不缓存，512项/2MiB上限，不创建持久事实库。原120秒服务上限未改，真实generation19及后续20已发布；未合流root。下条a7db77a是其历史预览基础。

- 2026-09-07 Worktree Candidate：原W7.4/1192的 `a7db77a23c96dbb028d08c259fa3b41ddbf9ddc1` 已有v2身份基础、Core planning_context与Graph/Personal共享快照预览；代码未进入root integration/main。数据仍只读消费真实v1/live/native，0个真实v2新登记；未迁移/回收，W7.5脏成果不变。预览范围/证据与剩余项见[夜间审阅](../validation/2026-09-05-durable-task-retention-and-resumption.md#夜间预览技术审阅2026-09-07)。以下未标注该Candidate的描述仍指原集成基线或注明日期的历史，不表示预览已发布。

- W8.8 infrastructure completion is not a consumer-ready claim. Current Personal does not consistently fold
  auxiliary participation or reconcile integrated lifecycle facts; W8.4-W8.8 classification is incomplete; the
  Maintenance page/API state is discrepant; Relation Inbox and Team remain unaccepted. These are one bounded
  usability program, not evidence for five new peer Workstreams.

- The current Graph can project registered Workstreams independently of folded auxiliary sessions, but it does not
  yet model one host conversation taking sequential roles or participating in multiple Workstreams. Proposed
  ADR-0037/Draft Design treat conversations, roles, worktrees and Workstreams as separate identities; no new binding
  or Graph behavior is implemented yet.

- W8.8 current Candidate source makes the single Console supervise bounded Graph and Codex coordination components.
  Fresh Graph generation 6 contains W8.1-W8.8 primary nodes and folds W8.1-INT/W8.2-INT/W8.2-G1/W8.2-G2; Desktop
  event delivery uses trusted project Hooks because a second App Server writer is rejected. A trusted real W8.8
  turn proved automatic Local-only binding from existing Git-private Workstream identity and bounded lifecycle inbox
  delivery without prompt/transcript persistence.

- 单一 Git 仓库根为 `D:\coding warehouse\project-orrery`；protected `origin/main` 已包含 docs-only SC1 exact `a9369dd`，产品 source baseline 为 `9ee831f`。
- 项目作者权威根为 `AGENTS.md` 与 `docs/`；`.project-orrery.json` 选择 `authority_status: integrated` 和 `authority_model_version: 1`。
- ADR-0018 已将任务分发改为 authority-first：创建 Workstream 或追加实质范围前，中央协调者先提交 ADR／Design／Plan scope amendment／Pending Validation；任务消息只引用 exact SHA 和路径。U2.3、W7.3、CI7 与 v0.3.0 Phase 0 已按此流程登记/修订；旧 transcript 只保留为非权威 provenance。
- 当前公开 v0.2.0 的发布源仍是 `skills/project-orrery/`。tag／ZIP／checksum／release manifest 指向历史发布提交 `20fc95b`，不随 main 上的实验源码改变。
- `skills/orrery-dispatch/` 是 S0 独立两文件 source Candidate；它与安装／迁移／审计用的 `skills/project-orrery/` 分开，也不是未来独立 S1 Conductor repository。
- ADR-0031 已授权 S1 在独立 `orrery-conductor` repository 中实现只读 Codex plugin/MCP UI 兼容层。当前只有
  Project Orrery authority；外部 repository、实现、安装和 Release 尚未产生，live Graph binding 等待 accepted
  U2.5 delivery envelope。
- S1 独立 repository 保留 clean Phase A `4e44d27...` 与 right-panel `3ac32ec...`；inline conversation UI 与
  Browser Panel 均因不够原生被维护者拒绝。任务现长期暂停，等待受支持的 Codex native sidebar/toolbar
  extension point；没有 live U2.5 binding、原生兼容、发布或 Release。
- ADR-0033 已接受 Product/Decision 与 Execution Coordination 双平面、focus-safe 事件收件箱、provider-neutral
  task/worktree 绑定和有界 control snapshot。W8.4 Worktree 已在 Project Orrery owner 下实现 strict
  coordination envelope、Git-common-private CAS inbox、focus lease、Execution-first lifecycle 与 Codex bounded
  notification translator；final exact `bf88b34...` 已完成 immutable/integration 10/10，但尚无 live desktop
  deployment 或发布，且该方向与只读 S1 DAG plugin 无依赖。operational cutover 已从
  exact `7e1be0a...` 创建两个无产品 scope 的隔离 Codex role sessions；两者确认职责后保持 idle，旧中央已按
  `dc21ef7...` 改名为可恢复、未归档的历史任务。
- W8.4 的历史 Freeze glob blocker 已由 revisions 37–39 收口：Git-private scope 现在登记两个 exact fixture
  path，单次 rebind 后 scope revision 3／`local_work_allowed=true`，development checks 全 PASS。两个 W8.4
  preservation/recovery stash 均保留。最终 portability Candidate `bf88b34...` 已 immutable 10/10 并完成本地
  integration 10/10；Core/CLI/Codex translator 仍为 fixture-compatible/unreleased，非 live desktop deployment。
- W8.5 Worktree 已在 revision-43 exact-set confirmation 后实现 provider-neutral compact control snapshot 与
  bounded JSON CLI inspection。它只消费调用方显式提供的 current facts，使用 attention-first 稳定分页并将
  missing/stale evidence 保持为 Unknown；exact `c3c7ec5...` 已 immutable/integration 10/10，并通过 495-ID
  contract、compile、diff 与 clean-tree。它不是 main、release 或 live task 能力。
- W8.6 Worktree 在 revision-46 唯一 exact-set confirmation 后新增 Core reference transport module、两个 bounded
  JSON CLI action，并只修改 source `orrery-dispatch` Skill。notice 只携带 identity、committed revisions、authority
  paths、execution/Local-only return/boundary tokens；inspection 默认有界且逐级升级。exact `a46892e...` 已
  immutable/integration 10/10；仍不是 live host task、已安装 Skill、main 或 release 能力。
- W8.7 Pilot 010 final exact `8413f5f...` 已本地验证和整合。唯一 cold-start P/R 的质量均为 0/1 且 access
  audit 均 contaminated，因此 role-aware treatment 依冻结门为 `not-adopted`；没有 retry、resume/Integrator
  pair 或 AGENTS/template 修改。该结果是完成评测后的拒绝结论，不是未完成实现。
- 当前 self-host 的两个同路径 Codex saved projects 是 Local-only 部署选择：项目级 1M 配置用于 Product/Decision，
  实现项目用于调度与 Worker。它们不是两个 Git 仓库，也不创建 Workstream 关系或公共产品默认。
- ADR-0034 已接受显式 Git-private worktree participation：operational role、primary Workstream 与 parent-bound
  auxiliary 不再靠标题/分支推断。W8.3 Worktree 已实现 strict Core event/CAS、CLI、scope scanner、Personal
  声明投影和 Graph auxiliary folding。当前 self-host Git-private store 有且仅有两个 operational role 与一个
  已折叠 auxiliary 的三条 current revision-1 participation chains；W8.2 primary、W8.2-INT auxiliary 和两个
  operational role 的 session/currentness 均已由协调修复并通过只读检查，原三条目标 Unknown 已消失。W8.3
  scope revision 2 只确认四条 W8.1 authority overlap 和两条 W8.2 semantic overlap；没有 Direct/L3/Unknown、
  exclusive resource、活动 peer expected write、身份推断、peer 产品写入或 Canonical 声明。
- W8.3 single-pass parent-currentness correction exact `aef91335e70e0a5e559d8db93866082e9fb42a84` 已进入本地
  integration branch。它以一次有界 worktree inventory 和每 peer 一次 status capture 取代递归全量扫描，只允许
  当前 refresh target 的已验证实际 Git identity 作为同事务 provisional parent；整合树 exact 9/9、changed-owner
  compile、canonical schema Git-blob SHA-256、`git diff --check` 与 clean-tree 均 PASS。W8.2 尚未因此完成
  refresh、Freeze、validation 或 integration。
- W8.2 Graph currentness/primary visibility exact `c789d106ba7d0a995704b297d0858a90243e70c0` 已完成 immutable
  30/30 和本地 integration 30/30。当前实现包含 manifest drift reconciliation、current attention admission、
  auxiliary folding、same-delivery manifest scan serialization 与 owned activation close 回收；CI registry contract
  与 diff/clean-tree 门通过。该事实不等于 main、Promotion、release、closure 或 cleanup，两个 preservation stash
  继续保留。
- PO1 在不增加文件角色或号码服务的前提下，把 decision proposal/number allocation 边界投影进 dispatch Skill，并在 repository gate 检查当前树 numeric ADR 唯一性；它不扫描或锁定 peer Candidate 编号。
- 当前本机 Codex home 有一份从 local integration `8b73f26` 复制的 `orrery-dispatch` 两文件安装；该外部本机副本不属于 Git tree 或发布资产。
- 未发布的平台中立源码位于 `packages/project-orrery-{core,cli,observatory}/`。A4/U2.3/W7.3 local integrated Candidate 声明 Core 0.1.19、CLI 0.1.22、Observatory 0.1.19。Core API 为 1，组件总状态为 `unreleased`。
- 薄平台层位于 `adapters/{codex,harness-json,claude-code,deepseek-harness}/`；Harness JSON 0.1.2 同时提供 A4 inspect/route 与 W7.3 有界 relation suggest/inspect/decision 请求，其余 Adapter 为 0.1.1，均 `experimental`／`unreleased`。Adapter 不拥有 canonical 作者模板、State、ADR、route semantics 或 Authority 规则。
- 自托管观测台位于根 `scripts/docsite/`。本地 integrated Candidate 只保留 `Start Orrery.vbs`（隐藏控制台）与 `Start Orrery Console.bat`（单控制台）两个根启动入口、统一静态 builder 与单 loopback supervisor；Personal／Team／Maintenance／Workstream Graph 保持受管 consumer。
- ADR-0016／ADR-0025 的生产 Unified Shell 已在本地 integrated Candidate 实现：一个用户可见 listener／URL／导航壳，Broker／Coordinator 等内部 capability 由 supervisor 隐藏管理；legacy whole-shell rollback 改为内部 `serve_orrery.py --legacy`，不再作为第三个根启动文件。公开 v0.3.1 仍未切换到这组 U2.4 bytes。
- ADR-0028 已把 U2.5 注册为独立后续边界。Phase A clean `6596a9f...` 位于
  `codex/u2-5-shell-first-graph-cache` 独立 worktree，实现 Shell-first/cache 基础设施且未修改 W7.4-owned
  Graph presentation；当前 integration branch 未包含该产品。维护者已授权 Phase B 精确导入 accepted frozen
  W7.4 `fe75fc2...` 后继续，预览前仍无自动测试权限。
- ADR-0029 已接受显式 Workstream 分类与 dispatch 登记：当前 provider 42 nodes 中 33 无 series、35 无
  program/phase、27 两者皆无；strict history 37 records 中 29 无 series、30 无 program/phase。W7.5 尚未
  创建任务或写分类事件，现有缺口继续诚实显示为未登记且不得从名称/lineage推断。
- ADR-0030 已接受 fast Candidate freeze：实现任务在短结构检查/commit 后可停止为 validation-pending，耗时
  exact-SHA validation 独立运行。W3.1 Worktree 已实现 `freeze-candidate`、Git-private freeze/validation receipt、
  exact-SHA async request/result 与 Personal/Graph/Maintenance 只读状态投影；该实现尚未进入 Canonical 或公开
  release。worktree removal 仍由 W6/W6.2 独立持有，validated 不等于 closed 或 cleanup-eligible。
- U2.1 integrated Candidate 修复首轮体验：中文 app 导航、全页 stop、历史 Maintenance 证据降级和 W7.1 legacy/archive graph 显示；它没有创建 relation root、赋予 archive 执行权或放宽 Quick Remove 当前资格。
- W7.2.3 integrated Candidate 只重构 Observatory Graph presentation：从左到右的确定性 rank、固定可读节点、按 connected component 对齐的工程图路线、按链双向展开／收起、三 lens 真实端点、画布内 inspector 与移动 relation ledger。关系由实线／虚线／复合线和固定视觉尺寸箭头表达，不在线路上覆盖文字；画布支持锚点式 `Ctrl + 滚轮` 缩放。rank 通道为 88px，独立链只保留 44px 分组空隙；全站滚动条使用深浅主题适配。Core relation schema／facts、W7.1 archive 证据与执行边界未改。
- U2.2 integrated Candidate 把 app 入口和作者文档树组合进一个连续 sidebar/scroll rail，并把 Maintenance 改为 header refresh、四类筛选、8 行分页、折叠技术详情与仅 eligible 行可见的安全删除入口。它只改变展示和有界浏览器状态，不复制或改变 Core eligibility／preflight／authorization／receipt，也没有执行删除。
- U2.3 local integrated Candidate 的 Personal active-task projection 只读取共享 Git worktree registry、Git-common-private bounded session JSON 和 Maintenance cache；公开 HTML/JSON 隐藏本机完整路径与原始 finding，缺失／损坏／cache stale 的已登记任务保持身份可见并标为待刷新。Git-private 数据仍不进入作者文档、发布包或远程同步。
- W7.1 integrated Candidate 只为 relation 已引用且 live endpoint 缺失的 Workstream 读取有界 Git-common-private retired-session archive，恢复 closed/offline/current/superseded 轴；archive 不进入 active tip、apply/undo、Review Ready 或执行面。
- W7.4 accepted frozen `fe75fc2...` 已保存 37 个历史身份、移除 bulk history UI，并恢复 11 条可验证 archived
  lineage；full/compact 预览均为零重叠。它仍是 validation-pending Candidate，不是 Canonical、closed 或
  cleanup-ready。
- 当前 integration line 已由唯一 integrator 加入 strict `workstream-history-index-v1.json` schema bootstrap；它区分 `closed-workstream` 与未闭合的 `retired-session`，禁止任意 display/classification/reference 字段。W7.4 `fe75fc2...` 已消费该基线并实现 writer/consumer，但异步验证仍 Pending。
- W1–W7 协作源码已经进入 main：Git-private Workstream session、Scope/finding、review/integration/cleanup、Personal／Team projection、workspace maintenance、LAN discovery／manual Host switch、stacked lineage、relation event/graph、apply/undo/recovery contract 和只读 Graph consumer 均存在。
- W7.3 Candidate 已实现 ADR-0017 relation capture：versioned append-only Git-common-private proposal／confirmation／role／series store，exact same-project ancestry `derived_from` 自动写入，四类 gate `depends_on`、Integrator-only `absorbs`、Personal／Team human integrator CAS，以及 CLI／Harness suggest/inspect/decision 边界。Agent、session、remote central request 与旧 revision 均不能确认；旧 v1 无 gate 关系保持 Unknown。
- 当前 self-host 已显式登记 Authority A、CI、Unified U 系列，并保留 A4→A3、CI7→CI6 为待确认修复建议；没有从名称前缀推断或回写 effective 历史。另有真实 `W7.3-integration-acceptance` linked worktree 从 exact W7.3 implementation commit 自动形成 `derived_from`，对 CI6 的 integration gate 仍是非阻塞 proposal。
- 当前 Git-private capture 还保留四个同端点的 open automatic Unknown lineage proposals，来自 Phase 0
  task-base 历史变化；它们不是四个语义决定。scope revision 6 已获维护者授权，只通过 append-only
  `superseded` 事件保留一个 current proposal，不删除历史或自动确认关系。
- revision-6 self-host repair 已给三个旧 automatic Unknown proposals 追加 `superseded`，当前 pending 为一个
  Unknown lineage 加三个 distinct dependencies。现有 Core/UI 仍错误暴露 human Accept/gate 给
  `derived_from`；revision 7 Worktree correction 已恢复 Core-only mechanical authority，页面获维护者确认，
  source 已冻结并在 `74afb989...` 取得 Fast 19/19、Checkpoint 30/30；最终 docs-SHA `a2d7737...` 页面已接受。
- Graph projection 使用显式 program／phase／series metadata 组织任务，但 membership 绝不创建 relation、gate、closure 或 ownership。一个共享 semantic projection 同时供本地固定 `elkjs@0.11.0` 与显式手动 legacy engine 消费；ELK 是默认只读布局，失败时先显示同事实 ledger，不静默 fallback。comparison 保持默认关闭，冲突 lens 只消费有证据的确认冲突事实。
- W7.4 Worktree Candidate 现在消费 integrator-owned strict `workstream-history-index-v1` schema。对 37 份 bounded
  archive 的重新计算得到 6 条 `closed-workstream` 与 31 条 `retired-session`；后者保留 12 implementing、
  18 validating、1 review-ready 的最后观察 lifecycle/runtime，而不再伪装为 closed。先前错误生成的 37 条
  `closed-workstream-summary` bytes 仍原位保留且不参与 projection；修复只向独立 `strict-records/` 追加 37 条
  strict records，并写入 hash-bound repair receipt。原 archive、branch、commit、relation/capture/series history
  与 evidence 未改写或删除。
- 同一 Candidate 已移除完整历史目录、bulk controls、identity-only cards 和目录入口。Graph 只投影具备原生
  语义、明确系列或经精确归档 lineage 校验的历史任务。37 条归档中 14 条声明 current lineage，11 条通过端点、
  OID、Git 祖先和无环校验恢复为只读 `derived_from`；3 条目标归档缺失／不唯一而保持无边。历史节点永久只读且
  不进入 tip、gate、Review Ready 或执行面。Core 也为
  relation proposal 生成确定性中文问题／原因／接受与拒绝后果／证据边界；Unknown `derived_from` 仍无 Accept。
  ELK 只对没有跨组语义边的 series 保留 compound；触及跨组边的 series 在同一 component 层展示，避免外层边
  引用内层叶子 port。历史端点不再从显式 series adjacency 中删除；真实浏览器默认 lens 显示恢复的归档链和
  显式系列线，且不再提供 bulk history 入口。ELK 为 ready。这些事实仅属于当前 Worktree
  preview；该完整关系基线随后取得维护者接受，但尚无自动测试证据。
- 维护者已接受完整关系图为默认基线；revision 5 仅增加同画布 compact-history projection。完整模式仍保留全部
  已验证归档 lineage、series 和 pending 输入；compact 以 maximal connected historical subgraph 生成纯展示摘要，
  保护 current／attention／Unknown／dependency／conflict／selected／一跳上下文，并保留真实 entry/exit 边。
  当前 Git-private U2.4/U2.5 输入使浏览器完整图增量成为 25 nodes／18 routes，但已接受的 23 nodes／15 routes
  逐项保持为子集；compact 为 15 nodes／8 routes／3 summaries，展开一组为 23／16／2，最终恢复完整默认且 ELK ready。
  full compound 顶层已由 ELK box 合成独立分量边界，避免 rectpacking 外框遗漏 nested-series 叶子伸展范围；
  最终 SVG render postcondition 对全部可见节点矩形做 pairwise intersection，非零时禁止标记 ELK ready。真实
  full 25／18 与 compact 15／8／3 均为 0 overlap pairs。
  生命周期与组织分类保持独立：真实 provider 42 nodes 中 33 无 series、35 无 program/phase、27 两者皆无；
  strict history 37 records 中分别 29／30 未登记。当前 full 可见 25 nodes 的只读诊断为 17／21／14，未登记卡片
  明示“组织分类未登记”；未按编号、名称、视觉顺序或 lineage 推断，也未写 membership／series event。
- CI5 将 27 个逻辑 Promotion shard 映射为每 OS 十个物理 lane；Fast 与 Promotion 分离，required check 名称保持不变。exact `9ee831f` 已通过 25-job 双平台 Promotion 并进入 main。
- 当前展示品牌为 Orrery。`project-orrery`、`project_orrery`、`.project-orrery.json`、v1 schema／receipt／hash domain 和 v0.2.0 资产继续作为稳定技术或历史标识。
- 非权威研究控制面位于 `experiments/context-routing/`；大型原始运行根为 `D:\coding warehouse\project-orrery-benchmark`，不属于 Git 仓库或发布包。

## Worktree 与事实作用域

- 一个 Workstream 使用一个独立 branch＋linked worktree／clone；主 worktree只用于唯一整合。linked worktree 共享 Git object store 和 refs，但拥有独立 HEAD、index 与工作目录。
- 当前本地整合阶段在 `.project-orrery.json` 显式选择 `refs/heads/codex/u1-u2-integration-baseline`，避免仍以旧 local `main` 计算 scope/merge base。该覆盖只属于本地 integration line；任何 protected-main/Promotion 候选必须先恢复 `refs/heads/main` 并重新绑定 exact SHA。
- `V0.3.0-final-rc` 已从 exact `88d80df...` 注册到独立 `codex/v0-3-0-final-rc` branch/worktree；scope revision 1
  仅完成只读 archive inventory 后停写。中央任务说明 revision 2 提交并由该 Workstream 刷新 scope 前，不能
  写产品、运行测试或把 Candidate/Worktree 状态称为 public release。
- release-input 产品提交已由唯一整合者选择性落到中央 `ef145180...`，没有合并任务分支的旧全局入口文档。
  任务分支和中央分支都保留；后续必须非破坏地汇合并由唯一整合者收口 State/PROGRESS/HANDOFF。
- Canonical／Candidate／Worktree／Local-only／Unknown 必须分别表达。Candidate HEAD 被 main 包含不自动产生 review package、closure record 或作者 Validation。
- Workstream session、review、closure、maintenance 与 relation transaction 存在 Git-private 区域；它们是协调证据，不进入作者文档或发布资产，也不能替代 State／ADR／Validation。
- 本机旧 session 的 lifecycle 可能落后于 Git ancestry。maintenance 在缺少 current closure／review／Validation 时必须保护目标；不得凭目录前缀、年龄或 branch 已进入 main 自动删除。
- `git worktree remove`、local branch delete、remote branch delete 和 ordinary-directory removal 是四种独立动作。当前产品只在本机人类确认后支持严格合格的 remove-worktree；branch 不随之删除。
- 2026-08-29 的 SC1 本机维护已归档并移除 W5D、CI4、R1、R2、R3、W6 六个 clean／closed worktree，只删除目录并保留全部 branch／commit。清理后为七个 registered worktree；并发创建的 `github-front-door-redesign` 及其余活动／待收口任务不在本轮范围。

## 结构与安全边界

- Core 持有 schema、manifest／兼容判断、Authority evaluator 与 canonical 作者模板；CLI 组合 Core 与 Observatory；Observatory 只负责派生投影。
- `orrery-operating-rules-v1` 的唯一 machine-readable owner 位于 Core `data/`，Skill `references/` 是 exact bytes 投影；CLI 收集仓库证据，Harness/Skill/Observatory 只消费，不成为第二个 evaluator 或 route owner。
- Skill project-template 是 canonical 作者模板的兼容投影；测试要求内容一致。旧 Skill 脚本是薄 wrapper，单独分发时回退冻结 v0.2 实现。
- Codex／Claude／DeepSeek Adapter 当前只声明 caller-provided attach；没有平台声明 launch／rebind／message。Adapter guard 不能阻止绕过 Adapter 的任意宿主写入。
- Team Mode 默认关闭；Personal 默认 zero-network。Team 只能同步版本化元数据，不能上传 Prompt／回答／transcript、源码正文、未 push diff 或成员凭据。
- W7B transaction 只写 Git-private confirmation／journal／receipt／compensation；真实 self-host 尚未执行 relation apply。Graph 只读，不提供 apply／undo／close／delete 按钮。
- Workspace Maintenance Phase 0–2 已实现；Phase 3 自动 worktree removal 和 Phase 4 OS scheduler 尚未实现。没有后台默认删除、daemon 或远程执行。
- authority-first 当前是作者流程硬边界；自动 Git-private dispatch receipt、CLI acknowledgment 和首次写入阻断尚未实现，不能把人工遵守写成宿主级强制执行。
- fast Candidate freeze 在 W3.1 Worktree 已有显式 CLI 命令与异步 receipt adapter，但没有 scheduler、默认
  consumer 或中央自动执行。冻结不等于 validated、closed、integrated 或 cleanup-eligible；验证 PASS 仍须
  独立 closure/integration 证据才能进入清理资格。

## 实现证据

- `.project-orrery.json`
- `packages/component-versions.json`
- `packages/project-orrery-core/`
- `packages/project-orrery-cli/`
- `packages/project-orrery-observatory/`
- `adapters/`
- `skills/project-orrery/`
- `skills/orrery-dispatch/`
- `scripts/docsite/`
- `scripts/ci/`, `.github/workflows/fast-validation.yml`, `.github/workflows/validate.yml`
- `tests/`
- [U2 Unified Observatory Validation](../validation/2026-08-29-u2-unified-observatory-production-integration.md)
- [U2.1 UX Acceptance Fixes Validation](../validation/2026-08-29-u2-1-unified-observatory-ux-acceptance-fixes.md)
- [U2.2／W7.2 Joint Acceptance](../validation/2026-08-29-u2-2-w7-2-unified-observatory-joint-acceptance.md)
- [U2.3 Navigation & Live Task Visibility](../validation/2026-08-30-u2-3-navigation-live-task-visibility.md)
- [W3.1 Fast Candidate Freeze and Asynchronous Validation](../validation/2026-09-01-w3-1-fast-candidate-freeze-and-asynchronous-validation.md)
- [W7.1 Archived Session Relation Projection](../validation/2026-08-29-w7-1-archived-session-relation-projection.md)
- [W7.2 Graph Readability](../validation/2026-08-29-w7-2-workstream-graph-readability-progressive-disclosure.md)
- [W7.3 Relation Capture & Confirmation](../validation/2026-08-30-w7-3-workstream-relation-capture-confirmation.md)
- [W7D Validation](../validation/2026-08-28-w7d-w7-integration-candidate.md)
- [CI5 Validation](../validation/2026-08-29-ci5-promotion-throughput-optimization.md)

## 已知缺口

- Core／CLI／Observatory 尚无独立公开发行物、多组件 release pipeline 或 manifest v2。
- 默认 docsite／Skill template 尚未启用 Unified Observatory 或 Personal／Team／Maintenance／Graph；公开 v0.2.0 不包含这些能力。
- 没有真实双机 LAN、自动 Coordinator 选主、云 relay、多设备迁移或远程 shell／Agent／merge／delete。
- W7 relation store 没有 self-host native apply 记录；旧 session 到 post-main closure 的兼容收口仍需保守人工流程。
- ADR-0018 的自动 dispatch receipt、scope revision CAS、Adapter acknowledgment evidence 和 first-write enforcement 尚未实现。
- S0 Skill 仅在当前本机安装、未发布，也没有任务状态聚合、scheduler、relation confirmation 或执行权限。
- W7.3 focused Candidate `44ea200` 已进入本地中央合流；CI7 current fingerprint `0eea7f...` 在 source
  `f41b659...` 上取得唯一 Fast 3/3 与 Checkpoint 4/4 PASS，均为 evidence-eligible、zero rerun。两份 exact
  vendored ELK bundle 仍保持同一 SHA-256，只有两条路径级 `-whitespace`。exact-SHA 最终整页验收、non-main
  Windows／Ubuntu Promotion 与 main／public／default 尚未发生。当前 self-host 三条 `depends_on` 仍只是待人工
  确认 proposal；没有把它们宣称为 effective dependency。
- workspace maintenance 没有自动 removal 或 OS scheduler；关闭应用后不会定时执行。
- 当前 integrated U2.4 runtime 仍用全页 startup gate；U2.5 Phase A cache/input currentness/per-consumer
  readiness 只在 `6596a9f...` Worktree preview 有机械证据，browser hydration 尚未实现或验证。
- 已有 accepted frozen W7.4 history/archived-lineage Candidate `fe75fc2...`，但其异步 validation、中央整合、
  closure 与 cleanup authorization 均未完成。该 Candidate 的 strict-history repair 计数为 37 archive、37 valid、
  0 excluded、6 closed、31 retired；
  旧错误索引 37 份 bytes 的 aggregate SHA-256 `9ee7925d...` 在修复前后不变。最新 loopback 预览继续显示
  11 条恢复归档 lineage，ELK ready 且 bulk history UI 已移除；完整关系默认基线与同画布 compact-history
  projection 均只保留其冻结 Candidate／preview 事实。在后续异步验收前未运行
  unittest、Fast、Checkpoint、Candidate 或 Promotion。history snapshot 仅提供 later W6 可消费的 readiness contract，
  不改变现有 cleanup eligibility。
- Claude Code 尚未完成认证后的真实模型路由；DeepSeek 与 Codex evidence 只覆盖各自记录的精确 runtime 范围。
- 自动 R1 脱敏导出器、跨平台 byte-for-byte archive 与 Brownfield Adoption 研究／Plan 均未实现。
