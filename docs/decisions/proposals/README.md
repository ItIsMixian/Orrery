# 决策提案与临时编号索引

## 当前待确认

- [本机进度只读订阅的保存与续期](PO-DEC-01a06c88-persistent-read-subscription.md)：Proposed，中央已向维护者展示边界但尚未接受；不授予实现或真实启用权。

## 既有正式化历史

2026-09-16维护者明确接受多包独立读源及按原责任收尾两项，分别正式化为[ADR0060](../0060-explicit-multi-package-read-sources.md)和[ADR0061](../0061-explicit-acceptance-responsibility-and-closeout.md)，原PO标识保留在Origin。L2持续批准仍为[Proposed](PO-DEC-01a06c88-local-scope-approval-continuity.md)，不包含在本次接受里。

2026-09-06维护者授权当前唯一整合者将以下五篇正式化为ADR-0038～0042；本页保留来源导航，旧PO文件可在Git历史 `d5a339c6568b47af771d78378b66e4d8ab0c4e50` 查到，当前有效原文位于正式ADR路径。执行权限仍以Plan启动修订为准，仅A/Q1有界准备；正式化不等于产品实现或全部写入放行。

| 决策主题 | 核心问题 | 对应实施线路 |
|---|---|---|
| [持久任务身份](../0038-durable-task-identity-and-resumption.md) | 执行环境退出后，什么必须继续存在？ | 持久任务主线A–D |
| [同源规划与增量复核](../0039-unified-planning-and-incremental-execution-preflight.md) | 中央与协调台怎样共享事实而不重复规划？ | 持久任务主线E，协作线复用 |
| [安静通知与交付路由](../0040-quiet-notification-and-delivery-routing.md) | 结果送到哪里、何时提醒、怎样避免打扰和遗漏？ | 协作体验Q1–Q3/Q5 |
| [按需上下文更新](../0041-on-demand-current-context.md) | 何时读取哪些变化，程序与Agent怎样分工？ | 协作体验Q4/Q5 |
| [ADR单主题写作规范](../0042-focused-adr-authoring-and-formalization.md) | 如何让新ADR持续聚焦一个决定并交代取舍？ | 作者模板/索引治理，不新增Worker |

自动回收的一次授权范围与启用政策保留为后续决策；讨论意图与具体机制保存在相关Design中，本轮不启用。轻量修复通道已有一般原则但未接通，不新增到本组范围。向量检索不进入本轮。
