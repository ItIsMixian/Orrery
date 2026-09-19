# E：peer冲突观察定向验收

## 2026-09-18 已退出primary误阻塞修复

本地整合及实际项目核对完成：候选77a54749e222cd80eebb75dc1616ccea92b23a0c，干净根快进后恢复用户两草稿，hash与原值相同，stash32af13a00a8511fe676ed39f93e64d91aaed8fb1保留。整合13项相关纯测试PASS/0.442秒，四项新测试已登记。中央文档提交令整合基线再次前进后，以集成代码公开refresh原6178，实际findings=[]，未再刷新两已退出peer；仍有原本的同范围L2确认门（本次不请求执行，未确认），不能说全部准入已自动化。随后公开release本次三路径、Scope90并同步自身participation，其他46项旧声明逐值保留，未删除树/分支或重写旧Q4/repair关闭记录。此为中央Solo技术验收及作者观察，不伪造本新包正式task-operation close。

前批Skill Graph待核项已在本轮开始读到8765 generation168/reader ready、两来源ready。新PEER-OBSERVATION作者观察已提交，末次新图核对generation169仍refreshing，未把提交或CLI通过冒称Console新节点已经显示；Q4/RECORDING-REPAIR快照仍closed/valid，刷新中快照不冒当前核验结果。

权威d6b8e9c，当前中央自行复用原6178三路径，Scope89/allowed/0 findings。正常旧门首次准入前，仅公开refresh/participation核本会话recording与Skill两棵退出树，空claims/retired保持；不使用候选checker自授准入，不触其他peer或真实验收事件。

实现仅扩展已有只读peer观察的primary状态谓词：active/active原分支不变；retired/released须空expected、非active runtime、实际clean，继续全部身份、参与链、唯一性、仅integration快进、lineage与前后复核。仍采集实时路径，不把peer忽略或其generic Unknown改current；自己的执行门不变。

验证：修改前相关24项PASS/1.469秒；修改后27项PASS/2.181秒，另36项原生元数据纯测试PASS/1.118秒。新增三纯测试覆盖退出正例、无写入/无执行权、残余claims/active runtime/dirty/坏hash/回退拒绝，以及collector实际路径/Direct和身份/参与链竞态。首次新增夹具因缺expected_session CAS失败，修正夹具后通过，未改变产品CAS。

一个临时真实Git测试PASS/29.619秒、193子进程（上限500）：创建两linked树→显式retired/released peer→中央提交无关文档→真实collector无Unknown/Direct误拦、peer仍stale且无执行权、原session/事件字节不变→peer新增文件→真实Unknown阻塞恢复。仅临时资产，无真实项目写入或网络。中央Solo技术自审通过，不冒独立/用户验收；候选整合与真实本项目只读核对续记。

Status: ADR-0057 candidate 5579e8d reviewed and locally integrated; actual C/Q4 readmission pending

## 中央最终复核：5579e8d

### 最终代码的真实Graph只读检查

中央从1f0fcda调用原Graph恢复树的真实inspect_worktree_overlap：unavailable_peers=[]，07a8封存父项观察available且execution_authority=false，证据摘要604cb894d0469baa5ae8049179c492713e872d377687ebaa3e3d9ca6c02471b9。仅4条其它peer之间L2（W7.5/W8.1、W8.5/W8.6），无Graph任务参与；未代其它peer确认。此前双方观察同步期间报告scope unavailable，稳定后本次未复现，不宣称已证明第一次失效的唯一原因。

此为最终代码真实只读collector证据，不授予Graph源码权；原Graph仍须在自己的公开Scope入口实际复核。中央已按维护者委托批准原五路径追加/同范围正常L2，Unknown/Direct/L3不得覆盖。没有继续修改07a8或其父记录。

独立审阅发现1d7da424漏查其它Workstream的持久绑定链，已返原owner在原三路径修复；5579e8d改用严格公开catalog并纳入前后摘要，独立复审确认阻断关闭。中央复跑最终三类共60项纯测试，60 PASS/2.486秒；diff-check通过，本地从e1b7d77快进到5579e8d92ed509c9b4a1f07e906ab0de5c1cb16d。14项新增纯测试已登记，不声称全仓CI通过。

旧443子进程原生场景只复用父环境移除与路径检查证据，不覆盖最终catalog修正。最终代码依赖纯测试与源码审阅；真实后继准入仍待核，不能称服务部署或全E收尾。维护者已授权中央判断已批准范围内非L3/L4的正常L2，Unknown/Direct/证据不足不降级放行；每次实际确认仍需原门复核及准确来源。

## 中央复核与本地整合

### 真实后继复核的剩余边界

