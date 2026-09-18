# Q3：核实交付入本机待处理箱

Status: Approved implementation scope
Date: 2026-09-16
Package: Q3; original W8.4-event-driven-execution-coordination / 6178
Authority: [ADR-0040](../../decisions/0040-quiet-notification-and-delivery-routing.md)，既有查询降级的本轮精确实施
Validation: [Pending](../../validation/2026-09-16-q3-verified-delivery-inbox.md)

## 授权结果

### 2026-09-18 当前会话自行完成真实查询降级验证

维护者明确要求E/Q3/Q5一并修复，仍不派发其他Agent。允许当前会话使用现有公共read prepare为原6178/本机local-owner、local-host取得只读来源能力，核真实已完成的Q4 delivery operation-6ed6b85bc0a708567bae7ba492a64b0a，随后通过queue_verified_delivery预演并仅对此交付apply入既定execution-coordination本机角色箱，再inspect核唯一项。使用既有独立签名历史来源，不复用其他会话写凭据、不重放Q4、不修改订阅/acceptance/close/peer，不调用sender、模型、网络或主动聊天通知。已有相同项则读回幂等结果，不创建新意图。遇indeterminate仅检查，不自动重试。

本次只验证已批准的查询降级能实际使用，不把它叫作已实现宿主主动安静通知；后者无可靠宿主能力仍明确受限。原来源版本/三scope/partial信息保留，结果不产生用户已读或验收事实。

2026-09-16维护者同意纠正0059重复立项，当前决定依据回归0040；本Plan以下已明确批准的来源核验、唯一写入、查询降级及安全限制原样有效。历史exact引用保留，不要求已交Worker重做或重复申请相同授权。

维护者已批准查询降级并要求继续。本次交付一个受控CLI入口：将真实、同项目、版本准确且附有passed验证来源的指定交付核实后，保存为固定目标的本机待处理记录，重启仍可查询、重复调用不重复排队。不是聊天消息转发，不调用sender/系统通知/模型，不自动sent/viewed/accept/close，不伪装整包或Workstream完成。

## 本机操作边界

沿既有coordination-delivery本机显式追加操作的信任范围，新增queue-verified命令，默认只预演，--apply才执行。apply仅表示意图；执行前核实际Personal配置、本机member/host、明确项目、已登记的固定返回目标及准确来源绑定。目标必须从已核实绑定/执行配置解析，不能自由重定向；无可信固定目标则拒绝。只读context只授权来源读取，不授权任意队列/原生Scope或交付写入。新入口的本机排队操作由本Plan明确授权，保持现有本机操作信任模型，不声称认证同OS账户下进程身份。不得由调用者传passed/verified/allowed字段替代核验。

## 来源与接线

复用resume_local_context、query_operations，只选择完整游标前缀中的指定operation_id和delivery。核event hash、binding、workstream、plan/package、registry revision、delivery_ref/version/coverage，拒绝pending、不相关事件及按时间猜最新。复用issuance和operation_source核原发行项目/worktree及validation签名/类型/授权，验证passed、HEAD、delivery_ref和coverage精确对应。

复用build_coordination_event和append_coordination_event后接queue_coordination_delivery。仅当现有validation-passed事件可准确表示该交付附带验证通过时复用，范围明确限于此包/版本；不能用completed或平台idle，也不能让旧消费者把它解释为整Workstream完成。若现有契约无法准确承载，则返回具体字段/消费者冲突，禁止偷偷改schema或降级证明。显示文案为“该版本交付的验证已通过，结果待查看”，partial交付保留remaining，不改变验收状态。

稳定item/event key绑定项目、包/绑定、用途与固定目标，时间取已验证来源；同版去重，新版本沿现有supersede/queued历史。event已写而queue失败保留事件，原意图重新核验后仅续缺失步骤；indeterminate先查询，不自动重试/回滚。预演和普通inspect不产生viewed或任何写入。返回版本/覆盖/来源可定位信息，不能输出读取locator、密钥或完整会话正文。

