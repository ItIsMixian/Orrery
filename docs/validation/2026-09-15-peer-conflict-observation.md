# E：peer冲突观察定向验收

Status: Candidate 19113a4 reviewed and locally integrated; actual C/Q4 readmission pending

## 中央复核与本地整合

### 真实后继复核的剩余边界

Graph接续74b8d7a后10条旧Unknown缩减为3条。随后6178公开无确认观察与participation同步成功（Scope59不变，participation52，旧字节备份1acd2afd77f668af67a39fdfc4df0fb62b18cb2afdccddc919913a8ed7dd642d）；中央也补齐自身SKILL-WORKFLOWS原身份参与登记，未确认源码门。尚未重跑Graph最终准入。

原6178只读核07a8：仅integration漂移且两项Git祖先检查通过，但lineage父W8.1-INT在真实枚举无session，只有retired/released旧参与记录。既有helper按本Plan缺父保守拒绝；不能从该历史片段补造当前父项。支持封存父项需要另行明确可接受证据，不属于本次已实现规则自动放行。故本次不宣称真实C/Q4已解除全部阻塞。

2026-09-15：中央核三路径exact diff及diff-check；独立只读审阅未发现阻断问题。中央在候选19113a41d004605d82ab6aaabcf8c64ad505a276复跑相同46项纯测试，46 PASS，1.310秒。已从000357f快进本地整合分支到该候选，未推送或发布。

原Worker另跑一个真实临时linked-worktree场景：原participation仍Unknown、integration-only路径可观察，五类路径保留且真实重叠仍Direct/L3拒绝，前后原生JSON逐字节不变。成功轮15.679秒/195个直接子进程；首次夹具缺子系统登记失败23个，合计218，未超过500。中央读取完整脚本和结果复核，不冒称独立重跑原生案例。证据保留在本机临时orrery-e-native-436e78026d6b4f1693868885d41baef0目录，不收入公开资产。

10项新纯测试按collaboration-maintenance依赖登记至W1-W2/w1-w2-a；单项2秒是保守预算，不是逐项实测。原有465项未登记及旧schema哈希夹具债务仍存在，未声称全仓CI通过。源码修复完成不等于真实C/Q4已准入、整个E收尾或生产服务部署。
Plan: [实施范围](../implementation/plans/2026-09-15-peer-conflict-observation.md)

## ADR-0057封存父项续接：Pending

维护者已接受Design并要求实施。新增验证为完整封存证据正例、单侧/损坏/多链/基点不符/活跃重绑定/读取失败/竞争负例，真实路径与Direct/L3保持、无父记录修改和无执行权提升。原19113a4通过不覆盖此新增分支；待原6178实现、自检、中央独立审阅及07a8真实只读核查。

当前观察：原Graph接续9e10761后，session/participation current但正常准入被10条旧peer Unknown阻止。三路径释放已真实完成，不把产品准入和缩减许可混同。

## 2026-09-15 原6178候选

代码及范围基线均为 `000357fd405d4d0165b5429d0b766f2e1f87f465`，绑定本Plan的package-E，保持W8.4原身份。仅修改Plan的三个精确文件；未更改participation reader/schema、权限writer、Graph、CI登记或其它工作树。候选版本由包含本记录的Git提交标识，不把工作树结果称为Canonical。

### 原门准入与一次性引导（不是候选自放行）

中央一次性bootstrap审计位于本机 `D:/coding warehouse/project-orrery/.project-orrery-backup/e-peer-bootstrap.audit.jsonl`。本次只读核查11条记录，全部声明仅改integration_oid/captured_at；11份完整旧字节备份均存在且SHA-256与审计一致。身份/CAS检查来自中央原引导执行记录；本次未重跑引导、未修改peer或把这次保全核查冒充完整独立执行复验。

产品修改前沿用未修改的原生门：Scope56→57正常确认；正式条件追加本Validation后Scope57→58；相关正常刷新至Scope59、expected34，findings为空、local_work_allowed=true、review_ready_blocked=false。人工L2使用维护者对同范围追加/刷新的既有明确许可，无候选检查器自放行。旧记录保全备份分别为：

