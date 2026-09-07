# Decision Proposal：任务身份独立于执行环境持久保留

Status: Accepted — 2026-09-06 maintainer-authorized direction; provisional ID pending integrator numbering

Date: 2026-09-05

Dispatch: Preparation authorized under the 2026-09-06 launch amendment; product writes require its exact-scope gate

Would amend: [ADR-0026](../0026-durable-workstream-history-and-human-readable-relation-decisions.md), [ADR-0027](../0027-retain-history-without-bulk-ui-and-recover-archived-lineage.md), [ADR-0034](../0034-explicit-worktree-participation-and-auxiliary-session-lifecycle.md)

Preserves: [ADR-0008](../0008-local-first-team-coordination-and-cross-machine-metadata.md), [ADR-0017](../0017-workstream-relation-capture-and-confirmation-authority.md), [ADR-0030](../0030-fast-candidate-freeze-and-asynchronous-validation.md)

## 问题与讨论结论

当前 Graph 同时消费工作树 session、共享关系事件和已归档历史。2026-09-05 的本地只读诊断观察到第 6 版缓存含 U2.4/U2.5，第 7 版不含这些身份，W7.4 也退出节点集合；U2.5 原工作树不在 registry，但其分支及部分关系记录仍在。原因和恢复依据须由后续精确验证补齐；缓存是线索，不是可直接恢复为当前事实的权威。

ADR-0026/0027 已决定历史独立保存，本决定补足登记到回收、恢复之间的闭环，不重新发明历史保留目标。维护者已接受方向并授权正式安排；产品写入受Plan当前启动修订及后续exact scope约束，不构成自动删除授权。

## 拟议决定

1. 正式登记过的任务默认持久保留。会话、工作树的归档或回收不删除任务身份及有依据的关系。保留与展示分离，延续 ADR-0027：不强制所有历史节点进入默认画布，不增加 bulk history 管理页。
2. 任务身份、宿主会话、工作树是三类独立身份；participation/binding 是关联记录。重用任务身份不要求永久重用同一会话或目录。接续必须记录新旧绑定，重新检查当前授权和 Scope；不能同时产生冲突写入权。
3. Core 复用并版本化扩展现有历史存储，以支持登记后的持久身份与后续事件。旧 retired/closed strict records 不得改写或冒充活动任务；关系、分类、验证与清理回执保持各自原所有者，避免重复事实库。
4. 任务状态与绑定变更必须可追溯，记录更新成本须与交付节点匹配；具体更新时点和失败处理由Design定义，不要求每次编辑重写全部文档。
5. 最终交付结论复用任务的 `docs/validation/` 文档及 exact evidence references；持久任务记录只保存有范围的摘要和引用。用户验收、机械测试、整合、发布保持独立，不因目录不存在、提交已存在或 Agent 自述自动关闭。
6. 已验收、已合并并完成约定验证后，可释放无独有交付价值的中间截图、过程日志、依赖和缓存。无需永久备份完整开发现场。最终成果、必要验收依据和持久身份必须保留；关键唯一报告不得成为失效引用，凭据不得进入普通保全包。
7. 身份判断默认复用尚未完成且交付目标相同的任务。原任务内迭代、换会话/工作树不新增身份；独立交付才建议新任务。误关闭追加纠正记录，原验收后出现的独立bug/新需求保留原验收并登记关联工作。延续ADR-0017：历史/组织关联不自动形成执行依赖。

## 备选方案与理由

| 方案 | 收益 | 代价或不足 |
|---|---|---|
| 保持session扫描，加大缓存保留 | 改动少 | 无缓存重建和工作树退出后仍可能丢身份，缓存被迫承担事实来源 |
| 仅在关闭/清理前保存历史 | 复用现有末端归档 | 未关闭任务、宿主外部回收或中断可能越过保存时点 |
| 从正式登记起持久保留身份，执行环境用绑定关联（选择） | 回收、迁移和接续不改变任务存在性 | 增加兼容迁移、修订对账和关键节点写入成本 |

选择第三种，并复用现有Core存储和分层证据，避免既依赖临时目录又维护第二份独立任务库。

## 后果

Graph重建有独立身份来源，临时工作树可在满足既有门后释放。历史保留仍不等于永久保存所有中间文件、当前状态永远有效或自动获得执行权。本地持久存储仍需独立备份策略；此决定不提供跨机器备份保证。

## 本次范围与非目标

先修 U2.4/U2.5/W7.4 的证据恢复和无缓存重建，再用受控案例验证回收后接续。W7.5 当前 dirty preview 不被扩大或合流。轻量修复通道、Claude 接入、Personal 重排、免打扰、执行/并行视图、自动回收 scheduler、公共发布均不进入首轮。

统一规划职责见[独立规划提案](PO-DEC-unified-planning-and-execution-preflight.md)，继续共用同一实施线路。宿主优先交互的细节留在Design。项目级自动回收/批量提醒是已讨论认可的后续方向，但具体删除授权政策须独立定案，不借本决定启用；分支/会话/工作树分别授权及Team边界保持。

2026-09-06正式安排窄解除先前HOLD：允许Plan启动修订1的A/Q1准备与指定协调台自身Local-only接续，禁止提前产品写入。正式编号由唯一整合者规范化；后续产品任务必须有已提交精确执行范围。

## 对应文档

2026-09-06 编辑重组：本文件原为多个主题的未提交Proposed草案；现聚焦任务身份与保留。没有修改已Accepted ADR，也没有撤销已讨论意图。

- [Draft Design](../../design/durable-task-retention-and-resumption.md)
- [Draft Implementation Plan](../../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md)
- [Pending Validation](../../validation/2026-09-05-durable-task-retention-and-resumption.md)
