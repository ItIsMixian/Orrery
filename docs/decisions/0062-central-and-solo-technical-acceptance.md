# ADR-0062: 中央授权会话负责技术验收，Solo如实自验

Status: Accepted — 2026-09-17维护者明确同意旧Q4迁移，并确认后续技术验收交具有中央权限的会话；单会话由该会话自己验收
Date: 2026-09-17
Amends: [ADR-0061](0061-explicit-acceptance-responsibility-and-closeout.md)、[ADR-0056](0056-four-outcome-workflow-skills.md)
Preserves: [ADR-0051](0051-agent-transcribed-user-acceptance.md)、[ADR-0052](0052-independent-operation-authority-source.md)、[ADR-0053](0053-operation-scoped-currentness.md)

## Context

单一决定问题：谁有权给出任务的技术验收结论，以及旧技术任务如何采用这一责任？此前已区分技术与体验验收，但旧Q4的记录仍把技术收尾绑在当前原生人工审阅工件上。Scope/HEAD已推进后无法对旧交付补齐该工件，不能以新交付、伪造human Reviewer或删门替代历史补登。维护者此次明确接受旧Q4技术范围迁移，并确定未来中央/Solo的技术验收责任。

## Decision

1. 技术验收由项目明确授予中央技术验收权限的会话负责，可依据真实测试、代码审阅和按范围需要的独立检查作出结论。Worker普通自测不自动变成中央验收；会话标题、Skill选择或Agent自述都不授予该权限。
2. 明确的Solo模式下，承担中央职责的当前会话可以实施后自己完成技术验收。记录标明Solo自验，不声称独立审阅或人为签字；不得仅因当前只看见一个会话就推定Solo授权。
3. 用户体验接受与技术验收仍分开。明确需要用户确认的范围继续使用真实用户反馈；不得因本决定把user/both范围降成仅技术，也不得自动把旧记录改成passed。
4. 旧Q4三个既定技术范围获准显式迁移到本规则。当前独立作者须冻结精确旧binding、delivery/version、完整范围、原约束与迁移依据；由有权中央会话按证据作出本次技术验收。原交付、旧要求、既有拒绝/返工/反馈保留，结果按今天实际复核时间记录，不倒写历史。
5. 对这类显式迁移，任务记录收尾可由完整中央技术验收替代旧的通用native-review-required条件；这是明确修改任务验收条件，不是假称旧原生人工审阅曾通过。替代只能作用于批准的精确任务范围和记录操作；未迁移记录继续原规则。实际源码审阅/合并、指定人工治理检查、发布及删除权限不因技术验收自动获得。
6. 中央授权、决策会话/验收者、记录执行者、Solo或分工模式、版本范围与证据来源须可追溯。当前运行准入与不可变历史交付身份分开校验；不能恢复旧写凭据、跳过当前授权、靠Scope编号回退或跨项目/账号借用目标。

## Alternatives and reasons

继续要求所有旧技术交付补当前人工原生review，会把技术收尾长期留给用户，且混淆历史事实与当前源码准入。不保留证据直接标通过会伪造验收。选择明确中央/Solo责任及逐目标迁移，符合维护者的实际分工，同时保留体验和治理边界。

## Consequences

减少不必要的用户技术签字，不减少真实验证。实现需要独立识别验收权与代录权、保留旧要求并显式记录替代依据；不能只改Skill或删除requires_review。此决定已接受，程序实现、安装、真实迁移与Graph消费仍分别验证。L2持续批准草案不由本篇接受。

## Implementation and validation mapping

- Design: [验收与读源契约](../design/acceptance-and-read-source-contracts.md)、[工作流边界](../design/orrery-skill-workflow-boundaries.md)
- Plan: [原验收包接续](../implementation/plans/2026-09-16-acceptance-and-read-source-contracts.md)、[原Skill包接续](../implementation/plans/2026-09-15-four-workflow-skills.md)
- Validation: [验收与读源](../validation/2026-09-16-acceptance-and-read-source-contracts.md)
- State: [文档系统](../state/documentation-system.md)
