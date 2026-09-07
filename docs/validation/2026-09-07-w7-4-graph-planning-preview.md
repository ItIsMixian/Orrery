# W7.4 C/E只读Graph与规划预览

Date: 2026-09-07

Status: Pending — no implementation or user acceptance

Plan: [启动修订5](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md#2026-09-07-启动修订5原w74的ce只读graph候选预览)

Design: [统一规划接入及机器可读契约](../design/durable-task-retention-and-resumption.md#10-统一规划接入让安排真正消费项目状态)

## 本段验收条件

- 原W7.4复用，Candidate包含已审阅B源码与exact任务说明；首写前fresh身份/Scope/participation合法。不把导入作者权威的候选merge冒充root集成或人工Approve。
- Graph读取既有真实v1/live/native和v2 catalog，保留来源、冲突、Unknown；无目录/cache不代表身份不存在，无v2不声称已迁移。不得使用手填fixture替代self-host事实。
- 计划由显式Plan注解和exact source SHA驱动，非法/缺失输入可解释降级；中文计划名、计划依赖和实际任务分开，B/C同一任务映射不复制实际身份。未派发计划不假冒正在执行。
- 复用原ELK和managed自动刷新；新增Plan/v2输入的fingerprint与输出匹配。预览派生cache隔离，不覆盖现有服务缓存；来源失败不静默发表空成功。
- 真实可打开URL、候选HEAD、Plan SHA、输入coverage/未登记数量、浏览器截图/DOM与服务PID/命令留存。窗口隐藏，不停止8765/8766，不调用模型/外网/真实事件writer。
- 仅静态/语法/一致性/构建与浏览器预览；自动suite Pending、人工可读性验收Pending。后续测试应覆盖合法后缀持久任务、Plan漂移自动更新、无native root及损坏源降级、分页/路径隐私/只读无副作用。未映射CI不冒称Hosted覆盖。
- 不改W7.5 Personal/CLI脏文件；Personal同源接线及E/Q4登记收尾明确未完成，不把本Graph切片当整个Goal完成。

## 结果

Pending。尚未生成本段页面或执行本段产品检查。实施后追加版本化结果与下一段所需State/DEVLOG事实摘要，保留原失败与未覆盖项。

## 2026-09-07 候选预览 v1（Worktree，非集成/人工接受）

### 身份与版本

- exact authority：`0b5670cbb2c822146f736a967f8c59c9f847edc4`；起点：`7e6f5a44b8e046cfdd4ca9af55892a26c7bfc1a7`。
- 产品源码：`b60eee6b3ff1f115ca1e703dee942d9d06ea1ca2`；本结果文档随后独立提交，最终Candidate由回执指定。
- 原1192 / `codex/w7-4-durable-identity` / `W7.4-workstream-history-relation-decision-ux`；平台绑定仍为 `project-orrery-codex` / `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`。
- 首写前工具证据：Scope revision12，2026-09-07T04:08:28Z fresh refresh为 `local_work_allowed=true`、L0 `scope-unchanged`、findings空、exclusive资源空；primary participation revision5为current/active。历史B三路径只是committed观察，没有写入。
- 7个产品路径和本Validation在九路径内；delivery模块无需修改。未修改CLI、serve_orrery、v1/v2 schema、history实现、Personal、W7.5或全局State/DEVLOG入口。

### 实现范围

- 新Core reader只读取显式Plan标记及已提交blob：8输入/256KiB文档/64工作包/128依赖/每包8任务上限，严格字段/标识/中文label/docs路径/重复/端点/循环校验。失败返回planning-unavailable/degraded，不从自由文本猜依赖。
- catalog与真实Graph/live/native/v1观察分层；v2-only身份可出现为Unknown节点，不从身份登记或delivery观察产生关系、当前Scope、Closed或执行权。规划映射不会复制实际身份，保留观察来源、冲突、缺口及participation声明。
- 页面增加中文作者计划ELK图、独立实际关系画布、计划100%/适合窗口、同事实文字计划、关联实际任务与折叠来源详情。任务观察明确不等于工作包状态。未声明映射不等于此前没有准备工作。
- 原managed刷新继续使用有界fingerprint：Plan解析与manifest共用reader/路径规范，exact源码SHA/blob进入指纹；现有history输入树包含identity-events，新增projection接线版本。没有新增模型轮询或真实writer。
- root/template构建脚本现在相同（同时补齐模板中既有participation provider缺口）；使用真实self-host provider，没有fixture替代。

### 预览服务与隔离

- URL：<http://127.0.0.1:43871/#workstream-relation-graph>。
- 最终源码服务启动：`C:\Users\1\anaconda3\python.exe -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser`，工作目录为1192；隐藏窗口PID `254252`。启动前确认端口未占用、候选runtime marker不存在，未停止/复用8765或8766。
- 环境：`ORRERY_PLANNING_INPUTS=docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md`；`ORRERY_PLANNING_AUTHORITY_SHA=0b5670cbb2c822146f736a967f8c59c9f847edc4`；`ORRERY_GRAPH_CACHE_KEY=w7-4-night-preview`；`ORRERY_TEST_NO_EXTERNAL_NETWORK=1`；PYTHONPATH为本候选Core/CLI/Observatory源码目录。
- 派生cache：`git-common:orrery/cache/workstream-graph-preview-w7-4-night-preview/`，与默认`workstream-graph-v1/current.json`及`last-known.json`隔离；未覆盖默认缓存。候选生成物不提交。
- 首版/中间候选PID `200552`/`235148`仅用于本次预览，核对命令身份后停止自身进程树以加载修改；旧浏览器tab2控制超时，改用同浏览器新tab3恢复检查。没有访问旧43741服务。
- 内置runtime helper保持既有路径；health观察broker not-configured、Team stopped、协调模型调用0、事件数75。没有请求问答/刷新生成，也没有发送真实事件、迁移、关系/分类writer或Hook/trust操作。

### 已取得的有界证据

- Python `py_compile`（7文件）、呈现JS `node --check`、`git diff --check`和root/template `git diff --no-index`通过；没有运行自动测试suite。
- committed Plan解析：ready、1份输入、10工作包，source blob `c3d87b525ad834c490f923e179714c420ac94629`，34478 bytes，diagnostics空。Plan注解revision1与任务说明“启动修订5”是不同版本维度。
- 首版真实浏览器DOM/截图显示50个观察身份、v2登记0、待补登记50、关联1个实际任务；B/C均指向原W7.4，不产生两个任务。计划和实际两组ELK完成，旧的11条归档恢复关系继续在真实页面可见。这只证明页面技术呈现，不冒充维护者接受。
- 最终源码服务已提供HTTP Graph projection；版本切换期间明确报告`cached-stale`/`source-fingerprint-changed`，未将旧缓存声称为当前。最终稳定页面证据在后续补充段记录。

### 未完成与后续事实摘要

- 自动suite、Plan漂移注入、合法后缀v2目录端到端、无native root/损坏源/分页/隐私负例均Pending；本轮不写fixture、真实事件或作者Plan来制造这些场景。既有B证据不冒充本段Graph验证。
- 真实项目v2记录仍为0；50待补登记是缺口，不是完成迁移。接口就绪与交付依赖仅为规划条件，不从任务状态自动判定满足或并行可执行。
- 预览固定到exact作者SHA；未配置显式SHA时reader按配置integration_ref解析。没有声称本轮已实验验证Plan提交漂移自动刷新。
- Personal同源接线、E/Q4登记收尾、完整Graph/人工可读性验收、W7.4关闭、集成、Promotion与发布均未完成。
- 建议整合者后续State/DEVLOG事实摘要：新增候选只读planning_context及Graph分层预览；实际来源/持久登记缺口保留；独立cache与exact Plan来源接线已实现，仅静态/真实预览证据，不是consumer-ready或整体Goal完成。本分支未改全局入口。

### 最终源码页面证据补充

- PID254252在`2026-09-07T04:25:14.007181Z`完成新源码generation；只读HTTP `/api/v1/workstreams/graph`：status/cache_state均ready，reason=`atomic-refresh-complete`，provider_runs_since_start=1，projection为35节点/19关系。源目录覆盖50身份与实际关系画布筛选后的节点数不是同一统计口径。
- 最终DOM：`[data-wg-planning] h3`为“计划做什么，实际做到哪”；`.wg-plan-scroll[data-layout-ready=true]`包含10个工作包和12条规划边；`#workstream-relation-graph[data-wg-layout-ready=true]`证明实际图ELK也完成。该证据来自真实页面DOM，不读取浏览器隐藏运行时对象。
- 计划中文节点包括“核对已有任务和记录”“让任务记录长期保留”“在关系图和工作台看见进展”“释放工作区后还能接着做”“按项目现状安排和接续任务”及Q1–Q5中文label。8个未声明映射的包未伪装为正在执行；B/C关联的实际卡片只有1个。
- 交互检查：“适合计划窗口”后canvas width约861、viewport width865；“计划100%”恢复原比例；点击B打开关联任务区域，`.wg-plan-records > div`数量1，文本为“实现中 · 进行中 · 证据待确认”和“尚未持久登记；已有会话/历史不视作迁移完成”。这是任务观察，不是B/C工作包完成结论。
- Plan SHA仍为`0b5670c...`，catalog ready，missing_mapped_task_count=0；v2_registered_count=0、v2_unregistered_count=50、mapped_task_count=1。未写真实历史来填平缺口。
- 本段最后用量查询为周额度8%（夜间起点5%）；未使用reset或提速。没有启动后续阶段。
