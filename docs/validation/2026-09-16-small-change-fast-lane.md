# 小修改快速通道：调用编排首段

Status: First-slice implementation independently reviewed and locally integrated; no human acceptance or formal operation close

## 中央验收与关机停点

候选aaa59f2ca55bda7ddc74eecf677c5306c34a96d5经独立源码审阅无阻断；中央复跑最终28纯测试，28 PASS/0.552秒，diff-check通过并在干净整合状态快进候选。用户三份作者文件临时保全后逐字节恢复，stash62d1acf905f3b7265541dfc3b9fb58e728fbdac6保留，未提交理念正文。11项新纯测试及适用原生测试登记，补对应代码路径映射；旧全仓CI债务仍未解决。

本首段按Plan已完成调用编排结果：current分支0 sync/1完整prepare；不是完整快速通道、跨操作权限证明复用或新的真实SMALL-CHANGE交付授权。没有对该包代录验收/close。用户要求本轮完成后关机，故不继续派发下一阶段；保存交接后使用非强制系统关机，不删除草稿/备份。
Plan: [精确实施范围](../implementation/plans/2026-09-16-small-change-fast-lane.md)

## 候选范围与实际准入

代码/权威起点 `3677500008ec0f08a96107bd5b29c202c1d12f74`，原6178执行者，SMALL-CHANGE包首段，仅 execution_planning.py、tests/test_operation_prepare_sync.py 和本 Validation。没有重做已完成Q4或挪用其正式操作授权；State、测试登记及全局入口由中央维护。

产品写入前使用未修改的公开入口：基线正常refresh Scope64→65（备份288f9b7b861e24aaf0b669355dc5cc8141fedf614a1670d5b0f1d5779a5593be.json）；append仅本Validation路径Scope65→66（备份cd7a7df9aee285eca14560f2d0e17480c6dcee862ea20ce450741cd230ce3852.json）；追加后refresh至Scope67（备份c3f1adec6a47f6ff91a16a68a07de23dd6923cd4e58b4f1ba83e10d368183afa.json）。原34项expected保留，最终35项；findings=[]、local_work_allowed=true、review_ready_blocked=false，session/participation current，participation56→57。L2来源准确记录“维护者委托正常低风险判断，中央批准本次三路径范围”；没有确认Unknown/Direct/L3、维护peer、清理历史或用候选自放行。

## 实现边界

`prepare_operation_with_native_sync` 每次从实际目标读取原生状态，在同次调用内核对当前本机Personal身份、非primary执行树、活动绑定/生命周期、Scope revision/fingerprint/gate及无活动finding、真实current主参与和implementation关系门。只有这些条件已有效才跳过sync；没有缓存、mtime快捷判断、跨调用证明或新CLI/Skill。关系门为原sync的附加检查，不能因完整prepare未负责这项检查就将其删掉。

快速分支返回 `native_sync.status=not-needed/performed=false/writes_performed=false/steps_completed=[]`，并保持 `local_work_allowed=false/execution_capability=false`，不假报完成同步或授予源码权；最后仍调用一次原 `prepare_operation_context`。完整prepare重核身份/Scope、peer/primary、真实冲突及独立作者；没有把本次快速判定作为它的权限输入。状态/参与/Scope需维护时仍至多一次原sync→prepare，原sync拒绝/partial/indeterminate则不prepare；准备拒绝或回执不确定不自动补sync、重试或重新签发。无调用方status/observation参数。

## 分层验证

- 首轮纯命令 `python -B -m unittest tests.test_operation_prepare_sync.OperationPrepareSyncTests tests.test_operation_prepare_sync.OperationPrepareFastPathTests -q`：19 PASS，0.101秒。
- 最终纯命令 `python -B -m unittest tests.test_operation_prepare_sync.OperationPrepareSyncTests tests.test_operation_prepare_sync.OperationPrepareFastPathTests tests.test_execution_planning.LocalExecutionSyncTests -q`：28 PASS，0.501秒。新类11项，旧组合9项/原sync8项；测试内Popen禁止，新增类socket禁止。覆盖0sync/1prepare、重复调用重新观察、不复用authority、需维护1sync/1prepare、失败/部分失败/不确定结果不prepare、自身参与/身份/角色/绑定/Scope异常、关系门拒绝、原CLI显式选择及无context对象输出、prepare拒绝不重试。新增漂移案例实际经过原operation_context→local adapter代码，在第二次原生状态读取时stale而拒绝，不只是替身抛出预期错误；布局/状态仍是受控纯夹具，不冒充原生Git。
- 唯一临时原生命令 `python -B -m unittest tests.test_operation_prepare_sync.NativeOperationPrepareSyncTests.test_valid_grant_sync_prepare_ready_and_original_reader -v`：1 PASS，22.804秒（夹具内22.763秒），258子进程，500硬上限。分阶段fixture20、linked目标/临时独立作者10、公开原生准入135、实际组合93，原reader恢复Git0。真实Git临时仓库/linked树、公开Scope准入、主参与链、独立临时author及原完整签发/reader均保留。组合内禁止sync调用，监测完整prepare恰好1次、真实overlap恰好1次；not-needed回执不授源码权，原session字节不变，原reader可恢复签名context。临时资源finally清理，无用户项目grant/input/正式事件或服务调用，socket禁止。没有第二轮原生或旧大矩阵。
- 历史同入口正例见[原组合记录](2026-09-08-task-operation-recording.md)：35.288秒/344子进程，前三阶段同为20/10/135，旧实际sync+prepare179。相较本次93少86；该历史证据未重新运行，不是同机器状态/缓存/版本的配对性能实验，时间差不外推固定比例或真实多工作树耗时。可直接证明的编排差异是current场景从1次完整sync+1次完整prepare，变为0次sync+1次完整prepare；原sync两次overlap调用不再重复，而prepare自己的完整overlap保留。
- `git diff --check` PASS。产品代码在原生运行后未再改动，随后只补纯漂移案例与本证据；未运行全仓CI或宣称旧夹具/漏登债务解决。

## 交付边界

本首段仅移除自身已有效时确定多余的同步，仍需中央独立审阅/本地整合。不是完整fast-lane体验、所有小修改免检查、无登记需求自动执行或全项目原子快照证明；Linux/真实用户服务性能未验证。SMALL-CHANGE没有正式操作grant，本次没有写其交付/验收/close或更新Q4旧context/事件；结果已准备，正式记录按当前包独立授权另行处理，不能复用Q4凭据。
