# ADR-0055: 项目本机持续只读订阅

Status: Accepted
Date: 2026-09-09
Origin: PO-DEC-01a06c88-persistent-read-subscription；维护者在明确询问“恢复当前服务，并采用持续只读方案”后答复“可以”。
Preserves: [ADR-0052](0052-independent-operation-authority-source.md)、[ADR-0053](0053-operation-scoped-currentness.md)、[ADR-0008](0008-local-first-team-coordination-and-cross-machine-metadata.md)。

## Context

正常启动观测台应持续读取所选正式进度，不要求维护者反复传短期引用。本决定只回答：能否保存受限读取选择，并在原范围内自动核验恢复？

## Decision

采用显式启用、项目本机保存的持续只读订阅。默认关闭；首次选择项目、来源、身份及读取范围后，条件仍可核验且订阅未停用、未撤销时，程序可在重启或短期访问到期后恢复读取，不逐小时索要确认。

未来记录仅在原选择已包含它们时可读，不自动增加项目、任务包或权限。停用、撤销、来源或身份冲突、无法核验时停止续读，保留并标识旧快照，不重建丢失的信任材料，不绕过撤销。暂时故障可有界重试，但不得恢复已撤销订阅。

只读能力不创建交付/反馈、不代验收、不关闭或删除任务、不授产品写入权。配置和凭据不进入Git或发布包，不引入模型调用或默认网络通信。本机保存的是成员的读取设置，不把共享事实限定为永远只能在本机；未来Team来源仍遵守ADR-0008的显式启用、成员本机确认及独立权限边界。

## Alternatives considered

- 每次提供短期引用：保持现状，但不能满足正常启动持续看进度。
- 只保存引用：省去启动参数，仍会过期。
- 受控持续订阅（采用）：减少人工维护，增加撤销、恢复和有界存储的验证责任。

## Reasons

让维护者决定读取范围和是否停止，让程序承担机械恢复。相比无限期凭据，保留持续核验与撤销能力，不把方便读取变成执行授权。

## Consequences

Accepted不等于implemented。现有historical read签发不能直接循环当续期机制，它不证明持续授权仍有效。必须实现订阅核验/停用门、并发/过期处理和有界存储；不得用全树源码准入阻塞只读操作，也不得删除正式历史来控制容量。

## Implementation and validation mapping

- Approved Design / Plan: [Q4持续读取](../implementation/plans/2026-09-09-q4-persistent-reading.md)，同文件分列设计与实施范围。
- State: [文档系统](../state/documentation-system.md)。
- Validation: [持续读取验收](../validation/2026-09-09-q4-persistent-reading.md)。
