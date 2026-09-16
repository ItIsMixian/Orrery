# ADR-0060: 同项目多包独立读取来源的显式组合

Status: Accepted — 维护者2026-09-16明确“确认采用”；尚未实现
Date: 2026-09-16
Origin: PO-DEC-01a06c88-multi-package-read-sources
Amends: [ADR-0055](0055-project-local-persistent-read-subscription.md)
Preserves: [ADR-0053](0053-operation-scoped-currentness.md)、[ADR-0054](0054-bounded-consumer-completeness.md)

## 具体缺口

当前ROOT持续订阅rev3只选择Q4，合法来源可读cursor7。Local catalog一次由一个grant生成一个包；同包update不能将Q4替换为C/DOC-DEMO，enable不能覆盖旧订阅。全图补登后仍不会自动消费其它包。不能disable重建来绕门，不能把include_future当其它包授权。

## Decision

保留现有Q4文件/rev3/历史和单grant。每个新增包取得独立合法同项目read来源，显式建立命名订阅槽；每槽仍遵守同包更新/撤销/到期规则。通过签名且CAS版本化的来源集合明确选择槽、订阅revision/hash与binding，不自动发现并加入，不扩单grant或生成写权限。

每源验证与游标分别保留，来源失败时只降级该源，集合标partial；重复binding冲突不得取最新覆盖。只有同一账本、同一完整事件前缀/hash一致，才允许声明共同快照和判断跨包消费者完整性。配置变化/关闭/撤销使旧结果失效，不用TTL ready缓存代替核验。

旧单订阅完全兼容；新格式独立存储，旧程序不能冒称消费新集合。集合签名仅证明配置，不赋予读取/验收/close/删除权。有限来源数、无模型/自动网络，HTTP不为补包启动Git。

## Alternatives and consequences

扩大Q4单grant或disable重建旧订阅会混淆权限/历史，不采用。仅继续显示Q4无法满足已批准的全图目标。采用逐包独立合法来源和显式集合，代价是需要处理各源游标、部分失效和授权锚点升级兼容；不能用集合签名替代任何成员权限。新增策略路径涉及现有锚点时，必须提供显式可验证的保全/迁移步骤，旧订阅不得被静默失效或改写。

## Implementation and validation

Q4原订阅和原权限保留，C/DOC-DEMO各自授权后同图显示；一源撤销只影响对应源且集合不假complete；不同cursor不拼造全局cursor；通过真实HTTP核绑定/反馈变化而非仅fixture。实现范围与唯一writer见[Plan](../implementation/plans/2026-09-16-acceptance-and-read-source-contracts.md)，正式化不证明实现或真实启用。
