# ADR-0058: 只在已授权操作边界同步自身原生登记

Status: Accepted
Date: 2026-09-16
Preserves: [ADR-0036](0036-codex-hooks-for-desktop-coordination-events.md)、[ADR-0044](0044-outcome-scoped-dispatch-and-material-amendments.md)、[ADR-0053](0053-operation-scoped-currentness.md)

## Context

E的规划/fresh/显式同步已有交付，常态调用仍缺接线。普通Hook的生命周期事件不能证明某项写入完成或授予维护权。维护者已接受“仅在已授权写入/接续操作同步自身；讨论、查询、普通Hook无写权”，要求先修图再落实。

## Decision

同步接在明确已授权的本机写入/接续边界，使用该操作核实的固定身份和实际目标。复用条件同步、完整备份/CAS与失败恢复，只维护自身。不从记录凭据、消息、名字或会话结束推导原生执行权。

讨论、普通read/query和状态Hook保持原职责，不默认触发原生写入。实现须区分同步意图与原生维护授权；接口无法证明授权或唯一目标时拒绝。Unknown/Direct/L3、未获确认的范围、并发漂移和indeterminate不自动覆盖或重试。

## Alternatives and reasons

每个Stop/输入都同步缺操作与权限证据，也把重检查带入交互，不采用。永远靠用户逐步催维护不满足目标。选择已授权操作边界接线，限定作用域并复用安全门；代价是必须找到真实调用者，不能只写Skill提醒。

## Consequences and mapping

不授权新服务、任意Git捕获、默认Hook写入或自签grant。L2委托按具体授权执行，不成为所有项目默认策略。实际调用点/顺序/精确写面归原E Plan；缺可信入口则明确报告，不冒称已接通。

- [协作Design](../design/quiet-coordination-and-current-context.md)
- [原E收口控制](../implementation/plans/2026-09-16-existing-package-closeout.md)
