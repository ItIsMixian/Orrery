# PO-DEC-EXCL-DESIGN: 独占资源的可验证写入授权

Status: Proposed

Implementation provenance (2026-09-08): 后续隔离实现由独立的
[ADR-0045](../0045-opt-in-local-exclusive-write-gateway.md) 与[实施 Plan](../../implementation/plans/2026-09-08-exclusive-resource-gateway.md)
授权，当前结果见[实施验证](../../validation/2026-09-08-exclusive-resource-gateway.md)。本提案保留原
Proposed 状态和讨论范围；后续 fixture 实现不代表本提案全部采纳或真实项目取得独占授权。

Date: 2026-09-07

Scope: EXCL-DESIGN 文档候选；未接受、未实现、未改变运行权限。

Authority input: `ab54e71139b2a6625d55d051f5e0b26afb071a21`，其中
`docs/implementation/plans/2026-09-07-exclusive-resource-ownership-design.md` 授权本三文档设计。
Preserves: [ADR-0007](../0007-multi-worktree-collaboration-and-branch-fact-scopes.md)、
[ADR-0018](../0018-authority-first-workstream-dispatch.md)。ADR-0044 同提交路径为
`docs/decisions/0044-outcome-scoped-dispatch-and-material-amendments.md`；本工作树旧基线未包含它，应使用 `git show <authority-sha>:<path>` 读取，不从旧入口推断新授权。

## 问题与当前事实

在参考源码的 `collaboration.py::evaluate_scope_expansion` 中，任一路径有
`exclusive_resource_ids` 就返回 L3，无须存在具体 peer。声明唯一 owner、确认 L2、拥有
integrator 角色都不能使这个函数放行。现有 W8.1 schema bootstrap 由唯一整合者提交严格资源，
Worker 只读导入并移出预期写集，是仍可采用的作者流程，不是本提案要删除的兼容机制。

完整交付授权可以减少作者修订，但不能代替运行时排他性。仅给 session 增加 `owner=true`
会同时遗漏身份伪造、旧脏成果、两个 owner、撤销与写入间竞争，以及不可见机器。

## 提议决定

1. 明确两档独立交付。近期 A 保留现有默认门，分发前集中安排唯一整合者 bootstrap，让首次分发
   带齐 exact 资源和 Worker 非独占写集；范围内返工集中交回原整合者，不为机械交接反复新批需求。
   A 无需新 gateway/确认 adapter/存储。后续 B 仅在确需 Worker 独占写入时另行批准完整通路；
   以下 grant/claim/apply 条款属于 B，不能将解决过碎派发变成必须先建授权平台。
2. 分开三件事：维护者批准的完整结果授权（grant）、Core 原子占用（claim）、每次受控应用的
   单次事务（write operation）。grant 只绑定批准范围；claim 证明指定本机协调域内没有已登记竞争；
   实际写入必须实时核对两者与资源状态。所有者不能靠自填角色、SHA 或 receipt 取得 grant。
3. grant 必须由可信本机确认入口产生，绑定已提交 authority 内容、准确成员/任务/执行环境和
   资源范围。首次接入没有此入口的宿主继续 bootstrap；不能把 `caller_kind=human` 参数当身份认证。
4. claim 以 Git-common 对应的本机协调域、规范资源集合、递增 epoch 和 CAS revision 排他，
   由同一 Core 存储所有生命周期转换；未完成写入、失联旧 claim、Unknown、重放和未支持版本均关闭通路。
   时间到期停止使用权，但不自动证明资源已交还。
5. 不改变 Direct/L3 peer 冲突、L2 本地确认与 review/integration/release 门。只有“因当前请求
   命中独占资源”的单方限制可被新执行通路中的完整证据满足；真实 peer L3 不能转换成 owner 豁免。
6. grant 的完整交付窗口内，已核验的普通自有提交、续期和恢复只更新运行证据；扩大路径、改变
   owner/任务/主机、替换有效 authority、安全契约或资源映射须重核相应批准。撤销的 grant 不得续活。
