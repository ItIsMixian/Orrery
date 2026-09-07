# 决策提案与临时编号索引

2026-09-06维护者接受已讨论方向并要求正式安排；以下五篇记录Accepted方向，继续使用临时PO-DEC标识，正式编号由唯一整合者规范化。执行权限以Plan启动修订为准，目前仅A/Q1有界准备，不代表全部产品写入已放行。每篇聚焦一个可独立评审/替代的决策，文档数量不决定Worker数量。

| 决策主题 | 核心问题 | 对应实施线路 |
|---|---|---|
| [持久任务身份](PO-DEC-durable-task-retention-and-resumption.md) | 执行环境退出后，什么必须继续存在？ | 持久任务主线A–D |
| [同源规划与增量复核](PO-DEC-unified-planning-and-execution-preflight.md) | 中央与协调台怎样共享事实而不重复规划？ | 持久任务主线E，协作线复用 |
| [安静通知与交付路由](PO-DEC-quiet-coordination-and-current-context.md) | 结果送到哪里、何时提醒、怎样避免打扰和遗漏？ | 协作体验Q1–Q3/Q5 |
| [按需上下文更新](PO-DEC-on-demand-current-context.md) | 何时读取哪些变化，程序与Agent怎样分工？ | 协作体验Q4/Q5 |
| [ADR单主题写作规范](PO-DEC-focused-adr-authoring-contract.md) | 如何让新ADR持续聚焦一个决定并交代取舍？ | 作者模板/索引治理，不新增Worker |

自动回收的一次授权范围与启用政策保留为后续决策；讨论意图与具体机制保存在相关Design中，本轮不启用。轻量修复通道已有一般原则但未接通，不新增到本组范围。向量检索不进入本轮。
