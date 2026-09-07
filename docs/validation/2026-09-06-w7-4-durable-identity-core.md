# W7.4 持久身份Core首段 — 待执行验收

Date: 2026-09-06

Status: Pending

Plan: [启动修订2](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md#2026-09-06-启动修订2复用w74完成core持久身份首段)

Design: [首段B契约](../design/durable-task-retention-and-resumption.md#2026-09-06-首段b契约限定)

本任务复用W7.4身份但不替代旧fe75fc候选证据。首段仅Core基础，无Graph/CLI集成、真实历史修复或任务关闭事实。

## 预定检查

- v1 schema/records字节不变，既有reader行为保留；v2为独立严格版本。
- stable workstream_id与平台/session/worktree引用独立，清空隔离cache和退出fixture工作树后仍可查询。
- 同idempotency key幂等，冲突key、stale CAS和broken previous hash拒绝。
- malformed/truncated链保持degraded/Unknown，诊断前缀不冒充完整权威，不改写历史。
- source_class不替代证据验证，交付/验证观察不自动关闭或赋权；v1/v2冲突不静默覆盖。
- 禁止Prompt/transcript/source/diff/secret/绝对路径进入持久事件；inspect/catalog不创建目录或写文件。
- 最终记录具体focused命令、exit、测试数量与SHA、代码候选SHA和未覆盖范围；不运行真实模型、Hosted或全量测试。

## 结果

2026-09-06修订3结果（协调回执）：3735 identity已刷新，旧finding resolved；W7.4仍由schema-migration exclusive gate阻塞，findings=0不是scope通过。产品owner已确认守卫语义并按既有integrator-owned bootstrap路径分离schema所有权，修订4提交后才创建该单文件资源。此时尚无schema/Core验证结果。

2026-09-06准备回执：1192已从78fb445恢复并注册scope revision7，原frozen分支保留；refresh exit5，唯一blocking finding为3735 participation head drift，未唤醒Worker。当前产品owner只读核对3735 clean actual378284a与revision2旧b7d1867，Plan修订3授权精确单目标Local-only刷新。产品测试仍Pending，此记录不把旧Unknown直接标成已解决。

Pending；尚未执行产品验证。完成后在此追加结果和必要State/DEVLOG整合摘要，不填写推测PASS。