## 四路径唯一写集

以下初版四路径经下方dated amendment扩大为五路径，仅增加已有生命周期投影消费者，不开放schema或其他writer。

- packages/project-orrery-core/src/project_orrery_core/verified_delivery_inbox.py（新增）
- packages/project-orrery-cli/src/project_orrery_cli/delivery.py
- tests/test_verified_delivery_inbox.py（新增）
- docs/validation/2026-09-16-q3-verified-delivery-inbox.md（证据）

原6178复用原任务，先正常登记四路径并核无冲突；低风险L2由中央按已有委托处理，Unknown/Direct/L3不得覆盖。Core ledger/schema/Hook/原writer/权限发行与E实现只读复用。中央负责测试登记、State及全局入口。禁止借用Q4 grant进行排队以外写入；本次不改真实项目记录/订阅/服务，不发布或清理。

## 定向验证

纯测试覆盖假passed/异项目/错误coverage/未知绑定或目标/未完成前缀拒绝、预演零写、同版去重、新版替代、partial保留、CAS失败、事件成功队列失败原意图恢复、输出脱敏、旧查询零副作用。一个临时真实本地存储场景通过产品入口读取合法交付→预演→apply→新进程inspect唯一待处理项→重复不增事件，核仍未sent/viewed/accepted/closed。复用合法fixture和原存储，不触真实中央/模型/网络，不跑全suite；重Git串行且最多500子进程。真实项目启用另由中央核实际来源和固定目标，不把临时例当已部署。

完成后交回exact候选与分层证据；仅最终结果或实质阻塞回报。不重新开发Q2/Q4，不把Q3查询降级宣传为宿主主动安静通知。

## 2026-09-16 接口核实修订：本机角色箱与查询生命周期

原owner只读核实两处接口差异：reference-notice的返回任务仅为传输入参，未有已登记具体会话路由reader；validation-passed的旧playbook固定建议request-integration。依据ADR-0059本轮只查询、不投递的已接受边界，作以下实施澄清，不新建角色、服务、凭据或任务。

1. 固定目标采用项目Git-common私有队列里的既有逻辑角色常量 `execution-coordination`，不对应聊天会话。移除本Plan初版要求的具体返回任务绑定前提。新入口不接受自由route-target，固定该值；来源仍必须同项目、合法绑定/精确交付与验证。只读capability不授原生/交付写权，本机队列操作仍核既定Personal/member/host条件。此降级只让本机查询者读取，不能据此宣称可向中央会话送达。
2. 增加唯一产品写路径 `packages/project-orrery-core/src/project_orrery_core/coordination_events.py`，仅调整 `plan_execution_lifecycle` 对明确包级查询事件的投影。使用现有可选facts.next_event=`await-delivery-inspection`、validation_status=passed及适配器定义的稳定包级event_key/source-reference形状组合识别；不得仅凭任意next_event覆盖普通事件。包级事件必须投影为await-delivery-inspection及等待查看的sequence，不建议整Workstream整合；grants全部false，无写入/转发。普通validation-passed原request-integration完全保留。标记仅分类，真实性仍由来源适配核验，不是凭据。
3. 不修改coordination-event-v1 schema。原task-operation binding:引用完整保留为来源，不能冒充已有64hex平台绑定；若需兼容hash字段，使用有域区分的确定性来源身份摘要，明确只是该来源关联摘要，不赋予平台/执行权限。适配器与查询应可回到原真实binding和版本；若旧消费者仍会误认来源则停报具体调用点。
4. 新测试仍归tests/test_verified_delivery_inbox.py，增加partial包验证事件不建议整合、普通validation-passed语义不变、孤立/伪标记不冒充核实来源、固定角色无会话ID或任意重定向，以及来源hash可追溯测试。其余四路径、失败保全和测试预算不变。原6178先登记这五路径再实施，不重复E或全peer维护。
