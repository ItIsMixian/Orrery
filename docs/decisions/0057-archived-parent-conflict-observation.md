# ADR-0057: 封存父项用于只读冲突观察的证据边界

Status: Accepted
Date: 2026-09-15
Origin: PO-DEC-01a06c88-archived-parent-conflict-observation

Preserves: [ADR-0034](0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md)、[ADR-0049](0049-unresolved-archived-parent-references.md)、[ADR-0050](0050-recoverable-history-preservation-before-cleanup.md)、[ADR-0053](0053-operation-scoped-currentness.md)

## Context

决策问题：现存peer的身份和源码路径可以实测，且仅整合基线前进，但其显式lineage父执行环境已不存在时，哪些历史证据足以让该peer继续参加只读冲突比较？

E的19113a4已实现普通integration-only peer观察，仍保守拒绝缺父session。真实07a8存在明确父ID/task base、有效本机session及Git祖先关系，但父执行环境只留下retired/released参与记录。此时不能补造当前父session，也不能从单侧Git祖先推出父身份。

维护者审阅具体边界后回复“可以”，了解实际缺口后明确“那就做吧”。据此正式化并安排原E范围实施；接受不等于产品已经实现或实际准入通过。

## Decision

允许将核实的封存父项作为**有限的历史身份/版本佐证**，仅用于现存peer的冲突观察。不把父项改成current，不把该证据供任务执行、关系确认、验收、消费者完整性或删除门复用。

须同时有：现存peer原生身份与完整路径可核；源session明确记录的父ID和基点；同项目严格校验且唯一匹配该父ID/基点的历史记录；版本对象及祖先关系可验证；已知当前记录无矛盾。现有保全记录可用时优先核实；旧项目可考虑符合Design严格条件的完整参与事件链，但单个摘录、Agent自述、名称或仅Git祖先不够。

所有现存工作树仍独立检查全部真实路径和声明，不因父项封存而忽略任何活跃执行者。缺失、损坏、歧义或矛盾证据继续Unknown；查询失败不能当环境已不存在。

## Alternatives considered

- 永远要求当前父session：规则简单，但合法回收后可能永久阻塞现存工作；保留为证据不足时的行为。
- 按Git祖先或旧名字直接认可：无法证明父身份，拒绝。
- 恢复/伪造父session：混淆历史和当前执行，拒绝。
- 采用有界封存证据组合（建议）：保持真实冲突检查，同时不要求已回收的父环境常驻；代价是新增证据校验和拒绝分支。

## Reasons

判断现存peer会改哪些文件，不应要求历史执行环境重新运行；但弱证据不能伪装成已验证父身份。因此只允许可核实的身份/版本交叉证明，并保留原始缺父诊断和用途限制。

## Consequences

这不是保证07a8必然可放行：仍须核完整链、基点匹配及冲突证据。新规则也不免除C/Q4自身Scope/L2或其它准入。只读结果可能减少无效阻塞，但不授予被观察旧任务任何权力。不改变ADR-0049的未核实历史引用为confirmed关系，不改ADR-0050删除前保全门。

## Implementation and validation mapping

- Approved Design: [封存父项冲突观察](../design/archived-parent-conflict-observation.md)
- [原E Plan及本次修订](../implementation/plans/2026-09-15-peer-conflict-observation.md)，更新原范围引用，不新增工作包。
- Pending及当前缺口证据：[E验证](../validation/2026-09-15-peer-conflict-observation.md)。
