# 实施准备：持久任务历史与回收后接续

Status: Candidate preview stage — 2026-09-07; maintainer experience acceptance and full-plan validation pending

Date: 2026-09-05

Decision: [Accepted decision](../../decisions/0038-durable-task-identity-and-resumption.md)

Additional decision: [同源规划与增量复核](../../decisions/0039-unified-planning-and-incremental-execution-preflight.md) governs E. ADR拆分不改变A–E工作包，不增加Worker或派发权限。

Design: [Approved Design](../../design/durable-task-retention-and-resumption.md)

Validation: [Pending Validation](../../validation/2026-09-05-durable-task-retention-and-resumption.md)

## 停止点

## 2026-09-07 启动修订10：Graph单区域与视角收敛

维护者明确授权继续下发返工：现有视角过多，计划区又未并入整体Graph，用户不知道该看哪里。本段覆盖修订5上下分图呈现要求，落实既有C/E只读体验，不新增调度器或改变ADR边界。夜间Goal已结束，本次不恢复Goal或追加其预算。

### 原任务与写入范围

主协调台01a06ef1-b5dd-7280-b922-4790dd453b3e续接原W7.4任务01a05d61-c0fb-7de1-b9ab-867a38ec3b58、1192工作树，代码基线3a0a56f3e0d0920eae006f1eed280b69f6f3e8ea。先核对实际HEAD/dirty/绑定并保留已有工作，按支持流程导入本次exact authority，登记下列Scope并fresh gate、核对participation。仅本任务可由waiting-for-user恢复active，lifecycle保持implementing。Unknown/Direct/L3不豁免；出现冲突或必要范围外文件先报告，不自行扩大。原Worker用Astra medium standard，不新建helper/validator/替代任务，协调台不写产品代码。

- `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_relation_graph.py`
- `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_presentation.py`
- `scripts/docsite/build_workstream_relation_graph.py`
- `skills/project-orrery/assets/project-template/scripts/docsite/build_workstream_relation_graph.py`
- `scripts/docsite/build_unified_observatory.py`
- `skills/project-orrery/assets/project-template/scripts/docsite/build_unified_observatory.py`
- `docs/validation/2026-09-07-w7-4-graph-planning-preview.md`

Core/schema、server/cache生产、Personal/classification及W7.5只读，root产品不合流；共享事实和验证语义不因UI简化改变。

### 交付要求

1. 一个Graph画布区域，默认本轮计划，以已有映射关联实际任务观察，不再上下摆放两套完整图。必要的计划/实际显示切换复用同画布并保持选中项和对应上下文，不新增一排主视角。未配置计划仍可看实际关系。
2. 默认折叠非本轮历史，完整关系/历史作为低干扰按需入口，折叠不删身份。接续/系列按需追溯，依赖/冲突作为画布筛选或提示，不保留大幅空白的独立冲突主页面。中文标签可读，不能靠整体缩到不可读适配；沿用本地ELK、主题、导航和移动端同事实读取。
3. 区分计划条件、待确认依赖与实际已确认阻塞。空冲突只代表当前来源未返回已确认冲突，不代表全面检查通过或可并行；比较建议不升级冲突，系列线不升级执行依赖。原关系/来源详情保留。
4. 进度只呈现已有依据支持的计划数量、实际关联与任务观察/未知项。同一任务服务多个工作包时保持实际身份唯一，Worker等待验收不代表各工作包完成。无工作包完成依据就明确说明，不按节点/提交数或口头约三成生成百分比；本段不新增独立工作包完成度schema或写入批准事实。
5. 保留共享snapshot/generation、自动刷新、旧快照提示与选择/折叠状态、暖态响应。root/template一致，不硬编码本项目工作包；不读取聊天、不增加模型或后台服务。

### 验证与停止点

交付真实43871候选预览。允许语法/diff/模板一致性、正常构建及有界只读HTTP/浏览器检查；仍先预览后suite，不写虚假事件、不真实迁移/删除/push/main/release。仅核对后可隐藏重启本候选43871自有服务，其他服务不动。检查单画布、历史展开、映射定位、诚实空状态、自然刷新保留上下文，未覆盖项保持Pending。

返回clean Candidate、URL、有限截图/DOM证据和缺口，主owner技术审阅后按修订8单目标支持流程收尾等待用户。不得代用户接受，或自动启动D/Q2–Q5及一般化进度记录实施。

### 2026-09-07 夜间目标授权与下一段准备

维护者明确启用目标模式：本夜优先推进至可打开的真实本地页面预览，技术检查由当前产品/唯一整合owner负责，可见体验明早集中验收。当前产品owner、主协调台、原W7.4身份沿用启动修订1/2；不新建helper/validator或重复任务。此节覆盖早期未启动停止点，不将工作包整体自动变为可写范围。

- 维护者2026-09-07直接修订Goal的软额度上限：仍从03:42 UTC的codex主周窗口已用5%起，最多新增45个百分点，总已用接近50%时不启动新阶段并安全收尾，替代先前35/40%上限且不重新计时计量。按有意义的阶段核对，不循环查额度；全账户并发消耗、取整及采样误差明确保留，不能冒称Astra/Sol严格成本实验。不用reset券、加速或额外付费实验，预算增加不扩大产品/权限范围。
- 2026-09-07维护者审阅并接受重组Goal：目标是明早提供真实页面集中验收，未指定准确时区或起床时刻；撤销此前由Agent自行添加的12:00 UTC/纽约08:00固定期限。提前达到可验收停点可提前交付，不为花满额度继续扩修。重建Goal不重置本夜额度基准或把阶段Graph预览缩成整体成功。
- 保留人工体验门：预览可以准备，不能代用户接受或越过先预览后测试的既有门。真实历史迁移/分类关系批准、自动回收/删除、push/main/release及宿主权限扩大均不在本夜范围。
- W7.4首段B返工候选为 `c43b3787247ea1886ea688875d3c727aeb8202cb`。产品owner已审阅增量源码/Validation，并在临时Git fixture独立复核三个合法后缀身份全部出现在catalog、父身份能继续追加至revision2。该结果仅关闭已复现漏项/锁碰撞审阅点；整合与consumer验收尚未完成，不关闭W7.4。
- 当前先开放主协调台一次有界只读下一段准备：核对自身/1192及相关W7.5的实际HEAD、dirty、Scope/participation与绑定，给出B候选本地整合前提、C/E最小页面接线的精确路径/共享接口/已有测试owner和W7.5重叠情况。可消费本任务相关的紧凑控制状态，不能扫描全部聊天或把Unknown当无冲突。原Worker已停止，准备不唤醒它做产品写入。
- 准备后由当前唯一整合owner先提交本地B整合及C/E精确范围/验证配置，再交原协调台复用原Worker实施；不让协调台自行扩schema/共享产品文件、不让两个Agent写同目录。不重写旧frozen候选，不覆盖W7.5的Personal/CLI脏改动。无法安全隔离的页面写入面先报告，不以“明早有页面”为由覆盖。
- 等待只针对本批相关任务；回执状态区分已收到/待审阅/已处理。用户讨论优先，已到达的candidate-ready随后消费，不要求用户重复提醒。没有其他有益工作时使用平台等待，不靠模型持续推理或反复读取聊天维持推进。

