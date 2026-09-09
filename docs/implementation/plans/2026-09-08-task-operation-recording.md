# 自动记录链：正式操作到进度与历史

Status: Backend implementation authorized after scope admission; Graph consumer follows frozen interface

Date: 2026-09-08

Design: [自动操作记录](../../design/task-operation-recording.md)

Validation: [Pending](../../validation/2026-09-08-task-operation-recording.md)

## 执行归属与已有成果

### 2026-09-09 后继：准备入口组合本机同步

显式sync已整合b864bb0，维护者要求继续完整接线。原6178沿原分支/模型/目录，将正式task-operations prepare入口加入显式opt-in先同步选项（如--sync-native），无需调用者另造七字段JSON串两命令。程序从实际目标取得完整旧session/Scope/identity条件，沿sync_local_execution本机owner/冲突门，不把条件当权限、不自动confirm L2；保留默认prepare及普通record/query行为。只接受原有显式--project/--policy等受支持输入，不把fixture/read路径升级成write。

同步拒绝/未知则不prepare；同步成功而prepare失败明确保留维护成果并报告准备未完成，不回滚、不伪造context。既有prepare仍核实际授权，不创建新grant/信任来源或绕门。实际已current不重复写入，未承诺后台捕获任意Git/宿主事件。此为现有正式操作准备的组合，不新增持久协议或权限。

精确四路径：CLI operations.py、Core execution_planning.py、新tests/test_operation_prepare_sync.py、docs/validation/2026-09-08-task-operation-recording.md。包源码前缀沿本Plan。其它旧二十路径不作为本阶段实际占用，正常无损登记/fresh，不声明却写入或重新占Graph测试均禁止。先纯测默认不维护/参数拒绝/真实条件采集/调用顺序/失败保全/幂等，最多一个临时原生组合例、500子进程上限，与Graph重Git串行。无真实session/grant/key/反馈、服务/模型/发布。交exact及最短调用示例，不称opt-in封装等于无人干预自动化。

维护者明确要求立即推进。后端复用原6178任务01a0671b-3759-7d40-a9f1-0ef6231c2c4e、原分支/模型/工作树；原反馈候选ff7b73b/Q2候选及stash不动，导入中央已整合反馈/接口基线并保留双边历史。Graph原W7.4先完成当前用户交互小修，待后端接口冻结后由原Graph owner接线；不能两个执行者同时改Graph文件。中央承担全链整合，不能把后端局部候选当全部完成。

这项归现有E/Q4/K3与C的接线结果，不新建任务系列、调度器、数据库、managed树或额外Agent。人类称呼“自动记录链”，具体派发按下方路径而非泛称整个Core。

## 中央资源先行

本轮最小资源补充已授权：task-operation-v1新增reopen以表达明确用户重开且无负面反馈的情况，字段/边界见Design。中央修改资源，原后端10路径内实现/隔离验证，原范围与权限不扩大；资源到达前继续其它kind并对纯重开返回unsupported，不伪装成bind/rework。

本说明提交后，中央仅bootstrap Core schema/task-operation-v1.json和schema/task-operation-context-v1.json两资源，再给exact提交；Worker只读消费，不改schema.py或旧schema。资源无法表达Design的确切案例时报告最小字段差异，中央修资源；不通过另起草案绕独占门。CLI __main__最后由中央接入。

## 后端精确写集（原6178）

Core前缀packages/project-orrery-core/src/project_orrery_core/：新增task_operations.py、operation_context.py；修改feedback_coverage.py仅受控来源/交付resolver适配并保旧fixture兼容，workstream_history.py仅已有v2可表达引用的可选受控存储上下文，不改旧strict。

CLI：新增packages/project-orrery-cli/src/project_orrery_cli/operations.py。

验证文件：tests/test_feedback_coverage.py、新tests/test_task_operations.py、tests/test_operation_context.py、tests/fixtures/task-operations/scenarios.json、docs/validation/2026-09-08-task-operation-recording.md。共10路径。不得改Graph/serve/现有协调事件与投递writer/原schema/AGENTS或根入口文档。

完整实现prepare、bind、部分/完整delivery、必要技术review依据、授权代录feedback、明确rework、版本沿用、close、query/cursor及恢复，不只交字段/纯构造器。真实来源适配若缺支持必须明确unsupported并给最小缺口，不能声称全链完成；已授权可实现部分继续，不以一次报告结束任务。

只允许隔离临时项目中走新writer及受控adapter案例，禁止对用户真实项目注入任务/反馈/接受/close、修改成员权限/删除/网络/push。普通操作拦截subprocess验证零Git；prepare必要检查与普通路径分别计数。沿已批准后端有界测试，当前Graph用户禁测不被本Plan解除，勿重跑旧反馈/保全全suite。

## Graph消费精确写面（接口冻结后原W7.4）

维护者已通过用途/Plan阅读及两项交互修复，并明确要求原Graph继续历史收录。责任划分：后端生成并持久化package close/交付/反馈证据；Graph负责同包稳定身份的历史条目/用途版本/交付/验收/连线展示、执行按消费者留锚点与收拢。不能将后端输入依赖解释为历史收录不属Graph，不能把已有底层任务历史当包历史已完成。

在最终后端接口未冻结时，原Graph可沿当前既有UI/reader授权完整核对并推进无需新接口的视图结构、按现有明确收尾来源的过滤与关联、选中暂留/返回等代码；无close证据不制造关闭。新task_operation_projection、cache/服务增量接线仍需下文exact接口SHA及准入，不提前并写后端或声称整链运行。将真正被接口阻塞的剩余点一次列明，不能整项只等待或另做无关装饰。新可体验结果必须向维护者一次通知，等待明确回馈，不反复提醒未变化内容。

Core planning_context.py；Observatory新增task_operation_projection.py、修改workstream_experience.py/workstream_graph_cache.py；root/template scripts/docsite/serve_orrery.py；tests/test_task_operation_projection.py及本Validation。该阶段必须另有exact接口交付SHA和明确准入消息才产品写入，不能现在并写。保留文档阅读/EXCL/HTTP安全与用户已认可视觉。

## 完成定义

单会话与多Agent用同一正式入口，执行任务正确绑定包，交付/反馈/局部返工/明确收尾可靠落盘，图增量显示且已收尾包及关系进入历史、必要时执行锚点保留。没有手填package-progress或手改HTML才能演示的步骤；原作者观察作为兼容来源明确降级/冲突。工作树存在与否不决定历史是否存在。

只验收已支持宿主/context路径；源码、隔离通过、实际启用、用户接受、发布分别报告。各阶段完整候选回中央，真实应用与测试授权不混用，不关闭/回收原任务或树。
