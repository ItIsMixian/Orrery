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

## 2026-09-10 实施修订：同包读取选择的显式更新

原生Scope从43推进至52时，现有签发会形成新binding；旧订阅固定binding导致后续合法交付无法纳入。因此补齐ADR0055的显式读取选择维护，不改变其默认不扩范围/停用撤销边界。不是新增任务身份、自动扩大选择或旧事件迁移。

原6178沿既有白名单实现CLI显式subscription-update及Core受控更新：输入新的当前有效read context、精确selection和预期订阅revision；不得通过改文件、删订阅或重新enable实现。旧签名选择和停用证据保留，更新有界、条件发布且可追溯；订阅已停用/撤销时拒绝，旧并发更新不能复活它。更新前后project/root/common/store/actor/host及信任来源边界相同，选择对应同一plan_id/package_id/workstream_id和不扩大的required范围；真实来源/canonical binding核对，不信调用方自述“同包”。不支持新增包、扩大scope或换身份；这些仍需另外明确授权。include_future不得从false隐式提升。旧v1已启用记录继续可读，新更新格式不通过丢字段适配旧reader。

后台只读消费新的已签选择；不自动生成选择更新、写grant、bind或验收。刷新中的旧lease不可冒称已消费新选择；中断/冲突保全并返回可判定状态，未确认更新不得继续标fresh。停用仍为终态，不增加重新启用能力。更新次数/字节有界，达到上限拒绝，不截断审计历史。无需新线程、数据库、schema文件或依赖。

本修订写集仍限原read_subscription.py、CLI operations.py、task_operation_projection.py、workstream_graph_cache.py、tests/test_read_subscription.py、tests/test_graph_operation_http.py及本Validation；其它产品文件不动。State由中央整合同步，原W7.5 dirty成果不触碰。先纯规则，后一个有限临时真实旧绑定→新绑定→显式更新→新记录可见用例（500子进程上限、零外网、无浏览器），包括错包/范围扩大/旧revision/撤销/停用/中断拒绝和历史保留。实际生产订阅/事件不由Worker修改。

完整接续安排：中央在此代码审阅后，以新的明确registry版本和有效范围引用建立下一次真实Q4绑定，旧registry6事件保留历史，避免同版双current；不回退native Scope。真实grant和验证input先由独立作者提交，实际工具调用成功后才标该调用已验证。读取选择更新只由中央按此同包边界显式执行；不删改旧订阅/事件冒充迁移。累计coverage必须来自实际对应版本/证据，不拿旧505工具实现覆盖后来持续读取代码，不手填complete或删除required范围。

本批任务说明提交后保持代码基线稳定至交回。仅针对实际过期项沿已有维护授权做一次公开定向校准，不循环九树、不confirm Unknown/Direct/L3；本包已有共享文件归属不重分发，不新开Worker。