- Scope56→57：`a54607ab45fc174ff23fdead524254d9784aa0ec5af6e41d7bc465303a43ec49.json`
- Validation追加：`587bb7c0ffd1c3f96fcd4ae971bfe5caafabf2041e8690f1c315bb4cd38963f4.json`
- 最终原门刷新：`fcd681a6957ab24f80d9299a3b2d93a1c2ed0a4c061c63a3351a31bd99540a2e.json`

以上是此前执行记录的续接摘要，不是本次又操作了三次。三条Graph路径此前已释放，不重新占用。

### 实现边界

`inspect_worktree_overlap` 内部新增只读分类，要求真实枚举、同common目录/本机Personal身份、完整session与唯一有效参与链、primary active claims、所有既有身份字段匹配且唯一stale原因为integration OID。再次解析相同ref，并用Git祖先检查拒绝回退/非快进替换。保留session/participation原Unknown诊断；附加证据明确 `use=peer-conflict-observation-only`、`execution_authority=false`。

实际路径仍由原collector收集committed/staged/unstaged/untracked及全部旧expected，原冲突/独占计算不替换。读取后再次核session、Git身份、参与记录；变化转为unavailable/Unknown。缺失参与链的stale peer不能走旧的无参与记录路径逃逸。重复peer身份亦拒绝。没有session/事件写回，不改当前执行者自己的stale路由拒绝或L2确认。

保守限制：不支持Team/foreign、operational/auxiliary、非active声明或证据不足身份。legacy无stack字段可观察；有current lineage时额外要求唯一已枚举且current的直接父项、精确parent HEAD/task base和Git祖先，父项自身须为legacy非stack。缺父、父项过期、多层stack及异常lineage仍Unknown，不能声称支持全部stacked布局。Git祖先检查证明端点快进关系，不能证明ref中间从未移动；无历史连续性保证。采集前后检查也不是跨工作树原子锁。

### 自测结果与边界

最终命令：

```text
python -B -m unittest tests.test_metadata_sync_concurrency.PeerConflictObservationTests tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests -q
```

结果：46/46 PASS，1.287秒，exit0（新增10项，原纯规则36项）。两类夹具均禁止subprocess.Popen，session/schema/参与链及CAS使用临时真实文件，Git身份/路径/祖先由受控seam提供；测试未创建Git子进程。不是原生Git集成、全仓CI、双平台或真实用户项目验收。

首次恢复运行新增6项曾4通过/2 ERROR：测试配置替身缺exclusive_resources；构造不合法operational事件时提前触发hash规范化验证。修正夹具后6/6通过；随后新增竞争、自己的准入、缺失参与和不相交collector断言。中间44、45项通过不与最终46累加计数。

中央整合时需登记以下exact test IDs（共同前缀 `tests.test_metadata_sync_concurrency.PeerConflictObservationTests.`）：

- `test_forward_integration_only_is_observation_not_current_or_grant`
- `test_identity_scope_and_supported_roles_are_not_relaxed`
- `test_missing_ambiguous_malformed_and_lineage_evidence_stay_unknown`
- `test_ref_replacement_rollback_and_self_observation_refused`
- `test_observation_does_not_admit_stale_executor_or_duplicate_peer`
- `test_real_invalid_or_duplicate_participation_chain_not_adopted`
- `test_collector_retains_expected_dirty_untracked_and_direct_conflict`
- `test_collector_refuses_identity_and_participation_race`
- `test_collector_missing_participation_stays_unknown`
- `test_collector_disjoint_stale_peer_is_observed_without_unknown_block`

未启动服务、未运行原生测试或大矩阵、未恢复内存调查、未写真实grant/操作/交付/反馈/close；未向中央跨任务转发进度。依范围授权仅在本任务交候选，不执行Skill通用delivery-workflow写回。中央后续负责CI映射、独立审阅/整合、全局State/DEVLOG及真实只读C/Q4准入核查；本结果不代表整个E或自动管线已完成。
