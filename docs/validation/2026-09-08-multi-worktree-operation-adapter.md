# 有界多工作树操作适配：Pending

Date: 2026-09-08

Status: Capacity repair validated in EXCL candidate; prior adapter locally integrated; real project activation pending

## 2026-09-09 协调引用与枚举预算分离：限定修复候选

任务独立author：`362535c93c8e98e8d1e6610e70dbbade632af010`，
`docs/implementation/plans/2026-09-09-coordination-reference-budget.md`；产品父基线与未移动的integration：
`279800f513f4acefbd592b9bd58424ddfd78f739`。三路径均已在expected25中，没有追加范围或合并author。
首写前已核Scope42、participation43 current及scope-gate-clear；此为首写准入，不代表候选提交后仍current。

前次真实partial prepare因协调collector的259 refs超过旧256门而拒绝；当时19成员、枚举212项未越界，
也未到最终联合512门。本修复仅分离派生引用预算：两个固定哨兵、最多256枚举项、primary加32 linked各最多5引用，
得到`2 + 256 + 5 * 33 = 423`。参与枚举仍256，固定输入与审阅collector原256门、最终联合512、
路径/成员安全、签名、currentness、授权和原128 KiB字节门均不变；不删历史、不跳引用、不截断。

纯夹具只模拟成员身份接缝，实际建立临时文件并执行原collector、枚举、去重和指纹计算；Popen及网络入口在新测试中禁用。
没有实例化issuer或调用prepare。259正例为19成员/162枚举项的可控夹具，不冒充重放真实212项布局。
423正例为33成员/256项，原publish/read_json完整往返；257枚举与最终513联合仍拒绝，512仍允许。
源码复核确认_LocalHost.validate逐项读取完整snapshot inventory；签名context引用完整snapshot摘要，
不是把423项直接塞进schema默认256的数组。未改reader、schema或profile，不外推完整签发链通过。

验证：`python -B -m unittest tests.test_local_operation_adapter.CoordinationReferenceBudgetTests tests.test_local_operation_adapter.InventoryCapacityTests -v`
可见完整结果为 **12/12 PASS，3.282s，exit0**。前一调用输出在上下文截断中丢失，未计为已观察到的PASS；
本次仅复跑上述纯测试，不运行原生矩阵。测试内部无Git/子进程；外部Git状态/差异检查不计入该断言。
`git diff --check`通过。没有真实prepare、新context、registry6 bind、source或delivery写入；
后继真实流程须先经中央候选审阅、原owner当前Scope核对及中央限定grant更新。全局State/DEVLOG由中央整合同步。

## 2026-09-09 最终来源联合容量：限定修复候选

任务说明author SHA：`a31fdff5ac43bd5214e91599b9c545b828c38724`，
`docs/implementation/plans/2026-09-09-operation-inventory-capacity.md`；产品父基线：`98e11a6936b30fc56000ff4de351c25bac2122f7`。
二者分列，未合并独立author或移动integration。实际公开append只增加Core local_operation_adapter.py及本Validation；
既有测试已登记，旧expected/历史保留，合计25。追加与后继fresh均findings=[]，L2各自明确本机确认后Scope40、participation41 current、local_work_allowed=true。
这是首写准入快照，不声称候选提交后的HEAD仍current；旧Scope38 bind grant未改，后续由中央独立更新。

只将prepare最终联合清单上限定为512，用同一真实_merge_input_inventory合并三个collector；稳定排序、同ref同hash去重、
同ref异hash拒绝而非覆盖，513拒绝不截断。各collector原256预算、参与目录/链/路径上限、签名、原生currentness与授权门均不变。
未改snapshot结构/currentness profile/序列化/schema或reader；原read_json与publish仍执行128 KiB字节门。
签名输入仍是原完整snapshot摘要，reader沿原inventory逐条验证，无256条截断。因此512只是数量上限，并不保证512个最长路径能通过原字节门。

仅执行纯测试，setUp禁止Popen、无issuer/prepare/真实凭证：

- `python -B -m unittest tests.test_local_operation_adapter.InventoryCapacityTests -v`：首轮8项中7 PASS/1 FAIL，0.031s。
  原reader将内部record byte limit包装为invalid stored JSON，测试期待未包装文本；修正为同时断言外层错误与原cause，未放松产品行为。
- 同命令复核：**8/8 PASS，0.030s，Git0/子进程0**。覆盖真实合并299、512、513、同值去重、异值双顺序/同组拒绝、输入不变、
  prepare接入真实合并函数、299/512元素经原publish/read_json完整往返、长路径512集合仍被原128 KiB读写限制拒绝且不留pending文件。
- `git diff --check`：PASS。

未运行真实prepare、原生旧矩阵、重新维护九树、sync全局finding修复、服务或授权签发；未改grant/anchor或删除历史。
当前仅候选修复证据，实际299来源准备能否通过后续门仍待中央审阅后明确续接，不把纯测试当真实bind完成。

## 中央整合与证据限制（2026-09-09）

后续中央在当前实际项目调用只读_layout/_members（未实例化issuer或prepare）：返回layout=supported、member_count_including_primary=19、prepare_performed=false、writes_performed=false，exit0。证明本次实际18个linked目录通过布局层；不调用真实grant/key、原生Scope或用户操作记录，不外推可写准入。