2026-09-06维护者解除本轮文档HOLD并要求正式安排，随后明确指定备用协调台替代异常的原协调台。以下最新启动修订为当前控制；早期“未提交/未派发/未实现”描述只保留编写阶段事实。当前阶段与候选证据见PROGRESS/Validation，不把方向接受、候选预览等同于整体验收或发布。

## 2026-09-07 启动修订9：消除投影重复Git查询导致的后台超时

修订8候选a7db77a已交付且其单目标waiting-for-user登记成功，但最终观察发现服务重复触发120秒provider deadline、未发布等待状态。主owner只读诊断证明169秒内manifest前后完全相同，Core/Observatory投影均ready；另一次分段计时为167.733秒，其中352次rev-parse累计111.627秒、62次merge-base约20.244秒，Graph加载124.944秒。真实服务日志连续记录timeout，不能把前台0.6秒当后台闭环通过。诊断时原服务也在运行，时长不是隔离benchmark或模型效率比较。

### 同任务限定修复

继续原W7.4/1192，不创建性能任务/helper。主协调台核对clean exact `a7db77a23c96dbb028d08c259fa3b41ddbf9ddc1`、原绑定、scope21/primary participation10及waiting-for-user状态；本修订明确授权为此技术缺口恢复runtime active（reason指向后台超时修复，lifecycle仍implementing），按支持接口导入本修订exact authority、登记以下六路径并fresh gate后才写代码。不得仅把runtime改回active后就声称问题解决，最终必须在fresh waiting-for-user状态下验证发布。

1. 新 `packages/project-orrery-core/src/project_orrery_core/projection_git_cache.py`
2. `packages/project-orrery-core/src/project_orrery_core/collaboration.py`：仅只读Git wrapper接线，禁止改Scope/guard/权限/lifecycle逻辑或mutation runner。
3. `packages/project-orrery-core/src/project_orrery_core/workstream_relations.py`：仅只读Git wrapper接线，不改关系选择/验证/历史语义。
4. `scripts/docsite/build_workstream_relation_graph.py`
5. `skills/project-orrery/assets/project-template/scripts/docsite/build_workstream_relation_graph.py`
6. `docs/validation/2026-09-07-w7-4-graph-planning-preview.md`

只在Observatory provider的一次只读调用里显式进入投影查询作用域；默认CLI、guard、scope refresh、writer和普通Core调用不启用。作用域用调用/线程隔离，异常或嵌套退出恢复原状态，不留下跨请求全局缓存，不monkeypatch进程全局subprocess.run。缓存key包含真实工作目录、完整参数、返回模式及必要环境区分；保留stdout/bytes、returncode与异常行为，不让调用者修改一份共享可变结果。

白名单限rev-parse只读元数据/引用解析，以及明确immutable OID参数的merge-base/rev-list；未知参数/失败查询不缓存，status/diff/写操作不缓存，mutation函数不改。每次作用域最多512项/2MiB结果，达到上限执行原查询而不是丢记录。HEAD/ref查询复用只限该投影窗口；退出后GraphDelivery原本的pre/post manifest与发布复核必须使用真实未缓存输入，漂移仍拒绝发布。缓存不是证据、权限或新事实源。

本段目标是减少重复启动进程，不删来源、不放宽120秒deadline、输入上限、hash/schema/Unknown校验或屏蔽错误；不增加长TTL、后台服务、模型调用或发布开关。Core保持平台中立，Windows隐藏子进程行为保留。root/template入口一致，旧无投影作用域路径保持原执行方式。出现Direct/L3/Unknown或范围外必要文件先返回精确证据，不waive。

### 有界验证与最终交付

仅静态/语法/parity及现有真实provider/HTTP/浏览器检查，不运行suite、旧冻结实验或真实迁移/历史writer。可使用现有169秒/167.733秒诊断作前值；允许一次带命中/实际Git调用数的修改后只读采集与一次正常服务发布观察，真实输入/source_version/50身份/原关系与Unknown保留，不以精简成另一份数据获得提速。声明场景未覆盖则Pending，不伪造fixture来填结果。

重启只限核对后的43871自有服务/进程树，其他服务/W7.5/root产品分支不动。后台须在原120秒限制内实际发布新generation，不仅直接函数调用成功。返回clean Candidate与发布耗时/真实同源结果；产品owner技术审阅后再按修订8单目标流程置waiting-for-user，并实际观察这个fresh状态进入两页。一般化E/Q4自动收尾、用户接受及发布仍未完成。

## 2026-09-07 启动修订8：可见页面跟随版本与本任务交付登记

修订7候选 `d469cca3e62544aa00409a03d1a5de9a904ed358`（源码 `4fe825b06d392b79f3d61bd34791e47225a2e002`）已实现暖态快照复用，产品owner独立重载Personal见50行及generation13/ready。静态复核发现Personal只在loading/stale时退避，Graph hydration在ready后不再schedule；因此“已打开页面随新版本更新”尚未闭环。本节修复既有C/E交付要求，不新增产品方向。

### 原Worker的四文件返工

协调台核对1192 clean exact d469cca/原绑定，按前述受支持流程合入本修订exact authority、刷新post-commit身份和下列四文件新Scope，fresh放行后续接原W7.4，Astra medium standard，不建helper：

- `packages/project-orrery-observatory/src/project_orrery_observatory/active_task_projection.py`
- `scripts/docsite/build_unified_observatory.py`
- `skills/project-orrery/assets/project-template/scripts/docsite/build_unified_observatory.py`
- `docs/validation/2026-09-07-w7-4-graph-planning-preview.md`

只修改现有浏览器侧delivery/Personal更新接线和对应记录，root/template一致；Core、server、缓存/校验语义与W7.5只读。使用现有 `/api/v1/health` 中 `consumers.workstream-graph` 的generation/cache_state/source_fingerprint作廉价版本检查；同一页共用检查结果，不各自反复下载完整数据。正常可见页面约15–30秒检查一次，版本或状态变化才读取相应已发布Graph/Personal内容；不得在浏览器向后台发起完整Core重采集。

