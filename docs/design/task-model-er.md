# 任务模型 ER 图索引

Status: Draft — 拟议逻辑关系图；不是当前数据库 Schema

Date: 2026-09-07

新增的成员身份、起草/维护/批准关联及团队协商规则见[主设计第9节](task-model-and-execution-experience.md#9-成员身份与团队决定新增讨论结论)。当前五区ER尚未扩充这部分字段；不能据此称模型已完全定稿。

先读[概念与执行体验约定](task-model-and-execution-experience.md)。下图用乌鸦脚表达基数：`||` 为恰好一个，圆圈加分叉为零到多个，`○|` 为零或一个。PK 表示稳定主键、FK 表示引用。**字段、关联实体与最小基数仍为建议**，已确认的行为写在每区顶部。

重复的 Task / Delivery 框是同一实体的引用，不是重复建表。虚线表示非标识关联；第二块是尚未展开存储结构的概念引用。状态是属性，不把每个状态单独建成实体。

可打开[离线 HTML 图册](../assets/task-model-er/orrery-logical-er.html)，也可直接阅读以下内嵌图片。

## 1. 工作线、任务与模块

工作线表达共同目标，模块表达改动领域；任务身份可以通过关联服务多个目标、涉及多个模块。

![工作线、任务与模块的多对多关系](../assets/task-model-er/orrery-er-organization.png)

[SVG 源图](../assets/task-model-er/orrery-er-organization.svg)

## 2. 计划与实际任务

工作包和版本记录先放在计划内部，不预设独立表或生命周期；计划可以协调多条工作线，具体映射尚待确认。

![工作线、计划与任务，版本与工作包为内部结构](../assets/task-model-er/orrery-er-planning.png)

[SVG 源图](../assets/task-model-er/orrery-er-planning.svg)

## 3. 执行绑定、会话与工作树

换执行位置不换任务身份。一对多描述历次绑定，并不自动允许多 Agent 同时写同一目录。

![任务与会话、工作树通过执行绑定分离](../assets/task-model-er/orrery-er-execution.png)

[SVG 源图](../assets/task-model-er/orrery-er-execution.svg)

## 4. 交付、验收及过程记录

一次验收可覆盖多份交付的具体范围和版本；交付就绪不等于整项任务已验收或闭合。

![交付、验收覆盖及简短过程记录](../assets/task-model-er/orrery-er-delivery.png)

[SVG 源图](../assets/task-model-er/orrery-er-delivery.svg)

## 5. 任务之间的关系

来源、依赖和修复对象分开记录。图中的“来源端”和“目标端”是关系角色，具体方向随关系类型定义，不直接等于执行顺序。

![有类型的任务关系及可选交付引用](../assets/task-model-er/orrery-er-relations.png)

[SVG 源图](../assets/task-model-er/orrery-er-relations.svg)

## 维护方式

[源数据和再生成说明](../assets/task-model-er/README.md)。修改模型时同步生成 SVG 和 HTML；PNG 用于 Markdown 阅读，不单独编辑。不能修改图片却把旧模型当成最新。
