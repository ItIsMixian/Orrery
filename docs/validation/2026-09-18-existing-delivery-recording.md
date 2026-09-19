# 已有交付记录解耦验证

Status: Locally integrated and central/Solo technically accepted; live graph preservation verified
Date: 2026-09-18
Scope: SMALL-CHANGE / recording-decoupling，ADR-0064。

待验证：已核实历史目标正确选择记录准备；未知/混合新交付权限仍完整准入；无关提交/中央草稿/peer 观察不误拦；身份/Scope/授权/交付/证据/审阅/存储变化仍拒绝；旧上下文不静默升级；普通记录 Git0；跨进程恢复、验收、关闭及执行视图收敛。生产 Q4/历史八项记录不动。

## 实施与准入

权威起点35e720936e6d6600e72a5ca56b5a4f5684706405。当前会话自行在隔离分支 codex/recording-decoupling 实施，没有派发 Agent。首次真实准入发现原6178仍声明五个重叠路径；核其任务已结束、工作树干净且HEAD已是整合分支祖先后，经公开 refresh/release/participation 交接五路径，保留全部备份/其它声明/Q4账本。原Scope86→87；本次Scope2经中央受托L2确认，allowed=true、0 findings。没有用候选修改自己的准入器。

实现仅 local_operation_adapter.py：先核独立作者和实际历史目标，再选择 existing-delivery-recording-v1；新交付仍完整原生准入。已有交付记录只固定身份/授权Scope、显式证据/批准来源、相关原生审阅和存储，不固定无关peer、HEAD/index或目录成员。旧签名快照不改；普通恢复不产生源码权。具体失效输入出现在错误中。

## 验证

- 基线23项PASS，修改后27项PASS；最终合并选择92项PASS/23.607秒（身份/依赖、原生新交付门、授权责任、证据、容量和调用编排）。不是全仓测试。
- 一条临时真实Local链：test_existing_delivery_records_survive_unrelated_commits_and_restart PASS/179.481秒，652子进程。沿真实旧bind/delivery、独立作者精确历史目标、中央授权Solo技术验收与close，添加无关提交及未登记linked树/草稿；prepare禁止调用peer扫描，后续提交后普通resume/query Git0；独立Python进程恢复读回closed=true/closure=valid；修改相关技术证据后有效性失效。原订阅字节和旧账本事件字节保留。没有真实项目授权/验收事件或网络。
- 该代表链重复产品批准0次；无关提交/草稿未拦截。准备链外的真实源码接管仍使用旧完整门，其开销未被这项改动消除，不承诺新交付或全部协作都已提速。
- 两项首次回归失败已区分处理：旧参与枚举测试仍写257，改为既有512上限+1；prepare先核授权后选择检查，旧快速通道夹具改验缺授权拒绝，另保留新交付stale拒绝测试。一次新测试插入位置错误已修，最终92PASS含这些检查。
- 十三类历史撤销/篡改旧测试实现未删，本次未重跑其完整native矩阵；不把复用证据写成重新通过。新链明确覆盖相关证据变动拒绝。

当前结论是本会话技术自审，不称独立审阅或用户体验验收。最终整合、测试登记、实际8765执行视图保全及本任务正式记录状态另据实补充，不把临时项目close冒充生产close。

## 本地整合

候选927b62a经受支持freeze入口固定并本地FF；整合复跑暴露测试夹具依赖真实root作者锚，2ab4357仅隔离该夹具，产品字节未改。最终44项整合检查PASS/0.289秒；12项执行视图/历史/聚焦收敛测试PASS/0.113秒（初次GBK编码失败，以Python UTF-8模式通过，无产品改动）。六项新测试及一个改名测试已登记。未push/公开发布。

两份用户草稿从stash dba2274c2670db19fc7d660e14a89cc041ae73df原样恢复，hash分别84C2C302…/47C916AD…一致，备份保留。真实8765初查未监听。Q4账本/订阅未改，本包记录作者技术结果，不伪造生产operation close。

## 实际服务与执行视图

按维护者要求从项目根启动可见8765 Console，无隐藏服务。真实HTTP generation162、reader ready、Q4 cursor10/hash889d16ab…保持；SMALL-CHANGE投影实际含本次2ab4357完整版本及新增交付说明，visual=accepted。执行视图函数消费实际HTTP数据核8项人工closed，默认隐藏C0/EXCL/DOC-DEMO，保留K0/B/C/E/K3为未闭下游锚点，历史8项全在且聚焦找回。没有UI自动化或改配色。

