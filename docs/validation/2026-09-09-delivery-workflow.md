# 显式交付 workflow：守卫修复先行

Date: 2026-09-09

Status: Confirmation guard candidate validated; delivery workflow not implemented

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