候选3e29e03ad5c0fcbc42c8ab614a8eb0552d5cdbfc经协调台及中央完整三路径源码复核，在dad21b4准入窗口明确释放后合流6da1c1d45145d8655904af9f841eca0c7642d55c。整合树实际执行`python -B -m unittest tests.test_local_operation_adapter.DirectoryBoundTests -v`，9/9 PASS，8.631s，exit0；未运行真实prepare或写真实授权。容量32已本地整合，不等于本项目所有原生门或Graph实际启用通过。

必须更正下方“旧字段保留”的范围：候选提交后的currentness维护中，EXCL owner用write_workstream_session重建session，丢失旧scope_observation、last_scope_expansion和finding_history。协调台报告已禁止继续改metadata，原进程内对象未找到精确备份；中央补查现有retired目录仅到2026-09-01、临时目录及maintenance顶层也未发现该次旧对象。不能称穷尽全盘恢复，也不能从聊天/摘要重建为原始证据。当前Scope/身份有效性与旧历史完整性分开；产品候选及本次测试可独立复核，不据其恢复缺失批准历史。此为本地协调证据损失，尚未恢复。

## 2026-09-09 实际布局容量检查

容量修复已在 EXCL Worktree 完成，尚未中央整合。任务说明版本
`a12ff23ab6bb9c68b4ef04383d6d6f039ee3857f`；中央非破坏导入后的起始 HEAD
`5a048b134eecc79d8ded6508e9232f06626135c2` 保留旧 `f0c8f84` 候选历史。首次 Scope13
发现两个 participation Unknown 后停止产品写入；协调台处理 peer 后，标准 fresh/L2 确认得到
Scope14、findings=[]、local_work_allowed=true、review_ready_blocked=false，integration观察为
`dad21b4856125bcec60dd7015263e0a656bc7761`。原任务绑定、三路径登记与 participation31保留。

产品仅将 `_MAX_LINKED` 从16改为32并同步布局说明；双向定位、成员逐项安全检查、Unknown/原生准入、
独立256输入总量门均未修改。没有过滤未知成员或删除peer。验证命令：
`python -m unittest tests.test_local_operation_adapter.DirectoryBoundTests -v`，Windows本机 **9/9 PASS，7.827s**。

- 临时文件系统分别建立18和32个完整双向linked定位，primary及每个linked成员全部通过布局解析。
- 真实33成员目录在primary与linked入口拒绝；惰性枚举回归断言仅消费第33项即停止并关闭scandir。
- 第18个成员的commondir重定向、gitdir错指、反向定位错指分别拒绝，不能只检查当前目标而漏掉其它成员。
- 重解析负例在真实临时目录的lstat结果注入OS reparse标志，原路径安全门拒绝；此项是故障注入，
  不冒称创建/竞态验证了真实Windows junction。
- 原participation第257项、feedback目录第257项、context archive第512项早停回归全部通过。

所有布局检查期间拦截`subprocess.run`并在调用时使测试失败；本轮测试未启动Git，也未运行真实prepare、
原生review或完整旧矩阵。没有当前项目锚/grant/key/真实操作记录/服务/网络写入。仅证明布局容量和保留的
目录安全边界，不代表实际项目授权、完整准入或跨平台验证已通过。产品/测试/本Validation三路径以外不写，
全局State/DEVLOG由中央整合时同步。

以下保留容量修复前的检查及前序整合证据：

中央只读`Get-ChildItem -LiteralPath '.git/worktrees' -Directory | Measure-Object`得到18；现有local_operation_adapter.py:355仍为`_MAX_LINKED = 16`，tests/test_local_operation_adapter.py:698/707明确覆盖第17项拒绝。由代码与实际目录数可确认真实布局超过当前支持容量；未调用真实prepare或读取授权/密钥，不声称已完成真实原生准入测试。后续需有界容量修复、18项规范双向布局正例及新边界早停负例，保留其它身份/Scope/审阅和输入总量门；不能删除或忽略peer使测试看似通过。

候选0d17ca01b78976a42464bee6d8186571e5e121c6经协调台独立限定源码复核未发现阻塞；维护者已明确确认ADR0053，中央读取完整产品diff后在干净integration树合流为44ebdef116f5896deda282d5896dba644256ab01。整合树DirectoryBoundTests五项及query不授源码权限一项共6/6 PASS 0.960s，diff检查通过。真实多linked/原生review耗时矩阵复用Worker逐阶段证据，中央未重复运行，不称跨平台或整个真实项目通过。

前序已整合版本支持至多16规范linked；本次候选扩至32，metadata-recording-v1仍不授源码权限。
消费者仍bounded-grant-only/Unknown，真实grant/key及Graph绑定未启用，无发布。

当前契约按ADR-0053明确记录currentness与源码准入分离；原“相关变化”指本操作实际消费的授权/来源/身份/审阅证据，不承诺普通Git0发现全部未登记peer源码。待验证：新签名快照profile/旧context拒绝静默升级、输出not-granted源码权限、无关peer未登记文件不误阻断不相关记录，但显式prepare仍真实发现冲突；相关来源hash/Scope/author/grant/native target或决定变化保持拒绝。无运行watcher或真实项目放权。

范围：[本机适配Plan](../implementation/plans/2026-09-08-local-operation-adapter.md)的下一完整交付与[Design](../design/local-operation-adapter.md)后续。前序仅单linked通过，不外推多peer支持。

待证据：临时primary+至少3linked的正式prepare/resume/操作可用；双向定位/Unknown/Direct/L3/成员变更失败关闭；仅本次相关输入失效，无关源码/独立历史不误触发；枚举早停，普通路径Git0。原安全检查不可mock为允许来代替正向；focused负例可注入竞争/非法输入。真实项目默认不启用，消费者/Graph另记。
