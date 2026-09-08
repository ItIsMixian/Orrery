# 正常收尾的历史保全

Status: Approved

Date: 2026-09-08

Decision: [ADR-0050](../decisions/0050-recoverable-history-preservation-before-cleanup.md)

## 输入与存储

在Git common private的独立`orrery/workstream-preservation-v1`中写追加事件。严格资源`schema/workstream-preservation-v1.json`由中央bootstrap；schema仅shape，writer仍独立校验真实调用证据、hash、CAS和安全路径，不能让调用者声明verified就通过。

事件包含schema_version/contract_type、workstream_id、operation_key、revision、previous_event_sha256、event_sha256、phase、recorded_at、binding、snapshot。phase为prepared/committed/failed；recorded_at取原操作绑定时间，不能重试时变now造新请求。operation_key从workstream+原closure或closed-transition/maintenance授权的稳定操作标识+exact binding推导。同请求重放返回原结果，异payload同key拒绝。hash按既有canonical digest约定排除自身event_sha256；previous绑定连续序列。

binding冻结trigger（integration/closed-transition/pre-remove）、operation_id、operation_evidence_sha256、session_sha256、head_oid。operation_id复用原事件/请求身份，不能仅用新闭合时间生成。snapshot保存实际lifecycle/runtime/closed reason、显示字段/模块/分支、安全验证引用和机械谱系；原生关系使用精确relation_id/revision/event_sha256引用，原store追加历史不变。机械谱系保留source/target ID、base/source/target HEAD、核实status及证据摘要；只有当时双端精确版本和原检查均可核实时verified，未知保留unknown，不按名字猜来源。

源/父身份先后删除不要求从已不存在目录重查当时事实；reader以完整strict envelope、绑定hash与保留证据投影历史身份和机械核实类型。原生引用经现有strict store查exact版本，与原native/history边去重；矛盾/损坏拒绝，缺失不能造确认。保持原current执行判断不消费旧核实记录。

## 时序与失败

runtime_condition逐值保存既有collaboration.RUNTIME_CONDITIONS七种合法值：active、waiting-for-user、paused、blocked-by-conflict、failed、offline、stale-unknown。unknown属于其它证据维度，不作为新的runtime别名；本未发布资源修正为原枚举全集，不将failed/stale-unknown折算unknown，不放宽原transition门。

review.write_closure_record通过原门后prepare，以原closure绑定幂等识别已有/半完成操作；原记录与session改变后commit。integration本来不是closed，不改成closed来满足builder。collaboration.transition_workstream_session合法closed变化同样接入，保存不能放入现有best-effort维护通知的忽略异常分支。

maintenance在fresh、资格和原完整archive hash验证成功后、executing/remove前保证同一版本的保全已经committed且复读通过；保存无效时不删除。只保全已有事实，不凭pre-remove新建闭合事实。现有executing/unknown/interrupted处理保守保留，不因envelope存在放行盲重试。

每identity锁、exact CAS、temp+fsync+不可覆盖发布复用现有identity event实现模式。准备/提交跨文件失败分别有可复查状态；reader不把prepared/failed当成功。重放只补缺失保存，不新增批准/重复生命周期。锁竞争、损坏、版本漂移失败明确，已有tree/archive/记录不破坏。

## 范围

无UI/server/CLI总入口重构，不改旧schema或执行门；Graph复用已做的历史/当前分层。正文/Prompt/回答/diff/API key及绝对路径不持久化。具体文件和隔离故障矩阵见Plan与Pending。