首次加载沿用有界warming退避；成功就绪不意味着永久停止跟随。标签隐藏/pagehide时暂停，重新可见或切到对应面板时先核对一次；失败退避且显示未核对/旧快照，不高频重试、不创建模型轮询。不同面板更新时保留必要折叠/选中与导航，不能让后台换图抢走用户当前页或短暂空白；只显示上次快照时明确时间和过期状态，不能把ready旧画面冒充实时。

本段允许静态/JS/Python/parity、真实浏览器只读检查；不运行suite或人为写虚假Plan/任务事件制造变化。可用自然发生的本次代码/文档提交，以及下文已授权的本任务交付状态更新，观察不重载页面的版本跟随；记录具体generation/时间/前后台差异。未取得的分支保持Pending，不以一次就绪外推所有失败场景。

### 技术审阅后的单目标运行登记收尾

产品owner审阅最终候选后可明确通知主协调台，只对原W7.4/1192进行本机operational收尾：预检实际clean Candidate SHA、唯一task绑定、session/Scope与primary participation revision，确认Worker已停止、仍是同一预览任务。通过受支持CLI刷新HEAD/Scope当前性，再用既有session transition将runtime_condition置为 `waiting-for-user`，reason引用本次真实候选预览与Validation；最后刷新/核对primary participation。保持生命周期 `implementing`、原角色/claims、任务身份和代码/分支不变，不伪造review-ready/validated/integrated/closed，不复活旧验证或修改其他任务。

这只是当前已交付任务的明确运行登记维护，不是E/Q4自动收尾产品已实现，不是新增v2历史/分类/关系事件或迁移。无需唤醒Worker做登记，不创建会话，不刷新所有任务。revision/绑定/dirty不匹配或出现新冲突则停止并返回精确差异；不能根据Plan文字直接覆盖实际执行状态。完成后返回一次结构化回执，产品owner据真实来源验证两页显示等待反馈/记录观察而非继续执行。用户体验验收仍由维护者完成。

## 2026-09-07 启动修订7：复用受管快照，解除Personal请求长等待

修订6候选 `7c1e3a793a4983f155c28261a548bbf1758c2645`、源码 `91f3ebbc441276dc8a6e91a46374ca10dd043cad` 已返回；共享身份/来源当次一致，但一次Personal采集约64秒。产品owner核对服务路由仍在每次 `/api/v1/personal/tasks` 与status请求中同步调用完整Core组合；已有GraphDelivery后台生产同一context且snapshot提供已发布projection。因此该等待作为同目标接线缺口处理，不新开性能项目或模型实验。

继续复用原W7.4/1192候选分支；协调台先确认clean exact7c1e3a7、原绑定和post-commit声明差异，再按修订6流程导入本修订exact authority、登记下列五文件Scope并fresh gate。只处理已授权已知L2，禁止waive Unknown/exclusive/L3；不修改root集成或W7.5。Worker已停止后才续接新范围，旧候选证据保留。

本段exact writes：`packages/project-orrery-observatory/src/project_orrery_observatory/active_task_projection.py`、`packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_cache.py`、`scripts/docsite/serve_orrery.py`、`skills/project-orrery/assets/project-template/scripts/docsite/serve_orrery.py`、`docs/validation/2026-09-07-w7-4-graph-planning-preview.md`。Core采集、schema及其他产品路径只读；root/template服务接线保持一致。范围外必要改动先返回依据。

- Graph/Personal通过现有受管GraphDelivery**已验证且已发布的同一snapshot/generation**读取其中的Core planning_context；Personal利用已有planning_loader入口接收该context，不在每个HTTP请求重复完整采集，不新建事实库或后台调度器。不得使用尚未完成projector/发布校验的原始provider回调内容充当有效快照；也不让Core反向依赖Observatory缓存。
- 前台只做有界投影/必要本机detail索引处理，后台由既有manager完成重采集/失效刷新；不对每次status/tasks请求启动新的worker/provider。无需规划配置的旧路径保持原有行为。保留唯一身份、现有本机绑定/辅助关系和来源冲突，不为速度丢失历史行或把无环境任务变成本机执行目标。
- snapshot缺失或后台尚未完成时快速返回明确warming/unavailable及可退避的更新提示，不阻塞请求等待整轮扫描；前端保持“加载中/尚不能判断为空”，不显示假0。已有last-known快照可供显示，但明确时间/generation/cache-state与过期/刷新/失败原因，不能标成当前已核实；两页面跟随同一发布版本切换。读取投影不授执行/关闭权。
- 保留既有异步刷新、取消/关闭语义与原候选隔离cache；不得用长TTL固定数据、忽略Plan变化、放宽hash/安全校验或直接写缓存造PASS。手动刷新只是请求已有刷新路径，不新建模型轮询。界面可按既有受管状态短退避更新，不增加后台无限高频请求。
- 本段允许一次有界真实只读采集计时/函数级成本诊断，以及修改后至多两轮真实HTTP/浏览器计时对照；不运行自动suite/fixture实验或读取Prompt/源码以作遥测。优先让暖态Personal请求低于5秒；未达时记录分段耗时和具体剩余原因，不以Shell快掩盖任务慢、不反复重跑无变化条件。首轮缺快照也应快速给出诚实加载状态。
- 仅重启核对后的43871本候选服务，隐藏窗口；不碰8765/8766、真实任务事件/历史/迁移/删除/发布。交付更新后的Graph/Personal两个URL、服务与Candidate版本、同源generation/身份对照、前后台耗时、冷态/过期状态可见性与未验证项；自动suite及维护者可读性仍Pending。

## 2026-09-07 启动修订6：Personal同源接线与可读预览收口

修订5候选 `454aa7796a6962f18f58951e6a5c24947fdcbdb8`（源码 `b60eee6b3ff1f115ca1e703dee942d9d06ea1ca2`）已由产品owner独立打开43871真实页面、核对DOM与截图；计划/实际分区存在，底层仍是50观察身份、0个新版v2记录，不能把旧v1持久历史说成未保存。它未经过用户体验接受、自动suite或root整合。

原W7.4继续同目标下一切片，无新Worker/helper；新写入前仍需原协调台核对1192 clean exact454aa77、唯一平台绑定、旧scope/participation版本，并按修订5的受支持流程刷新当前身份、在原候选分支合入本修订exact authority、登记下列六文件新Scope并fresh放行。root integration不合流产品。新冲突/Unknown不能waive；旧Candidate和运行服务保留，停止/重启仅允许经过PID/命令/工作目录核对的本候选自身服务。

本段exact writes：

