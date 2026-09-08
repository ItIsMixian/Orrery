# ADR-0049: 保留目标归档缺失的历史父引用

Status: Accepted

Date: 2026-09-08

Amends: [ADR-0027](0027-retain-history-without-bulk-ui-and-recover-archived-lineage.md) Decision 4，仅目标归档确实缺失的只读展示边界。

## Context

决策问题：有效源归档明确记载父身份与版本，但父归档缺失时，是否仍应把这个来源声明完全隐藏？维护者在原W7.4任务要求实施底层恢复规则，协调台转交唯一整合者正式化。当前代码将目标缺失与目标歧义合并拒绝；工作侧报告三条此类来源，尚待候选逐项验证，不能直接称为三条已恢复关系。

## Decision

允许保留有证据的**未核实父引用**及Unknown引用端点，仅用于只读历史追溯。源归档必须通过原严格验证，谱系status必须为current，父ID、task_base_oid、validated_head必须明确且可验证；Git版本及源侧祖先检查继续执行。父归档必须确实缺失，不能以歧义、损坏、拒绝解析或查询失败冒充缺失。

这是源记录中的声明，不是已验证derived_from关系。目标身份归属/版本仍Unknown，不以源侧Git祖先成立证明父身份正确；不进入active/confirmed关系、执行依赖、AND、阻塞/就绪计算或批准入口。不写入archive/relation/history，不创建真实任务、工作树或批准事件。

ADR-0027其余拒绝规则保持：未知谱系、字段/OID无效或漂移、自环/环、歧义及无法解析Git对象不能借此例外显示为可接受的引用边；名称、编号和相似性仍非证据。目标归档后来可解析时重新走原完整验证，不自动提升确认状态，不并列重复节点或两条相同来源。

## Alternatives and reasons

- 保持完全隐藏：最保守，但把“记录里存在声明”也丢掉，用户无法理解缺口。
- 用源声明补出确认父关系：可画完整链，却把单侧声明当双端证据，拒绝。
- 选择隔离的未核实引用：保留可追溯信息，同时明确证据缺口；代价是reader/UI需区分引用与关系。

## Consequences and mapping

不会保证所有历史可恢复，也不把折叠孤立节点当恢复。缺失引用与已验证关系必须分别计数和解释；旧决定文件原文保留。

- [Approved Design](../design/preview-aligned-workgraph.md)
- [dated Plan amendment](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md)
- [Pending Validation](../validation/2026-09-07-task-model-graph-and-coordination.md)
- [当前实现事实](../state/documentation-system.md)
