# ADR-0050: 收尾与清理前可恢复的历史保全

Status: Accepted

Date: 2026-09-08

Amends: [ADR-0026](0026-durable-workstream-history-and-human-readable-relation-decisions.md)，实现其正常收尾保存目标，明确跨模块发布及失败恢复边界。

## Context

维护者已要求修复正常回收后历史核实结论保留。现有maintenance完整备份与Graph历史reader目录不同，且verified closure snapshot builder没有正常调用者。只修展示不能保证未来证据自动保存。本篇决定：在保留原收尾/删除安全门的前提下，如何避免执行环境先消失、证据后补不回。

## Decision

Core持有独立版本化、Git-common-private、追加式保全envelope；在合法integration/closed收尾和实际工作树删除前，以同一exact身份/版本冻结紧凑状态、机械谱系核实依据及原生关系事件引用。它不是新关系批准，不以保全收据授予删除/执行权。integrated不能伪装closed，未核实声明不能提升confirmed。

跨文件操作使用可恢复的prepare→原动作→commit协议，不宣称多次rename具有事务原子性。pending不作为成功收尾事实；后续原动作已落盘而保全未完成时，返回明确partial/history-not-ready，并支持同一请求幂等补齐，不重做批准或重复推进生命周期。

删除前，原fresh、actor、clean、lock、路径、绑定、资格及备份校验均继续满足，且保全记录必须完整可读并绑定同一版本；保存失败禁止remove。删除失败或结果未知时证据保留，不盲重放remove。已有旧记录仅在目标仍存在且证据有效时有界补齐，不做全库迁移。

已核实历史与当前可执行仍分开；后续取消/纠错不删除旧版本，也不恢复旧权限。保留原archives/relations/history schema与记录；新reader明确读取新保全源，不伪装成旧归档路径。零网络Personal、无transcript/源码/凭据/绝对私有路径入envelope。

## Alternatives and reasons

- 仅复用维护备份：有原始文件却未接reader，无法保证正常历史查询。
- 强制把integration改closed：破坏生命周期事实，拒绝。
- 单独保全协议（选择）：多一个内部持久格式，但可绑定证据、恢复部分失败并阻止过早删除；需要明确幂等和故障测试。

## Consequences and mapping

仅授权隔离实现/测试，不运行真实收尾、批准、删除或发布。已有关系与安全门不放宽。资源由唯一整合者bootstrap，Worker读取不可改；详见[Approved Design](../design/workstream-preservation.md)、[Plan](../implementation/plans/2026-09-08-workstream-preservation.md)和[Pending](../validation/2026-09-08-workstream-preservation.md)。