1. `packages/project-orrery-core/src/project_orrery_core/planning_context.py`
2. `packages/project-orrery-observatory/src/project_orrery_observatory/active_task_projection.py`
3. `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_presentation.py`
4. `scripts/docsite/build_workstream_relation_graph.py`
5. `skills/project-orrery/assets/project-template/scripts/docsite/build_workstream_relation_graph.py`
6. `docs/validation/2026-09-07-w7-4-graph-planning-preview.md`

**共享入口**：补 `collect_project_planning_context(project_root, ...)` 作为Core只读组合入口，复用已有Graph/catalog/participation/succession读取与修订5严格Plan解析，不从Personal/Graph各自推断身份或重建事实库。两消费者输出同样的source/version/coverage与独立观察轴，避免同一请求重复读取相同来源；没有配置规划输入的旧路径保持兼容。底层读取不依赖Observatory，避免循环import。坏输入输出有界Unknown/degraded，不用异常空列表伪装无任务。

**Personal**：仅在现有 `active_task_projection.py` 采集/呈现边界接入上述Core结果，沿用原Personal面板委托和动态fragment接口，不修改W7.5持有的 `personal_observatory.py`、classification模块、CLI __main__或作者文档。已有任务保留其可用本机detail绑定；仅持久历史/无环境任务不伪造本机操作入口。按Workstream ID呈现唯一任务，多个执行位置与观察冲突留详情；无身份的工作区不冒充正式任务。合并来源不得把v1历史、v2登记、会话观察互相升级，统计与实际行数/口径一致。

**可理解性**：默认突出本轮计划、已关联的实际任务及“记录待核对”，中文工作包名和明确来源可用于导航，不把映射当任务改名批准或工作包已完成。Personal可复用同源简短计划/实际摘要并链接同页Graph；正常列表使用已有可读名称，技术ID、版本及迁移统计默认折叠。Graph默认摘要用工作包/实际任务数量，不再把“v2登记0”笼统命名为“持久登记0”；详情明确旧历史已保存与尚未接入新版身份记录是两件事。不要增加强制用户确认墙或操作表单；不借收口重设计W7.5组织编辑体验。

**日常更新**：43871候选继续隔离cache和零外网；去掉原预览固定 `ORRERY_PLANNING_AUTHORITY_SHA`，使用配置integration_ref的已提交Plan（显示实际解析SHA），不读dirty作者文件。原源码/Plan引用与未验证历史保留。用正常页面加载及其已有只读刷新接口观察两消费者输入版本/覆盖一致；不为测试提交虚假Plan或写真实任务事件。计划漂移、无缓存重建等自动情景仍留待正式验证授权，不以一次页面加载宣称全部通过。

**并行判断**：共享入口到位后Graph展示与Personal适配在产品上可分工，但当前适配仍修改同一个Core文件且两处需共同收口，首轮由原Worker接续比新增交接更直接。达到稳定入口并提交后，后续登记收尾E/Q4可独立考虑现有owner复用；不要据此自动创建第二任务。本段不是“不允许以后并行”。

允许同修订5的语法/diff/root-template一致性、必要构建和真实浏览器检查，不运行unittest/pytest/自动suite，不做人工Approve、真实迁移/删除、发布或W7.5写入。返回clean Candidate、Graph和Personal两个URL、服务身份、同源数据对照、DOM/截图及未完成项；本Validation顶部更新为真实当前阶段，旧Pending段落明确为执行前历史，避免新会话误读。技术owner继续审阅，用户明早接受体验；E/Q4登记收尾、真实迁移、正式自动验证与整体发布不冒称完成。

## 2026-09-07 启动修订5：原W7.4的C/E只读Graph候选预览

本节是夜间下一段精确范围，覆盖此前仅准备的限制，但不放宽人工体验、真实迁移和发布门。B返工 `c43b3787247ea1886ea688875d3c727aeb8202cb` 已局部审阅通过。为避免预览前修改配置integration_ref及假冒人工整合批准，今晚先在1192原候选分支继续，不合流到root integration，不登记Integrated/Closed。

**接续操作**：主协调台先确认1192实际clean HEAD仍为c43b378、原平台绑定及scope revision10/participation revision4只因旧b7da3c HEAD而过期；仅按受支持Core/CLI核实当前身份并刷新，不继承旧写入权。可在1192现有 `codex/w7-4-durable-identity` 分支非破坏性合入本修订exact authority commit，以保留B源码与本轮作者权威；root与Candidate的变更路径应再次核对，合并冲突停止，不自动选ours/theirs。仅此候选导入不移动root integration ref。协调台自身可在clean/claims released且真实角色不变时快进到本任务说明并刷新自身operational身份。Worker首次产品写入前确认任务说明、code HEAD、新Scope与primary participation，fresh gate必须allowed且无exclusive/L3/Unknown；授权范围内已知L2按受支持确认流程处置。

**唯一执行者**：原W7.4 task `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`，原Workstream ID不变，Astra medium standard，无helper/validator。本段不改W7.5的HEAD/记录/10项dirty；其Unknown不是无冲突，如它阻断当前范围，返回精确原因由产品owner收口，不能代其注册或waive。

**本段可写路径**（仅以下9项；其中一个新Core模块、一个本段结果文档）：

1. `packages/project-orrery-core/src/project_orrery_core/planning_context.py`
2. `packages/project-orrery-core/src/project_orrery_core/workstream_relations.py`
3. `scripts/docsite/build_workstream_relation_graph.py`
4. `skills/project-orrery/assets/project-template/scripts/docsite/build_workstream_relation_graph.py`
5. `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_relation_graph.py`
6. `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_presentation.py`
7. `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_cache.py`
8. `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_delivery.py`
9. `docs/validation/2026-09-07-w7-4-graph-planning-preview.md`

第8项只允许为同一projection传递计划/诊断内容及隔离cache适配所必需的改动；不得另造刷新/通知框架。history.py与v1/v2 schema只读；不改Personal、CLI __main__、serve_orrery、State/DEVLOG/全局入口、测试注册表、release/依赖版本或其他shared契约。如实际必须改范围外文件，先返回缺口，不自行扩大。

实现Design第10节“C/E预览的最小机器可读规划契约”：统一catalog进入Core Graph provider、已有历史/live/native事实分别保留；增加明确的计划/实际呈现及无缓存/来源缺失诊断；现有任务的阶段事实不从计划映射推断。计划输入使用本文件下方明确注解，默认没有配置的其他项目保持兼容，不从自由文本自动构造。root/template脚本保持一致，不硬编码Orrery项目工作包内容到产品代码。

