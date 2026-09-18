# 小修改快速通道：首段调用编排优化

Status: Approved bounded implementation under the maintainer's Q4-then-fast-lane instruction
Date: 2026-09-16
Preserves: [ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)、[ADR-0053](../../decisions/0053-operation-scoped-currentness.md)
Design context: [快速通道设计](../../design/small-change-fast-lane.md)
Validation: [本段验证](../../validation/2026-09-16-small-change-fast-lane.md)

<a id="package-SMALL-CHANGE"></a>
### Package SMALL-CHANGE: 小修改快速通道

Package ID: SMALL-CHANGE
Purpose: 在既有授权的小修改流程中减少重复同步和重复检查调用，保留完整源码准入与真实交付记录。

## 首段结果

<a id="recording-decoupling"></a>
### 2026-09-18 同包追加：已有交付记录解耦

维护者已批准并要求中央本会话独立实施，不派 Agent。依据 ADR-0064 与 local-operation-adapter Design，仅修已有精确交付后续记录的准备/恢复依赖，不改新交付及源码准入；原首段完成事实保留，不代表此追加已完成。

完整结果：实现、定向正反例、一个临时真实 Local adapter 交付→中途提交/恢复→无关文档变化→技术验收/关闭链及执行视图收敛检查、中央技术验收、记录实际结果。复用现有工作包，不逐步骤建任务；不重放 Q4、旧八项关闭或改生产授权。现有 UI/配色保持；不公开 push/release、不删除工作树、不修改两份用户草稿。

实施精确路径：Core `local_operation_adapter.py`；`tests/test_local_operation_adapter.py`、`tests/test_acceptance_read_source_local.py`；必要新测试 `tests/test_existing_delivery_recording.py`；`docs/validation/2026-09-18-existing-delivery-recording.md`。如调用入口存在强制源码同步，仅允许在 `execution_planning.py` 和 `tests/test_operation_prepare_sync.py` 对已核实记录模式接续做兼容，不给普通 Hook 写权。中央负责 Design/Plan、全局索引/进度观察、测试登记与模块 State/DEVLOG 同步。

验证先纯规则，再只跑一条真实代表链；既有撤销/历史绑定反例复用并做受影响回归，不重跑全仓。记录重复用户审批数、无关变化拦截数、实际关闭结果与子进程/耗时，不能以组件 PASS 冒充真实链完成。准备如遇旧门拒绝，报告精确对象并在现有授权内处理；禁止用待验证候选给自身源码写入放行。

Pending：[本轮验证](../../validation/2026-09-18-existing-delivery-recording.md)。

原Q4真实记录与HTTP读回已完成。维护者要求随后做快速通道；本段沿已接受规则落地调用编排，不接受更广泛的缓存授权或无任务写入。原6178执行者复用，新增包登记但不新建会话/工作树，不挪用Q4正式操作授权。

现有prepare_operation_with_native_sync总是完整sync后再完整prepare，即使原生状态已经有效。本段只优化该组合：从实际目标获取状态及必要本机参与/Scope条件；仅自身原生状态已current、参与/Scope条件有效时跳过不需要的同步，仍调用原prepare_operation_context完整核验所有条件。过期/需维护时保留原条件sync→prepare；拒绝/部分失败/indeterminate不自动循环或重新签发。检查与prepare间漂移仍由原prepare拒绝。

不能把旧allowed、mtime或caller字典当新准入；不得复用跨调用的权限证明、删除最终fresh、改grant/schema/原生权限/硬门，亦不实现新独立需求自动授权。跳过同步的返回说明必须明确未进行同步、最终权限仍取prepare，不假报synchronized或已获源码写权。现有需同步分支结果和CLI显式选择兼容；必要说明仅在本Validation，不新增公共CLI命令或Skill。

## 唯一owner与三路径

1. packages/project-orrery-core/src/project_orrery_core/execution_planning.py
2. tests/test_operation_prepare_sync.py
3. docs/validation/2026-09-16-small-change-fast-lane.md

原6178在新exact基线正常登记范围/准入后写入，保留旧声明和历史。正常低风险L2中央按维护者委托判断；Unknown/Direct/L3/实质新范围不覆盖。其它Core/CLI/schema/Skill、产品服务与正式操作记录只读。不改用户product-philosophy未提交内容，不为准入维护所有peer。

## 验收与完成边界

先纯调用计数：已有效分支0次sync且1次完整prepare；需维护分支至多1次sync和1次prepare；同步失败/indeterminate不prepare；prepare拒绝不自动补sync/重试；自身参与过期/Scope未准入不能误选快速分支；真实条件变化不能绕过最终门。保留旧显式CLI行为，畸形输入拒绝。

必要一个临时原生代表案例最多500子进程、串行、无真实项目授权或服务操作；统计该组合与旧路径可证明的调用次数差异，耗时如实报告，不预承诺秒数。不运行全仓矩阵；旧CI漏登债务不混称已解决。中央登记新测试、独立审阅并本地整合。

该首段完成只代表去掉确定的冗余同步，不代表所有小修改都免检查、新需求免登记、所有原生扫描都快速或完整fast-lane体验已验收。后续需要可信跨操作证明复用时另明确失效/竞争规则，不在本段偷改ADR-0053。
