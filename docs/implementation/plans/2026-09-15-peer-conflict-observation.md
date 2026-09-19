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

### 2026-09-18 已退出primary的整合前进误阻塞

维护者明确要求按原顺序修底层误阻塞。当前中央自行复用原6178执行树，不派发原Worker；精确三路径沿下文不变。复用ADR0034的显式退出及现有peer-conflict-observation-only机制，不改通用参与状态、权限、schema或新建ADR。本次独立登记native-admission-repair/PEER-OBSERVATION，旧E已验收覆盖及Q4操作不变。

完整结果：只有真实同仓Personal primary、有效唯一参与链、明确retired/released、expected为空、runtime非active、实际clean、所有身份/HEAD/dirty不变而仅integration快进的已退出peer，才可同现有active-primary一样进入只读冲突观察。不是跳过peer；实时路径仍采集，采集前后身份/会话/参与证据复核，异常回Unknown。该peer自身仍stale且无执行权，operational/auxiliary不扩大适用，缺证据、真实改动/占用、撤销及Direct/L3继续拒绝。

中央提交权威及Graph登记后正常准入。首次只允许更新本会话前两批已退出树的自身观察（recording-decoupling和orrery-skill-workflows），通过现有refresh/participation保留完整历史、退出状态及空claims；不改任何其他peer，不用候选检查器给自己放行。中央已获同范围L2委托，Unknown不确认。实现含正负例、collector并发变化测试、一个临时Git真实例、源整合与真实只读collector检查，测试复用不跑全矩阵。执行结束释放本次声明，保留worktree。其余新交付/持久L2协议及协作改造不由此宣告完成；不重放真实close、不公开发布。

### 2026-09-15范围修订：封存父项

维护者已接受[ADR-0057](../../decisions/0057-archived-parent-conflict-observation.md)及[Approved Design](../../design/archived-parent-conflict-observation.md)，明确要求实施。原6178唯一owner、原三路径不变；复用19113a4已整合成果，只补封存父项证据分支及验证。此前“缺父均Unknown”对具备ADR-0057完整证据的只读观察由本段补充，其余拒绝和执行权边界不变。

通过既有严格reader核保全/完整参与链、同项目身份与精确基点；确认当前枚举完整且无活跃重绑定/冲突记录。父存在但不可读/过期不冒充不存在；仅历史摘录或单侧祖先不够。保全与参与记录并存须核矛盾，找不到受支持接口时报告明确缺口，不能伪造complete。必要读取workstream_history.py及worktree_participation.py，但不改这些writer/schema或新建存储；三路径无法保守实现则交中央收拢精确变更。

纯测试覆盖Design全部正负例、五类真实路径、自己的stale执行拒绝、Direct/L3及无写入；一个临时原生案例最多500子进程，包含父环境消失且封存证据可用，以及证据不足仍拒绝。复用已适用的46项证据、不重跑全矩阵；最后独立只读核07a8。测试不允许修改真实07a8/父项/凭据/服务以凑通过。

本修订不追加一轮旧peer引导授权，不用候选checker给自身准入。正常公开自观察更新可保留findings且不授源码权；如当前原门仍阻塞实施，给出确切所需操作，由中央按授权边界处理，不再询问相同设计是否接受。中央本轮允许wait持续跟进，普通消息不跨任务转发。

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