**页面与运行授权**：仅在候选工作树用既有 `scripts/docsite/serve_orrery.py --port <空闲loopback端口> --no-browser` 启动真实本地预览，先核对端口/服务身份，不停止或复用8765/8766现有服务；新服务通过受支持运行路径管理，后台进程隐藏窗口并记录PID/端口/启动命令。设置 `ORRERY_PLANNING_INPUTS=docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md`；隔离Graph派生cache key明确采用 `w7-4-night-preview`（具体环境变量与路径在Validation说明），现有current/last-known缓存不得覆盖。禁止AI/网络生成、真实任务/分类/关系/历史写入、Hook/trust变更。允许候选自身生成的站点/缓存/临时pyc，不把它们提交。仅正常页面访问与只读HTTP/DOM检查；不要用fixture填入真实页面。

**先预览后测试**：允许语法、diff/root-template一致性检查、现有构建与真实浏览器预览；本段不运行自动测试suite，也不把浏览器技术检查当维护者接受。未来focused owner为graph observatory/unified graph drift及planning_context的新测试，须在后续精确验证范围另行放行。本段先交可打开URL、源码/Plan版本、输入coverage/缺口、截图或DOM证据以及State/DEVLOG建议事实摘要；代码clean候选但不关闭W7.4。Personal同源接线、收尾登记E/Q4与完整Graph验收仍未完成，不能缩减总Goal。

### 当前明确规划注解（只读展示，不是新任务登记）

<!-- orrery:plan-packages:v1 -->
```json
{
  "schema_version": 1,
  "plan_id": "orrery-durable-and-quiet-coordination",
  "revision": 1,
  "packages": [
    {"package_id":"A","label":"核对已有任务和记录","line":"持久任务主线","scope_ref":"docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md","depends_on":[],"task_ids":[]},
    {"package_id":"B","label":"让任务记录长期保留","line":"持久任务主线","scope_ref":"docs/validation/2026-09-06-w7-4-durable-identity-core.md","depends_on":[{"package_id":"A","condition":"delivery"}],"task_ids":["W7.4-workstream-history-relation-decision-ux"]},
    {"package_id":"C","label":"在关系图和工作台看见进展","line":"持久任务主线","scope_ref":"docs/validation/2026-09-07-w7-4-graph-planning-preview.md","depends_on":[{"package_id":"B","condition":"interface-ready"}],"task_ids":["W7.4-workstream-history-relation-decision-ux"]},
    {"package_id":"D","label":"释放工作区后还能接着做","line":"持久任务主线","scope_ref":"docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md","depends_on":[{"package_id":"B","condition":"delivery"},{"package_id":"C","condition":"delivery"}],"task_ids":[]},
    {"package_id":"E","label":"按项目现状安排和接续任务","line":"持久任务主线","scope_ref":"docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md","depends_on":[{"package_id":"B","condition":"interface-ready"},{"package_id":"C","condition":"interface-ready"}],"task_ids":[]},
    {"package_id":"Q1","label":"核对宿主通知与已有接口","line":"安静协调","scope_ref":"docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md","depends_on":[],"task_ids":[]},
    {"package_id":"Q2","label":"保存结果并避免重复提醒","line":"安静协调","scope_ref":"docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md","depends_on":[{"package_id":"Q1","condition":"delivery"},{"package_id":"B","condition":"interface-ready"}],"task_ids":[]},
    {"package_id":"Q3","label":"在原会话安静交付结果","line":"安静协调","scope_ref":"docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md","depends_on":[{"package_id":"Q2","condition":"delivery"}],"task_ids":[]},
    {"package_id":"Q4","label":"自动核对变化和补齐登记","line":"安静协调","scope_ref":"docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md","depends_on":[{"package_id":"E","condition":"interface-ready"}],"task_ids":[]},
    {"package_id":"Q5","label":"一起验收不中断的工作流程","line":"安静协调","scope_ref":"docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md","depends_on":[{"package_id":"Q3","condition":"delivery"},{"package_id":"Q4","condition":"delivery"}],"task_ids":[]}
  ]
}
```

上述工作包沿已批准A–E/Q1–Q5线路，仅明确有据的展示映射。C本次只派发Graph/E输入先行部分，不表示Personal已派发；E/Q2的interface-ready依赖不等于必须等前置整包关闭，也不自动批准并行。无task_ids只表示没有本注解确认的实际任务映射，不能宣称从未执行过准备工作。

## 2026-09-06 启动修订1：新协调入口与有界A/Q1准备

### 身份、权威与执行配置

- 产品/决策owner：当前会话 `01a06c88-8547-72d3-929a-1d729aa2176c`；原产品中央不再接收本轮普通回执。
- 主执行协调台：`01a06ef1-b5dd-7280-b922-4790dd453b3e`，当前标题“Orrery · 执行协调台 · 备用”，worktree `2311`。名称不影响其被维护者明确指定的角色；无需改名或新建会话。
- 停用原协调台 `01a063ed-30bc-7630-9680-75e31dd4eb16`。不发送新派发，不归档/删除/恢复其异常旧turn；不编辑底层宿主session。
- 代码参照固定为 `b7d1867370dabe6d01f157a529a6c1c12aef3895`；任务说明版本为包含本修订及ADR-0038～0042正式化的exact commit，由reference-only交接提供。另读 `378284a29acb40ed43ae8372255f73f686aeac04` 的W7.5 amendment 2，保护其既有授权与dirty工作，不能以主树旧Plan覆盖。
- 本轮Worker偏好：`gpt-6-astra` / `medium` / standard，禁止自动启用加速或创建helper/validator。该配置只应用于明确复用并接续的本轮执行任务，不批量改变已有会话。
- 账户自然重置前先做紧凑接手；启动较长Worker工作前重新查询实际额度，不推断已重置、不消费重置券。普通任务不新加任意Token预算；本修订不授权付费模型实验。

### 当前允许动作

1. 协调台读取exact权威和必要来源，只读核对自己worktree/role binding。可在自己的干净工作树快进到任务说明版本，并通过现有受支持CLI/API登记真实 `operational/execution-coordination`、released claims；只写本机自身participation及显式角色绑定，不伪造Workstream session，不修改旧协调台或Worker记录。不支持安全切换则报告精确缺口，不猜角色。
2. 合并完成A/Q1只读准备：核对U2.4/U2.5/W7.4证据、当前共享记录/Graph、现有schema与接口、相关写入重叠。限定项目相关来源，不全量读取聊天或无界扫描所有工作树。
3. 优先查已有W7.4任务 `01a05d61-c0fb-7de1-b9ab-867a38ec3b58` 的身份和可恢复能力；原目录不存在不自动认定任务不存在。可在查重后复用原会话做只读调查；当前不得新建平台任务、INT/helper/validator或执行写入。W7.5 `01a06c74-8d75-7183-bd80-447d6b3c27fe` / `7ebb`继续保留，不能扩范围或覆盖。
4. 返回一次紧凑准备结果：可复用owner与平台ID、实际可恢复基线、持久身份方案、首个schema/产品最小变更面的exact paths、拟用focused验证、跨路线接口及冲突。输出是调查材料，不是需求批准或验证PASS。

