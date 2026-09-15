# E：整合基线前进后的只读peer冲突观察

Status: Approved bounded follow-through — 维护者2026-09-15要求按E优先顺序继续推进
Preserves: [ADR-0034](../../decisions/0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md), [ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md), [ADR-0053](../../decisions/0053-operation-scoped-currentness.md)
Parent scope: [E既有债务范围](2026-09-08-debt-closeout.md)
Validation: [本次定向验收](../../validation/2026-09-15-peer-conflict-observation.md)

<a id="package-E"></a>
### Package E: 统一规划与增量复核

Package ID: E
Purpose: 让规划和执行复用同一套项目事实，只核对相关变化，减少重复扫描和重复安排。
Related decisions: [ADR-0053](../../decisions/0053-operation-scoped-currentness.md), [ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)

本文件补充原E，不缩减其完整范围，也不把本次修复当整个E已完成。保持原Workstream身份和原6178执行者，不新增任务节点。C/Q4仍等待本前置，其三路径转交已经完成，不重做。

## 已知缺口与修复边界

inspect_participation_identity将primary的stale session整体视为Unknown，即使参与事件链有效且worktree/HEAD/branch/dirty fingerprint完全匹配、唯一差异只是integration_oid。冲突检查在取得实时路径前便跳过它，从而把无关整合提交变成全体Worker的准入阻塞。

本次仅在原生peer冲突观察处增加严格区分：观察另一工作树的真实路径声明，不等于授予它源码执行权。不得把stale session或participation全局改成current，也不得降低当前执行者自己的fresh/Scope/L2、Direct/L3或独占门。

允许采用这一只读观察路径的条件须由程序核实：来自真实本机worktree枚举；同仓库及适用的本机身份；现有参与事件链有效且唯一、primary身份/工作流匹配；完整旧session有效；所有既有身份、HEAD、branch、integration_ref、dirty fingerprint等条件匹配；stale原因仅为integration-oid-changed；整合ref未被替换/回退，并有必要的受控Git依据。对真实Git重新采集的路径及原expected一并做原有冲突计算，不遗漏dirty/untracked、宣称消失的claims或隐藏peer。

其余缺失、歧义、malformed、foreign/不支持身份、真实漂移、orphan/lineage异常或证据不足保持Unknown。此例外不应用于operational或auxiliary过滤，不改变生命周期/关闭/消费者规则；只读观察不能供执行权限消费者复用为grant。保留原始stale诊断，明确其仅可用于peer冲突观察。

## Owner与精确写面

复用原6178/W8.4执行者，产品仅：

1. packages/project-orrery-core/src/project_orrery_core/collaboration.py
2. tests/test_metadata_sync_concurrency.py
3. docs/validation/2026-09-15-peer-conflict-observation.md

测试新增exact IDs由中央按既有CI登记规则在整合时同步scripts/ci/change-mapping.json；不与只读CI盘点并发改同一文件。worktree_participation.py、schema、权限writer、运行时通知、Graph产品及其它工作树代码只读。若上述只读分类无法在此边界保守实现，报告具体差异，不私改权限合同。

先核原任务现状，接续包含本Plan的精确基线，保留全部dirty/历史。需要追加本Validation路径时使用正式条件Scope入口；仅仅读取本Plan不等于已经准入。

## 首次引导与运行约束

禁止使用尚未审阅的候选检查器给自身放行。若现有门阻碍本修复首次准入，中央仅可对已核实的旧peer做一轮有界观察同步：完整原字节备份、真实身份及全对象CAS，仅integration_oid与captured_at；其它字段、权限、claims、历史和代码逐值不变。任何其它漂移拒绝，不能把Unknown确认掉。完成后仍走原未修改门取得正常准入；需人工L2时明确请求，不自动确认。该引导不是永久修复或通用授权，结果单独留证，不循环刷新全体。

范围内源码/测试可按完整结果推进；不得长轮询或向中央转发普通进度。只在本会话留下最终结果/真实新阻塞，中央按需读取。无真实服务重启、grant、交付/反馈/close写入、公开发布或清理授权。

## 验收

先纯规则和最小受控collector测试：仅基线前进的正例；worktree/HEAD/branch/ref/dirty变化、无效/多重事件链、foreign/unsupported身份、缺失/lineage异常、整合回退的负例；同一路径仍产生Direct/L3；原claims和所有路径保持；无session/事件写入；自己的源码准入仍拒绝stale，不能从peer观察得到写权。

必要原生验证仅临时项目，选择一个代表案例，串行且最多500子进程，不全套Git压测。不修改断言期望掩盖旧schema问题；复用适用证据，分别报告新增纯测试、原生证据和全仓CI既存债务。源码交付后中央审阅整合，使用真实只读准入检查核实C/Q4前置是否解除，不把本包通过当全E或全自动管线完成。
