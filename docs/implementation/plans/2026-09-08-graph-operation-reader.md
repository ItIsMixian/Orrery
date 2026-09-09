# Graph正式操作记录只读接线

Status: Approved implementation of existing Graph consumer scope

Date: 2026-09-08

Parent: [自动记录链Plan](2026-09-08-task-operation-recording.md)的Graph消费范围。

## 执行配置

原W7.4、原恢复树D:/coding warehouse/project-orrery-recovery/w7-4-20260908、原模型/分支；已验收36a5088与中央568aa74保留。后端接口以已整合的0d17ca01b78976a42464bee6d8186571e5e121c6（合流44ebdef）为输入，普通记录currentness沿已确认ADR0053。不新建Worker/worktree，不再做一轮总调查。

## 完整结果与已有边界

实现已有受支持Local read context→query_operations→Graph交付/反馈/close/reopen历史展示与既有缓存合并刷新。仅服务所有者显式提供已有签发read locator，固定使用服务自身ROOT与受支持common身份；可新增服务启动参数--operation-context-ref（默认未配置，不持久化凭据），不得从HTTP参数选择任意project、context或权限。恢复必须核descriptor真实mode=read；无配置显示未配置，失效保留上次可读快照并标过期，不静默签发/降权/prepare/创建key或grant。启动参数只是已有授权只读locator的传递，不产生新信任来源。

新增纯只读projection adapter复用resume_local_context/query_operations：以稳定绑定和版本关联现有包，packages/history反映完整receipt前缀，events中的pending不可驱动已完成状态，cursor校验和错误恢复保持同源。与作者过渡观察冲突时明确冲突/来源版本，不按标题覆盖或把历史read当当前执行/当前批准。返回currentness_scope、source_write_authority与relation_scope不丢失；局部来源不覆盖图上其它任务。

沿现有缓存/页面刷新生命周期有界消费，不增scheduler、全Git/provider重采集或逐帧查询。请求中不prepare、不调用writer，未配置时不尝试发现/创建上下文。结构/动效与用户已验收版本保持；真正状态变化才更新相应节点和历史。

消费者保持bounded-grant-only/Unknown，不把空consumers当none、不自动收起未知消费者锚点；完整消费者契约不在本次写入范围。此为现有已批准只读消费机制的实施，不标整条自动链已上线。

## 精确写入面

packages/project-orrery-observatory/src/project_orrery_observatory/下新增task_operation_projection.py，修改workstream_experience.py、workstream_graph_cache.py、unified_observatory.py；root和skills/project-orrery/assets/project-template下scripts/docsite/serve_orrery.py；docs/validation/2026-09-08-graph-operation-reader.md。共7路径。Core writer、schema、planning_context和凭据/授权配置不写。若现有缓存必须额外build入口才可接，先报具体符号/路径，不私加全目录权限。

## 交付与验证

### 2026-09-09 后继：真实HTTP读取闭环

原Graph在原恢复树/分支/模型续接已有缺少的HTTP证据，不重做已交源码。临时受控项目经真实Local prepare/read与正式操作写入，再由真正统一服务HTTP路由返回Graph，证明同绑定的一次交付增量到HTTP payload，不只直接调UnifiedState方法。既有隔离loopback授权内实施，不代表当前用户项目上线。

精确两路径：新tests/test_graph_operation_http.py、docs/validation/2026-09-08-graph-operation-pipeline.md。产品接口只读，具体缺陷报中央，不重新占已转给6178的两旧测试。最多两个场景覆盖真实读取增量及无效/write引用拒绝，可同临时服务复用；不伪造ready、不跑browser/UI/几何/lint、不改用户8765/43872/43871，不外网/模型/雷达/真实grant。测试own临时端口/进程并可靠结束，不新增常驻服务。无法禁用不受控网络/任务时停止启动并报缺口。

阶段actual expected仅两路径；用正规入口无损维护且相关reader版本统一后才引入新字段，不删字段兼容旧程序。与6178四路径无交集，重Git准备由协调台串行，单场景500子进程上限，不重跑旧矩阵。交实际请求/响应来源与结果、候选及未覆盖边界，HTTP通过不冒充浏览器体验或真实部署。

### 2026-09-09 正常来源跨提交进度收口

原卡片与消费者候选已整合；按task-operation-recording Design新增的当前来源内容核验段，原Graph复用原恢复树/身份/模型接续。精确六路径：Core operation_consumer_sources.py；Observatory task_operation_projection.py、workstream_graph_cache.py；tests/test_task_operation_projection.py、tests/test_graph_operation_pipeline.py；docs/validation/2026-09-08-graph-operation-pipeline.md。允许提炼复用已有只读绑定预核，不新增文件/schema/权限或修改CLI/服务配置/consumer-domain作者文档。先读本提交和父Design并正常无损登记/fresh，基线需保留ad729b5、45e2aca及中央CRLF修复，不重建session或丢历史。

先用真实临时Local与正常当前来源复现：无关提交推进integration且Plan内容不变，卡片不应失去已记录进度；随后只改Plan内容且registry/IDs不变，旧记录应待核对。再实现后台有界内容证明及普通读取Git0，覆盖冷启动已存在旧绑定、后台准备失败/在途不阻塞快照、来源代际不匹配、新绑定未预核、固定旧预览不能混用当前证明。测试可用既有内部数据/API方法和后台刷新机制，不运行浏览器/视觉/几何测试，不注入当前用户项目事件或启动其服务。按受影响单项串行，不重跑未变411秒或旧消费者全矩阵；若真实边界缺陷不能在六路径表达，先给精确差异，不另起同义设计或削弱检查。

