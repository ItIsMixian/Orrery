# 独立操作作者来源：Pending

Date: 2026-09-08

Status: Pending implementation

## 完整候选中央初审

后续修正版266ff23e9dfb314e0830507c47f587daab3ac6f6（parent 4ee6eba）：中央已核对该增量全部diff。三处改为枚举中早停，新增四个惰性迭代器用例覆盖拒绝项计数、scandir关闭、超界不publish/load与正常单linked布局；该具体缺陷源码复核通过。Worker报告四项加实际CLI链共5/5 PASS 44.037s，中央未重复运行。签名存储/历史权限/Graph边界的独立定向复核已交协调台，整体整合判断仍待完成，不把此段当最终发布或真实项目启用。

候选4ee6eba4e8afe8e534dba0f4c61aa65aa6fc2c2c已交；协调台独立核对clean/10文件在原12路径。中央定向读取author anchor/high-water/currentness、prepare/resume、typed source、操作与query变更；尚未宣称全量复审通过或整合。

源码发现并交原执行者普通修正：local_operation_adapter._layout的list(peers.iterdir())、_ContextArchive.store的len(list(iterdir()))，以及task_operations.authorize_feedback_append的list(glob())均先全枚举再判断限额；须在读取中早停、未知条目计总量，并以定向迭代计数负例验证。中央未运行复现或重跑Worker测试，不能把源码诊断写成动态PASS。

当前接口限制仍明确：standalone或primary+单linked candidate，实际多worktree项目不自动启用；query关系范围bounded-grant-only、无已知消费者也须Unknown，历史read不证明当前授权。Graph接线前先完成对应最小消费准备，不将此候选当自动收拢/真实项目整链上线。

来源：[ADR-0052](../decisions/0052-independent-operation-authority-source.md)、[Design](../design/local-operation-adapter.md)、[Plan](../implementation/plans/2026-09-08-local-operation-adapter.md)。只修正独立author ref的授权/currentness，原candidate/target/Scope检查不变。

中央资源：task-operation-authority-anchor-v1、task-operation-context-v3；保留v1/v2，不迁移真实数据、不建立本项目锚/ref/grant/key。Worker继续原12路径。

待执行：真实Local临时项目required-review完整正向；独立ref更新不改变candidate/target；跨进程签发/恢复；旧context拒绝来源变化与撤销；回退/同版本冲突拒绝；错误expected SHA不能选来源；不支持ref布局/路径/竞争失败关闭；普通Git0，prepare单列。已有not-required及崩溃恢复由Worker报告，不是本增量的验证结果。

中央检查：两个Draft202012 schema结构通过；anchor一个合法、三个非法对象校验通过；四份直接作者文档相对链接、本地ADR-0052编号唯一性及git diff --check通过。以上不证明产品currentness、审阅正向或跨进程行为；这些仍待原执行者实施验证。未创建真实Git ref、锚、密钥或grant。