7. B 的首次最小实现限本机 schema 文件、独立 linked worktree、显式 opt-in 和受控 apply。
   凭据、发布、真实 migration 执行与 Team 跨机写入不在该切片中。Team 中央继续只读发送请求，
   非共享存储机器上的本地 claim 不得宣称全局锁。

这是待批准的安全契约变更，不由本次设计任务分配正式 ADR 编号。上述“必须”约束提议方案，
不追溯授予现有任务权限。

## 方案比较

| 方案 | 优点 | 代价/边界 | 结论 |
| --- | --- | --- | --- |
| 预先安排唯一整合者 bootstrap（A） | 现有流程可用；首次分发带齐资源，Worker 无独占写权 | schema 返工仍由原整合者集中处理；精确白名单/实质变化门仍适用 | 近期推荐，可独立结束，不依赖 B |
| grant + claim + 受控 apply（B） | 完整授权可跨多个提交；竞争、撤销与恢复有明确证据 | 必须增加可信确认入口、事务存储、路径安全与写入工具；不是一行条件修改 | 确需 Worker 独占写入才另行选择 |
| 所有独占变更由单一整合者消费 patch 队列 | Worker 只产提案；一个真实写入者串行应用；不需要对 Worker 授权 | 中央吞吐/可用性瓶颈；patch 基线漂移与批准来源仍须校验 | 可行中间方案，与 bootstrap 共存 |
| role/白名单 + 过期 lock 文件 | 接线简单 | 自述伪造、别名绕过、旧写入存活、扫描后竞争；TTL 不是 fencing | 不采用 |
| 中央分布式锁服务 | 在线统一仲裁潜力 | 需成员认证、分区策略、远端实际写入 fencing；违背本机最小切片 | 延后独立设计，不能用 Team 快照代替 |

B 的存储也尚未选定。优先评估 JSON＋既有原子记录模式＋共同平台锁：延续本项目 MD/JSON 习惯，
多资源转换必须合成一个带 CAS 的事务 envelope，索引是可重建派生物，须补齐崩溃/分叉处理。
SQLite 可用库内事务、唯一约束和索引降低手写仲裁复杂度，但新增迁移、恢复、诊断维护面；同样
不能把目标文件与记录变成天然原子事务。现有 JSON 源码提供复用依据，没有两方案实测证明 SQLite
更合适。Design 第 5 节给出实际协议对比；有界基线及维护成本支持后才选择，SQLite 不是已定默认。

## 安全能力与待审取舍

本机保证只适用于所有独占操作经过已选 Core gateway 的合作进程。相同 OS 用户可改存储、调用 shell
或替换程序，因此随机 token、哈希链、SQLite 与文件锁均不构成对该用户的密码学隔离。若要求阻断恶意
同用户进程，需单独 OS 身份/ACL/受隔离 broker，超出最小切片。不能以工具通路 PASS 声称文件系统全面防写。

建议中央审阅时确定：是否接受上述受控工具保证；是否接受初版按整个资源类别串行（不同 schema 也可能
互斥）；可信确认由哪个受支持宿主入口承接，以及 JSON/SQLite 的证据支持。A 可先独立完成；B 建议
保守：无入口不启用，不细分旧类别，不允许 Team 跨机执行。50ms/200ms/2s 与 10 分钟租期均为
[设计](../../design/exclusive-resource-ownership.md)中的未实测讨论样例，统一待基线/待选择，
不是既定验收、阻断阈值或现行默认；近期 A 无需引入这些参数。

## 交付映射

- [Draft 设计](../../design/exclusive-resource-ownership.md)：数据、状态、并发/恢复、兼容及最小 owner 范围。
- [设计审阅记录与 Pending 矩阵](../../validation/2026-09-07-exclusive-resource-ownership-design-review.md)：exact 源码依据与证据限制。
- A 按现有授权流程安排，不依赖本提案接受或新平台。B 若需推进，先中央接受/修订提案、分配 ADR、
  选择存储/入口并批准实现 Plan 与 Pending Validation，再分发；Graph 任务继续原范围。
