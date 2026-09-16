# ADR-0059: 核实交付的本机待处理与查询降级

Status: Deprecated — 2026-09-16 经维护者同意纠正重复立项；有效决定回归ADR-0040
Date: 2026-09-16
Preserves: [ADR-0040](0040-quiet-notification-and-delivery-routing.md)、[ADR-0047](0047-version-bound-feedback-coverage-records.md)、[ADR-0051](0051-agent-transcribed-user-acceptance.md)

## 2026-09-16 去重说明（当前）

本篇核心选择已由ADR-0040第1–4项覆盖：持久待处理、固定入口、送达/查看/验收分离，以及宿主无法可靠通知时查询降级。把本轮查询接线范围另立ADR属于重复，维护者已同意纠正。后续决策入口引用ADR-0040；本轮真实来源/CAS/不主动通知等实现限制保留在[Q3 Plan](../implementation/plans/2026-09-16-q3-verified-delivery-inbox.md)和[Design](../design/quiet-coordination-and-current-context.md)。

保留编号、原接受与实施历史，不重编号、不删除。以下为当时记录，不再构成第二个独立有效决定；本次去重不撤销已有明确实施授权、证据或结果，也不扩大原范围。

## 原记录（历史）

## Context

Q2队列/查询可复用，但真实Hook inbox只有平台状态，不能作交付凭证。宿主原生安静提示尚无已核实能力。维护者接受Q3本轮最小结果：核实交付存本机待处理箱供查询，不主动注入聊天，不冒称quiet已实现。

## Decision

只从受支持、同项目、完整且版本准确的真实交付来源建立待处理条目，绑定原固定接收入口，复用CAS、去重/版本替代和历史保留。失败不假称成功，不从Stop/idle或Agent自述生成完成，不把包交付等同整个Workstream完成。

本轮只查询降级，不调用真实sender、系统通知或模型，不自动标送达/查看/接受/close。读取来源能力不自动成为待处理写权；排队仍须明确本机操作授权与准确目标。证据不足或现有契约不能准确表达时拒绝，不能往旧事件类型硬塞错误事实。

## Alternatives and reasons

普通跨会话消息会注入讨论，不当作quiet。临时回执/人工翻会话不能证明持久待办存在。选择核实交付后持久入箱、按需读取，不新增通知平台；代价是没有主动提示，不能宣传为原生quiet。

## Consequences and mapping

保留Q3身份，不新增包。区分查询降级可用与宿主通知未支持；Q5/K6验收支持路径及限制，不假造反馈或重做Q2/Q4。来源适配/事件表达/唯一writer/验证窗口须在原Q3精确Plan中先收拢。

- [协作Design](../design/quiet-coordination-and-current-context.md)
- [原Q3实施线](../implementation/plans/2026-09-06-quiet-coordination-and-current-context.md)
- [收口控制](../implementation/plans/2026-09-16-existing-package-closeout.md)