### 产品写入门与后续

本修订只授权准备和上述自身Local-only角色接续。不得修改Core/CLI/schema/Skill/Observer产品、真实历史/分类/关系事件、W7.5 dirty内容、测试注册表或其他任务状态；不启动服务、自动回收、迁移修复、模型实验、push/main/tag/release。

A/Q1结果供当前产品owner补齐首个精确实施scope并提交后，再由同一协调台接续该唯一owner；这是工程范围收口，不要求维护者重复批准已确认的产品方向。若涉及新的产品取舍/权限扩张，才升级维护者。优先修复持久登记和无缓存重建；Plan/实际最小Graph自动呈现仍是C/E的必要交付。

协调台确认接收后结束当前派发轮次，不循环等待Worker。普通生命周期留在协调台；本准备阶段结束时仅将上述一次结果发给当前产品owner。该一次显式回传不宣称quiet通知链路已经实现。所有后续实际并行须fresh Scope和明确文件归属，不按预览图直接放行。

## 顺序

## 2026-09-06 启动修订4：整合者schema bootstrap，Worker只读消费

修订3已由协调台完成3735声明revision3刷新；原finding已resolved。W7.4 fresh refresh仍exit5，findings为0，但新v2 schema路径触发 `schema-migration` exclusive L3。产品owner核对 `evaluate_scope_expansion` 确认exclusive是独立硬门；修订2将schema列入Worker写入范围不符合现有路径，不得靠确认或修改守卫绕过。

复用W3.1/此前W8的integrator-owned bootstrap方式：维护者已授权的当前唯一整合owner（本会话）在干净integration工作树创建且仅创建 `packages/project-orrery-core/src/project_orrery_core/schema/workstream-history-index-v2.json`，按Design首段B契约完成strict schema及隔离正负样例校验。不得改v1 schema、history实现、CLI/Graph/Skill或真实事件；不得新增bootstrap会话。先提交本授权，再提交独立schema资源与其验证回执。

schema固定四类typed payload：registration、status-observed、delivery-referenced、binding-observed；使用原workstream_id，事件链/CAS/hash与来源声明遵守Design；不赋予关闭、分类、执行或删除权限。字段明细以中央提交的schema资源为唯一实现契约，Worker不能另写兼容草稿。

bootstrap完成后主协调台消费最终exact SHA，将schema路径从W7.4 expected_writes移除但保留为只读依赖；Worker可写范围缩为history模块、新tests/test_workstream_history.py、本段Validation三文件。自身/1192仅在clean且无产品写入时快进、重新绑定实际identity/Scope/participation，再fresh检查。只有无exclusive/L3/Unknown且local_work_allowed=true才唤醒同一W7.4执行；若剩余L2来自本三文件已授权范围，按受支持的本机确认程序核对并处理，不添加新写入面。新冲突保持失败关闭。

此修订仅修正schema所有权，不增加功能范围、不自动确认关系或关闭任务；旧frozen分支与W7.5保持原状。bootstrap回执通过不代表Core实现或整体验收完成。

## 2026-09-06 启动修订3：刷新唯一旧operational声明

启动修订2已恢复1192隔离worktree、分支 `codex/w7-4-durable-identity`、原W7.4平台绑定和fresh scope revision 7，零产品写入。唯一阻塞 `finding-c1255674250f31da637b` 来自3735的product-decision participation旧HEAD，非已证实的产品文件重叠；不得waive Unknown。

当前产品/唯一整合owner授权主协调台通过现有受支持Core/CLI追加这一个operational声明的下一revision，前置条件为：目标 `D:\tool\Codex\.j-b3194a416d82ed8b\worktrees\3735\project-orrery`，worktree ID `local-287fe6aa47175e0691f2cedb`，branch `refs/heads/codex/w8-1-coordination-binding-authority`，实际clean HEAD `378284a29acb40ed43ae8372255f73f686aeac04`；现有participation revision 2，旧head `b7d1867370dabe6d01f157a529a6c1c12aef3895`，operational/product-decision、active、claims released。保持真实角色/状态与released claims，只绑定最新实际identity，不创建Workstream session、不赋写入权、不唤醒或移动3735会话、不修改其代码/HEAD。目标dirty、revision或角色不符则停止并报告差异。

之后协调台可将自身clean worktree及1192的零写入worktree快进到本修订任务说明SHA，通过受支持接口更新自身operational声明及W7.4 scope/binding/primary participation到实际identity，再fresh检查。只在 `local_work_allowed=true`、无blocking finding时向同一W7.4 task派发修订2四文件产品任务；出现其他Unknown/Direct/L3不扩大授权。不能为此创建新Agent或反复全量读取；已读未变权威复用，补读本修订和必要差异即可。

## 2026-09-06 启动修订2：复用W7.4完成Core持久身份首段

### 已收到的准备结果与本地核对

新协调台已确认自身operational/current/released及平台绑定，额度查询为primary 1% used，未使用reset。候选owner为既有W7.4 task `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`；原工作树退出，branch与frozen `fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd`仍在。不得改写这份冻结候选或把其旧Validation升级。当前root代码已包含history模块；没有 `tests/test_workstream_history.py`，schema入口实际为 `schema.py`。这些只读核对纠正了准备报告中的建议路径，不是产品测试证据。

### 复用与代码基线

本次是同一未闭合W7.4目标的持久性返工，沿用Workstream ID `W7.4-workstream-history-relation-decision-ux`，不另建任务。使用该会话原目标目录 `D:\tool\Codex\.j-b3194a416d82ed8b\worktrees\1192\project-orrery`（恢复前须确认实际平台绑定一致且路径不存在/未被占用），从包含本启动修订的exact authority SHA建立新的linked worktree和分支 `codex/w7-4-durable-identity`。原frozen分支保留不动。若宿主绑定不是该目录，不强行迁移或修改session文件，返回实际不一致证据。

协调台可用受支持的Git/Core/CLI恢复这一隔离环境，注册同一Workstream新的scope revision/平台绑定并按ADR-0034登记primary参与，准确保留旧冻结证据。预期写入、code/task-description version与安全检查通过后，再向原task发送reference-only恢复消息，配置Astra medium标准速度。禁止新会话/helper/validator。缺失/冲突不能用伪造session或忽略其他工作树解决。

