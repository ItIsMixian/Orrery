# B/D补全：正常收尾与删除前历史保全

Status: Approved for isolated implementation; central schema bootstrap complete

Date: 2026-09-08

Authority: [ADR-0050](../../decisions/0050-recoverable-history-preservation-before-cleanup.md) / [Approved Design](../../design/workstream-preservation.md)

Validation: [Pending](../../validation/2026-09-08-workstream-preservation.md)

## 一个完整可验收结果

中央schema-only bootstrap已提交`355f6c76c7fcc66eab28ddfdb7501402e0a5ddbe`，JSON/Draft2020-12结构检查通过，无产品测试。Worker只读消费该资源，不需schema.py注册或重测资源。若实际旧输入需要契约更改，返回字段/反例由中央处理，禁止私改资源或放宽验证。原生记录已完成全部阶段也不能凭调用者声明生成verified；沿Design核实实际证据。新任务说明即含本段补充的exact提交。

复用原W7.4任务、外部locked恢复树与codex/w7-4-recovery-20260908、原模型；从已交63b1450候选继续，不覆盖或删除该成果。用户要求正常回收后保留任务与当时核实依据，本切片归原B/D工作范围，不另建任务系列/会话/工作树。K3暂保资源队列，无Graph→K3功能依赖。

中央先提交本权威，再仅bootstrap新schema/workstream-preservation-v1.json，结构检查后单独提交；随后给exact schema SHA。Worker只读导入资源并取得本Plan任务说明，登记本段写集，必要fresh允许后实施，不绕过Unknown/Direct/L3。外部恢复目录所有命令显式workdir，dirty按实际检查保全。

## 精确写集

Core目录`packages/project-orrery-core/src/project_orrery_core/`仅：

1. workstream_history.py：新prepare/publish/verify、strict读取及紧凑历史投影。
2. review.py：正常integration closure接入、重放/partial处理。
3. collaboration.py：显式closed接入，不改原授权/Scope门。
4. maintenance.py：原校验后的删除前保全门、失败收据。
5. workstream_relations.py：只读新历史依据消费/去重，不改真实关系writer/批准。

Tests仅tests/test_workstream_history.py（可新建）、test_collaboration_w3.py、test_collaboration_contract.py、test_workspace_maintenance.py、test_workstream_relations.py。Worker可更新本切片docs/validation/2026-09-08-workstream-preservation.md。除此包括schema.py/资源/CLI/UI/server/workspace_cleanup.py/根入口作者文件只读；确需扩文件带反例回中央，不能别名绕界。

## 实施和验证边界

中央resource是唯一新增schema写入，不授予真实项目保存、收尾、确认、清理、迁移、网络、main或发布。Worker只在隔离临时Git/linked树走真实函数链、保全与remove，执行前核对临时路径边界；不调用真实恢复树/其他Worker的close或remove。不重跑全suite/provider/Git基准；本段新增受影响测试、语法和必要源差异检查即可。

完整交付含合法integration/closed两条路径、pre-remove最后保障、双端先后回收、当前执行不放行、幂等与崩溃/落盘失败/未知删除结果测试。未满足不能只交schema或手写confirmed样本测试就停止；范围内排错自主完成。

clean exact候选回协调台→中央审阅；保全证据与删除成功分开，不自动释放lock、关闭原W7.4、推广main或启用真实清理。用户体验当前Graph可与本切片隔离实现分开，不为每次作者提交重启服务。
