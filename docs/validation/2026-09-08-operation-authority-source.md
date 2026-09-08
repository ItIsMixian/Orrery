# 独立操作作者来源：Pending

Date: 2026-09-08

Status: Pending implementation

来源：[ADR-0052](../decisions/0052-independent-operation-authority-source.md)、[Design](../design/local-operation-adapter.md)、[Plan](../implementation/plans/2026-09-08-local-operation-adapter.md)。只修正独立author ref的授权/currentness，原candidate/target/Scope检查不变。

中央资源：task-operation-authority-anchor-v1、task-operation-context-v3；保留v1/v2，不迁移真实数据、不建立本项目锚/ref/grant/key。Worker继续原12路径。

待执行：真实Local临时项目required-review完整正向；独立ref更新不改变candidate/target；跨进程签发/恢复；旧context拒绝来源变化与撤销；回退/同版本冲突拒绝；错误expected SHA不能选来源；不支持ref布局/路径/竞争失败关闭；普通Git0，prepare单列。已有not-required及崩溃恢复由Worker报告，不是本增量的验证结果。

中央检查：两个Draft202012 schema结构通过；anchor一个合法、三个非法对象校验通过；四份直接作者文档相对链接、本地ADR-0052编号唯一性及git diff --check通过。以上不证明产品currentness、审阅正向或跨进程行为；这些仍待原执行者实施验证。未创建真实Git ref、锚、密钥或grant。
