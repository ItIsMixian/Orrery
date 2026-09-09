# ADR-0053: 按操作区分记录当前性与源码准入

Status: Accepted

Acceptance clarification (2026-09-08): 最初由Agent直接登记Accepted的过程已向维护者复盘；维护者随后明确“这次我就确认了”。当前接受依据为本次后续确认，不追认早先派发时已经充分披露/确认。

Date: 2026-09-08

Preserves: [ADR-0007](0007-multi-worktree-collaboration-and-branch-fact-scopes.md)、[ADR-0044](0044-outcome-scoped-dispatch-and-material-amendments.md)、[ADR-0052](0052-independent-operation-authority-source.md)

## Context

多工作树适配把所有peer源码变化都当作普通记录上下文的失效条件，却没有可靠连续变更证据。参与记录仅能证明显式登记，index/HEAD也不能发现未登记的unstaged/untracked改动。要求每次元数据登记同时保证全体源码准入实时有效，会导致重复Git扫描或必须增加新的OS监测设施。维护者已要求中央收口此阻塞并继续实施。

## Decision

正式区分两类操作：源码写入、Scope扩展、candidate冻结、原生review/整合仍遵守既有实际Git/冲突/独占检查；task-operations中的绑定、交付/审阅结果登记、反馈、返工、包级close/reopen只写受控记录，不授任何源码或原生生命周期执行权限。

记录上下文的当前性限于其当前项目授权、身份与绑定、精确来源/版本、与该记录实际相关的原生审阅证据及账本安全。显式prepare仍执行既有完整目标准入；随后不把未登记peer源码变化的“未被观察”解释为“没有冲突”，也不要求为了保存历史记录证明全体源码仍无冲突。prepare时的源码准入只是一份当时观察，不能随record成功继续宣称当前源码可写。

涉及记录自身的grant/author ref/Scope登记/依赖证据、当前candidate或native target、审阅决定/期限、存储身份和相关定位变化仍导致失效，不取消现有精确绑定或撤销门。若记录确实要声称新的源码准入/当前独占资格，必须回对应原生操作，不能借此规则降级。历史read仍不授当前写权。

## Alternatives and consequences

- 所有记录前重扫Git：提高耦合与本机成本，不采用。
- 异步watcher计数冒充完整实时证据：可能漏掉未投递事件，不采用。
- 新建带同步barrier的可靠变化provider：可以另行研究，但不是本轮自动记录链必要设施，不新增常驻服务。
- 按操作承诺定义当前性（选择）：保留安全检查在真正依赖它的操作上，普通记录Git0；代价是接口必须明确区分记录可用与源码准入，Graph不能将其混写。

实现：[本机适配Design](../design/local-operation-adapter.md)、[现有Plan](../implementation/plans/2026-09-08-local-operation-adapter.md)、[Pending](../validation/2026-09-08-multi-worktree-operation-adapter.md)。只在临时项目验证，不启用真实项目授权、源码执行、自动关闭工作树或发布。
