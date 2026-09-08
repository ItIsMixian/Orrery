# ADR-0044: 按完整交付授权，仅实质变化修订分发

Status: Accepted

Date: 2026-09-07

Amends: [ADR-0018](0018-authority-first-workstream-dispatch.md), [ADR-0039](0039-unified-planning-and-incremental-execution-preflight.md)

Preserves: [ADR-0007](0007-multi-worktree-collaboration-and-branch-fact-scopes.md), [ADR-0017](0017-workstream-relation-capture-and-confirmation-authority.md)

Origin: 维护者明确要求按较完整的结果授权Worker自主推进，并授权中央一次完成小范围分发规则/Skill调整。Core独占资源授权并未因此变更。

## Context

决定问题：何时需要新的任务说明版本，而不是在现有授权内继续实施？本轮计划逐步限定文件和机械动作，使页面更新、schema分工等可预见步骤反复停下。现行Design“设计内实施细节也用Plan amendment”过于宽泛；authority-before-dispatch并不要求每个实现步骤单独批准。

## Decision

1. 默认以完整、可验收的交付结果划定任务，包括相关组件/路径边界、验收范围、执行者可选实现方式和禁止事项。普通实现、范围内排错、相关测试、兼容修正、已授权自有服务正常更新应在起始安排中覆盖。文件清单可以具体，但不应无必要地缩成逐步骤许可；不得用全仓库通配符规避隔离。
2. 仅当目标/验收口径、公开或跨组件契约、安全/隐私/付费/发布边界、另一个任务的写入归属，或已批准路径边界实质改变时，才走新的Plan amendment。必要架构/安全决定仍先ADR。原已批准设计内的内部实现选择不等同于契约变更。
3. 在已批准边界内的实现次序调整、局部修复和相关验证，由原Worker执行并在正常结果记录中留证，不要求每次中央提交新任务说明。按现有Core流程进行安全的同模块scope扩展或运行登记不自动构成新的产品决定；如精确白名单排除了目标文件，必须修订或返回，不得借此越界。
4. authority版本与运行/Scope观察版本分离。暂停后恢复可以继续引用同一有效authority，并按实际漂移更新运行登记；无关作者提交、普通阶段回执或缺少一次握手，不是重新编写产品需求的理由。真正的过期、冲突及权限门不得跳过。
5. 分发前定向确认独占资源的既有处置方式。当前schema仍走唯一整合者bootstrap，提前纳入同一交付安排，不能反复碰L3后再重试。未来可验证独占写入授权属于另一个安全机制改造，本ADR不实现、不批准白名单绕过或删检查。
6. 范围内返工/技术交接由owner和执行协调接住；只在确实达到人工体验门、存在需人决定的新取舍或真实阻塞时通知维护者。保留用户明确指定的阶段检查点，不能用“大授权”取消它们。

## Alternatives and reasons

- 每次实施调整都提交修订：追踪细，但把普通开发动作变成协调事务，增加登记和上下文成本。
- 整项目无限授权：省交接，但失去任务隔离与产品决定边界，不采用。
- 完整结果授权、实质变化修订（选择）：让Worker在明确范围内自主实现，保持可追溯决定与危险动作控制；代价是分发前要认真确认完整写入面和可预见运行/验证需求。

## Consequences and mapping

更新[分发Design](../design/authority-first-workstream-dispatch.md)、[S0计划](../implementation/plans/2026-08-30-s0-orrery-dispatch-skill.md)、Dispatch Skill和本机同一条款；证据见[验证](../validation/2026-09-07-outcome-scoped-dispatch.md)。这是本地分发语义调整，不代表Core独占授权已实现、所有历史Plan已扩大或公开发布。既有任务继续按原有效范围执行，后续实际重组才建立新的完整授权。