### 唯一可写文件

- `packages/project-orrery-core/src/project_orrery_core/workstream_history.py`
- 新 `packages/project-orrery-core/src/project_orrery_core/schema/workstream-history-index-v2.json`
- 新 `tests/test_workstream_history.py`
- 新 `docs/validation/2026-09-06-w7-4-durable-identity-core.md`

schema直接沿现有history模块读取方式加载；不需要改不存在的schema/__init__.py，也不预先获得schema.py写权限。旧v1 schema、所有CLI/Personal/Graph/Skill/package/CI registry、全局State/DEVLOG/PROGRESS/HANDOFF均不在首段写入范围。原W7.4旧Plan/Validation不重写。

### 工作与验证

落实Design“首段B契约限定”，提供严格v2注册/追加/inspect/catalog基础能力。只在隔离临时Git fixture写事件；禁止给真实self-host记录追加/迁移事件。focused验证限定新测试模块，覆盖v1字节/行为兼容、目录/cache缺失后身份可查询、CAS/幂等、损坏链诊断、来源非升级、隐私和read-only无副作用；必要Python语法及diff检查允许。每轮只对新修正针对性复测，不跑全suite、正式Fast/Checkpoint/Promotion或修改注册表以凑通过。

先交付clean source commit与本段Validation，作为Core开发候选，不声称完整W7.4关闭/整合或Graph恢复。已有test inventory没有此模块，因此CI映射/正式候选门由后续独立精确收口，不假称新focused结果已进入Hosted覆盖。

本段有界结果含affected-State/DEVLOG应更新的事实摘要与代码/验证引用，由当前唯一整合者在合流时同步，避免同W7.5竞争共享作者文件。该例外只限本四文件首段，不取消一般State同步义务。

### 返回与下一步

普通阻塞回主协调台处理；模型/宿主身份不可恢复或需要超范围文件时返回具体缺口。完成后发一次candidate-ready回执给主协调台，由其按当前产品owner路线转交；不循环等待。产品owner检查后决定下一精确scope和是否合流。此授权不允许真实迁移、清理、自动回收、通知接线、main/push/release或重跑旧W7.4验收。

以下先分析现有工程，再给工作包和并行结论。工作包不是已经创建的 Worker，也不表示需要每包新开会话。

### 当前工程状态（2026-09-05 只读核对）

| 影响安排的现状 | 安排结论 |
|---|---|
| 已有历史/关系/绑定/关闭/维护模块，但历史接续不完整 | 复用并补齐，不重建数据库；先证据对账再确定兼容扩展 |
| W7.4/U2.5提交仍在、原工作树已退出；W7.4验证仍Pending | 优先核对和恢复已有成果，不把它们当作已验证的当前执行环境 |
| W7.5有Personal/CLI和共享文档未提交改动 | 原任务保留；本轮涉及同路径的工作必须协调，不能覆盖 |
| 自动回收已有W6后续线路且依赖历史readiness | 首轮先证明历史与接续可靠，不同时启用自动删除 |

