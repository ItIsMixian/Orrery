# 测试覆盖 State

Updated: 2026-09-07

## 当前验证体系

- 修订9候选3a0a56f：单次受控实读约75.9秒、原服务deadline内自然发布约81秒；主owner独立API观察后续generation20/ready、两页actual_tasks逐值相同50身份。缓存默认不启用/作用域退出、只读白名单及mutation未改由源码审阅支持；线程/异常/容量等分支未跑suite，不外推全覆盖。旧167秒诊断时服务并行，不能把差值当严格benchmark。

- 2026-09-07 Worktree Candidate a7db77a：B身份基础有分阶段focused证据；C/E及返工只运行授权的静态/语法/parity、真实HTTP和浏览器检查，没有suite/Hosted。主owner独立核对两页同源50身份/37既有历史/0 v2，源码修复不丢合法.lock身份及旧详情失效；暖态约0.6秒的Worker记录与后台约100–122秒必须分开。坏源/冷态/取消/隐私等完整自动覆盖、人工接受和root整合仍Pending，见[夜间审阅](../validation/2026-09-05-durable-task-retention-and-resumption.md#夜间预览技术审阅2026-09-07)。下面schema-only条目是root集成范围，不否认1192后续候选实现。

- 2026-09-06唯一整合者schema-only提交 `85da0e1...` 新增workstream-history-index-v2严格事件资源：Draft2020-12自检及4正/17负内存样例PASS，旧v1未改。没有新增正式CI test ID或修改registry；Core存储/CAS实现与完整持久接续验证仍Pending，见[本段Validation](../validation/2026-09-06-w7-4-durable-identity-core.md)。

- A 2026-09-04 bounded live inspection returned Personal in 1,704 ms (19 rows), relations in 15 ms (18 proposals)
  and Maintenance in 1,195 ms (`ready`, cache current, background refresh running, one contract error). Maintainer
  screenshots still show incorrect/stale Personal semantics, rejected relation-card readability and approximately
  twenty seconds of Maintenance waiting/empty UX. Endpoint response evidence therefore does not close consumer
  usability; Team remains unvalidated.

- W8.8 focused surface passed 21 tests in 189.935 seconds: single-pass participation/legacy projection,
  timeout-degraded Graph delivery, launcher/helper ownership, Hook CAS/focus/privacy, template parity and binding
  contracts. Fresh self-host generation 6 and source install/package checks pass. The explicit Hook trust gate and
  one ordinary real W8.8 turn also pass; automatic binding produced bounded lifecycle events, omitted sensitive
  payloads and caused zero Orrery model calls. Final correction exact `c55cd23...` passed its immutable owner 1/1,
  compile, three-copy byte parity, repository gates and clean local integration.

- W8.7 final no-model closeout 复跑既有两个 `ContextRoutingOracleV02Tests` owner IDs，2/2 PASS（50.280 秒）；
  static validator 通过 Oracle v0.2／Pilot 010 controls、nested Git、Scope/event/proxy/formal/R0 合成链和
  Codex 0.153.0 handshake，并明确 `model_calls=0`。affected compile、支持的 inventory（495 IDs／27 shards／
  10 lanes／94 Fast／106 Checkpoint）、P 76/76 与 R 73/73 raw seal 及 `git diff --check` 全部 PASS。旧
  `--json` argparse exit 2 仍保留为历史事实；没有新增 test ID、重跑 pair 或修改 runner/Oracle/control。

- W8.6 将 reference-only notice strict shape/committed revision/privacy、initial/resume、monitor=false、progressive
  default/named/full-history/Unknown/zero-action 与两个 bounded CLI action 折叠进原十个
  `PlatformSessionBindingTests` IDs；Candidate/integration 10/10 PASS（1.498／1.579 秒）。affected compile、source
  Skill quick validation、exact 495-ID/27-shard/10-lane contract 与 `git diff --check` PASS。

- W8.5 将 deterministic compact projection、4/8-task size、9-task stable pagination/attention counts、missing/
  duplicate binding、stale→Unknown、privacy、zero-action 与 bounded CLI assertions 折叠进既有十个
  `PlatformSessionBindingTests` IDs；Candidate/integration 均 10/10 PASS（1.060／1.143 秒），affected compile、
  495-ID/27-shard/10-lane contract 与 `git diff --check` PASS。不宣称 live platform compatibility 或 release。

- W8.3 Worktree 已新增 8 个 participation owner tests，覆盖 strict schema/cross-field、deterministic hash、
  append-only CAS、CLI dry-run、zero-network、operational currentness、auxiliary lifecycle/parent 和只读 folding；
  三个既有 Collaboration/Relation/Personal 精确回归与两个 Graph provider 精确回归通过。它们属于 development
  evidence，不是 immutable-SHA Validation。revision-24 将 schema parity 修正为以 committed Git blob bytes
  （SHA-256 `eac91a6a...559`）为 canonical，并独立证明 checkout 差异至多为 CRLF/LF；schema/product/loader/
  event contract 与 `.gitattributes` 均不改变。它的语义 surface 仍仅为 exact 13 IDs、affected-test compile 和
  canonical blob hash，`git diff --check` 仅作 hygiene。revision-18 self-host preflight 另以 exact authority path／semantic
  validation surface、三条 source Candidate ancestor、零 active expected write 和 3/3 current participation
  store 证明六条且仅六条 L2；唯一 confirming refresh 在 scope revision 2 将六条全部 acknowledge，保持
  current/active/local-work-allowed。W3.1 acknowledged-L2 Freeze correction `01c8d5ebd0697855456f65b1609506b07888a2b5`
  已由唯一 integration line 独立取得 `tests.test_candidate_freeze` 8/8（207.214 秒）、changed-owner compile 与
  `git diff --check` PASS；该门仍不构成 Canonical、release 或 peer 产品写入证据。
- W8.3 single-pass correction Candidate `aef91335e70e0a5e559d8db93866082e9fb42a84` 的 immutable receipt 记录
  exact 9/9 PASS、Candidate unchanged、zero retry。相同 9 IDs 在本地 integration tree 重放为 9/9 PASS
  （231.439 秒），并通过 affected-owner compile、canonical participation schema Git-blob SHA-256
  `eac91a6a5a9462aad4e99d6085be96bcd94aaf9fd837e2f8d585f830471eb559`、`git diff --check` 与 clean-tree。
  regression 折叠在既有 test method 内，unittest method inventory 不因本次修正扩张。当前 integration tree 尚未
  导入 W8.2 combined branch 上的 CI7 registry correction，因此此处不宣称 registry parity；这些证据不替代
  W8.2 的新 Freeze/immutable validation，也不证明 W8.4、Promotion 或 release。
- W8.2 revision-33 Candidate `c789d106ba7d0a995704b297d0858a90243e70c0` 的 exact owner surface 在 immutable
  checkout 30/30 PASS（48.371 秒），相同两模块在 integration tree 30/30 PASS（50.473 秒）；CI registry
  contract、`git diff --check` 与 clean-tree 均 PASS。既有 drift test 同时保留 8 秒 readiness、provider-run/
  generation/currentness 断言并增加 same-delivery manifest scan 不并发的检查，没有新增 test ID。
- W8.4 Worktree 将 event/inbox/focus/lifecycle 与 Codex translator 断言折叠进既有
  `PlatformSessionBindingTests` 10 个 owner IDs，development run 10/10 PASS；affected compile、Draft 2020-12
  schema self-check、CLI help、canonical schema Git-blob hash、`git diff --check` 均 PASS。unittest inventory 保持
  495 unique IDs／27 shards／10 lanes。immutable Candidate validation 与 live host acceptance 仍 Pending；角色化
  文档入口在新 context Pilot 通过前不得修改当前 `AGENTS.md` mandatory chain。
- W8.4 post-recovery development surface 再次取得既有 owner IDs 10/10 PASS（2.384 秒），compile/schema/CLI/
  adapter canonical parity、495-ID inventory 与 diff gate 同步 PASS。Candidate SHA/Freeze receipt 和唯一 immutable
  exact-owner run 尚未产生，因此这些结果仍不能升级为 immutable acceptance。
- W8.4 revision-40 portability correction 将同一既有 owner method 的五个 schema parity 检查统一到 canonical
  `HEAD:<path>` Git blob；development owner 10/10（1.112 秒）、affected-test compile、五个 exact blob hash、
  495-ID／27-shard／10-lane inventory 与 `git diff --check` 均 PASS。最终 Candidate `bf88b34...` immutable 10/10，
  local integration 10/10（0.984 秒），Candidate unchanged/no retry；schema、产品、fixture、manifest、test ID、
  registry 与 acceptance 未变。
- ADR-0030 将 Candidate Freeze 从验证执行中分离：freeze 目标 `<30s` 且禁止运行 unittest/Fast/Checkpoint/
  Candidate/Promotion、临时 Git fixture、site/package/provider scan；异步阶段继续使用现有 exact-SHA 路由、
  budgets、leases 与 no-repeat。W3.1 Worktree 的 Core/CLI/adapter 与 Personal/Graph/Maintenance 投影已由四个
  focused owners 验证；尚未运行 Fast/Checkpoint/Candidate/Promotion 或形成公开 release evidence。
- ADR-0024 的 v0.3.1 emergency patch 已完成。它没有重放无关 child suites 或本地完整 Candidate；最终 exact
  `1d9223c...` 只运行六个旧 Promotion 失败 ID、两次 exact-Git build、一次 installed-project Windows launcher
  smoke 与一次 exact-SHA Windows/Ubuntu Promotion。同 SHA non-green 没有重试。
- 验证分为 `Fast → Checkpoint → Candidate → Promotion`。Fast 只提供局部反馈；Checkpoint 证明 Workstream checkpoint；Candidate 运行完整本地门；Promotion 绑定 non-main exact SHA、规定 OS 和 required checks。
- Fast 使用 15 秒预算；Checkpoint 使用 90 秒预算；完整 Promotion 保留每个 final unittest ID、动态 build、结构／docsite／链接／发布包／diff gate 与安全预算。
- CI6 integration baseline inventory 为 404 unique unittest IDs、27 logical shards、10 physical lanes/OS、88 Fast、89 Checkpoint；U2 登记后为 415，U2.1 将四组新断言折叠进既有 owner test IDs，registry inventory 保持 415。`team-relations-execution` 保持独立 300 秒 Promotion 预算。
- CI6 新增 repo-local `scripts/ci/validate_change.py`，从 Git diff、Git-private Workstream subsystem／expected writes 与版本化 mapping registry 自动选择 exact test IDs，并生成绑定 HEAD/base/dirty fingerprint/registry 的 tier receipt。直接 `unittest` 仍可调试，但不能声明正式 Fast／Checkpoint 证据。
- CI7 Worktree Candidate 将宽 Observatory mapping 拆为 `observatory-shell`／`observatory-graph`／`observatory-maintenance`／`observatory-team-personal`；actual Git paths 优先，宽 expected-write 与路径重叠失败关闭，subsystem 只在无路径证据时保守 fallback。receipt 追加非权威 `cost_diagnostics`、四类 over-budget 诊断、单次 feature triage 与第二独立 Workstream recurrence advisory；这些字段不参与 PASS/FAIL、Authority、release 或自动任务。
- CI7 maintainer amendment 当前新增 versioned composable `all_of` acceptance gates（experience／contract／measurement／operation／matrix）、exact contract/blob + relevant-surface fingerprint、legacy shadow/new-task opt-in/explicit adoption、human-only experience/operation authority 与 mechanical evidence 的 prior human contract approval。Personal 仍 zero-network；Team 只投影 request-only bounded metadata。
- Opt-in routed validation 现由 one-run Git-private lease 绑定 Workstream/scope/stage/fingerprint/exact IDs/p95/budget/receipt inputs；runner 在加载测试前拒绝 missing/forged/stale/expired/consumed/wrong-stage lease。unchanged success 返回 prior receipt；failure/timeout 为 `validation-cost-blocked`，无 human override 不可重跑。iterating 只有 non-evidence focused（20 tests／20s／120s per scope）；Fast/Checkpoint predictive headroom 为 20 IDs/10s 与 single 30s/total 60s，未修改原 15／90 秒预算。
- lane runner 为每个 logical shard 启动独立 Python 子进程，保留原 shard result 并生成 lane receipt；失败、缺失、重复、extra、manifest/SHA/OS/order drift 或取消均使 aggregate 失败关闭。
- required check 名称仍为 `smoke-test (windows-latest)` 与 `smoke-test (ubuntu-latest)`；main branch protection strict 且 enforce-admins。

## 当前通过证据

- W3.1 已完成严格 receipt loader、freeze command、asynchronous result adapter 与三处只读状态投影的
  Worktree 级 focused evidence：Candidate 7/7、Personal 14/14、Graph 12/12、Maintenance 8/8。这些结果
  证明 pending／validated／failed／closed 分轴和清理 fail-closed，不等于 Candidate、Promotion 或 Canonical。
- W7.5 当前只有 Accepted ADR、Approved Design、Implementation Plan 与 Pending Validation；没有任务/worktree、
  分类 proposal/event、产品写入、preview 或测试证据。accepted frozen W7.4 exact Candidate 已存在，但本轮没有
  获得创建 W7.5 任务的指令。
- U2.5 Phase A clean `6596a9f...` 只有 syntax/import 与真实 lifecycle preview evidence：首个导航 Shell
  446 ms、unchanged cache hit provider-runs 0、active-refresh stop 1.201s、relations loading 16ms；没有
  unittest/Fast/Checkpoint/Candidate/Promotion。Phase B 与最终维护者验收仍 Pending。
- W7.4 history schema bootstrap 只完成 JSON decode 与 Draft 2020-12 schema self-check；没有运行产品 unittest，
  也不证明 W7.4 writer、migration、archived-lineage projection 或 UI 已实现。
- U2.4 Worktree Candidate 保持既有 owner IDs：Unified 16、Graph membership 正负 1、root/template parity 1，
  合计 18/18 focused PASS；Python compile、双根 runtime SHA-256 parity 与 `git diff --check` 通过。修正后真实
  cold start 701 ms 返回 starting，第二启动复用 exact PID/port/instance，55.317 秒后完整 ready；ready-stop 与
  独立 starting-stop 都为 202，marker/listener/process 全回收。self-host provider/projection 唯一运行确认
  33/13 → ready 33/20、无 W5D placeholder。没有运行正式 Fast/Checkpoint/Candidate/Promotion。
- U2.4 revision 3 沿用既有 owner IDs：Unified lifecycle/launcher 7、Graph safety 2、archive read-only 1，
  10/10 focused PASS（2026-09-01，4.557s）；compile 通过。active archive 是 37/37 exact bounded entries，
  extras 保留 13 roots/74 files/2,309,661 bytes，oversized session 保持 126,892 bytes 与 SHA-256
  `fd08c4ea...f6f22b`。direct Graph 为 7-node/5-edge provider → ready 7-node/7-edge projection；fresh Unified
  活动任务数为当前 4 worktrees。direct console-path reuse 296ms，真实 batch 1005ms 返回，两者的
  PID/port/instance 均不变；双根 runtime SHA-256 为 `4d1b23a6...a2f49a193`。
- 2026-09-01 本地 integration 没有重跑上述 unittest：合流后的产品／测试／模板树与 exact `00b2eb4...`
  byte-for-byte Git diff 一致；冲突只在 ADR index 与 U2.4 Validation。合流执行 conflict-marker、cached
  diff-check、三个 Python owner compile、三个 JSON decode 与双根 runtime SHA-256 parity，全部 PASS。
- v0.3.1 release exact `1d9223cb07b94674b58471e0c19addf748b16221` 的六个失败 ID 一次运行 6/6 PASS；
  两个 fresh root 的 164-entry exact-Git build byte-identical，ZIP SHA-256 为 `2970fc208d529022b0ac33c2b6a35e9874ef87fa90d67bd0dafb52fc5d2b6445`，
  checksum 文件 SHA-256 为 `1650f51f76b8f24362aeb6929eb0ebac6166b7e20239d400c085d9bd3b440e78`，
  receipt SHA-256 为 `926f98a489be29570b1a144bdd6ee7fd15f19f4d3de5fe22644d4f86e11c4ba9`。
- 同一 exact archive 的 fresh installed-project smoke 为 HTTP 200；第二次正常启动复用 PID `212636`、port
  `8765` 与 instance，exit 0；stop 为 202，marker/listener/PID/matching process 均归零。没有调用 Computer Use。
- Promotion run `33465321477` 的 preflight、双平台 repository gates、20 个 lanes 与两个 required smoke checks
  全部 PASS；tag workflow `33465760947` 的 portable installation、tagged package 与 checksum 也 PASS。
- Windows launcher hotfix Worktree Candidate product exact `06a277d...` 已完成 Unified 16/16、template/runtime
  inventory 1/1、source scaffold parity 1/1 与 Python compile／diff checks。一次 clean Windows VBS smoke 保持
  PID／port／instance 全相同，记录单次 ready／单次 reuse；760 条两进程 audit 覆盖 11 个生产 child caller，
  全部为 `CREATE_NO_WINDOW=134217728`，0 invalid。stop 后 marker／PID／listener 均回收。此为 focused mechanical
  evidence，不是 Fast／Checkpoint／Candidate／Promotion 或发布证据。
- CI5 本地 contract/mutation 17/17 PASS；inventory 为 390／27／10／57／81，无 missing、duplicate 或 dead selector。
- CI5 本地 Fast 57/57 为 3.235952s；最终两次 Checkpoint 均为 81/81，42.806990s／43.071302s，预算未调高。120.961576s 的真实 Git journey 只保留在 Promotion。
- exact SHA `9ee831f0d6f64306fe821f8c70229df54648d3eb` 的 Fast run `33235942078` 成功；Promotion run `33235992711` 为 25/25 jobs PASS，Windows／Ubuntu required checks 双 PASS，各自聚合 390 tests／27 shards。
- CI5 hosted wall time 为 3m56s；20 个 lane jobs 共 23.9 job-min，lane 内测试步骤共 14.352 分钟，派生 setup/checkout/install/artifact overhead 约 40%，满足 `<30 lane job-min` 与 `<45%` 的 advisory 目标。
- 同一 exact SHA 已进入 main，main Fast run `33236225082` 成功。该证据关闭 CI5 hosted acceptance，不创建新 Release。
- SC1 开始前本地主工作树 clean；`validate_ci.py --all`、integrated structure、Fast 57/57 与 `git diff --check` 均通过。
- W6.1／CI6／A3 整合时保留 CI6 schema-5 manifest，并把 A3 七个低成本 Authority consumer tests 登记进 data-only mapping registry；CI contract 与 A3 7/7 专项通过。Hosted exact-SHA Promotion 仍由整合候选单独取得。
- U2 Unified Observatory focused 11/11 与最终 adjacent 12/12 PASS；CI6 final Fast 根据当前 diff 选择 49 项并 49/49 PASS，final Checkpoint 选择 54 项并 54/54 PASS（evidence-eligible，未超预算）。真实动态单 URL、静态无控制、Host／Origin／cookie／token、Team／Authority／AI／Maintenance 不升级、helper/marker 回收和 desktop/390px browser 均有独立证据。
- U2.1 新增 legacy Maintenance/current refresh、legacy/archive graph/empty refusal、startup-cached graph endpoint 与全局 stop 资源回收四组断言，并折叠进既有 owner test IDs；registry byte-for-byte 不变，不扩大历史 W6.1 `<24` Checkpoint selector。focused 五套 47/47、折叠后 exact methods 5/5、Unified 11/11；最终 CI6 Fast 选择 38 项、Checkpoint 选择 44 项，均 evidence-eligible PASS，详见 U2.1 Validation。
- W7.1 的四个 archived-session 安全回归已登记为 `team-lan-core` Promotion-only medium evidence，不进入 Fast／Checkpoint；其分支 focused 19/19、exact Fast 57/57、Checkpoint 85/85 及真实 self-host read-only graph 均通过，最终整合 Candidate 仍需 Promotion 重放。
- W7.2 将布局、折叠、lens 端点、inspector 与 desktop/mobile ledger 断言折叠进既有 Workstream Graph owner IDs，CI inventory／registry 不变。W7.2.1 覆盖 `Ctrl + wheel`、路径焦点、无线路标签、按链收起和 dependency 空态；W7.2.2 增加固定 marker 和全站主题 scrollbar；W7.2.3 固定 88px rank／44px component 间隔并拒绝 synthetic blank row。focused Graph＋Unified 18/18 与 JS syntax PASS；真实 self-host 桌面节点无重叠、边不穿框，390×844 无页面横向溢出，console error/warning 为空。最终 CI6 Fast／Checkpoint receipt 见 W7.2 Validation。
- U2.2 用既有 owner tests 固定单一连续侧栏、15-entry/8-row Maintenance 队列、四类筛选、eligible/zero-eligible、折叠 policy/history 和移动紧凑行；隔离 Fast 34/34、Checkpoint 40/40 与三档浏览器通过。与 W7.2.3 合流后，联合 Fast 38/38 与真实 1440/390px 页面通过；联合 Checkpoint 的 44 项在既有 Maintenance real-Git fixture 上达到固定 90 秒预算，因此未声明 evidence-eligible PASS。
- S0 `orrery-dispatch` 使用 `skill-creator` quick validator 检查 frontmatter、名称与 scaffold placeholder；文件 inventory 固定为 `SKILL.md`／`agents/openai.yaml` 两项。该结构门不证明宿主级 first-write enforcement、实际 task creation 或公开安装兼容性。
- S0 首轮 Fast dry-run 对未登记的新 Skill 路径失败关闭；任务说明 amendment 后只把 `skills/orrery-dispatch/**` 加入 generic `release-packaging` mapping。最终 dry-run 为 44 tests／0 unknown，正式 Fast 44/44 在 15 秒预算内通过；test IDs、budgets、stage authority 与 Promotion coverage 不变。
- PO1 扩展 repository gate：当前树 numeric ADR 编号必须唯一，`0000` 模板／历史和 `docs/decisions/proposals/` 不参与正式编号分配。函数级 synthetic fixture 验证 unique/proposal/0000 通过、duplicate `0018` 拒绝；没有新增 unittest ID 或改变 CI tier inventory。
- A4/U2.3 中央合流把 portable inventory 的 hash domain 固定为 LF canonical bytes，使 Windows CRLF/LF checkout 等价且额外内容仍判 tamper；A4/Adapter/wheel 15/15、Unified/Personal 25/25 通过。正式 routed Fast 84/84（9.470s/15s）与 Checkpoint 89/89（17.312s/90s）均 evidence-eligible；390×844 中央 Browser 为零横向溢出、help x=0/width=390、唯一功能 Ask Docs、0 console warning/error。
- W7.3 `5fee848` 的 Core/capture/permission suites 与原 Browser evidence 可保留；`05c83b` 虽增加图内 connector，
  维护者仍拒绝其 55% 默认缩放、共享关系总线、线标签重叠和常驻 inspector 挤压。后续门固定 100% readable
  reset、按 lens 分边、pairwise coincident/crossing/bend/stretch/segment/gap/label-clearance 几何指标、专用 390px
  topology 和真实截图人工验收；旧 PASS 不足以关闭 UI gate。GX1 `f5fd5af` 的 8/12 结果只提供几何参考。
- CI7 原 Candidate `a520ebc` 已缩窄 Observatory routing 并增加 total-cost diagnostics，但尚未阻止 Agent 在
  人类接受前运行正式层级或对同一 fingerprint 原样重跑。维护者已批准 additive acceptance policy v1：组合
  gates、surface fingerprint、Git-private validation lease、focused iteration 累计预算、predictive refusal 与
  timeout cost-blocked；15／90 秒预算和各层证据含义不变，产品实现仍 Pending。
- ADR-0020/W7.3 新门要求 program/phase schema、explicit self-host W repair、prefix negative controls、membership
  non-escalation、same-source/target bundle 与 mixed-semantics refusal、branch/trunk hit testing、semantic selection
  以及桌面/移动视觉验收；未通过前不得把 W grouping 或 route bundle 写成产品事实。
- ADR-0021 Final RC 只消费 current child receipts 并运行 integration/release-owned gates；默认手工重放全部
  A4/W7.3/CI7 suites 被禁止。RC 专属门是 manifest、migration/restore、deterministic package、final runtime、
  dual-platform Promotion 与 publication identity，且同 fingerprint 遵守 CI7 no-repeat。
- W7.3 registry 覆盖 relation schema/fixture、exact-base 幂等 lineage、cycle、role spoof、CAS、stale、legacy、privacy、zero-network、Harness bounded JSON、program/phase/series non-authority、status taxonomy、comparison/conflict 分离以及 pinned-ELK semantic/layout contract。revision-17 focused program/Graph suites为 13/13 PASS；JS byte-safe syntax、vendor inventory和组件版本清点 PASS。scope revision 18 的两条 exact `-whitespace` 属性、vendor SHA-256 与完整 staged diff check 均 PASS。
- W7.3 当前 total succession 自托管投影在桌面/移动均为 19 nodes／14 edges。Browser focused closeout 覆盖 1440×900 默认 100%／fit 46%／reset 100%、语义色 edge selection 与只读 inspector，以及 390×844 same-fact ledger；两端页面横向 overflow 为 0，console warning/error 为 0。中央 current fingerprint 已取得 Fast 3/3 与 Checkpoint 4/4 PASS；最终整页 acceptance 仍必须绑定后续 clean docs SHA。
- Final RC exact `76a6961...` 的 Candidate dry-run 为 100 IDs、0 unknown、timing allow；唯一 fresh lease
  `404cbf0e...` 完成 100/100 PASS（66.346133s、zero rerun）。两次 exact-Git package byte-identical，完整
  Windows final runtime PASS。Promotion run `33451288289` 的 36 个失败 ID 保留为旧 SHA 证据；新 SHA 尚待
  Windows/Ubuntu Promotion，不用本地重复全量 451 项。
- revision-18 exact `a0a728b...` 的 fresh Candidate 56/56（2.096941s）、双根 package 与完整 final runtime
  PASS；run `33454661325` 最后 5 个 ID 的本地 closure 为先 3/5、再只跑剩余 2/2 PASS。新 SHA 尚待 Promotion。
- exact `a0a728b...` Promotion run `33456504779` 双平台 PASS；两端 aggregate 均为 451 tests/27 shards/10
  lanes、complete=true、0 errors，两个 required smoke checks success。
- 原始 `a520ebc` CI7 routing/cost 实现的 focused contract/portfolio 5/5、完整 `test_ci_validation` 25/25 与 CI contract PASS；当前 inventory 为 421 exact IDs／27 shards／10 lanes／92 Fast／98 Checkpoint。W7.2 Graph-only 从 CI6 的 `collaboration-maintenance + observatory-ui`／23 Checkpoint（含 Maintenance fixture）收敛为 `observatory-graph`／2（不含 fixture）；U2.2 Maintenance 为 22 项且保留真实 Git fixture；Unified security 为 4 项有界 adjacency。该 pre-amendment 开发树 routed Fast 42/42 为 8.057895s，Checkpoint 42/42 为 7.526136s；它们不替代下条 amendment exact-SHA 事实。
- Amendment assertions 并入现有 CI7 final test ID，因此 Promotion inventory 仍为 421 而不是通过增加 final IDs 扩张；focused policy/lease/p95/no-repeat stable sweep 16/16 PASS。exact `290482f` 唯一 Fast 对 42>20 在 test loading 前 predictive refusal，保持 non-green 且未重试／未由 Checkpoint 替代；唯一 Checkpoint 42/42 PASS（16.417209s/90s，evidence-eligible）。中央旧 fingerprint 的 Fast 3/3 PASS 与 Checkpoint 组合门 failure 均保留；修正后 current fingerprint `0eea7f...` 在 `f41b659...` 上以 fresh lease 完成 Fast 3/3（0.804195s test runtime）和 Checkpoint 4/4（2.580301s），均 evidence-eligible、zero rerun。

## 覆盖面

- `tests/test_project_orrery.py`：安装、非覆盖升级、发布包、更新兼容、凭据与模板投影。
- Authority suites：fixture/evaluator、compatibility、projection、migration/restore、AI non-escalation 与 release-candidate gate。
- Adapter suites：Codex、Harness JSON、Claude Code、DeepSeek Harness 的薄层、归档、依赖失败与生命周期。
- Collaboration suites：W1/W2 session／Scope／finding、W3 review/integration/cleanup、Personal／Team、LAN harness、lineage、maintenance、relation graph 与 apply/undo/recovery contract。
- Unified Observatory suite：versioned registration/discovery、collision/escalation fail-closed、quarantine、static boundary、single-URL runtime、HTTP security、consumer non-escalation、helper lifecycle 与 legacy rollback。
- Documentation governance suite：provider-neutral finding schema、11 类正负 synthetic fixture、soft-budget advisory 与零写入／零网络边界。
- A4 suite：Core inventory/schema/digest/unknown-version/tamper、Skill/Core/template drift、CLI/Harness receipt、10 个跨 subsystem 四轴 conformance 场景、route mutation/absence gate、Ask Docs preflight、new/brownfield byte preservation 与 Unified Authority static/dynamic projection。
- Context-routing suites：24-task corpus、Pilot 002–009 frozen control packages、读取代理、JSONL audit、retention、Oracle v0.2 与 contamination/failure controls。
- Repository gates：integrated installation、isolated docsite、Markdown links、forbidden artifacts、release dry build、workflow/static contract、secret boundary 与 `git diff --check`。

## 证据解释边界

- GitHub Promotion 证明 exact source SHA 在指定 runner 上通过，不证明公开发布、其他 runtime、真实多机或模型自然语言正确。
- Agent receipt 只属于自述；JSONL 是事后审计。没有可工作的实时 Hook 阻断，不能宣称直接读取被执行前拦截。
- synthetic Git fixture、loopback HTTP 和 in-app Chromium 分别证明确定性 contract／本机 transport／页面行为，不外推为真实双机 LAN、远端执行或生产可靠性。
- 合法 skip／expected failure 保留原语义；被中断、没有 `Ran`／`OK` 或缺少 exit code 的命令不算通过。
- 历史失败轮保留在 Validation／GitHub Actions；后继 exact SHA 通过不改写原失败事实。

## 验证证据入口

- [Validation 索引](../validation/README.md)
- [U2.2／W7.2 Joint Acceptance](../validation/2026-08-29-u2-2-w7-2-unified-observatory-joint-acceptance.md)
- [S0 Orrery Dispatch Skill](../validation/2026-08-30-s0-orrery-dispatch-skill.md)
- [PO1 Decision Allocation Enforcement](../validation/2026-08-30-po-decision-allocation-enforcement.md)
- [U2.3 Navigation & Live Task Visibility](../validation/2026-08-30-u2-3-navigation-live-task-visibility.md)
- [U2 Unified Observatory Production Integration](../validation/2026-08-29-u2-unified-observatory-production-integration.md)
- [U2.1 Unified Observatory UX Acceptance Fixes](../validation/2026-08-29-u2-1-unified-observatory-ux-acceptance-fixes.md)
- [W7.1 Archived Session Relation Projection](../validation/2026-08-29-w7-1-archived-session-relation-projection.md)
- [W7.2 Workstream Graph Readability](../validation/2026-08-29-w7-2-workstream-graph-readability-progressive-disclosure.md)
- [W7.3 Workstream Relation Capture & Confirmation](../validation/2026-08-30-w7-3-workstream-relation-capture-confirmation.md)
- [W3.1 Fast Candidate Freeze and Asynchronous Validation](../validation/2026-09-01-w3-1-fast-candidate-freeze-and-asynchronous-validation.md)
- [CI5 Promotion Throughput Optimization](../validation/2026-08-29-ci5-promotion-throughput-optimization.md)
- [CI4 opaque token reliability](../validation/2026-08-29-ci4-opaque-cli-token-argument-reliability.md)
- [R3 brand-only closeout](../validation/2026-08-28-r3-orrery-brand-only-closeout.md)
- [W7D integration](../validation/2026-08-28-w7d-w7-integration-candidate.md)
- [Authority M2 integration](../validation/2026-08-21-authority-meta-model-m2-local-canonical-integration.md)
- [W1/D1/C1 integration](../validation/2026-08-22-w1-d1-c1-canonical-integration.md)
- [Context-routing State](context-routing-research.md)

## 已知缺口

- v0.3.1 launcher smoke 验证了最终 ready/reuse/stop，却没有约束首次可见 HTTP 的时间；因此公开版本仍允许
  完整关系图先阻塞约 95 秒。U2.4 Worktree Candidate 已用 701 ms starting-page、starting-state reuse、后台
  activation 与 starting-stop 回收关闭本地机械缺口；它未运行发布矩阵，也尚未形成公开 patch evidence。
- revision 3 的两入口文件与 archive/Graph 恢复只有 focused mechanical evidence；不包含前台双击的
  人类感知验收、exact-hash 旧文件升级删除或发布矩阵。
- v0.3.0 final runtime 没有捕获公开 Windows launcher 的连续闪窗缺陷。后续 hotfix Worktree Candidate 已用
  Windows `CREATE_NO_WINDOW` audit 和第二次正常启动的 exact PID／port／instance 复用关闭机械覆盖缺口；没有
  使用桌面自动化或记录人类肉眼闪窗感知，因此主观可见体验仍可由维护者在 patch publication 前手动双击确认。
  完整 Candidate／Promotion 和 patch publication 仍属于后续 release scope。
- v0.3.0 release-input Fast 75／Checkpoint 81 与 bounded Focused 均在测试加载前拒绝。后续 Candidate dry-run
  在 merge `0f82d565...` 上选择 81 tests，acceptance=`shadow-allow`、timing=`allow`、runner_errors=[]；
  `successful=false/evidence_eligible=false` 只是所有 dry-run 的固定非证据语义，reuse refusal 不阻止 fresh
  Candidate。scope revision 4 的 exact `ac44630...` Candidate 为 80/81；唯一 failure 是
  `test_ci_validation.py` 的 fixture-ID 期望漏掉已存在的 `release-candidate-packaging`。scope revision 5 只修
  这一行；新 fingerprint `f4530713...` 的 dry-run allowed，唯一 fresh Candidate 在 `ba230555...` 以 81/81
  PASS、zero rerun、evidence-eligible 完成。旧失败未重试、拆批或改写。
- corrected final runtime 的 Codex/Unified/upgrade/migration/dependency/Skill lifecycle 已通过，但 final ZIP
  direct Harness validate 在 CLI JSON 前因 extracted `assets/project-template/` 未被 runtime context 解析而
  non-green；invalid request 仍 exit 2。scope revision 8 exact `e120aaa...` 修复后 Candidate 36/36、双根
  package 与完整 final runtime 均 PASS；旧 `ba230555...` 结果未复用。
- exact `e120aaa...` Promotion run `33449930707` 在 test/lane 前失败：`test_inventory.py --lane-list` 的 stdout
  混入 docsite discovery 日志，导致 `$GITHUB_OUTPUT` invalid format；required checks 正确失败关闭。scope
  revision 9 只稳定 machine-list stdout 和 AI-disabled discovery，不改 inventory/lane/coverage。初始
  `14f771f...` Candidate 41/42 的 bare `_common` test-module collision 未重试；final `4556db3...` Candidate
  42/42 PASS，Promotion inventory 仍为 421 IDs。
- exact `4556db3...` Promotion run `33451288289` 完整记录每 OS 451 tests/27 shards/10 lanes，但 Ubuntu 33、
  Windows 36 个 ID non-green。修复 Candidate 为 `76a6961...`；在该 SHA 的新 Promotion 通过前不能宣称
  dual-platform 或 release-ready。

- 动态图形 reader 依赖测试默认可跳过；高风险 UI／HTTP 改动仍需显式动态与浏览器验证。
- CI7 clean Candidate 与 fresh central Fast/Checkpoint 已完成；exact non-main Windows／Ubuntu Promotion 仍待 Final RC。本地 cost diagnostics 只证明机械测量与 advisory 计算，不证明宿主 token usage、未来节省或整体 ROI。Hosted/public acceptance enforcement 未启用，仍须维护者另行决定。
- Unified runtime composition test 当前用 full Personal fixture 替代真实 U2.3 lightweight panel，因此没有覆盖
  Relation Inbox 对已移除 `.po-foot` 的依赖；`807096d...` 页面在人工 DOM 检查中发现该缺口。revision 5
  必须先改为真实轻量契约并给维护者看页，之后才允许 fresh routed validation。
- relation capture 现有 idempotence 只覆盖 same exact base，不覆盖 task-base A→B 时旧 automatic Unknown
  proposal 的 supersession。revision 6 增加 exact lifecycle regression；测试代码可先写，但维护者预览前不得执行。
- relation capture 还缺少“任何 human role 都不能接受 `derived_from`”的明确回归，Unified 也未断言 lineage
  卡片无 gate/accept。revision 7 已写入这两项契约且页面获维护者确认；测试尚未执行，下一步只走 CI7
  dry-run 和 current-fingerprint one-run leases。
- post-freeze 两组 dry-run 均在加载测试前失败关闭：先发现两个未登记新 ID，折叠后再发现
  `relation_inbox.py` unmapped。revision 8 不增 test ID，而是建立 exact relation-capture surface、把 inbox
  归入 Unified shell，并用 data-only portfolios 防止错误选择 slow Maintenance fixture。
- revision-8 real-window dry-run 已无 unmapped/registry drift，但 Fast 25 超 20，且 exact Core owner timing
  Unknown；mapping-only 3/4 窗口因漏掉产品而弃用。revision 9 只运行一次非证据 Core owner，并把四个现有
  Brand 深检移到 Checkpoint、保留两个 Fast 哨兵；预计 20/30，Promotion 覆盖不变。
- revision-9 Fast 20/20 PASS；Checkpoint 29/30，唯一 failure 是 hardcoded portfolio ID list。补一行后
  `test_ci_validation.py` 触发 ci-control，使新 dry-run Fast 41/23.297s 拒绝、Checkpoint 51/27.988s allowed。
  revision 10 撤回两条新 portfolio/一行 list，保留 precise mappings；失败 fingerprint 不重跑。
- revision-10 rollback 后为 20/30；Checkpoint 14.991s allowed，Fast 因 setup p95 9.320s + actual-path deep
  check 0.817s = 10.300s 拒绝。revision 11 只把该 existing test 移到 Checkpoint，Fast 仍有 inventory/mutation
  两个 mapping 哨兵；无 ID/预算/Promotion 变化。
- revision-11 final fingerprint `4b4c56c...` 在 `74afb989...` 上完成 Fast 19/19（0.170343s）与 Checkpoint
  30/30（7.119383s），均 evidence-eligible、zero rerun。旧 Fast green/Checkpoint failure 与后续 predictive
  refusals全部保留；direct Core focused exit code 丢失，结果保持 Unknown，exact owner 仍由 Promotion 执行。
- Phase 0 final page `a2d7737...` 在 1440×900/390×844 完成同事实 Browser review：零横向溢出、空 console、
  4 pending、lineage 无 Accept/gate、Team 0 actions、Graph 0 decision actions。Final RC runtime/Promotion 未运行。
- CI6 已有保守自动影响分析；Fast／Checkpoint evidence reuse 当前只实现 versioned refusal contract，跨 SHA Promotion reuse 与远端 runner cache 仍不存在。
- Context-routing 没有实时 Hook、自动 R1 脱敏导出或异地 raw evidence backup。
- v0.2.0 archive 尚无 Windows／Linux byte-for-byte 一致性门。
- Claude 认证后真实模型路由、真实双机 LAN、远程／中央 relation confirmation、自动 worktree removal 与 OS scheduler 没有验收证据。
- Unified Observatory／Authority 没有默认 production consumer 或公开 release evidence；Documentation D2 scanner／CLI 尚未实现。
- 纯 Skill 指令仍没有强制 pre-model hook；A4 只机械保证 Core/CLI/Harness 与 root Unified Ask Docs 路径，其他宿主保持 advisory/Unknown。
