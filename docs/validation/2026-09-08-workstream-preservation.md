# 正常收尾历史保全：Pending

Status: Implemented candidate; targeted checks passed; pending central technical review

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

## 2026-09-08 原 W7.4 隔离实施证据

### 中央对 0b17c32 的审阅返工：定向端点采集

`0b17c32e86b8465b9080092885fa20a96ca12665` 因采集范围问题未通过中央技术审阅：旧 `_preservation_snapshot` 在筛选相关身份前对全部现存 worktree 调用完整 status，并全局检查重复身份和环，导致无关 peer 可以阻塞本次保存。下述返工替代该实现；前版其余正常链/故障证据不等于此问题已通过。

- 返工仅修改 `workstream_history.py`、`tests/test_workstream_history.py` 和本 Validation，仍在原 11 路径授权内。首写前原候选 clean，自身 session current、Scope17、scope gate clear、L0 unchanged/allowed，无真实 peer scope 刷新、无新增豁免。
- 一次有上限的 Git worktree registry 读取，加一次 common-private metadata pass：从 Git 管理目录 `worktrees/<id>/gitdir` backlink 定位私有 session，不在每个 peer 中运行 rev-parse/status。单文件有字节上限，索引仅保留 ID/HEAD/branch/父引用和完整 session 摘要，不积存所有 peer 的完整 payload。
- 定位唯一自身、必要父、明确引用自身的子端点；最多 64 条关联谱系加自身。仅这些端点调用完整实际检查，并把实际 session 摘要、HEAD、branch 与轻量索引绑定，漂移拒绝。相关父链上的环在轻量索引内检查，不触发全祖先实际采集；无关重复、坏状态、环不进入本操作的拒绝条件。
- 新 `TargetedPreservationTests`：107 个轻量索引身份（含 100 个额外无关身份）加无关重复、环、坏状态时完整 status 恰 3 次，且调用目标集合恰自身/父/子；registry 与 metadata 各 1 次。自身/父/子重复、相关环、实际 HEAD 漂移、metadata→actual 变化共 6 个负例都拒绝，最多进行 1 次完整检查。
- 真实临时 linked tree 的 metadata discovery 只产生 1 条 common-dir Git 查询，完整 status 调用为 0；检查索引仅保留 4 个路由字段和摘要。不得把此轻量发现阶段当作事实核实，事实核实仍由选中端点的真实检查完成。
- 针对受影响的机械保全路径，把独立双端测试改为父先 close/remove、子后 close/remove，仍使用真实 parent-binding builder、公有 close、已验证临时路径和正常 Git remove；父保存时必须捕获相关子端点的当时核实，子保存时读取精确保留依据。未重跑耗时全组或全库 Git；复用前版其余未变目标。
- 本轮第一轮 4 个目标 PASS（33.808 秒）；随后收紧轻量索引内存占用与端点数量上限，当前源码的同 4 个定向目标再次 PASS（35.278 秒）。修改 Python 语法和 diff 检查 PASS。没有更改资源/schema.py、Graph/UI/CLI/server、workspace_cleanup.py，没有操作真实 close/remove 或重启服务。

本节取代上方最初 Pending 产品状态；原始矩阵保留。消费 author `9e1b58e4d461114ef2ceaa50353a4cc2947d9b05`、bootstrap `355f6c76c7fcc66eab28ddfdb7501402e0a5ddbe` 和 runtime 修正 `cbbc76f02bd1610f1bbfd90ed6f16d88ecd63318`。恢复起点 `63a54d5ad7e58a16c90ea1e17cd7c702fc3f48a4`；协调台已保全重启前 28,995 字节 patch，自身 Scope17/participation24/current、gate clear/L0 allowed 的恢复回执已消费。只改 Plan 的 5 Core、5 tests 和本 Validation 共 11 路径，不变资源/schema.py、旧 writer、UI/CLI/server、workspace_cleanup.py、全局作者入口。

### 实现

- 独立 common-private `workstream-preservation-v1`，工作身份目录用 ID 摘要避免平台保留名称/冒号路径；逐身份锁、连续 predecessor/CAS、temp+fsync+create-if-absent 发布，不覆盖已有事件。严格读取拒绝重复 JSON 字段、未知项、坏 hash、断链、歧义操作、非法 phase、缺字段、重复原生引用及不安全/reparse 路径。prepared/failed 不投影为已完成，崩溃残留锁不自动抢占。
- 合法 integration 原门通过后保存 prepare，原 closure/session 动作保持 integrated，再 commit/复读；合法 closed 转换同样接入。原 operation ID、记录时间与 exact session/hash 绑定重放，半完成返回 partial/history-not-ready，不重复批准或 lifecycle revision。原动作已成功但确认回执丢失也可补齐。原整合/actor/transition/Scope 与 freshness 判断未放宽。
- maintenance 原 fresh/资格/完整 archive hash 检查后、executing/remove 前增加保存成功且可复读门。保全失败与 archive 成功分别记入收据；树与备份保留。既有 failed/unknown/interrupted 授权不因有保全而可盲重试，分支和 commit 不删除。
- 快照由真实 session/Git 检查生成，不接受调用者提供的 verified snapshot；记录原 runtime、lifecycle、closure reason、身份显示来源、module、branch、验证引用和 native exact revision/hash。原生已有事件不改写；后续 cancelled/纠错不抹去旧版本，proposed/Unknown 不升级。
- 双端先后回收后以 strict envelope 和原先核实的 exact OID 读取机械历史，不再要求已删除目录重查事实。读取层机械投影进入独立 historical_relation_events，与已有 native/历史的相同核实版本去重，不进入当前 relation records、执行 edges 或批准门；新保全来源明确标识，不伪装旧 archive 路径。

