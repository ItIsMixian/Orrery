# 正常收尾历史保全：Pending

Status: Pending implementation

## 中央审阅记录：候选与已修复发现

候选0b17c32的隔离writer/维护链由Worker报告9个不同目标覆盖，协调台独立确认clean及11路径；中央审阅正常收尾/commit/删除前顺序和存储代码时发现_preservation_snapshot逐个inspect全部live树、无关重复/cycle也全局否决，要求同范围返工，未将该候选判通过。

后续b9539f9f27ceeb1479d1d93f8b2c07d1202f34fc在原候选上改3路径。中央读取exact源码差异，确认实际检查改为一轮有界轻量metadata识别本身份/父/明确子端点，actual仅对所选端点执行；相关父链歧义/环与实际版本漂移仍拒绝，无关歧义不再全局否决。该项源码发现已消解。Worker报告107身份fixture下actual仅3次、4目标最终PASS35.278s及父先回收测试；中央未重跑耗时测试或冒称现场集成通过。完整候选仍待本地整合，未真实close/remove、发布、用户接受或释放工作树锁。

Date: 2026-09-08

Plan: [B/D保全切片](../implementation/plans/2026-09-08-workstream-preservation.md)

已定位：maintenance备份目录与reader来源不同，builder无正常调用者；这是源码核对，不是已修复。

中央修正schema runtime枚举遗漏：原合法closed/abandoned/failed反例不能被初版资源接受。现在逐值保留collaboration原七值，移除不属于runtime的unknown别名；使用AST读取常量与schema集合相等检查、七值逐项validate及unknown负例/资源自检，不导入运行模块或操作真实session。Worker继续相关合法状态的实际隔离链测试；此资源修正不新增产品范围。

中央bootstrap `355f6c76c7fcc66eab28ddfdb7501402e0a5ddbe`只有一个独立schema资源，JSON解码、Draft2020-12 check_schema及diff检查PASS；未执行正常writer/删除、真实数据或产品测试。资源shape不验证权限/真实性/CAS，实施必须补语义校验。

- 隔离linked树走合法integration/closed→自动prepare/commit→实际maintenance remove→主树reader；真实lifecycle不伪造closed，身份/当时机械及native核实保留，当前effective=false。
- 源与父先后回收；新保全与native历史去重；后续取消/纠错保留，proposed/Unknown不升级。
- prepare前/后、原动作前/后、commit前/后故障；已改变原记录而保存失败返回partial，重放不重复批准/状态事件。
- exact同key幂等、异payload冲突、CAS/锁竞争、坏hash/缺字段/歧义/版本漂移/reparse及落盘失败。
- 保存失败/不可复读禁止remove，原备份和树保留；remove失败/unknown后证据不丢且不盲重试。
- 原actor/权限/Scope/clean/lock/路径/证据/资格门保留；分支commit不删除；无真实数据/网络/作者修改。

产品及上述验证均未完成。已有63b1450读取保真证据可复用，不能冒充正常writer链通过。
