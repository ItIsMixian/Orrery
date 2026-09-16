# 工作包状态颜色验证

## 2026-09-16 撤除已部署读回

候选a984454中央源码审阅、26定向PASS0.016s后整合b90154e。仅Validation新增段落冲突，保留两侧原文后解决；用户草稿从保全stash f00bb3baea234e1cafa4e98f26723c6f333b8303恢复并核Git内容一致，stash及三个PO保留。

按同源正常停止/唯一端口核验后启动新服务241352，未修改Q4订阅或记录。实际HTTP panel无--delivered与“已交付，非验收”额外图例，图例色块数4；随后generation120/reader ready/freshtrue/cursor7/package1/计划证明ready。不是浏览器视觉验收或其它包验收完成，不变更任何accepted/close事实。

当前体验结论：维护者拒绝a1fffcc新增石色及额外图例；技术回归PASS不能覆盖该拒绝。原Plan已追加撤除专用色块的窄返工，保留交付事实、不造验收，当前Pending。

## 2026-09-16 撤除额外颜色候选

按 authority `eff50b83c672b85410e057db78b2d9c28c8d6cd8` 最新 dated Plan，保留代码基线 `371d193da63be18c4ff744b014a87c6fb36ed353`，相关产品字节一致，不为作者修订重复 FF。仅原四路径修改。

- 删除 `--delivered` 石色变量、专用填充/边框色、专用文字着色及额外图例色块；交付卡片共享既有 recorded/unknown 中性配色，不新增调色方案。
- 保留 `delivered` 数据分类、实线与已交付文字；没有请求不变紫、没有接受不变绿。未开始仍为原虚线，已有运行、阻塞、验收和返工判断没有修改。布局、动效及交互保持不变。
- 一次普通 fresh 后读回 current/findings=[] 的纯 L2；中央确认 exact session `1ed71b40403529d09cea502f648e2f5419eb485811465976573880d9695d98a8`，公开完整 CAS 确认成功（chunkf96811）：local_work_allowed=true、findings=[]，最终 version `112f2cdf0dd306f7b2df9a7bd8853e610832c9423e5d55bcb0c27a45d212f4e4`，backup `89ca8b25af6c6789d84e7dbe629718fbb54ea1a46ba6f70411189cbad0a3c006.json`。Scope60/17 expected 不变，无 peer 维护。
- 下述定向命令 26 tests PASS / 0.018s（chunkcd1310），`git diff --check` PASS。断言覆盖无新增颜色变量/专用文字色、图例仅原四色、共享中性色与实线，以及交付文字/非验收/非未开始的保留；原安全语义回归仍通过。

本轮仅源候选，未启动或更新服务、未跑浏览器或全套测试、未写正式记录。技术结果不是用户体验接受；真实部署与体验仍待中央接续。下文石色为被拒绝的历史候选，不代表当前方案。

## 2026-09-16 真实体验返工

维护者反馈大片pending紫色及已交K0/C0灰虚线，原显示候选技术通过不构成体验通过。按 `7de1b2d077919a5fbbe6adb09e3754ee53de587f` dated Plan 在原四路径返工，已准备独立候选，待技术审阅与真实体验读回；未改验收记录。

### 本次结果（替代下文首版 pending 配色结论）

- 作者 `pending` 无论有无 candidate 均只表示“验收安排待核对”，不表示在等用户，不从自由 note 推断已接受或请求。详情保留作者来源并解释缺少请求、责任及范围依据。
- 运行 Unknown 时，当前可信的完整交付使用独立 `delivered` 实线、石色边框，非绿非紫；标题保留已交事实及运行未知/未提请说明。过期正式交付仍不获当前交付色。真实运行/阻塞及暂停仍分别显示，不抹去运行轴。
- 验收绿色、旧版本不迁移、重开及返工保守规则保持，历史接受记录仍在详情；技术审阅仍不是人工接受。不改变原始作者/正式记录，不自动补 feedback。
- 图例明确紫色仅供有明确用户请求依据的状态，当前来源未提供；现有输入不会生成待用户验收紫卡。没有伪造新字段或假生产者来凑正例。

### 准入与回归

干净 FF 到 7de1b2d，公开自身 participation77→78，仅更新版本观察，原 state/role/claim 保持；一次 fresh 得 findings=[] 纯 L2，中央受托确认后公开完整 CAS 成功。最终 session `06fb097bc7e365570a6e53eacd05cdf620bc7ebd4fd838600d93232c5f88b9eb`，local_work_allowed=true（chunke2642f），backup `a30743a992e23b2d2e3ddde794ededfc93b0e6dc85d1ef87b8794f055f4b0e7e.json`。未扩大 expected 或维修 peer。

同下述定向命令，26 tests PASS / 0.016s（chunka19042），`git diff --check` PASS。新增真实当前 registry12/作者观察经 Core `_parse_progress`、`_bind_progress` 再完整 `build_experience_model` 的回归，遍历来源状态而不硬编码包 ID；覆盖 pending/no-candidate、已交 not-requested、源对象逐字典不变，以及正式当前/过期交付实线区别。旧接受与新交付、重开/返工、多包 Unknown 等既有定向例一并通过。无浏览器/HTTP/全套/真实事件测试、无部署。

明确请求正例暂无法由真实契约提供：`workstream-package-progress-v1.json` 无责任/验收类型/请求引用/当前覆盖绑定字段；`task_operations.py` 提供交付、技术审阅、真实反馈和重开请求，未提供“等待某用户验收”的请求投影。需要生产侧给出可信请求引用、责任/类型、版本覆盖及撤销/完成当前性，由中央另核精确契约；本四路径不扩 schema/writer。保守显示修复已做，不宣称完整验收责任链已打通。

## 首版候选历史（不是本轮体验验收）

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