本次隔离执行工作树经公开release释放全部7项声明，Scope3、participation retired/claims released，未删除工作树/分支/历史。此为执行资源退出，不冒充原生integrated close或生产task-operation close；本次技术交付/验收是作者记录，真实操作闭环证据来自临时项目。后续正常新交付仍需原完整准入，本变更不承诺整个协作生命周期已全部解耦。

## 用户要求补正式关闭后的实际停点

### 本次后继实际结果（旧停点保留为历史）

最终服务核对：9108f08整合后4项AuthorityMaterialReuseTests PASS/0.221秒。按要求仅启动项目根可见8765 Console，保持同一实例完成冷准备。实际HTTP generation165、Graph/operation reader ready，legacy-default与small-change来源均fresh/ready，分别Q4与RECORDING-REPAIR closed=true、closure_current.status=valid、pending为空，cursor14/hash33bcb77b…未新增事件。独立“记录流程修复”节点可见。既有只读收敛脚本消费实际HTTP模型及真实Node视图函数，8项人工关闭、默认隐藏C0/DOC-DEMO/EXCL、保留K0/B/C/E/K3下游锚点、全部历史及聚焦恢复均通过。无UI自动化、重放关闭、公开发布或工作树删除；服务冷准备延迟仍存在，不由ready结果推称即时加载。

重启接续：高水位材料复用补丁保全且字节未改，复用暂停前16项定向PASS。复用已完成的持久多源诊断：前三轮因冷准备预算未ready，第4轮33.073秒两来源及两份Plan proof均ready，currentness fresh、未耗尽预算。单项证明诊断也完成，当前Q4与RECORDING-REPAIR绑定matched；不重跑原实现链或重写11–14事件。恢复后原四路径Scope8正常准入、0 findings；本轮只固定/整合候选并验证真实Console。

独立collaboration-improvements/RECORDING-REPAIR已登记，源27b9a05；当前中央绑定到自己的原执行树，不复用不支持rebind的旧会话。独立作者ff1cdc5a追加精确任务grant，原Q4 grant不变；公开authority-continuation保全旧默认订阅后锚2→3，仅追加review策略白名单。

真实bind/delivery/technical-acceptance/close分别写入revision11/12/13/14，最后cursor hash33bcb77b2bf1b8d6d2e53374603e274cb6cc8959ee2c4bcb5cb478c491113a5f，binding:8cc7c2dfc222f617dff2cc6e92168884，交付2ab4357，closure valid/pending空。没有重新运行原实现测试或伪造用户验收。旧Q4事件和默认订阅原字节保全；命名只读来源与legacy-default组成active集合。

新增授权曾导致旧Q4技术有效性误失效：原代码将整个author_source变化视作撤销。按bc27b16补只读保全：从当前精确独立作者的签名prepare快照证明原grant仍唯一、active且hash/revision完全相同；当前锚/高水位、全局policy身份/批准基础、白名单单调扩展及旧备份hash均检查。未知、冲突、撤销、篡改仍拒绝。Host内只复用已验签材料，每次重核支持文件字节/目录集合/当前作者/高水位，不缓存权限或取消旧write context检查。

补漏12项定向测试PASS/0.363秒；相关34项PASS/2.425秒。真实只读ROOT两个来源分别查询：Q4与RECORDING-REPAIR均ready/closed/closure valid，总79.883秒；未写旧验收或关闭。原Scope4写context在Scope7下仍拒绝，未复活写权。首次多源冷查询只取得checking，没有把它当成功；后续以完整只读回执为准。整合与可见Console最终读回继续核对。

9bdaefa仅提交正式记录收尾范围，未签发新grant/写事件。用户截图对应generation163：新增说明已消费，但标签仍“小修改快速通道”、task_ids仍W8.4，不是独立修复节点。执行归属不完整，不能声称本次独立任务已登记。

为复用稳定身份，原6178干净FF9bdaefa；公开原生观察遇本会话新隔离树Unknown，未确认或绕过。平台会话rebind被现有Codex adapter明确拒绝，未更换身份或借旧凭据。双方只更新自身观察；操作作者仍3c619282/anchor2，旧Q4账本/订阅不动。独立节点与原包追加显示已向用户询问，后续先解决真实归属，不运行未核实的准备脚本或把作者accepted当正式close。
