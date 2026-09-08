# ADR-0043: 按版本化交付条件表达阶段就绪

Status: Accepted

Date: 2026-09-07

Amends: [ADR-0017](0017-workstream-relation-capture-and-confirmation-authority.md) — 补充交付级只读语义；不替换既有执行门或确认权限。

Preserves: [ADR-0038](0038-durable-task-identity-and-resumption.md), [ADR-0039](0039-unified-planning-and-incremental-execution-preflight.md)

Origin: 维护者已确认版本绑定的交付依赖、分阶段等待、同阶段AND与运行状态分离，并明确授权真实数据关系补全；当前唯一作者整合者据此正式化。实现、真实记录补录和执行门切换不是本ADR已完成的事实。

## Context

决定问题：任务没有整体结束时，如何准确解释某个消费者阶段是否取得所需交付？现有capture保存required_for，但当前relation_gate_eligibility依据生产任务integrated/closed判断；identity delivery事件已有版本引用。只用整任务结束状态无法表达接口已交付、联调仍在进行；只把历史来源线补进执行图也不能解决。

## Decision

1. 用版本绑定的交付需求及其证据表达消费者某阶段的输入条件。生产任务身份、所需交付版本/范围、消费任务及范围版本、消费阶段分别明确；不以“最新交付”静默替换指定版本。
2. 需求来源、关系确认、交付就绪观察、任务运行及验收/关闭是不同维度。已有确认权限保持ADR-0017，不因作者补录或Agent判断自动产生confirmed relation。
3. 同一消费者、消费范围版本和阶段下显式要求全部满足的条件才构成AND组。未知、过期、矛盾、明确未满足分别保留；没有条件不等于输入已齐全。局部等待不证明执行者仍有其他可做的工作。
4. Core持有版本化只读条件规范与评估；复用原关系、Plan、交付记录作为来源，不建立另一个可编辑状态库。先以独立只读输入契约实现，不扩宽旧schema、不把capture整体版本常量升级或复制旧事件。后续来源适配器必须解析真实版本及证据，不能把调用者填入的测试对象当生产事实。
5. 首次接线只用于解释Graph与同源上下文，不调用或替换旧执行门，不产生allow/execute/close权力。是否改造执行门须另有明确范围和安全验证；新投影即使显示满足，仍不豁免既有执行前检查。
6. 补录保留原证据引用、原发生时间的已知/未知状态及实际补录时间/来源，不改写历史批准。无法消解的矛盾并列，不按最后写入覆盖。需求/交付/来源版本变化需要相关失效，不将旧的满足状态沿用到新版本。

## Alternatives considered

- 继续只看生产任务整体完成：改动最少，但会把可消费的早期交付误表达为必须等全部结束。
- 直接改现有执行门：能统一判断，但会把尚未验证的证据恢复影响到执行安全，扩大当前风险。
- 先建立只读版本化交付条件（选择）：保留旧安全门，先让真实关系可解释；代价是暂时需要明确展示新投影与旧执行门的职责区别，并补源适配与兼容测试。

## Consequences

图形不再从节点颜色或完成状态猜输入。成本是需要逐条明确消费范围/阶段、解析引用和报告覆盖缺口；历史证据不全不能保证全部恢复。此决定不引入新团队权限、数据库、自动关系确认、调度器或回收。

## Implementation and validation mapping

- [Approved Design](../design/versioned-delivery-conditions.md)
- [Plan启动修订5](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md)
- [Pending Validation](../validation/2026-09-07-task-model-graph-and-coordination.md)
- [State](../state/documentation-system.md)