最终交普通exact候选与已测/未测证据；不宣称已解决一小时read过期、保存配置、真实启用或自动收拢。额度检查点35%停止新步骤，40%上限，不新增第三产品Worker或购买/重置额度。

### 2026-09-09 并行换行兼容修复（原EXCL接续）

Graph真实管线发现Core _plan_blocks把CRLF中的CR收入Package ID导致合法Plan被拒绝。原EXCL容量交付已结束，复用原6a37分支/工作树/模型，独立修复本输入兼容缺口，不等待Graph重新承担五路径外源码。任务说明为包含本段的提交，基线至少包含容量整合a50f26a；与Graph五路径及6178十一写集无交集，不新建managed树或第四Worker。

精确写集：packages/project-orrery-core/src/project_orrery_core/planning_context.py、新增tests/test_plan_package_line_endings.py、docs/validation/2026-09-08-graph-operation-reader.md三路径。仅在用途块解析边界规范化CRLF以等价支持LF，不改原始文档字节/commit/blob指纹、来源版本比较、权限或其它解析语义；重复/错ID/错anchor/缺Purpose仍拒绝。覆盖LF/CRLF等价、混合换行、围栏代码伪块、重复/错误ID及anchor负例，普通纯解析测试不启动Git或服务；不得仅把fixture改LF而留下真实用户输入缺口。

读取exact范围后登记新Scope并走原生准入；本任务不恢复已经丢失的旧metadata历史，也不能将新准入当旧历史保全。禁止用write_workstream_session重建已有session作currentness维护，保全当前已存字段，不能从摘要补回旧ack/findings。若支持入口不能无损维护当前session，报告具体门，不私写覆盖。仅必要支持的参与/Scope更新，不改真实grant/key/操作/服务/网络；测试通过交普通exact候选供中央审阅，协调台只处理真实阻塞及结果，一条回执，不逐项抄送。

### 2026-09-09 未完成结果：卡片进度的正式来源投影

维护者随后明确要求优先完成真实正式记录驱动的Graph进度。当前消费者四路径在安全边界保全，运行中的有界测试可结束，不丢弃工作；本段卡片进度优先切入，消费者自动收拢后移，不再等待其整包完成。原Graph继续原恢复树/身份/模型，登记本段五路径并完成fresh准入后写入，不将旧消费者Scope当本段授权。中央负责既有正式只读来源的真实启用准备与入口整合，18/16容量修复由第三Worker独立继续；实际grant/key和用户项目事件仍不得在准备中偷写，最后启用前明确必要权限和影响。此优先级不要求先完成自动归档，亦不把只读详情接线冒充完整自动进度。

中央源码复核发现当前attach_operation_records仅附operation_records与current_note，不修改卡片status/visual；现有隔离测试只证明记录内容和hash变化。因此不能把它称为“当前卡片交付/验收进度自动更新”已完成。本段落实父Plan第45行的同源增量显示，不新增事实优先权或放宽历史来源边界。按上段维护者最新优先级，在保全消费者后切换精确Scope，不追加第四Worker。

精确写集：Observatory task_operation_projection.py、workstream_experience.py，tests/test_task_operation_projection.py、tests/test_graph_operation_pipeline.py，以及docs/validation/2026-09-08-graph-operation-pipeline.md共5路径。消费真实完整receipt前缀，在唯一、精确匹配的当前包绑定且来源ready时，把正式记录明确标成“记录中的交付/验收/收尾”维度，卡片可见而非只藏在详情；不将历史read提升为当前执行/源码权限，运行和整合维度仍取各自来源。作者兼容观察与正式记录的真实冲突须在卡片明确显示待核对并保留双方，不用last-write-wins；缺失/多binding/错版本/过期不升级完成，pending不推动完成。收拢判断沿ADR0054的独立消费者来源，不从上述卡片状态推定可以归档。

验收必须断言正式delivery、局部/完整feedback、close、reopen导致的对应卡片可见进度内容，而非仅hash或详情数组变化；分别覆盖作者观察缺失、相容、冲突、局部coverage、stale和错binding。复用已有真实Local管线，不造用户项目事件；数据层隔离测试按debt-closeout授权，UI自动测试继续禁。相同节点身份、focus/zoom与已验收动效保留，不重做全图。若正式记录缺少完成维度的证据，不补猜字段，应准确显示已有记录和未知部分。

用户禁UI/tests/lint/自动检查先视觉继续；允许正常必要生成与自有43872更新，不动43871，不运行模型或更改网络设置。可交未配置/明确过期的真实界面及源码接线，不捏造生产操作来演示；正式跨操作自动更新的受控验证仍待对应用户授权，不因这次任务自动写当前项目事件/反馈/close。Pending逐项标注，正常提交保存代码不伪造正式freeze receipt。

首写前读取本exact Plan、登记7路径并fresh准入；普通排错/同范围实现继续到完整可交付代码及明确限制。原协调台只处理真实准入阻塞，不代替Worker实现或再写总准备。
