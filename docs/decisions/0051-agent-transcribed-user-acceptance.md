# ADR-0051: 明确用户验收反馈的Agent代录

Status: Accepted

Date: 2026-09-08

Amends: [ADR-0047](0047-version-bound-feedback-coverage-records.md)，新增显式授权代录来源；不改旧fixture schema含义。

## Context

维护者确认：聊天里对明确交付说“通过”后，允许Agent代录为有效验收，注明来源，不再要求另点确认。此前真实自动记录链缺乏反馈来源策略，不能用fixture冒充真人认证。

## Decision

允许受该项目明确授权的Agent，经Orrery正式入口，将维护者对确定任务/工作包、交付版本和范围的明确反馈登记为有效接受或拒绝。来源标为“Agent根据用户反馈代录”，记录代录执行者、授权策略版本、上下文中可定位的反馈引用及被覆盖的exact交付，不保存完整聊天。不得标记为宿主直接认证的人类操作。

含糊、多版本或范围不清楚的反馈先澄清。Agent没有自行判断用户已经接受的权限；无明确用户反馈、有效项目代录授权或唯一交付绑定时，记录仍为reported/unverified。重复登记幂等，冲突/纠正保留历史并按明确覆盖处理；新版本不自动继承接受。

该授权只用于产品交付的验收记录，不代替独立技术审阅、真实依赖确认、资源授权、代码发布、合并门、凭据/团队权限或工作树删除批准。验收有效也不直接触发生命周期关闭或回收。单会话与多Agent共用此规则。

## Alternatives and consequences

每次另点确认有更直接的操作证据，但重复打断对话；选择明确标源的授权代录，降低交互负担，同时承认它不是独立宿主认证。必须通过新的受支持来源上下文/记录契约实现，不能把旧source.kind字符串改成human就放行，也不能用prompt文本或任意JSON授权自身。

## Implementation

[自动记录链Design](../design/quiet-coordination-and-current-context.md)与[Plan](../implementation/plans/2026-09-06-quiet-coordination-and-current-context.md)消费本决定。需要冻结来源回执与operation context契约、精确文件范围和Pending后才派发产品实现。当前只完成政策接受，不声称真实代录入口已上线。
