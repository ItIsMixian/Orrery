# ADR-0041: 按需更新中央的相关项目上下文

Date: 2026-09-06

Status: Accepted

Origin: PO-DEC-on-demand-current-context; 正式化于2026-09-06，依据维护者对当前唯一整合者的明确授权。

Dispatch: 2026-09-06启动修订仅授权有界准备，产品写入受精确范围门约束

Amends: [ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md)

Preserves: [ADR-0009](0009-authority-meta-model-and-semantic-conformance.md), [ADR-0012](0012-document-governance-and-information-lifecycle.md)

## 问题

长期中央可能继续使用旧决定，但每轮重读全部文档和Worker聊天会膨胀上下文。快照、书签和摘要不能自动变成用户批准或模型已理解的证据。需要明确何时更新以及由谁判断变化。

## 拟议决定

1. 当问题/行动依赖最新项目事实时查询，概念讨论不强制刷新。程序比较明确的已核对版本与当前相关事实，返回有界差异、适用范围、引用和缺失项；不靠mtime或标题推断全部影响。
2. 身份、revision链、回执版本匹配和新鲜度由程序核对；Agent处理语义解释。不同事实维度不互相覆盖，自述或较新的消息不能替代所需验证/授权依据。普通记录矛盾先由协调台处理，不默认交给用户。
3. 文档变化按明确适用范围与引用筛选。相关授权、安全及决定撤销/替代在行动前必须核对；读取条款和必要上下文，不默认完整聊天或全量ADR库。覆盖不全/范围未知必须明确保留，不能静默丢弃。
4. 已核对版本记录是可重建的导航书签，不是第二份权威状态或精确模型读取证明。与统一规划事实入口复用；用户新讨论的意图与当前生效决定分别表达，旧文档不能抹掉新反馈。
5. 区分新鲜度检查和正文读取：已读内容仍在上下文且版本未变时直接复用，不因下一轮消息、下一次编辑或新写一篇ADR而重读。变化时只补相关条款；上下文压缩/会话切换或明确不确定时补足必要范围。既有首次进入强制链不被此规则绕过。

## 备选方案与理由

- 依赖长期会话记忆：接线少，但不能可靠发现决定变化或重启后缺口。
- 每轮全量重读：较易实现，但成本高、无关信息多，仍不保证理解正确。
- 按需增量导航＋必要条款读取（选择）：兼顾成本与可追溯性；代价是明确引用、范围和书签的维护，以及未知情况的渐进调查。

## 后果与边界

需要识别关键变化和覆盖不足，不能承诺只读diff总是足够；首次接手仍需初始化必要上下文。此决定不直接替换现行AGENTS强制阅读链，角色化入口必须有独立范围和验证。通知如何择时另见[安静通知提案](0040-quiet-notification-and-delivery-routing.md)。

## 对应文档

- [同源规划提案](0039-unified-planning-and-incremental-execution-preflight.md)
- [协作体验Design第5–6节](../design/quiet-coordination-and-current-context.md)
- [协作体验Plan工作包Q4](../implementation/plans/2026-09-06-quiet-coordination-and-current-context.md)
- [待执行验收清单](../validation/2026-09-06-quiet-coordination-and-current-context.md)
