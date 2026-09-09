# 显式交付 workflow：守卫修复先行

Date: 2026-09-09

Status: Source-first workflow candidate validated by pure tests and one temporary native positive; real project activation not performed

## 同一原生正例的有界补验

中央明确原范围允许修正夹具后补验同一代表性案例，不增加案例或预算。产品代码候选
`505df7b5b36db7837b5ec2df6ee7cb339ea7399c`；integration仍
`4bcc82541d0da91631f6bb01d4d6f04a287f49fa`，未合流root。
修正版公开准入实际findings=[]、local_work_allowed=true、review_ready_blocked=false、Scope47、scope-gate-clear；
完整preimage备份 `session-backups/b40aadf01f5da21772d36337d929746868bcb9b5cdfeede98037082d5733ac11.json`。
未确认Unknown/Direct/L3，未为此维护全体工作树。

命令：`python -B -m unittest tests.test_delivery_workflow.NativeDeliveryWorkflowTests.test_one_temporary_real_complete_delivery -v`。
**1/1 PASS，28.112s，exit0；finally实际输出173个子进程**，低于500硬上限，socket入口禁用。
同一临时项目使用原LocalProject合法夹具、实际prepare、真实source/writer/query，不mock授权门：
workflow返回completed/complete/remaining=[]；再用原resume_local_context恢复同一合法locator，
显式重复调用返回deduplicated=true且精确cursor不变。临时项目finally清理；未读取或更改当前真实项目grant/事件。
这证明一个临时原生完整正例及同进程恢复reader后的幂等重复，不冒称独立进程故障恢复、全部原生负例或真实项目启用。
之前ERROR9.681s及当次精确计数未输出的事实保留如下；本次不将它改写成首次即成功。

## Source-first workflow 后继候选

沿同一author `49d4d09ec0de189432e58ef7a803427b1f66739b`（包含ccc05947修订），
产品父基线采用已审守卫整合 `4bcc82541d0da91631f6bb01d4d6f04a287f49fa`。
只改原四路径：新Core delivery_workflow.py、CLI operations.py、新tests/test_delivery_workflow.py、本Validation。
没有扩真实grant/事件、合并author或修改writer/context/source/schema。

必要peer维护完成后，原生refresh(False)先核findings=[]，再由修正版入口进行明确L2确认；
首写准入session current、Scope46、expected28、scope-gate-clear，participation不需追加。
完整备份 `session-backups/844eaa327f21cd55de81b6c0e72c06100a5f9bc50eb46a6ebef717a5e44e5121.json`；
首写准入不外推候选提交后current。旧错误ack及历史仍保留。

### 入口与意图约束

公开Core `deliver_workflow(context, **request)`；CLI：
`python -B -m project_orrery_cli.operations delivery-workflow --project <root> --context-ref <existing-local-write-ref> --request <request.json>`。
调用方提供已有合法context，本入口不prepare、续签、确认L2或授予权限。
request必需字段为intent_id、workstream_id、validation；validation严格单个对象，字段为
delivery_ref、head_oid、coverage、result、evidence_ref。最多64覆盖项、请求64KiB。
remaining_scope、completeness、artifact_sha256、review_refs、validation_refs可省略；显式给出时必须等于派生值。
head型、artifact=null、review_refs=[]、唯一真实验证来源；多验证/额外字段/不同派生值拒绝。

owner namespace与intent ID决定稳定source_ref，**不含可变目标/grant/交付内容hash**；同一owner内换目标仍命中原ref。
来源原receipt绑定完整规范validation及精确授权，remaining/完整度由已签required_scopes决定，其他绑定字段从原catalog读取。
先完整query→公开resolve_source/operation_source核原来源或record_source真实validation→必要bind→delivery→query。
同授权新context沿原ref核对；不同内容或授权拒绝，不先重签已存在source。

同交付的新intent仍建立真实验证来源，核原交付唯一验证来源在当前精确授权下的完整payload一致后返回原事件；
保留原事件validation_refs，不替换历史引用或生成第二个delivery。此为关联已有交付，不新增不同来源的交付事件。
pending只允许本意图的原事件按原key/payload/revision恢复，外来pending拒绝。
各写阶段异常或取消返回indeterminate、writes_performed=null、已完成步骤及稳定恢复引用，禁自动重试。
最终完整query核已有前缀、精确bind/delivery事件及cursor revision/hash；缺失/不一致不报完成。
CLI不输出context locator、签名或key；indeterminate/rejected返回非零。

### 验证与限制

- 首轮9项纯编排测试PASS 0.064s；随后补已有交付新意图和完整恢复边界，13项PASS 0.062s。
  公开存储/授权接口用显式测试替身，真实workflow字段校验/派生/阶段顺序/恢复判断执行；
  **不把这些替身称作真实授权或持久writer验证**。Popen/socket入口均禁用。
  覆盖新/已有绑定、已交付新意图、同内容幂等、每个validation字段变化与目标/授权变化、派生值拒绝、
  source前失败/source后失回执、已有binding后的source退出、bind/delivery前后失败及pending恢复、
  同授权新context、最终读回失败/游标不一致、CLI凭据不输出及非零退出。
