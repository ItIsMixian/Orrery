# ADR-0052: 操作授权来源与被审阅代码版本分离

Status: Accepted

Acceptance clarification (2026-09-08): 最初由Agent直接登记Accepted的过程已向维护者复盘；维护者随后明确“这次我就确认了”。当前接受依据为本次后续确认，不追认早先派发时已经充分披露/确认。

Date: 2026-09-08

Preserves: [ADR-0051](0051-agent-transcribed-user-acceptance.md)、[ADR-0018](0018-authority-first-workstream-dispatch.md)

## Context

本机操作的包级审阅映射包含已生成原生review-package的hash和candidate head。如果将其提交到候选分支，原生candidate-head检查失效；提交到原生target_ref又使target-oid检查失效。仅增加调用者author_sha无法证明该版本仍被项目授权。维护者已要求补齐这一阻塞，保留现有审阅检查，不启用真实项目授权。

## Decision

采用由项目维护者显式配置的本机操作作者来源锚，指向同一Git仓库内独立于候选分支与原生审阅target_ref的完整作者ref。授权和审阅映射从该ref当前的已提交版本读取，不导入被审阅代码树。调用者给出的SHA仅可作预期版本断言，不可选择另一授权来源。

锚配置是项目本机启用行为，不由grant、任务消息或普通prepare自行创建；缺失默认不支持。该来源只为既有正式操作提供政策/映射，不授原生Reviewer、整合、发布、删除或远程权限。已签发上下文仍须核对当前锚、来源版本和撤销；变更、已观察到的回退、不可安全解析时拒绝旧写权。独立来源不免除原生candidate/target/Scope/freshness检查。

首轮仅临时项目实现和验证，不在本仓库创建真实锚、作者ref、grant或签发密钥。单会话也可消费同一显式来源，不要求新增中央会话。

## Alternatives and consequences

- 将映射导入候选或目标：形成版本循环，拒绝。
- 接受任意author_sha或永久缓存旧政策：不能证明当前授权和撤销，拒绝。
- 独立显式作者来源（选择）：让记录版本与代码版本独立，同时增加一项本机配置和有界当前性检查。它不是隔离同OS用户恶意文件篡改的安全设施，也不证明未被观察的瞬时ref变化。

通过窄支持布局和失败关闭保持普通路径Git0；具体格式、锁和版本规则见[Design](../design/local-operation-adapter.md)，写集/临时验收见[Plan](../implementation/plans/2026-09-08-local-operation-adapter.md)与[Pending](../validation/2026-09-08-operation-authority-source.md)。本决定已登记不等于产品已实现或真实启用。