具体版本和诊断依据见[验收清单的规划输入](../../validation/2026-09-05-durable-task-retention-and-resumption.md#规划输入核对2026-09-05)。运行状态会变化，Plan不复制完整控制快照。

### 这份安排是否消费了Graph共用状态

上一版分析直接读取Git registry、W7.5 worktree-private session/Scope和作者Plan/Validation，属于Graph使用的部分底层来源，但没有通过统一控制快照生成调度分析。本次补读共享Graph第7版投影：W7.5仍为implementing/active、W3.1为stale；U2.5/W7.4缺失；`blocking_dependencies=[]`、`execution_capability=false`。这份投影不完整且不能证明实时写入活动，因此空依赖绝不作为“全部可并行”的依据。

当前 `control_snapshot.py` 从调用方提供的事实生成紧凑响应，不自动发现/修复所有缺失身份；Graph cache也不是另一套任务真相。首轮仍需把相关持久记录、关系、Scope与Git现状对账，再由Agent形成有依据的安排。现有程序尚未提供完整的ready/blocked/parallel-eligible调度结论，本Plan中的并行分析是规划判断，不是已运行调度器的结果。

### 工作包、先后和验收点

| 工作包（非任务编号） | 输入依赖 | 可交付结果 | 实现责任建议 |
|---|---|---|---|
| A：现有数据/代码对账与兼容契约 | 当前基线和已有证据 | 恢复字段证据表、schema迁移方案、exact文件范围、拟用验证owner | 首选一个现有历史owner接续；缺少工作树不自动等于必须新建任务 |
| B：持久身份与更新链 | A契约经审阅并提交 | writer/reader、幂等/CAS、迁移及中断处理 | 与A同一执行owner，避免把紧耦合schema和实现拆开 |
| C：Graph/Personal查询与重建 | B接口稳定；W7.5重叠写入已明确处置 | 同源投影、身份缺失诊断、无缓存重建和真实图预览 | 首轮仍由同一owner完成；Personal只做必要数据接线，不重排UI |
| D：受控回收后接续 | B、C达到要求，必要交付引用可读 | 隔离环境的回收/恢复记录、宿主查询结果、能力限制 | 复用同一owner和现有维护/adapter模块；不另建validator会话 |
| E：统一规划接入 | B/C共享事实reader稳定；最终与D联合验收，但开发不必等待D完成 | 有界采集输入、缺失/过期诊断、Plan安排依据与派发前复核 | 独立验收包，优先同一Worker接续；涉及dispatch/CLI范围须单独明确，不自动另建会话 |
| 后续：真实自动策略和其他Harness | D通过、独立授权与范围 | 策略启用及每宿主证据 | 留给W6/adapter后续线路，不属于当前执行承诺 |

### Worker并行分析

**单线默认一个primary Worker，零helper；A→B→C提供共享读取接口后，D与E不存在必须整包串行的业务依赖。** 同一Worker仍可顺序完成以节约上下文；跨路线是否值得启用第二个Worker取决于exact Scope和共享接口，不因图上分支就自动新建。最终验收覆盖D/E共同接续情景。

- A中的证据盘点与接口草拟可以在同一Agent内批量读取，不需要并行Agent。
- B完成前，C不能自行发明reader字段，D不能假设历史readiness已成立，因此不提前启动这两个Worker。
- W7.5已经有独立工作树，但其Personal、CLI入口和共享文档写入与C重叠；独立目录只提供隔离，不消除合流冲突。允许本轮做无重叠的只读A；产品并行必须先通过fresh Scope检查，C等W7.5写入冻结/释放并完成显式重叠处置后再进场。这里只等待写入协调，不要求W7.5整个产品完成才可开始A/B。
- 在首个宿主闭环通过之后，其他Harness适配才可能独立并行；需稳定Core接口、各自文件范围、可核对测试环境以及用户给定的并发/成本权限。本轮不启用。
- owner候选优先核对已有W7.4会话/任务绑定与上下文价值；当前只完成仓库层重叠分析，尚未做平台恢复能力和fresh Scope审计，不能据此宣称某Worker已获执行权限。若需新任务/新会话，先返回确切必要性，遵守查重与授权。

### 具体执行步骤

1. **只读证据盘点**：逐项核对 U2.4/U2.5/W7.4 身份、关系、历史、Git refs 与必要验收引用。为每个字段标明 verified/observed/unknown；不归责未查明的工作树移除原因。
2. **Schema 与 owner 方案**：复用 history 模块及共享存储，提交兼容旧 strict-records 的版本化模型、幂等/CAS和查询契约；关系与组织事实不复制所有权。处理旧 schema 仅能表达 retired/closed、严格字段以及缺省值的限制。
3. **持久接续实现**：登记/关键节点 writer、相同身份 reader、Graph/Personal 接线、缺失来源诊断、原子刷新与重建。先隔离 fixture 验证；真实修复使用逐项证据绑定的 dry-run，实际追加需在后续 scope 中明确授权。
4. **无缓存重建验收**：使用隔离 cache 或受控副本，不删除用户现有缓存。验证已核实身份和关系在目录退出、重启、重新生成时保持一致；不把 Unknown 恢复成活动事实。
5. **受控回收—接续**：仅使用新建的测试 fixture 环境和已授权宿主测试范围。任务仍可查询，结果/验证引用可读，原/新会话路径和 fresh Scope 可靠；不触碰真实 W7.5 dirty 工作树。
6. **单独评审下一阶段**：评审项目级自动回收策略、保留期和多 Harness 能力矩阵。第一阶段通过不自动开启真实删除、scheduler 或其他宿主接入。

### 2026-09-05 新增工作包E（2026-09-06澄清：共享reader可用后即可开始）

- 先盘点 `control_snapshot.py`、`coordination_transport.py`、相关CLI与dispatch消费者的现有接口；提交拟修改的精确路径和检查点，不笼统改写所有AGENTS/Skill。
- 建立从持久记录、关系、binding/participation和Scope实际采集的统一规划入口，带版本、覆盖范围、来源与Unknown；不拿Graph空依赖当作无阻塞。
- 在既有规划/交接路径消费该入口，Plan只留复用/拆分/并行理由与输入引用。该集成是本组新增产品工作，不再仅作为后续建议。
- 接入区分中央planning输入与协调台execution-preflight输入：前者用于形成Plan，后者比较相关revision/绑定/Scope/资源变化，未变时不重做规划；Worker只接收本任务必要输入。不要为三个用途建立三份事实存储。
- 明确中央拥有正式工作包与并行方案，协调台只在Plan授权内局部排序/等待；越界返回产品决定，不重复整个计划。补充同任务返工、绑定更换、误关闭纠正及独立修复的身份判定案例。
- 会话选择先过滤授权/宿主能力/隔离/写入冲突，再比较上下文相关性、恢复成本及并行/合流收益。仅消费有界摘要与可用遥测，不为查重读取完整聊天；新任务身份不自动新建会话，原会话异常或过期可更换。
- 缓存遥测按宿主能力可选消费，未提供保持Unknown，不自建缓存优化器或凭会话ID估算费用；已有上下文复用与模型输入缓存分别记录。测试使用固定输入/stub，不为这项优化新开模型对照实验或修改宿主请求配置。
- 派发前fresh检查输入漂移与写入资格；使用受控fixture验证，不真实派发新任务。
- 2026-09-06补充：E负责将已授权提交/接入版本/绑定变更/交付停止后的运行登记同步接入确定性流程，并提供漏同步时的有界安全补齐入口；Q4消费结果、调用同一入口，不新建writer。具体权限、CAS、部分失败与验证版本不升级边界见[协作Design 5.1](../../design/quiet-coordination-and-current-context.md#51-关键操作后自动同步登记2026-09-06实施澄清)，验收由[协作清单的关键操作登记同步](../../validation/2026-09-06-quiet-coordination-and-current-context.md#关键操作登记同步待验收2026-09-06)统一持有。此项未实现、未派发，不改变W7.4首段B及当前返工范围。
- 验证一个已有任务应复用、一个有明确依赖应等待、一个输入缺失只能条件式安排、一个初始可行但派发前发生冲突的案例。不要通过真实创建多个Agent来测试任务膨胀。

## 实现前必须补充的精确执行配置

- 唯一执行 owner 的查重结果及是否可复用；不预先创建 helper/validator。
- exact code baseline、task-description SHA、schema bootstrap 与 expected file list。
- 受控测试目标和一次性 real-data repair 的精确授权（若有）。
- 按风险匹配的 focused owner IDs；不重放全部历史 suites、不用改动行数替代风险判断。
- 阶段结果写入 affected State、Validation、DEVLOG 的责任；全局入口由唯一整合者更新。

## 非目标

不修改 W7.5 UI、不实现轻量 bug 通道、角色化 AGENTS、中央通知/等待治理、Claude 执行接入、执行/并行 Graph lens、Team/remote 权限、默认发布或实际批量回收。相关讨论保留为后续，不视为本轮顺带授权。

统一规划输入与派发前复核已纳入E；自动调度算法、自动创建任务与Graph执行视图仍不在范围内。

2026-09-06 预览及近期产品接线要求：A/Q1先共同明确身份/接口与本轮登记保全，B和Q2仅在接口约定稳定且Scope无冲突时可分线。E交付共享输入接口即可被Q4消费，不要求E全部关闭。计划图是审阅辅助，不登记执行节点。维护者要求基础完成后优先补产品Graph最小“计划安排/实际进展”同源投影与日常自动刷新；此项尚待精确实施范围，不以静态图代替，也不混同完整自动调度器。

交付范围澄清：上一段“尚待精确实施范围”仅指文件/API和验证owner准备，不表示产品要求尚未确定。C/E必须收口计划/实际最小投影并接入已有自动刷新；没有此项真实验收，本轮不能宣布完整交付。不新增独立Worker或要求维护者再次批准“应该自动更新”。此前排除Graph执行视图的表述仅排除完整调度引擎和高级可视化，不排除此处已确认的最小计划/实际呈现。
