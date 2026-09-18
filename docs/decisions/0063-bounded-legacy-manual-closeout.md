# ADR-0063：一次性历史人工关闭

Status: Accepted — 2026-09-18维护者明确要求本批人工关闭，不再追查缺失旧记录，之后按正常规则关闭。
Amends: [ADR-0061](0061-explicit-acceptance-responsibility-and-closeout.md)的历史缺记录处理，不改变正常task-operation收尾规则。

## 决定

仅对本次已明确个人验收的EXCL、DOC-DEMO、K0、C0、B、C、E、K3记录人工关闭。新记录以本次日期、接受版本、原工作包定义与范围摘要绑定；不伪造旧执行者、交付、机器close或旧时间。保留历史观察和关闭依据，普通accepted不能自动产生此记录。

此例外须是显式已提交的有界legacy-manual-closeout批次；不能由Worker自测、缺失记录或图颜色触发，后续正常工作仍走现有交付/验收/close。新版本、范围/包定义变化、撤回或更高修订的未接受状态，不沿用旧人工关闭。

执行视图在当前完整登记计划及其输入关系中核对下游；存在未完成、未核实或未覆盖的活动原生依赖时保留关闭锚点。无消费者才可收起，搜索/聚焦/历史保留访问。关闭不删除工作树、不授执行/发布权，不推定消费者已完成。

## 实施

同一当前会话直接实现，使用已有计划输入读取器读取独立人工关闭标记，模型区分manual closure与task-operation closure，不改既有账本。范围和验证见live-acceptance-closeout Plan；该一次性决定不展开协作流程改造。