Graph接续74b8d7a后10条旧Unknown缩减为3条。随后6178公开无确认观察与participation同步成功（Scope59不变，participation52，旧字节备份1acd2afd77f668af67a39fdfc4df0fb62b18cb2afdccddc919913a8ed7dd642d）；中央也补齐自身SKILL-WORKFLOWS原身份参与登记，未确认源码门。尚未重跑Graph最终准入。

原6178只读核07a8：仅integration漂移且两项Git祖先检查通过，但lineage父W8.1-INT在真实枚举无session，只有retired/released旧参与记录。既有helper按本Plan缺父保守拒绝；不能从该历史片段补造当前父项。支持封存父项需要另行明确可接受证据，不属于本次已实现规则自动放行。故本次不宣称真实C/Q4已解除全部阻塞。

2026-09-15：中央核三路径exact diff及diff-check；独立只读审阅未发现阻断问题。中央在候选19113a41d004605d82ab6aaabcf8c64ad505a276复跑相同46项纯测试，46 PASS，1.310秒。已从000357f快进本地整合分支到该候选，未推送或发布。

原Worker另跑一个真实临时linked-worktree场景：原participation仍Unknown、integration-only路径可观察，五类路径保留且真实重叠仍Direct/L3拒绝，前后原生JSON逐字节不变。成功轮15.679秒/195个直接子进程；首次夹具缺子系统登记失败23个，合计218，未超过500。中央读取完整脚本和结果复核，不冒称独立重跑原生案例。证据保留在本机临时orrery-e-native-436e78026d6b4f1693868885d41baef0目录，不收入公开资产。

10项新纯测试按collaboration-maintenance依赖登记至W1-W2/w1-w2-a；单项2秒是保守预算，不是逐项实测。原有465项未登记及旧schema哈希夹具债务仍存在，未声称全仓CI通过。源码修复完成不等于真实C/Q4已准入、整个E收尾或生产服务部署。
Plan: [实施范围](../implementation/plans/2026-09-15-peer-conflict-observation.md)

## ADR-0057封存父项续接：Worker candidate prepared

维护者已接受Design并要求实施。原6178已完成下面的实现、自检及07a8只读证据核查，仍待中央独立审阅/整合与后继真实准入；原19113a4的证据不自动覆盖此新增分支。

### 2026-09-16独立审阅返工：跨Workstream绑定inventory

中央独立审阅发现 `1d7da42427d33105a02d92a1d8125992faa6ead2` 仅读取父ID自身v2链，不能排除另一Workstream有效v2链复用相同封存worktree ID的active/未释放绑定；无现存目录或新participation时仍可能采用旧封存证据。该候选尚未整合，此条阻断属于原ADR-0057范围内遗漏。下面“最终”哈希和56项结果属于1d7da424当时状态，不覆盖此次返工最终字节。

返工保持原三路径，产品/作者基线未另扩展。首次候选的公开无确认观察返回Scope60、findings=[]、local_work_allowed=false，备份 `f6c6bcee790a41f02c1bfe817f919b87a6550e75eeba050a14b9088e47006d8d.json`；未以候选获源码准入。维护者明确授权中央判断既有范围内低风险确认，中央据此批准本次Scope60正常L2，非用户再次逐项点击。授权不涵盖Unknown/Direct/L3、证据不足、新范围、宿主拒绝、产品权限策略改变、新ADR接受、发布或删除。

实际确认使用 `git show e1b7d770bd1d336446b47c2ca72fad14cee0bab2:packages/project-orrery-core/src/project_orrery_core/collaboration.py` 读取已整合原检查器字节，在该Python进程加载执行，未改工作树或将候选用于自放行。首次外层断言因raw overlap包含其它peer之间的全局L2而提前停止、没有写入；随后由原公开refresh按既有_scope_refresh_findings正常筛选本任务相关项、内部重算并拒绝不安全确认，未手工删除finding或绕过peer。

以实际完整版本/身份条件确认通过：Scope60→61，findings=[]、local_work_allowed=true、review_ready_blocked=false；原字节备份 `06e7deb2e625a2c39a4536ff5200882af0069cc400d0aa0b52b3773947d90b1a.json`，session version `a6db8c88a18151abf98fc9e954e949ea66bafdb38db3fb27e6dece180438a003`。只有此后写返工产品。

