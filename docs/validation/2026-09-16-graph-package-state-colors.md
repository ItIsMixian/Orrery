# 工作包状态颜色验证

## 2026-09-16 真实体验返工

维护者反馈大片pending紫色及已交K0/C0灰虚线，原显示候选技术通过不构成体验通过。已批准原Plan dated返工，当前Pending：区分待用户请求与一般pending，保留交付事实与运行未知，真实来源形状回归。未改验收记录。

Status: Candidate prepared — display semantics only; review and deployment pending
Authority: [Approved Plan](../implementation/plans/2026-09-16-graph-package-state-colors.md)

## 范围与准入

基线 `765ccc84c6a4faad17552f74040ac3dade73ffe3`，原 C / W7.4 恢复树。仅修改 Plan 四路径，无 schema、生命周期 writer、正式操作、订阅、用户服务或生成 HTML 写入。

首次 fresh 遇 6178 participation Unknown 后停止；原 owner 维护后，自身 part76 仅旧 HEAD，公开 CAS 同步 part77，state/role/claim 不变。一次 fresh 得 findings=[] 的纯 L2，中央受托确认后公开 CAS fresh、追加两条精确缺项、后置 fresh 均成功。最终 session version `117366e136968425ea05efe48aef866bc72b3fe7f1ac16b5b1df4714f7ec8555`，findings=[]，local_work_allowed=true（chunk404d45）。原 expected 与历史保留；中途工具连接断开先读回，确认 append 尚未发生才恢复该步骤。

## 已实现的显示语义

- 可信单包执行观察：实施/调查/验证蓝色，明确冲突/异常/等待人工输入黄色；单纯输入条件未就绪不自行把正在执行改成受阻。
- 部分交付为独立附加轴，不代替运行状态。明确 pending 显示紫色；已交但未提请、等待技术审阅不使用紫色。
- 采用当前正式验收判定；旧版本等价交付不携带验收，重开不沿用整卡绿色。作者接受观察须有候选版本，部分交付的接受只作子范围说明；详情明确标记作者观察，不冒充正式操作。
- 并发执行优先蓝色，保留验收说明。暂停/空闲/离线、未开始、冲突/过期/缺失来源分别说明，灰框原因直接显示在卡片，线型有区分。
- 图例使用同组颜色变量；详情单列验收及其来源。维持既有布局、字号、交互与动效，不改用户已经验收的图结构。

## 定向证据

命令：`python -B -X utf8 -m unittest tests.test_task_operation_projection.PackageColorDisplayTests tests.test_workstream_relation_graph_observatory.PackageColorLegendTests tests.test_graph_operation_http.RuntimeDeliverySummaryTests -q`

23 tests PASS / 0.012s（chunkde959c）；12 个新增纯显示/图例用例及 11 个既有运行/交付摘要用例。覆盖共享执行者不互涂蓝、部分交付、明确阻塞、暂停/未开始、过期/冲突、明确 pending 与未提请/技术审阅、对应验收、旧版等价交付、重开/返工及运行与验收并存。`git diff --check` PASS。未跑全 suite、真实 native 测试、HTTP/浏览器自动化或视觉验收；未启动模型或重启服务，不能声称真实页面已更新。

## 明确保留的来源缺口

本候选是“显示语义修复，不含多包当前活动绑定”。Core `collaboration.py` 产生会话 phase/runtime，`workstream_relations.py::_node_from_session` 输出 workstream 级观察，没有当前活动的 plan/package/scope 绑定；Graph `apply_runtime_display` 因而仍不将共享 host active 分配给任意包。`planning_context.py::_parse_progress/_bind_progress` 与 `workstream-package-progress-v1.json` 是作者交付/整合/验收观察，契约明确不提供 runtime；`task_operation_projection.py::_recorded_progress` 仅历史收据，不能推断正在执行。

后续需可信生产路径提供当前 plan/package/范围版本与 session 对应、包级运行阶段和阻塞原因及有效性/冲突依据，由中央收拢精确契约和接线范围。本候选不解析作者 note、不硬编码包 ID、不新增虚构活动字段；不能宣称整个包级运行来源已接通。多包明确活动归属正例须等真实来源契约后补，当前只验证缺归属保守显示。
