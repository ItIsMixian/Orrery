# Plan用途与图内源文档阅读

Status: Purpose, Plan/ADR reading and two interaction fixes accepted in user experience; broader Graph scope remains open

维护者后续明确认可线条/标签黑框修复及未开始卡片详情切换两项。此为对应交互体验接受，不是自动测试/安全路径通过，不代表包历史收录、整个Graph或自动记录链完成。后续应继续Graph自身历史呈现责任，后端收尾事实生产另有owner；每个可体验交付到达需一次明确提醒，不能只记录回执。

维护者实际体验明确认可用途/任务详情及打开关联Plan/ADR。本次只记录该范围体验认可，不外推安全案例、所有交互、全部Graph或自动链已验收。另报两项原范围缺陷待修：点击线/线标签出现粗黑焦点框；未开始任务（真实宿主安静投递）点击不能切换详情，仍显示先前Q2。修复应保留合适键盘焦点提示、使所有状态的卡片可读，且不借此新增启动/执行权限。此前禁测先视觉未解除。

作者模板阶段已写入三个implementation README，source/本机Dispatch Skill同步引用式用途规则；未运行测试/验证脚本，未发布。以下reader/UI和安全项仍Pending，旧工作包purpose兼容字段尚未自动退役。

Date: 2026-09-08

Plan: [实施范围](../implementation/plans/2026-09-08-plan-purpose-and-source-reading.md)

- 模板/派发指引维护结果与程序实际接线分开记录；旧Plan不批量改写。
- 一处purpose更新后任务卡片/登记引用一致，不再另写进度用途。
- 执行依据版本与最新版本清楚区分，Plan段落/关联ADR可读，旧版本不静默跳新。
- 关闭抽屉/返回Plan保持图位置和选中；缺源/超限/不安全路径明确处理。
- 未来授权验证应覆盖Markdown脚本/路径遍历/跨源及版本/hash错配；当前禁测，不运行这些检查，不称安全通过。
