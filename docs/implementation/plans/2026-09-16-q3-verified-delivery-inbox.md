# Q3：核实交付入本机待处理箱

Status: Approved implementation scope
Date: 2026-09-16
Package: Q3; original W8.4-event-driven-execution-coordination / 6178
Authority: [ADR-0059](../../decisions/0059-verified-delivery-query-only-pending-items.md)
Validation: [Pending](../../validation/2026-09-16-q3-verified-delivery-inbox.md)

## 授权结果

维护者已批准查询降级并要求继续。本次交付一个受控CLI入口：将真实、同项目、版本准确且附有passed验证来源的指定交付核实后，保存为固定目标的本机待处理记录，重启仍可查询、重复调用不重复排队。不是聊天消息转发，不调用sender/系统通知/模型，不自动sent/viewed/accept/close，不伪装整包或Workstream完成。

## 本机操作边界

沿既有coordination-delivery本机显式追加操作的信任范围，新增queue-verified命令，默认只预演，--apply才执行。apply仅表示意图；执行前核实际Personal配置、本机member/host、明确项目、已登记的固定返回目标及准确来源绑定。目标必须从已核实绑定/执行配置解析，不能自由重定向；无可信固定目标则拒绝。只读context只授权来源读取，不授权任意队列/原生Scope或交付写入。新入口的本机排队操作由本Plan明确授权，保持现有本机操作信任模型，不声称认证同OS账户下进程身份。不得由调用者传passed/verified/allowed字段替代核验。

## 来源与接线

复用resume_local_context、query_operations，只选择完整游标前缀中的指定operation_id和delivery。核event hash、binding、workstream、plan/package、registry revision、delivery_ref/version/coverage，拒绝pending、不相关事件及按时间猜最新。复用issuance和operation_source核原发行项目/worktree及validation签名/类型/授权，验证passed、HEAD、delivery_ref和coverage精确对应。

复用build_coordination_event和append_coordination_event后接queue_coordination_delivery。仅当现有validation-passed事件可准确表示该交付附带验证通过时复用，范围明确限于此包/版本；不能用completed或平台idle，也不能让旧消费者把它解释为整Workstream完成。若现有契约无法准确承载，则返回具体字段/消费者冲突，禁止偷偷改schema或降级证明。显示文案为“该版本交付的验证已通过，结果待查看”，partial交付保留remaining，不改变验收状态。

稳定item/event key绑定项目、包/绑定、用途与固定目标，时间取已验证来源；同版去重，新版本沿现有supersede/queued历史。event已写而queue失败保留事件，原意图重新核验后仅续缺失步骤；indeterminate先查询，不自动重试/回滚。预演和普通inspect不产生viewed或任何写入。返回版本/覆盖/来源可定位信息，不能输出读取locator、密钥或完整会话正文。

## 四路径唯一写集

- packages/project-orrery-core/src/project_orrery_core/verified_delivery_inbox.py（新增）
- packages/project-orrery-cli/src/project_orrery_cli/delivery.py
- tests/test_verified_delivery_inbox.py（新增）
- docs/validation/2026-09-16-q3-verified-delivery-inbox.md（证据）

原6178复用原任务，先正常登记四路径并核无冲突；低风险L2由中央按已有委托处理，Unknown/Direct/L3不得覆盖。Core ledger/schema/Hook/原writer/权限发行与E实现只读复用。中央负责测试登记、State及全局入口。禁止借用Q4 grant进行排队以外写入；本次不改真实项目记录/订阅/服务，不发布或清理。

## 定向验证

纯测试覆盖假passed/异项目/错误coverage/未知绑定或目标/未完成前缀拒绝、预演零写、同版去重、新版替代、partial保留、CAS失败、事件成功队列失败原意图恢复、输出脱敏、旧查询零副作用。一个临时真实本地存储场景通过产品入口读取合法交付→预演→apply→新进程inspect唯一待处理项→重复不增事件，核仍未sent/viewed/accepted/closed。复用合法fixture和原存储，不触真实中央/模型/网络，不跑全suite；重Git串行且最多500子进程。真实项目启用另由中央核实际来源和固定目标，不把临时例当已部署。

完成后交回exact候选与分层证据；仅最终结果或实质阻塞回报。不重新开发Q2/Q4，不把Q3查询降级宣传为宿主主动安静通知。