### 已取得的有界证据

- 首轮 2 项实际链测试 PASS（104.953 秒）：正常 integration→closed、exact closed 重放，以及真实 maintenance remove；删除前断言路径在本次 `orrery-collaboration-*` TemporaryDirectory 下，删除后 common reader 可读三个 committed 操作，branch/commit 保留。
- closed 故障及 strict 检查已独立 PASS（最终补充前 30.194 秒）：prepare 落盘失败、原动作前失败、commit 前失败、重放只增一次 revision、failed runtime 不改名、同 key 异 payload/时间、CAS、锁竞争、坏 hash、缺字段、隐私路径、cycle、HEAD 漂移拒绝。新增 prepare 已发布但回执丢失案例纳入最后回归。
- integration partial 回放 PASS（53.158 秒）：prepare 前失败不改原状态，closure 已落盘/session 失败，session 已更新/commit 失败；同请求省略时间重放仍复用原 closure/time，不重复生命周期，未获 Integrator 能力仍拒绝。
- commit 已发布但回执丢失与原 transition 负例 PASS（24.427 秒）：不把 implementing 直接改 integrated，不接受无 reason/未整合的 integrated closure；blocked-by-conflict 原值保留，重放不新增记录。
- 四种 maintenance 故障子案例均 PASS：保存失败、保存后复读丢失、Git remove 失败、Timeout/结果未知。保存/复读失败时 remove 调用次数为零，archive 仍 verified；删除失败/未知时 committed 保存仍可读，原 authorization 再执行被拒绝。与一次当时失败的独立双端断言合跑总 261.439 秒；不把该整组输出误报全 PASS。
- 双端回收与 native 去重两个修正后测试 PASS（74.894 秒）：legacy 场景用真实 Git/parent-binding builder 构造未 native auto-capture 的旧 session，实际 public close 和正常 git worktree remove 后，只读层保留一条机械核实，不造 current edge。另一场景走真实 native auto-capture，再加入隔离 native/proposed 样本和后续 cancellation，所有 exact 版本保留、去重且当前无效；原 native event 内容改动后 strict reference reader 拒绝。
- 测试初版错误已保留说明：曾断言不存在的 graph.records；忽略了正常 registration 自动生成 native event；手写 native fixture 初版遗漏 writes_performed 与误用非派生关系的 ancestry 默认值。均修正测试设置/断言，未放宽产品契约来凑通过。

### 边界与待审阅

上述测试只作用于隔离临时 Git/linked 树；没有运行真实项目 close/remove/approval/migration、没有网络/push、没有重启 Graph 或启用真实自动清理。原 Graph `63b1450` 体验候选不变。未跑全 suite、provider/Git benchmark、未重测中央 schema bootstrap。进程被硬杀后留下的锁需要显式人工核对；本实现不抢锁、不重放未知结果的删除，不宣称跨文件原子事务或系统断电硬件保证。需中央技术审阅，不是人工接受/发布/关闭授权。

### 最终定向回归

- 8 个新目标合跑 PASS（344.515 秒）：`PreservationFlowTests` 五项、W3 integration partial 重放、Collaboration 原门/commit 回复丢失、native exact reference 去重。加上前述 maintenance 四故障目标，共 9 个不同目标测试；不把重复执行重复计入覆盖数。
- 末次小修明确恢复提交实际发生写入的回执，不把 commit 补齐说成零写；严格保全追加达到上限、同 operation ID 异绑定在发布前拒绝；老 identity 命名空间不支持的新格式合法 ID 保留原名而不强行查旧路径。native 当前性断言使用实际 `effective_active_succession` 字段，不以不存在的字段作空断言。
- 所有修改 Python AST 解析及 `git diff --check` PASS；对比基线 AST，原 `build_relation_record`、`validate_relation_record`、`append_relation_event`、`load_relation_history` 完全未改。没有扩大写集或改实际关系 writer。
- 最后针对回执与真实当前性字段的两项检查再跑 PASS（78.501 秒）。另收紧旧谱系复用条件：缺父时 source HEAD 和 task-base 都须与保存版本一致；相同源 HEAD 下新 task-base 的 Unknown 不可借旧核实升级，独立用例覆盖该分支。
