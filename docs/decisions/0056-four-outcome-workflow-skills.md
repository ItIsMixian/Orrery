# ADR-0056: 四个完整工作入口，而非按角色拆分Skill

Status: Accepted
Date: 2026-09-15

Amends: [ADR-0033](0033-dual-plane-event-driven-orrery-coordination.md), [ADR-0018](0018-authority-first-workstream-dispatch.md)
Preserves: [ADR-0044](0044-outcome-scoped-dispatch-and-material-amendments.md), [ADR-0048](0048-integrated-observatory-and-complete-planned-work.md)

## Context

决定问题：Orrery如何以少量可发现的完整工作入口覆盖讨论、安排、实施和成果接收？原两个Skill缺少执行及结果后继入口；按角色拆成六个又将共享上下文的步骤割裂。维护者在逐项讨论后明确同意按四入口方案实施，包括扩大Dispatch职责；此前对安静协调、计划级授权及执行者复用的确认继续有效。

## Decision

1. 采用 `project-orrery`、`orrery-orchestrate`、`orrery-execute`、`orrery-review` 四入口，分别负责项目理解维护、任务安排跟进、实施交付、审阅及授权整合。内部模式和引用按需加载，不强制四个角色会话或固定流水线。
2. orchestrate承接原Dispatch交接并补齐结果处理和合法后继安排；execute包含正常排错、自测和受支持的交付登记；review默认只审阅，明确授权后才整合，复用仍适用的证据。原成员权限、独立审阅要求、来源／版本／Scope门不因Skill选择改变。
3. 执行者先继续、再复用、最后新建；适合当前有界委派的使用subAgent，需要独立人机交流或持续接续时使用独立会话。适用宿主规则仍优先；任务身份与执行会话数量独立，不以换执行者绕过阻塞。
4. 对外一次安装这组入口。旧Dispatch源码作为兼容历史保留，不再维护另一套完整流程；本机迁移先完整备份旧入口再移出发现位置，不静默删除历史或覆盖用户其它Skill。主project-orrery保留既有内容，仅增加工作流导航，不整体覆盖开发副本。
5. Skill的正确判断和运行机制的可靠事件传递分别验收。安装这组Skill不代表安静通知、所有宿主自动调用或subAgent正式记录链已经通过端到端验证，不扩大本轮底层实现。

## Alternatives considered

- 保留两个、堆叠引用：发现入口仍可能缺失。
- 六个独立入口：边界清楚，但交接及证据上下文重复，增加选择成本。
- 四个完整工作入口（选择）：合并协调／派发及审阅／整合，保留实际操作的权限边界；需验证模式选择和旧入口迁移。

## Consequences

现有Dispatch窄交接的Skill合同被本决定扩展，但Core／CLI权限不变。新入口需经过格式、引用、行为场景及安装保全验证；源码、安装与公开发布分开表达。本轮只授权本地实现与验证后安装，不公开发布，不把ADR-0037整篇提案改为已实施。

## Implementation and validation mapping

- Approved Design: [Skill边界](../design/orrery-skill-workflow-boundaries.md)
- Implementation Plan: [四入口实施](../implementation/plans/2026-09-15-four-workflow-skills.md)
- State: [发布与工具链](../state/release-and-toolchain.md)
- Validation: [四入口验收](../validation/2026-09-15-four-workflow-skills.md)
