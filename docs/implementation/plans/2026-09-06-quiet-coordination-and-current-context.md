# 实施准备：安静协调与按需上下文

Date: 2026-09-06

Status: Q1 preparation authorized — 2026-09-06; implementation not started

Decisions: [安静通知与交付路由](../../decisions/0040-quiet-notification-and-delivery-routing.md)、[按需上下文更新](../../decisions/0041-on-demand-current-context.md)。执行职责引用[同源规划与增量复核](../../decisions/0039-unified-planning-and-incremental-execution-preflight.md)。ADR拆分不增加实施线路或Worker。

Design: [Draft Design](../../design/quiet-coordination-and-current-context.md)

Acceptance: [待执行验收清单](../../validation/2026-09-06-quiet-coordination-and-current-context.md)

## 现状与缺口

已有Core events/focus、control_snapshot、reference transport和Codex Hook bridge，不需要重建基础事件系统。真实调用仍可绕过它直接send-message；已观察到协调台持续wait及预览仅留在协调台的问题。宿主安静通知、完整投递回执、按需书签更新未取得端到端验收。当前状态摘要不会自动补齐源记录。

持久任务主线工作包E负责统一输入和派发前复核。本线负责事件如何到人、普通阻塞如何处理、中央何时消费变化，不实现第二套规划器。

## 工作包与并行边界（建议，不是已派发任务）

| 包 | 结果 | 依赖与写入协调 |
|---|---|---|
| Q1：现有调用/存储/宿主能力盘点 | 固定入口与四类事件的最小契约，标明支持/Unknown | 可独立只读，与主线并行不需要额外Agent |
| Q2：入箱/去重/投递接线 | 同事项版本更新、送达与验收分离、失败可查 | 复用event/transport；与主线binding/CLI及共享文档可能重叠，先明确exact owner |
| Q3：一个宿主的安静交付验证 | 固定目标、焦点/空闲检查、保守降级；无模型等待循环 | Q2之后，先证明宿主能力再选择实现，不假定Codex支持自定义通知 |
| Q4：状态对账与相关文档变化读取 | 程序核对、按需变化导航、中央读取相关条款 | 消费主线B/C/E交付的稳定共享输入接口，不必等待E整包结束；control_snapshot/transport接线不能双方同时随意修改 |
| Q5：单任务真实闭环 | 一次预览交付、普通失败处理、待决项与讨论不受干扰 | Q3/Q4及明确宿主测试授权之后；不创建多Agent来验证没有任务膨胀 |

单线内优先复用一个执行owner顺序实现，不默认helper。主线与本线概念上可分工，但需通过当前Scope重叠检查才能实际并行；Q4不能先复制一套临时状态接口。实际owner、基线、文件清单、schema/adapter版本及focused test IDs须派发前提交。

## 执行门

### 2026-09-06 补充：关键操作登记同步与漏更新接续

落实[Design 5.1](../../design/quiet-coordination-and-current-context.md#51-关键操作后自动同步登记2026-09-06实施澄清)。已有机械对账要求覆盖目标，本补充明确调用时机和验收，不新增ADR/Worker。主线E拥有操作收尾同步及受支持的补齐入口；Q4识别差异、调用入口并返回有界结果，不复制存储/刷新逻辑。

精确派发前须核对既有participation、session/Scope、binding与操作回执接口，明确更新顺序、部分失败恢复、调用权限、exact写入路径和focused tests。前置门集中报告可机械发现的身份过期、写入范围和exclusive冲突，不能将findings=0等同于允许执行。正常收尾自动同步；漏同步在下次接续前由程序核实后补齐，成功不产生额外用户待办。无事件支持的宿主明确其延迟与降级方式。

本项随E/Q4交付，不能只以文档提醒Agent代替接线。当前只修订文档；不追加到W7.4首段B三文件或其列表漏项返工，不授权此刻刷新真实运行登记。产品写入仍需该后续阶段的exact Scope与受控验收，现有Worker继续消费原任务说明版本。

2026-09-06维护者授权正式安排；当前只开放[主线启动修订1](2026-09-05-durable-task-retention-and-resumption.md#2026-09-06-启动修订1新协调入口与有界aq1准备)的Q1有界准备，使用新指定的原备用协调台，不并行新建Worker。Q2–Q5产品写入仍需精确scope提交。后续先做受控fixture/stub投递与焦点竞态测试，禁止给真实中央注入测试消息；宿主真实测试需明确目标会话和通知策略。用户先审阅可见体验，再运行该阶段需要的验证，按风险匹配范围，不重跑全项目suite。

普通任务不默认Token预算门；长批次沿用用户明确的预算。不得把现有测试规则、权限要求或产品标准改成更宽以完成闭环。失败以具体原因和现有工作保全位置收尾。

## 停止与交接

按主线启动修订完成Q1后回到当前产品owner作精确实施范围收口。早期HOLD已被本修订窄解除，不授权插件安装、真实通知注入、自动提醒或新平台任务创建。