- 最终 `python -B -m unittest tests.test_delivery_workflow.DeliveryWorkflowTests tests.test_operation_prepare_sync.OperationPrepareSyncTests -q`：
  **23/23 PASS，0.083s**（14项workflow纯测试、9项原prepare纯兼容检查）；另覆盖只读重试查询失回执
  返回indeterminate但不虚称本次发生写入。`git diff --check`通过。
- 唯一一次临时原生尝试：`python -B -m unittest tests.test_delivery_workflow.NativeDeliveryWorkflowTests.test_one_temporary_real_complete_delivery -v`，
  **ERROR，9.681s**。LocalProject已固定actor_ref/host_ref，测试再次传入导致TypeError；发生在prepare调用参数绑定阶段，
  workflow尚未执行。Popen计数守卫上限500始终启用，网络禁用；精确实际计数当次未打印，不能臆填。
  原临时项目在finally清理。已修为project.prepare()并将计数打印移至finally，**本轮未重跑**。
  因此原生完整正例、跨进程真实恢复未建立，不把此前c978真实partial或别的旧测试外推成本workflow通过。
- 未启动服务、UI/HTTP旧矩阵或真实任务新事件；未重放c978 partial，未实现Hook自动触发或长期只读订阅。

以下为已审守卫候选的原证据，保留其历史时点：

任务独立author `49d4d09ec0de189432e58ef7a803427b1f66739b` 的同名Plan优先要求修确认守卫；
产品父基线 `8297d4fbcaee55cfb4e824e43e1456d91b1b1387`，未合并author或推进integration。
本候选仅 collaboration.py、test_metadata_sync_concurrency.py、本Validation；不将它称为正常登记完整交付。

## 实际错误与恢复

在较早的正常范围追加中，公开append无finding、expected25→28；后继refresh(confirm_l2=True)重算出现
Graph Unknown `finding-b64f1ab7a72d0fc8a8ec`，被错误写成本机acknowledged、1/2且仍blocking。
这是**未获授权的Unknown确认**，不是合法批准。Scope45下review_ready_blocked仍true，保护断言停止，未产品首写。
原两份完整备份位于Git-private session-backups，文件名分别为
`12ac2077254d964fc7360731ced486ec5b6caf16ac2272d822ea34dca0ea70c6.json`、
`c2a963af6c77ba0ea01d83fd78904cb7baf16e478fd80b6f25149039a045b4b4.json`；未删除或回滚。

Graph owner观察恢复后，本owner仅refresh(confirm_l2=False)，返回L0、findings=[]、local_work_allowed=true、
review_ready_blocked=false、session current、Scope45、scope-gate-clear。旧错误ack由原reconcile自然保留为
resolved历史（ack数量仍1），不追认其曾有效。恢复备份为
`771c0ac1f18929f11e20aa756b1396c59a75c05d5d887c9c4c201f19dcb3aa73.json`。
该首写准入与后继提交后的currentness分开。

## 修复与纯验证

公开refresh在首次观察及实际重算后都检查Unknown/Direct/L3；传confirm_l2=True时立即拒绝，
在任何ack、session写入或备份发布前停止。公开acknowledge_overlap_finding同样拒绝Unknown，
因此acknowledge_workstream_finding不能绕过。confirm_l2=False原观察/历史保留行为不改，正常明确L2仍可确认。

新增4项纯测试：初始Unknown/Direct；预先无finding、实际重算出现Unknown/Direct/独立authority-L3；
直接公开ack Unknown；正常明确L2。实际refresh、reconcile及原生session文件路径执行，
Git身份/观察采用既有纯夹具，重算窗口注入finding，不冒充真实并发仓库测试。
拒绝路径断言不调用ack/writer、原session字节及目录列表不变；正常路径核完整preimage备份。

- 4项定点命令：`python -B -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests.test_confirmation_guard_refuses_initial_unsafe_findings_without_writes tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests.test_confirmation_guard_refuses_unsafe_actual_recompute_before_any_ack tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests.test_confirmation_guard_public_ack_unknown_preserves_session tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests.test_confirmation_guard_preserves_explicit_safe_l2 -v`：4/4 PASS，0.059s。
- `python -B -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests -q`：36/36 PASS，1.022s。
  随后将L3注入改为authority而非Unknown，单独覆盖severity分支；同命令最终36/36 PASS，1.119s。
- `git diff --check`通过。该纯类setUp拦截Popen，测试内部Git/子进程0；没有重跑NativeMetadataSyncTests或原生矩阵。

没有schema/权限/真实grant/prepare/操作事件/服务变化。source-first workflow及其完整矩阵仍待后续实施，
未重放容量partial；全局State/DEVLOG由中央整合时同步。