修正复用公开 `inspect_workstream_catalog` 的有界严格v1/v2 inventory，不再仅按父ID读取。catalog degraded、有诊断或读取失败即Unknown；检查所有其它身份完整v2链中的相关worktree绑定。跨Workstream复用同一封存ID，即使其它身份后来released，仍按身份复用不明保守拒绝。不同worktree ID的无关绑定不产生假匹配，但仍进入全catalog证据摘要。只有新式保全、没有完整参与链可定位历史worktree ID时，遇任何已知绑定保持Unknown，不能伪称绑定范围已核实。父ID自身原active/状态检查保持，全catalog纳入前后摘要；没有修改catalog reader、writer或schema。

最终自检命令仍为下面三类纯测试的组合：`ArchivedParentConflictObservationTests`、`PeerConflictObservationTests`、`MetadataSyncConcurrencyTests`，60/60 PASS，2.365秒，exit0；原56边界保持，新增4项，全部禁止Popen。`git diff --check`通过。新增exact IDs前缀 `tests.test_metadata_sync_concurrency.ArchivedParentConflictObservationTests.`，由中央整合时登记：

- `test_cross_workstream_binding_without_live_tree_or_participation_refuses`
- `test_unrelated_binding_is_not_a_false_match_but_enters_snapshot`
- `test_cross_identity_catalog_race_discards_observation`
- `test_incomplete_catalog_and_unbound_preservation_stay_unknown`

本次只读调用真实公开catalog返回ready、37项、diagnostics=[]、无degraded item、writes_performed=false，说明当前真实inventory接口可完整返回；这不是再次执行07a8 archived helper或后继准入。未重跑临时原生或全矩阵。原443子进程证据仅复用实际父移除、原路径采集和原缺链拒绝部分，不声明覆盖本次跨身份catalog修正；新增跨身份、摘要竞争及不完整拒绝由最终纯测试覆盖。全部真实peer/父项/角色记录、服务、凭据与正式交付事件未改。原生观察Scope61写入与未确认源码权限/正式收尾保持区分；提交后需观察同步时不伪装成已current。

### 本轮基线、引导与准入

代码与作者基线为 `e1b7d770bd1d336446b47c2ca72fad14cee0bab2`，原E/原6178/三个文件不变。先干净快进、读取ADR-0057/Approved Design/dated amendment及完整reference notice，再走未修改原门。第一次无确认刷新仍有唯一07a8 Unknown，备份 `19d6031d19899b79016c41e57e02ace479689a42b7d6bcf81bcabd9fb041c164.json`；没有候选自放行。

维护者另行明确允许一次07a8公开无确认观察同步，由中央执行，不是本Worker维护peer：中央报告原字节备份 `f1889e942330469cab898e1123f0fc287eb07617d8b8faa5264c42f7b8413b7d`，project-orrery5/orrery/session-backups；保留身份/expected/lineage/lifecycle/release历史与4条finding，local_work_allowed=false，不改父项/角色或确认门。该摘要来自中央执行回报，本Worker未重演此维护，也不外推未来peer维护权。

其后自身原门findings为空但为正常L2，Scope59备份 `8940caf7fd38e4bd9748b28ed09d253a33a72b65f24bad9861a8e0db46ae1e70.json`。维护者获知精确原因并明确“允许”后，以实际完整版本/身份条件和confirm_l2=True通过未修改原门：Scope60，findings=[]、local_work_allowed=true、review_ready_blocked=false；备份 `7c622ad172c169a68e01648a6be2cc5823999cbec7e2d03d355d28f5503f5b6c.json`，session version `9c93b2f4994286d73d779db34ee71ccf445906aa3daa09606d01f0efd038ac6a`。仅此后开始产品写入。

### 实现与拒绝边界

仅当原integration-only peer例外满足其所有条件且当前父session缺失时，进入新增私有封存证据collector。最多32条实际worktree枚举，枚举重复/缺目录/读取失败/变化均拒绝；还检查主树与当前观察者，不能漏掉不在peer列表内的父项。任何现存父ID、复用worktree ID/branch或身份读取变化都不能冒充父环境不存在。

复用原生完整参与链reader、严格preservation reader和v2身份reader。参与链须唯一、同workstream/worktree/role归属不漂移、terminal retired/consumed且claims released、HEAD精确匹配task base；保全存在时一并核版本/分支/机械关系，不能择一绕过矛盾。父项prepared/failed保全操作不能被committed-only投影视图隐去。已知多层父谱系、矛盾机械边、活动/未核实绑定或新状态、缺对象/祖先证明、读取超界等均拒绝。首次不递归恢复多层谱系。

完整原路径仍交原冲突计算；不加入虚构父scope、current父节点或confirmed关系。保留原Unknown和parent-unavailable lineage诊断，在专用conflict_observation中附缺当前父session、精确基点、来源引用/摘要及execution_authority=false。采集后重新核身份、参与链、枚举和封存证据摘要，变化即丢弃；不声称跨工作树原子快照。通用执行/关闭/消费者规则、schema及writer未改。

