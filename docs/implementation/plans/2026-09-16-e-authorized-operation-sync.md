# E：授权接续交付的一次调用

Status: Approved implementation scope
Date: 2026-09-16
Package: E; W8.4-event-driven-execution-coordination，原6178 owner
Authority: [ADR-0058](../../decisions/0058-native-sync-at-authorized-operation-boundaries.md)
Validation: [定向验证](../../validation/2026-09-16-e-authorized-operation-sync.md)

## 结果与授权

维护者已批准边界并要求实施。本次明确授权本机接续交付操作：复用真实自身维护门，自动同步自身、完整prepare、执行既有交付workflow与读回。不是记录grant附带维护权，也不是旧prepare改名。原6178正常准入后实施六路径；普通低风险L2由中央受托判断，Unknown/Direct/L3不覆盖。

## 实施契约

既有task-operations delivery-workflow增加显式--resume-local模式，要求project、既有policy-path/grant-id、actor-ref/host-ref、author-sha、原request；拒绝context-ref/history-ref混用。旧context-ref模式、普通prepare/query/Hook保持无新增维护副作用。

delivery_workflow.py新增组合入口，先核请求形状和实际Personal配置、唯一隔离root/worktree/branch/绑定、本机member-host-active_host、非finished session、active primary participation及Scope门。参数必须匹配实际身份；模式只是意图，不是权限。维护沿既有sync_local_execution信任边界，不从记录凭据或自述ready推导。

固定身份、完整session版本、Scope revision，复用prepare_operation_with_native_sync的current快速路径或条件同步，confirm_l2=False。同步成功或无需同步后完整prepare一次；记录权仍核独立作者anchor、既有grant、包/Plan/Scope及撤销。内存context传原deliver_workflow，复用validation source→bind→delivery→readback；禁止输出context/凭据。

顶层分别返回native_sync、prepare、delivery、failed_stage、已知/未知写入事实。维护成功但prepare拒绝必须如实保留，不回滚、不改grant、不谎称零写入。总completed仅在最终读回成立，partial coverage不假完整、不自动accept/close。

恢复复用backup_digest、scope_session_version、participation_revision、original_conditions；execution_planning仅补受控恢复参数转交。完整版本与备份核验后只续剩余步，不把partial重新采条件当新意图。每次恢复重新核身份/授权，prepare后失败重新prepare；正式记录沿原intent固定stage keys查询续接。indeterminate/取消/丢回执停止自动推进，先核事实、不自动retry/rollback，不新增第二账本、不承诺任意断电自动恢复。

## 六路径写集

- packages/project-orrery-cli/src/project_orrery_cli/operations.py
- packages/project-orrery-core/src/project_orrery_core/delivery_workflow.py
- packages/project-orrery-core/src/project_orrery_core/execution_planning.py
- tests/test_delivery_workflow.py
- tests/test_operation_prepare_sync.py
- docs/validation/2026-09-16-e-authorized-operation-sync.md

原生collaboration/participation、local_operation_adapter、operation_context、task_operations、schema/ledger/Hook只读复用；安全边界需扩大时交具体失败序列。中央负责State/测试登记/全局入口。不动Q4 author/grant/订阅/cursor、Graph；不捕获任意Git、不调用模型或服务、不真实项目交付写入、不发布或清理；不宣称D真实Codex恢复或全宿主自动化。

## 验证和交回

纯例覆盖CLI一次路由、current零同步仍prepare、旧模式零新增维护、错误身份/root/Team/closed/无参与拒绝、CAS和风险门、partial原checkpoint恢复、indeterminate无重试、维护后prepare失败、同intent不重复、partial不假完整及脱敏。复用旧夹具，不重跑无关大矩阵。

一个临时隔离原生正例：合法已授权提交造成自身观察漂移，既有独立作者/记录grant/验证源，经一次新入口完成同步到读回，核HEAD/expected/旧candidate/历史不改、重复intent不重复。500子进程硬限、重Git串行，不以自动确认换通过。交回exact candidate、差异、分层证据及剩余限制；只在最终结果或真实阻塞回报。
