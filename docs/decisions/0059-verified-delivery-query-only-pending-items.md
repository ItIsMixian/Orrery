# ADR-0059: 核实交付的本机待处理与查询降级

Status: Accepted
Date: 2026-09-16
Preserves: [ADR-0040](0040-quiet-notification-and-delivery-routing.md)、[ADR-0047](0047-version-bound-feedback-coverage-records.md)、[ADR-0051](0051-agent-transcribed-user-acceptance.md)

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