### 最终纯测试

```text
python -B -m unittest tests.test_metadata_sync_concurrency.ArchivedParentConflictObservationTests tests.test_metadata_sync_concurrency.PeerConflictObservationTests tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests -q
```

56/56 PASS，2.005秒，exit0。新增10项，其余46项原边界回归。所有测试禁止Popen；Git事实为seam，历史schema/文件/参与链/保全链/v2绑定reader是真实临时文件。首次7项测试出现2 FAIL/1 ERROR，后又2 FAIL，原因是夹具历史/关系目录不符合既有严格路径契约以及observer错误继承peer lineage；修正夹具后通过，未改变产品断言来掩盖失败。后补拒绝路径最终计入56项，不累计中间次数。

中央须登记的新exact IDs，前缀 `tests.test_metadata_sync_concurrency.ArchivedParentConflictObservationTests.`：

- `test_complete_retired_chain_preserves_paths_and_no_execution_or_writes`
- `test_absent_truncated_unreleased_wrong_base_and_multilevel_refuse`
- `test_duplicate_or_reused_identity_refuses`
- `test_inventory_failure_parent_reappearance_and_object_failure_refuse`
- `test_preservation_only_and_consistent_chain_are_accepted`
- `test_preservation_contradiction_cannot_fall_back_to_good_chain`
- `test_pending_preservation_cannot_be_hidden_by_committed_only_reader`
- `test_archive_evidence_race_is_not_adopted`
- `test_new_active_binding_and_conflicting_status_refuse`
- `test_self_lineage_and_damaged_preservation_do_not_fall_back`

### 单次临时原生案例与版本边界

脚本和完整结果保留于本机 `C:/Users/1/AppData/Local/Temp/orrery-e-archived-native-7cd63a12af97447694177281ce7b9213/`，文件为verify_archived.py、result.json、process-calls.json及preserved-parent-event.json。原生PASS，47.739秒，Python PID157236，443个直接子进程，exit0；500为硬上限、无并行/重试/全矩阵。该计数为Python subprocess审计，不是系统级全后代采样。

实际创建独立临时仓库/linked父项与peer，公开登记后验证父目录在该临时根内且clean，才实际移除父worktree。历史参与链仍在，integration前进后peer仅integration stale；真实五类路径完整、重叠Direct/L3拒绝，观察前后全部Git-private JSON逐字节不变。同一案例再将父事件移到保留证据目录，验证缺链变Unknown/只剩自身scope。只移除了临时父工作树；原事件、脚本、结果和其余临时现场保留，未删除真实项目环境。

原生导入时产品文件SHA-256为 `ab8cddec71cdec69cd2cf741a73f1d57b3e859d1cb20b22f1724dba29930f2b4`。运行期间源码随后追加了严格拒绝prepared/failed父保全操作及摘要包含父保全全链的检查；原生进程已加载旧函数，因此不宣称原生重跑了最终字节。最终产品文件SHA-256 `dededc9bec24fd5b384226d4106d9cd233569657ca0a60bad2dc126ebfd2663e`；新增的收紧分支由最终纯测试覆盖，原生正负例均是无新式保全文件的legacy分支，复用其路径/实际移除证据，不为补版本重复443进程负载。脚本SHA-256 `eb7b7639f4bf237e11d67d7e3bab40658b235be84afa453baadb400083e21a78`，结果SHA-256 `d5b34a35ab17970329780b522a342af6b621a36f0b1573209a822381bcc10cad`。

### 真实07a8只读核查

使用最终产品helper读取真实完整枚举、07a8 session和原生历史链，未调用Scope刷新或执行准入。父项 `W8.1-INT-platform-session-binding-schema-bootstrap` 确实无当前session，历史链与 `cc2cc0e0176c0413106f02b8a926ef1fd2558785` 精确一致，返回只读封存证据。引用 `git-private:worktree-participation:local-46a8a8dfde39f0c3dca170c2:1:545ae5cdaaa9f84bc2390f3b91db4e574b57918ec63e85ba722edfd0130e2c9e`，组合证据摘要 `35bd38045d641ad47a598b90a2ab84a2bc58efb6c68f45825063ac3023ea3530`；execution_authority=false。

07a8此时因中央引导已是current/stale_reasons=[]，所以该核查只证明最终封存reader对真实证据可用，不冒充当前真实stale入口或Graph/C/Q4已通过。前后07a8 session原字节与全部参与链相同；未改07a8、父项、凭据、服务或真实操作记录。中央负责独立审阅、CI登记、整合与后继准入；本任务不正式close、发布或写交付事件。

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
