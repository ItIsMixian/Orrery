# Q4持续读取完整交付

Status: Authorized — ADR-0055 Accepted；实施/验证尚未完成
Date: 2026-09-09
Authority: [ADR-0055](../../decisions/0055-project-local-persistent-read-subscription.md)

<a id="package-Q4"></a>
## Package Q4: 重启与到期后持续读取

Package ID: Q4
Purpose: 一次明确启用后，正常启动观测台即可在原授权范围内持续读取正式任务记录；停用或核验失败明确停止，不依赖中央反复手工换引用。

本修订落实既有scope-q4-persistent-reading，不新增工作包、不改已签主Plan或既有正式事件。Q4完整目标仍含正常工作流登记；本结果不等于整个Q4结项。

## Approved Design

Core拥有订阅、身份/范围核验、停用/撤销与短期读取恢复；CLI提供显式启用、查看、停用；既有统一启动器发现当前项目已启用订阅，Graph后台使用同一受控读取器。默认关闭，一次性--operation-context-ref兼容，不自动把旧引用升级为持续授权。

订阅绑定实际project/common/root、actor/host、可验证来源和精确读取选择。当前真实启用仅沿现有Q4读取选择；范围内新事件可增量消费，新包/新来源/不相容版本不得隐式加入。来源身份与本机设置分开；不启Team或远程访问。

不得循环prepare_local_context(history_ref=...)冒充安全续期。恢复前及持续消费期间核验当前订阅状态、相关撤销、信任材料、身份与范围；过期旧引用不是持续授权证据。保留历史读取与当前执行权的区别，不加全树源码fresh前置。

有界后台刷新/退避，不在HTTP请求线程跑Git或签发。停用/撤销后旧reader不能继续标fresh；用受支持锁/条件写入防止并发旧续期复活订阅。短期材料有界、可恢复，不无限积累至archive上限；不删除交付/作者/审计历史，不重定义旧context schema，损坏或丢失信任材料fail closed，不重建issuer。

## 唯一执行者与白名单

原6178 / W8.4-event-driven-execution-coordination，原分支和独立目录，不新建会话。中央独占作者文档/全局登记/真实首次启用/用户服务部署；协调台仅单线交接和必要准入维护，不写产品。

完整实现、普通排错和验证写入白名单：

- packages/project-orrery-core/src/project_orrery_core/read_subscription.py（新内部模块）
- packages/project-orrery-core/src/project_orrery_core/local_operation_adapter.py
- packages/project-orrery-core/src/project_orrery_core/operation_context.py
- packages/project-orrery-cli/src/project_orrery_cli/operations.py
- packages/project-orrery-observatory/src/project_orrery_observatory/task_operation_projection.py
- packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_cache.py
- scripts/docsite/serve_orrery.py
- tests/test_read_subscription.py（新）
- tests/test_graph_operation_http.py
- docs/validation/2026-09-09-q4-persistent-reading.md
- docs/state/documentation-system.md（仅本候选事实）

复用既有CLI与统一启动入口，不引入依赖、新公共发布契约或另一个常驻服务。不改旧schema、collaboration/bootstrap、安装器、AI设置、Graph绘制动效或根PROGRESS/HANDOFF。白名单外必要改动一次列清，由中央处理实质修订，不绕门。

首次/恢复产品写入前读取登记exact任务说明版本。必要正常scope追加/身份/participation维护沿既有公开授权执行，保留字段、备份、成果；不重建session、不确认Unknown/Direct/L3、不循环九树维护。协调台先核实原Graph已交付且无并写，再给共享文件独占窗口。中央本批提交后保持基线稳定到候选交付；普通实现选择不反复修订作者版本。

## 相邻范围

上游复用已整合正式读取/签发/增量Graph及完整显式delivery-workflow，不重做容量/CAS/卡片。下游为真实正常交付→自动消费的Q4整体验收。B/C/E整包不因本项完成而倒推完成；新任务身份或旧W编号重命名不在范围。

## 验收与交付边界

1. 默认关闭不读正式源；显式启用后普通启动不带读引用也能读取，另一个进程重启仍成功。
2. 可控时钟越过短期到期后安全继续；范围内新增正式事件进入Graph，无手改进度，不能只证明旧快照显示。
3. 停用/撤销、来源/身份替换、越范围、损坏/丢失、过期无法恢复停止fresh；并发旧续期不能复活订阅。
4. 重复恢复材料数量有界且不丢历史；写中断保全可判定，未知结果不盲重试；HTTP线程零Git/模型调用。
5. 一次性读取兼容，保持read-only/execution-capability、Personal零网络、write context拒绝与未知消费者暂留。
6. 不跑Graph浏览器/UI自动验证；先纯规则，再有限临时项目/独立进程/HTTP数据验证，记录耗时和子进程数，不反复全矩阵。中央技术审阅后才部署8765并启用当前Q4已选范围，不改保存AI设置。

一次交付exact候选SHA、路径、分层证据与剩余缺口；普通中间进度留执行任务，只有真实阻塞或可审阅结果上报。真实普通启动和到期恢复通过后才能称长期读取上线；不写用户接受/close，不删除normal-recording剩余。
