# E：授权操作同步验证

## 中央审阅与本地整合

Exact candidate `4e0f85d3af05e99053d38ed81f22615746cfd6e5` 已由独立只读审阅者检查授权分离、CAS/checkpoint、故障事实与旧路径隔离，无阻断。中央于该候选工作树独立复跑下列58项纯测试，PASS/0.629s/exit0，未复跑native。已快进本地integration至该SHA；唯一用户product-philosophy草稿精确保全并原哈希恢复，stash保留，无push/发布。下文Worktree措辞描述Worker交回时点；当前已本地整合，不代表真实启用/正式交付记录/人工验收。新增17测试全局登记待中央完成。

Status: Worktree candidate implemented; focused evidence below; integration and acceptance pending
Authority: [Approved Plan](../implementation/plans/2026-09-16-e-authorized-operation-sync.md)

## 实现与版本边界

原6178 / W8.4-event-driven-execution-coordination / E，父基线
`c5ed63107672f1ba879a2ed70948bb060fe5acf8`。本记录随六路径候选提交，exact候选SHA由最终Git提交及中央回执定位。

既有 `task-operations delivery-workflow --resume-local` 一次调用核实本机Personal身份与原生维护门，
自动同步自身、完整prepare，然后执行原 `deliver_workflow` 的source→bind→delivery→readback。
必须显式给project、policy/grant、actor/host、author-sha及原request；拒绝context/history、read、旧sync开关混用。
普通context-ref交付、prepare/query及Hook不新增维护。mode/参数只是意图，不授维护权；记录权限仍由原独立作者与grant核验。

组合入口固定完整session版本/实际identity，原生Scope/participation/CAS/备份、原prepare/记录writer均复用；
没有改schema、原生writer、author/grant、服务或另建账本。返回分离native_sync/prepare/delivery；
有维护成功而prepare失败时保留已知native结果，不回滚；prepare回执未知时总写入事实保守为null。
未知、取消、不相关pending和漂移均不自动重试。返回不包含新签发的context、descriptor或凭据。

`--native-recovery` 仅在本机接续模式转交有界checkpoint：original_conditions与resume。
原生入口核对原backup_digest、完整版本和participation revision，只续余步；不能以current快速路径跳过checkpoint核验。
丢失回执而没有可信checkpoint时明确indeterminate，不猜测恢复，不承诺任意断电自动接续。
恢复交付仍每次重新prepare，沿原intent/stage keys读回，不重复签validation源或追加相同交付。

## 自身准入（不是产品功能测试）

- 干净ff-only到父基线；Graph/6178旧participation观察互等曾产生Unknown，未确认或绕过。
- 自身公开participation CAS 58→59，Graph owner独立完成73→74后，一次fresh回到无finding纯L2。
- 中央精确委托条件：Scope67/version `840148e3f9cf2cb20cbaf639dc18dd77a5ed8d13cb2d551d2168de2f3dec010e`、
  指定HEAD/原身份、无finding；公开追加唯一Validation路径，原35条expected保留为36条。
- append后Scope68/version `b79dd9086750f742df1298def7d7d7a5b2bec008c51d6cf71a65371ada0301fd`；
  必要fresh后Scope69/version `1b583aa8e0aa0f77acc67ee5145a088da62c24904b5507c93d75effcb6507bb1`，allowed=true/findings=[]。
  两次完整旧对象备份digest分别为
  `b0121779cfc8d83e079a66deb69bc3692e7edd899ea14e119e8061a7a30b4098`、
  `afa7ff19db414c06702faf6b2d62ec9782a464f3f850b587e91ad86dfa42966f`，位于本session的`session-backups/`。
  未维护peer、未改旧expected/角色/历史。此人为准入不被产品自动使用；产品同步仍不confirm L2。

## 纯验证

最终命令：

```text
python -m unittest tests.test_delivery_workflow.LocalDeliveryWorkflowTests tests.test_delivery_workflow.DeliveryWorkflowTests tests.test_operation_prepare_sync.OperationPrepareRecoveryTests tests.test_operation_prepare_sync.OperationPrepareSyncTests tests.test_operation_prepare_sync.OperationPrepareFastPathTests tests.test_execution_planning.LocalExecutionSyncTests -q
```

**58/58 PASS，0.597s，exit0**。各fixture阻止子进程；不运行native测试类。
覆盖真实CLI到新组合/旧workflow的编排、current零同步仍完整prepare、错误actor/host/root/Team/finished/无参与/范围门拒绝、
固定目标在两次读取之间漂移拒绝、checkpoint原条件转交/坏形状与异目标拒绝/partial保留、
原生风险/indeterminate/取消不推进、维护后prepare失败、同intent重prepare与源丢回执恢复、partial不假complete/close、
旧记录模式与query零新增维护、输出不泄露模拟context locator/descriptor。
复用原LocalExecutionSyncTests的条件维护与写后失回执纯例；原生故障/跨进程掉电不由这些mock例外推。

开发中另有49项0.177s、15项0.049s、57项0.580s通过；不替代最终58项结果。
`git diff --check` 通过。新增测试ID共17项（新组合12、恢复4、原生1）；全局CI登记按Plan由中央处理。

## 唯一临时原生正例

```text
python -m unittest tests.test_delivery_workflow.NativeDeliveryWorkflowTests.test_local_resumption_cli_syncs_committed_drift_and_delivers -v
```

**1/1 PASS，113.267s，exit0；492/500子进程**（fixture30、初始原生准入135、授权提交3、一次CLI接续324）。
计数涵盖fixture与清理，500达到前拒绝新进程；无网络/服务/模型。不是系统总体进程采样或内存调查。

临时项目/linked工作树、独立author既有记录grant、原生初始session与participation都真实建立。
初始fixture显式准入为Scope2；授权feature提交产生自身HEAD/participation漂移；新CLI不确认L2，实际条件同步到Scope3后
完整prepare一次并通过原validation source、bind/delivery writer与reader读回。无mock原生门或prepare授权结果。
记录的是fixture既有精确获授权validation版本，不把维护后的HEAD当作该旧validation已验证的新版本。
核HEAD保持提交结果、expected/platform绑定/生命周期/validation surfaces/既有finding与release历史字段未被重建。
该临时session并未种入复杂历史candidate；复杂历史保留依赖原同步器与既有分层证据，不冒称本例穷尽历史。

测试内部只捕获真实prepare返回值供原reader复核，CLI不输出context/locator。
同意图由原reader恢复context再走旧workflow，cursor/coverage相同、deduplicated=true、remaining=[]，这段Git0。
重复完整新CLI的编排由纯例覆盖，未再运行第二次全native prepare以避免越过总预算。
临时fixture已正常清理；不接触Q4真实数据。

原生通过后仅补 optional-request形状拒绝、未知session状态拒绝、维护reason表述和prepare失败的保守未知返回，
并补旧模式隔离纯例；最终58项纯例覆盖修订，**未重跑原生**。新成功流程未改，但不称最终所有字节重跑了native。

## 尚未宣称

- 没有真实项目接续交付启用，没有更新Q4 cursor/订阅/author/grant，没有推送、发布、用户验收或close。
- 不覆盖所有shell Git、Hook/讨论、冻结/整合、D真实Codex恢复或所有宿主操作。
- 没有新原生partial失败/跨进程断电矩阵；checkpoint编排和底层既有故障证据分层。
- 当前实现与定向验证已准备，正式交付记录未写（本包没有可借用的Q4记录权限）；中央按Plan审阅、登记并维护State/全局入口。
