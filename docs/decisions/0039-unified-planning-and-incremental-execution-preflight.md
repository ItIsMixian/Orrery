# ADR-0039: 同源规划与增量执行复核

Date: 2026-09-06

Status: Accepted

Origin: PO-DEC-unified-planning-and-execution-preflight; 正式化于2026-09-06，依据维护者对当前唯一整合者的明确授权。

Dispatch: 2026-09-06启动修订仅授权有界准备，产品写入受精确范围门约束

Amends: [ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md)

Preserves: [ADR-0018](0018-authority-first-workstream-dispatch.md), [ADR-0017](0017-workstream-relation-capture-and-confirmation-authority.md)

## 问题

中央不了解已有任务就可能重复规划；协调台从头再分析又造成双重推理。Graph和control snapshot已有部分事实，但不完整或过期输入不能证明无冲突、可并行。需要决定两角色如何共享输入并分担判断。

## 拟议决定

1. 中央按当前目标消费有界结构化事实，负责正式任务复用、工作包、依赖、串行/并行方案、成本权衡和允许调整的范围；协调台消费同源的最新执行条件及相对Plan的变化，未变时直接执行，不重复完整规划。
2. 程序负责身份、版本、依赖条件、Scope冲突和授权检查；Agent解释语义拆分和收益。Graph是同源视图，不是从几何推导执行权限的入口。未查询到依赖不等于不存在。
3. 协调台仅在Plan明示权限内局部排队、等待、刷新绑定或交原Worker修复；默认不写产品代码。正式拆分/范围/接口/验收变化和新增付费、账号权限等需要返回相应决策方；不得通过新建helper、validator或同名任务绕过阻塞。
4. 自主安排是批准范围内的推进，不是无限创建任务权。协同模式遵守用户当前参与和局部委托。单会话可以顺序承担角色，任务身份与是否新开Worker分别判断。
5. 普通任务不新增强制Token/时长预算门；长批次使用用户明确预算和检查点。无预算不等于无限尝试；无变化失败不重试，具体检查沿用现有验证规则。

## 备选方案与理由

- 仅中央读全量状态：规划完整但中央被执行细节持续占用。
- 仅协调台读状态并负责拆分：中央可能不知道已有工作，交接后才发现计划不可行。
- 两者共享事实、中央规划而协调台增量复核（选择）：保持产品决策质量，减少重复推理；代价是需要版本绑定、覆盖范围和漂移检查。

## 后果与边界

需要统一输入的实际采集/消费接线，不能只提供一个接受调用方自填数据的接口。范围缺失则条件式规划，不放行未知写入；最终执行前仍fresh检查。该选择不实现最优自动调度器、全局语义依赖推断或执行视图重绘，不绕过现有提交权威门。

## 对应文档

- [持久身份提案](0038-durable-task-identity-and-resumption.md)提供身份基础。
- [主线Design第10节](../design/durable-task-retention-and-resumption.md#10-统一规划接入让安排真正消费项目状态)及[主线Plan工作包E](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md)。
- [协作体验Design](../design/quiet-coordination-and-current-context.md)展开普通阻塞处理；不因此新建第三条执行线路。
- [主线待执行验收](../validation/2026-09-05-durable-task-retention-and-resumption.md)与[协作体验待执行验收](../validation/2026-09-06-quiet-coordination-and-current-context.md)。
