# D与E/Q4：本地候选验证与保留边界

当前追加入口兼容修复：原6178已在原20路径内的三路径完成下述本地候选验证，待中央审阅整合；未对真实session调用追加或释放，未部署scope_release_history。原四路径后继仍待中央整合后的明确登记安排，不能追加即允许。

## 2026-09-09 显式范围追加兼容修复候选

权威/父基线：`a921083293f0051b202210eaa399702e091f0295`，本Plan“准入兼容修复：恢复安全的显式范围追加”。
真实本机准入沿旧公开fresh：peer维护后findings为空，只确认无冲突的既有授权L2；Scope34、原expected20、participation37 current。
未用新入口改变真实登记。产品写面仅Core `collaboration.py`、`tests/test_metadata_sync_concurrency.py`及本Validation。

公开`append_workstream_scope`只接受精确新增literal paths、完整旧session版本、旧Scope revision、七字段actual identity和本机理由，
沿实际Personal/member/host/exact非主worktree/current约束；参数与理由不是批准凭证，调用者仍须持有对应已批准Plan范围。
保留原expected顺序，只追加而不缩减；重复/已存在/不安全/越界/reparse路径拒绝。每次1..128路径、单路径1024字符、理由512字符，
仍由共同writer执行1MiB总量保护、完整对象CAS、actual identity复核和原bytes备份，不重建session。

新范围用真实collector重新观察并与本机peer重算，复用Scope Expansion B及既有祖先语义；入口不暴露关闭peer检查的选项。
Unknown/Direct/L3及独占资源拒绝发布；L2只接受显式member-local确认，不自动确认，不将调用参数变成授权。
只更新expected、Scope revision、captured_at及既有last_scope_expansion；历史/候选引用/绑定/生命周期/角色和旧观察保持，
前一last_scope_expansion与全对象在共同原bytes备份中保全，无新schema、JSON塞字段或伪造finding。
追加返回fresh_required=true、local_work_allowed=false；原观察revision落后时原生session路由也拒绝。
后续普通fresh重新观察/评价，必要L2需再次明确确认，不能把追加时的确认冒充后继fresh或参与记录同步。

已有执行证据（串行；纯测试fixture禁止Popen）：

- `python -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests -v`：32/32 PASS，0.837s，Git 0。
- 补充非空历史/原生路由断言后，`python -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests tests.test_execution_planning.LocalExecutionSyncTests -v`：40/40 PASS，1.244s，Git 0。
- `python -m unittest tests.test_metadata_sync_concurrency.NativeMetadataSyncTests.test_native_scope_append_preserves_session_and_requires_fresh -v`：1/1 PASS，17.463s，总子进程259/500；独立临时repo及一个linked worktree，关闭全局Git配置和hooks，无远端/model/服务。
- `git diff --check`：PASS。

纯验证覆盖新增路径peer冲突/独占、Unknown即使confirm也不写、显式L2与后续fresh、并发旧版本/Scope/identity、写入期间identity变化、
并发胜者保全、重复重放、路径/本机目标限制、reparse、发布失败的原bytes及锁清理；非空finding/lifecycle历史、review引用和platform绑定按字段保留。
最小原生正例覆盖真实collector/CAS/备份及追加后fresh的预期路径来源。旧strict schema删除release字段后仍能读追加结果，
这里只验证无新格式，未宣称旧版本执行器具有本次新增的revision门。
未重跑完整矩阵、既有原生审阅或真实服务；未调用真实append/release、签发权限/上下文、改Hook或发布。
任意恶意外部文件系统竞态、断电及跨存储事务不在本次保证内；写调用抛异常仍须保守核查当前版本，不能认定未写或自动重放。

中央整合补记：ea339be及01f825d已合流ebd92e28d1d6b298d566d0c75c2e0a2043854461；限定审阅写入未知回执后，整合树LocalExecutionSyncTests 8/8 PASS0.354s。未重跑主体原生/完整CLI矩阵，不声称自动调用、真实部署或全部故障恢复。

## 2026-09-09 显式本机同步封装候选

### 中央审阅返工：写后丢回执不能报告确定未写

保留ea339be3c5a07f252c90908e56513864e7e78903。原实现只在native返回后记录writes/steps，
因而Scope已原子落盘后抛错可误报refused/false，resume的participation落盘后抛错也可误报false。
现于每次native写调用前登记pending_write，正常返回才清除；调用期间异常明确返回
status=indeterminate、writes_performed=null、local_work_allowed=false、automatic_retry_allowed=false，
保留已知步骤、原请求有效条件（identity为实际使用的七字段）、当前尝试的版本/identity/revision/session定位及已有resume。
这是保守未知，不能因异常推断没有落盘；不会自动重试Scope，也不会把未知步骤标成完成。
正常返回后的已确认写入仍报告true，写入前已知拒绝仍false；普通只读预演不变。

新增两项纯故障注入分别让真实_scope writer原子发布后抛ValueError、让resume的真实participation
事件落盘后抛OSError，验证记录确实变化而返回不称未写/成功；第二条进一步只读核已有事件后续接，
不再调用Scope或重复append。命令沿本节纯测试入口，12/12 PASS0.369s，Popen禁止/Git0。
原条件断言初次误将identity展示字段也视为并发条件，12项中2 FAIL（0.362s）；修正为核对实际七字段，
不改产品语义，最终同命令-q 12/12 PASS0.370s、exit0。未重跑原生或旧矩阵、未部署真实记录。
本节下方“Scope写后丢回执未注入”仅是ea339be历史停点，本次已覆盖异常返回路径；真实强杀/断电仍未验证。

沿13efddb9be28745ea9b7565539e3eda3995e3bbe（含6d13c5e后继接线）续接，保留全部既有候选。
两peer公开维护后一次fresh findings=[]，仅原20路径正常L2，Scope33/session current/participation36 current、
allowed=true，HEAD/integration均13efddb；没有确认Unknown或以record凭证授native权。
本次实际5路径：Core execution_planning.py、CLI coordination.py、test_execution_planning.py、
test_coordination_transport.py和本Validation。无schema、Hooks、服务或真实运行记录部署。

公开Core sync_local_execution与coordination sync子命令已接通；默认预演、只有--apply执行。
--request是有界JSON，仅expected_session_version、expected_scope_revision、expected_identity、reason及可选resume；
额外owner/权限字段拒绝。版本/identity只是条件，入口重新读取真实本机Personal模式、精确isolated root、
session member/host/active_host、同一worktree/branch、非finished生命周期、已有平台绑定及active primary participation。
Team、foreign/缺失owner、缺绑定、需新建参与身份或变更角色均拒绝。已有观察因提交而stale时不是授权依据，
实际overlap/evaluate重新判定；冲突/Unknown/需L2在写入前返回needs-review，不自动confirm。

执行只调用公开refresh_workstream_scope及transition_worktree_participation，使用完整版本/identity条件；
不调用session初始化或私有writer。顺序Scope→必要participation→只读最终Scope/participation/依赖门及最后身份版本复核。
正常完全current是无写入no-op；预演没有文件更新，也不签发能力。结果的maintenance_reason仅为本次显式调用说明，
不是新授权事件或已持久化交付事实。最终任何门未通过都local_work_allowed=false；execution_capability始终false。

Scope成功后的resume包含scope_session_version、backup_digest和原participation_revision。
续接核本机真实原bytes备份/digest、原完整版本/Scope、未改变的非观察字段及finding历史前缀、当前身份和真实门，
只续余步，不再refresh Scope。事件完整落盘但回执丢失时核链已是同身份current/revision+1，不重复追加。
resume不是签名权限；找不到备份、版本/绑定已变或不能对应原意图时拒绝，不能靠调用方owner字段跳门。
部分失败返回已完成步骤和恢复条件，不回滚用户commit、绑定或历史。Scope本身异常返回前是否已完成物理写入的
强杀/丢回执边界未注入验证；缺恢复条件时需原生记录人工核查，不声称任意故障自动恢复。

纯命令`python -m unittest tests.test_execution_planning.LocalExecutionSyncTests tests.test_coordination_transport -v`
初次9/9 PASS0.242s；补备份目录安全检查后-q 9/9 PASS0.240s；最终补participation丢回执断言及只返回
maintenance_reason字段后-q 10/10 PASS0.283s。均禁止Popen/Git0，覆盖预演无写入、合法同步/当前no-op、
Scope成功后余步恢复、丢回执不重复、Unknown/L2不写入、owner/identity/resume漂移拒绝、最终依赖拒绝及CLI非零退出。
纯fixture提供身份/overlap/dependency输入，实际CAS、备份与participation链是真实临时文件，非真实授权证明。

协调台批准单项串行窗口中的实际命令：

```text
python -m unittest tests.test_execution_planning.NativeExecutionPreflightTests.test_explicit_sync_after_local_commit_preserves_native_history -v
```

1/1 PASS20.316s、exit0，全程399/500子进程，创建超限前硬拒绝，无自动重试；临时root/linked、真实初始Scope与
Codex manifest声明的本地绑定、范围内commit、实际Scope/participation/最终依赖与身份门通过，原范围/绑定/历史字段不丢。
结束立即释放窗口。此原生证据在最后只新增maintenance_reason输出字段前取得；该输出及丢回执路径以最后10纯覆盖，
未把原生旧运行倒写为新增测试后的重跑。没有调用Codex宿主、真实项目/服务/模型或旧长矩阵。

交付是显式本机同步封装，不是后台全自动：日常操作自动调用、可信Hook完成事件、真实启动接线/部署、
完整宿主跨进程/断电恢复、真实reader订阅与授权/发布仍独立。record的not-granted不被当native许可，也不再被
误用为否定所有本机维护的依据；当前Personal之外或安全门不足的场景继续明确拒绝。

## 2026-09-09 正规本机Scope释放入口候选

依据b663e38c2cb2051ff61526a3b306898b9a291d8d「中央格式资源补齐」，只读消费中央schema，
实际仅修改collaboration.py、test_metadata_sync_concurrency.py和本Validation。
正常FF保留已有全部候选；peer维护后一次fresh无findings，仅原20路径正常L2确认，Scope32/allowed、
session current/participation35 current，HEAD与integration均b663e38；未私改peer或写真实新格式。

公开Core入口为release_workstream_scope(project_root, released_paths, expected_session_version,
expected_scope_revision, expected_identity, reason)，均为keyword条件。它是显式本机Personal-owner操作，
不是远程/JSON权限API：真实本机status的member/host须匹配session及active_host，必须current、local可观察、
真实精确root；Team/外部owner/身份或版本未知拒绝，不接受caller传入角色或自造history。
当前只支持规范化的精确字面路径，拒绝glob、ADS、.git、保留设备名、尾随点/空格、控制字符、
symlink/reparse及逃出目标的路径。不是所有历史glob范围的通用释放或Team授权实现。

只移除旧expected中的非空路径子集（可全部），保留剩余顺序；检查staged/unstaged/untracked，
diff --no-renames包含改名前后路径；Windows路径比较按本机大小写语义，目标存在dirty成果则拒绝。
scope revision只加1，历史仅追加，保留旧Scope观察/候选/验收/生命周期等其它字段。
history最多128、单次最多128路径、路径1024字符、理由512字符和session1MiB，超限拒绝不截断。
历史backup_digest绑定真实旧bytes；新增私有expected_backup_digest在共同锁内核对，防止语义等值但
格式bytes已改变时写入错误备份引用。共同CAS和最后实际identity检查不改变既有writer规则。

释放结果fresh_required=true/local_work_allowed=false；_session_scope_gate在Scope观察revision落后于
最新release revision时明确拒绝，保留旧观察而非伪造新fresh。正常collect重新消费剩余expected，
真实已提交/dirty路径仍按其自身来源保留，不能把释放expected称为抹去所有来源的Scope。

纯测试命令`python -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests -v`：
初次22/22 PASS0.550s；补顺序历史/竞争与reparse后24/24 PASS0.599s，补Windows别名/输入上限后
同类`-q` 24/24 PASS0.599s。均禁止Popen/Git0，没有为同一失败fingerprint重跑原生。
覆盖保留旧字段、准确bytes/hash、全部/部分释放与历史前缀、增加/重复/回放/脏路径/未知owner/Team拒绝、
版本/身份/格式bytes竞争拒绝、不安全路径、历史上限、释放后须fresh及新旧schema读取差异。
旧strict schema由中央补字段前的结构（当前schema仅去除该新增属性）构建：旧session被新旧reader接受，
含新字段session被新reader接受而旧strict reader拒绝；这是schema reader边界，不冒充旧整包运行测试。

协调台单项窗口内实际命令：

```text
python -m unittest tests.test_metadata_sync_concurrency.NativeMetadataSyncTests.test_native_scope_release_is_backed_up_and_removed_from_observation -v
```

1/1 PASS（8.686s，exit0），临时Git fixture全程173/500子进程，超限创建前硬拒绝，无重试。
真实本机session→release README→备份bytes一致→实际collect无该expected且保留keep.py→正常fresh通过，
history不丢；结束即释放窗口。没有重跑旧四项或长矩阵/服务，没有真实session格式部署、发布或迁移。
旧reader拒绝新格式是明确不兼容边界，真实启用前必须统一相关reader版本；不得丢字段求兼容。
合作锁不防任意恶意外部文件替换，断电/强杀/全部Windows别名并发安全未验证；后续fresh仍必要。
整包自动同步的可信宿主操作完成入口仍独立Pending，本入口不签发该能力。

## 中央整合与释放历史资源（2026-09-09）

已合流16db728及其2f915db/b12b462链，包含共同CAS与五旧夹具兼容迁移。整合后17项纯并发/夹具检查PASS0.402s，未重跑四项原生或整条Graph管线。中央bootstrap可选scope_release_history严格结构并通过Draft202012Validator.check_schema；其入口语义/旧reader拒绝/上限/真实字节与历史保全仍待原owner验证。新格式尚未写入真实session，不冒称旧strict reader可读新字段或已发布。

Date: 2026-09-08

Status: Bounded D/E implementation locally verified; central candidate review pending

## 2026-09-09 二十路径夹具兼容迁移候选

按72576ec及afbc6c2的已提交修订，保留2f915db/b12b462，正常合并作者来源至4669976f53e1cd3ef89d32ab8612e0a408236c4d。
Graph一次性自举操作由原owner执行，本任务没有修改Graph记录或将自己的20路径伪称缩成3路径。
两Direct及后续EXCL Unknown解决后，一次fresh得到findings=[]，仅对批准20路径正常L2确认，
Scope31/allowed=true/review_ready_blocked=false/session current/participation34 current；integration afbc6c2。
之前的Unknown/Direct拒绝保留，没有确认它们或循环刷准入。

本次兼容修改：LocalProject.admit首次才创建session，后继深复制未修改的完整旧对象，保留历史、生命周期、
已有写面及验收字段，用真实identity和完整对象CAS更新夹具观察；显式第二Scope只允许revision前进。
consumer/projection两处第二binding共用该条件夹具入口，不再重建session；既有断言保留。
relations已有parent及capture已有target覆盖均提供未修改旧对象/实际identity；首次初始化不变。
capture/series重复测试直接调用auto_capture_derived_from/register_task_series，仍断言无新写入/事件不增加，
并新增session完整对象未变断言。以上只是临时夹具，不能用作真实项目授权或自动同步实现。

纯回归命令`python -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests -v`：
17/17 PASS（0.415s，exit0），禁止Popen/Git0，含真实CAS/备份/参与链上的旧历史和第二Scope/重复登记回归。

协调台授予串行窗口后，用unittest.defaultTestLoader.loadTestsFromName逐一加载以下精确入口；
每项加载前patch subprocess.Popen，创建第501个进程前抛错，失败立即结束、无自动重试。
四项均1/1 PASS，统一执行进程exit0，结束即释放窗口：

| 测试入口 | unittest耗时 | 全项子进程计数/上限 |
| --- | --- | --- |
| tests.test_metadata_sync_concurrency.NativeMetadataSyncTests.test_local_fixture_readmission_and_second_scope_use_real_prepare | 16.524s | 334/500 |
| tests.test_workstream_relation_capture.WorkstreamRelationCaptureTests.test_registration_auto_derived_from_is_exact_and_idempotent | 22.144s | 423/500 |
| tests.test_workstream_relation_capture.WorkstreamRelationCaptureTests.test_explicit_series_is_display_metadata_and_predecessor_stays_proposed | 10.392s | 176/500 |
| tests.test_workstream_relations.WorkstreamRelationTests.test_archived_session_live_precedence_equivalent_duplicates_conflict_and_unreferenced | 6.551s | 135/500 |

未测：consumer/projection完整多binding长链、原生required_review长链、capture中target生命周期场景完整原生、全套旧矩阵。
这不是基础三管线整体通过声明；共享夹具入口的真实初始化/重复登记/第二Scope/prepare由第一项覆盖，
其它迁移调用的静态核查与既有证据分层保留，不降低未运行场景的断言或伪造准入。

正规逐路径释放入口仍有独立契约问题，未塞入此次测试迁移：当前strict collaboration-v1.json的session
additionalProperties=false（142行），只有last_scope_expansion（126–136行，扩张级别/决定/reason/time）、
last_transition（102–111行，生命周期转换）和仅限overlap-finding的finding_history（125行）。
没有能表达逐次释放的旧revision/释放路径/完整旧版本/理由/备份引用的结构化字段。不能把释放伪作finding、
生命周期转换或把JSON历史塞进reason来冒充已支持契约；备份保全旧bytes本身不等于已登记释放事件。
按Plan“不私扩schema”，向中央提出最小可选scope_release_history字段/对应严格事件定义需求，待明确后再实现入口；
本次未改schema或制作unsupported骨架。整包自动同步的可信完成调用入口问题也仍独立Pending。

## 2026-09-09 原生条件更新：独立候选子结果

### 中央审阅返工：reparse拒绝与旧夹具迁移清单

保留候选2f915dbbffbf9b7c41240508a312aea4cc07edac。中央在该clean候选复核15项纯测试通过（0.382s），
指出备份目录is_symlink/is_dir不覆盖Windows junction/reparse。新增纯回归注入lstat的
FILE_ATTRIBUTE_REPARSE_POINT，保留真实目录/文件mode；旧产品1项/2个subcase均FAIL（0.021s，exit1）。
修复以lstat同时拒绝symlink与reparse属性，备份目录mkdir前后检查，读取已有session/备份文件同样拒绝。
修复后命令`python -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests -v`
16/16 PASS（0.367s，exit0）；setUp禁止Popen，Git0。没有真实创建junction或跑原生矩阵；
这是OS属性判定的纯回归，不声称防御恶意进程在检查后替换路径的全竞态安全。

只读检查既有私有writer全部调用及这六个相关测试文件的周边公开调用，行号对应2f915db基线：

| 文件（tests/下）与行号 | 实际用途与最小迁移 |
| --- | --- |
| test_local_operation_adapter.py:111 | admit在104先初始化session，111必为覆盖。先deepcopy保存原对象，再修改副本，传expected_session及status identity。239再次admit还会在104被create-only拒绝；须区分首次初始化与已有身份的原生刷新，不重建历史。 |
| test_operation_consumer_sources.py:246 | 已有session；239更早就在第二binding场景重建旧session。须原生刷新已有Scope到所需revision并保留历史；若保留夹具局部字段更新，则用修改前完整对象CAS。 |
| test_task_operation_projection.py:392 | 同上；385是已有binding之后的重建，不能只补392参数而漏掉更早拒绝。 |
| test_workstream_history.py:536 | raw Git新建child后第一次写入，建模legacy session，create-only仍有效；无需迁移该调用。 |
| test_workstream_relations.py:286、314 | 新LocalGitRepository的child与raw Git新建parent首次初始化，仍有效。765读取该parent再修改，必须保留修改前完整对象并条件写入。 |
| test_workstream_relation_capture.py:211 | 已有target session生命周期夹具覆盖，须原生transition或保留旧完整对象的条件夹具写入。377、475还有公开重复初始化用于capture/series幂等检查，应改测相应auto_capture_derived_from/register_task_series的重复操作，不通过session重建验证幂等。 |

最小需追加迁移写集是上述五个文件（不含test_workstream_history.py），不是产品放宽CAS。
共享admit被其它管线复用，修复后应保留无损历史和原测试的真实来源/授权语义；不能删除assert或mock准入为通过。
这些文件当前均只读、没有修改或执行；全库公开初始化调用的兼容性未全面验收，后续迁移仍需中央授权及有界验证安排。

本节更新下方历史Pending：依据074a2a43118549e2891aa75e89aae0d3797526e8的十五路径修订，
在4216ad0063ec135d2a66651eba836051867ffeae基础完成共同writer条件更新；不是整包自动同步完成。
本次实际写集为collaboration.py、review.py、worktree_participation.py、新test_metadata_sync_concurrency.py和本Validation。
首次实现准入Scope30/allowed、session及participation current、findings=[]，原历史完整保留。

实现：完整session规范化版本CAS、写入前原始bytes内容寻址备份、共同session排他锁和实际目标身份复核；
collaboration既有writer及review三处writer均传入自己读取的完整旧对象和身份。
participation以session锁→事件链锁的固定顺序，提交前同时检查session、identity和自身revision/hash。
锁冲突立即拒绝，不轮询、不回收未知持有者锁；session/单份备份限制1MiB，备份历史不自动删除。
Scope的L2/Unknown语义不变，没有自动确认或新权限。

兼容边界：write_workstream_session现在只初始化不存在的session；重建既有session明确拒绝。
私有_write_private_session省略expected_session也仅允许create-only，不再是无条件覆盖入口。
旧调用方应使用原生更新，或在合法维护中传实际旧完整对象；不能为兼容旧夹具恢复盲写。
现有测试中直接盲写私有入口的夹具可能需对应迁移，未运行全矩阵，也未声明这些旧调用兼容。

实际执行记录（均为本候选开发过程，非本次恢复后重跑）：

```text
python -m unittest tests.test_metadata_sync_concurrency -v
python -m unittest tests.test_metadata_sync_concurrency.NativeMetadataSyncTests.test_commit_then_conditional_scope_and_participation_preserve_binding_history -v
python -m unittest tests.test_metadata_sync_concurrency.MetadataSyncConcurrencyTests tests.test_workstream_resumption.ResumptionRefusalTests tests.test_coordination_transport -v
```

- 第一条在尚未加入Native类时两次分别11/11 PASS（0.276s）和13/13 PASS（0.307s），exit0、禁止Popen。
- 原生单项首次ERROR（0.786s，exit1），临时夹具遗漏.project-orrery.json，未形成正向证据；补夹具后1/1 PASS（39.005s，exit0）。
  临时Git/linked环境真实提交→条件Scope→participation→绑定漂移拒绝，完整累计295子进程，500全程创建上限；无真实宿主或授权。
- 最终轻量命令31/31 PASS（0.427s，exit0），15项CAS/13项接续拒绝/3项CLI，均禁止Popen，Git0。
  覆盖同旧版本双原生writer仅一胜、review与Scope竞争、真实字段/历史保留、未知锁保留、Scope Unknown不确认、
  锁内身份漂移拒绝、原始bytes备份/replace失败后恢复、Scope成功后participation失败仅补余步、事件落盘后丢回执重试不重复。
  review权限与部分来源为纯夹具，不称真实人类批准。原生PASS后仅将既有session拒绝移到build前并补纯回归，
  最终轻量检查覆盖该变动；原生单项没有再跑，不把39.005s倒写为最终所有bytes重跑。

局限：共同锁仅协调更新后的合作writer，不能阻止旧版本程序、任意外部Git/文件写入；最终fresh仍必要。
多记录不是跨存储事务，review artifact/保全记录可能先落盘后session CAS失败，失败不能称整体成功。
事件写入的断电/部分物理写入恢复未验证；已验证的是提交前失败和完整落盘后丢回执。
本轮没有重跑旧D/E原生矩阵、全suite、服务或真实项目自动同步。

整包仍Pending的确切信任入口：operation_context.currentness_claims明确source_write_authority=not-granted；
prepare_local_context需要已current的原生登记，不能用来证明提交后修复的授权；resume_local_context校验旧签名快照，
不能把已漂移的旧快照当当前写权。尚无可证明已授权操作完成的可信调用/回执入口，故没有添加自动wrapper、
JSON local-owner授权、Hooks、新grant或伪造fresh闭环。此条件更新子结果可独立审阅，后续自动接线由中央处理该缺口。

## 中央有限整合（2026-09-09）

### 新增未完成项：关键操作登记同步

逐路径释放子结果Pending：Graph旧expected占用造成两Direct，尚无公开缩减入口；原6178先仅三路径实现受控缩减、完整旧版本/CAS、dirty拒绝与历史保全，之后再由原owner释放。当前没有解除Direct或迁移测试通过声明。

2026-09-09中央候选审阅：2f915db纯并发15项PASS0.382s；b12b462的reparse产品diff已核，Worker16项纯检查证据待随最终候选整合。五个旧夹具文件迁移按Plan新段续接，Pending：初始化/更新区分、历史保留、真实门与capture/series幂等断言不弱化。尚无整合或旧管线兼容全通过声明。

原6178及中央定向检查发现公开Scope无完整session CAS、participation缺关联session版本条件、review.py存在同对象writer。十五路径修订已列Plan；并发无损/关联CAS/恢复证据仍Pending。准入当前仅两个已识别peer participation Unknown，协调台在稳定基线内定向处理；不称已准入或已产品写入。

只读审计确认现有reconcile_execution_records仅重放已有pending操作；提交/绑定后的session、Scope、participation自动同步尚未实现，旧D/E通过不覆盖此结果。原6178按本轮Plan续接，Pending：合法同步、可信授权/唯一目标、完整历史保留、并发版本拒绝、部分失败恢复、幂等及Unknown不自动确认。无真实项目写入或新增通过声明。

中央及协调台分别审阅d9b936d和c6917b9后，将最终候选合流为8b824437daf8e88e48aba3188e065fd21deb92a5。中央按Plan保留项补总CLI的resumption路由；整合树coordination_transport与ResumptionRefusalTests共16项PASS（0.058s），不重跑D/E原生矩阵。直接入口检查最初因未设置源码PYTHONPATH而失败，第二次补Core/CLI后仍缺Observatory导入；最终以三包src路径设置临时PYTHONPATH，delegate参数/退出码断言及resumption --help均exit0。未安装包、启动服务或执行真实恢复，入口检查不冒充wheel安装验证。

真实原生正向证据仍归属d9版本，选择器修正归属c691版本及其11项纯单元。collector仍拒绝跨Plan重名package，选择器健壮性不提升该输入契约；默认execute无受信host仍unsupported。主工作树本地整合不等于发布、真实宿主支持、消费者收拢或实际自动启用。

## 2026-09-09 中央审阅修复：Plan局部包身份

保留原候选`d9b936dbf59d9f0313f89c7a7db8483bdee47012`，本次仅修改原11路径内的
execution_planning.py、test_execution_planning.py和本Validation。恢复原生准入后
Scope29/session current/participation29 current/findings=[]，local_work_allowed=true、
review_ready_blocked=false；未重建session、未确认Unknown。

中央指出的选择器缺陷已用纯单元输入复现：两个Plan分别有A/X时，裸package_id索引和
选择集合把另一Plan的任务/依赖卷入。现改为(plan_id, package_id)索引、选择及局部依赖
展开；保留旧package_ids字段，新增可追溯package_refs，plan_prerequisites附plan_id。
MAX_RELATED仍64，其它限额未改，native门/操作writer/D恢复逻辑未改。

先执行三个新增回归，旧产品得到2 FAIL/1 ERROR（0.002s，exit1）：前两项捕获错误相关集合，
第三项指出输出尚无package_refs。修复后的实际定向命令：

```text
python -m unittest tests.test_execution_planning.ExecutionPlanningTests.test_same_package_ids_in_unrelated_plans_do_not_expand_selection tests.test_execution_planning.ExecutionPlanningTests.test_dependency_expansion_uses_its_own_plan_package tests.test_execution_planning.ExecutionPlanningTests.test_multiple_plans_selected_keep_each_dependency_and_package_reference tests.test_execution_planning.ExecutionPlanningTests.test_reuse_and_unchanged_projection_do_not_create_identity tests.test_execution_planning.ExecutionPlanningTests.test_explicit_dependency_expands_endpoint_and_waits tests.test_execution_planning.ExecutionPlanningTests.test_missing_inputs_only_allow_conditional_arrangement tests.test_execution_planning.ExecutionPlanningTests.test_unrelated_task_change_reuses_but_relevant_change_invalidates tests.test_execution_planning.ExecutionPlanningTests.test_proposed_dependency_and_unknown_shared_source_stay_conditional tests.test_coordination_transport -v
```

11/11 PASS（0.027s，exit0），各test的setUp禁止Popen，Git/子进程0；两受影响Python文件AST
及git diff --check通过。不重跑D/E原生单项或旧矩阵；下节两原生PASS只属于d9b936d产品版本，
不能改写成本次选择器版本的原生完整重跑。

源边界：当前只读复用的planning_context.py在全体plans间仍以planning-duplicate-package拒绝
重名包（本地第539–541行）；本轮按中央要求修正选择器并用纯单元source验证，不修改该
共享reader或宣称真实多Plan重名输入已通过整个collector。此项供中央审阅/其owner处理。

## 2026-09-09 最终版本定向收口

本节为当前结论，下文保留各历史失败/修复与当时停点，不作为当前阻塞。
沿原6178/分支及755adb6、9da6934、a438437对应Plan，写集仍为11路径。
两peer恢复currentness后，一次fresh无findings但原授权范围需L2确认；在协调稳定窗口
明确确认同一11路径后Scope28、session current、participation28 current、findings=[]、
local_work_allowed=true、review_ready_blocked=false；HEAD9da6934，integration
`90695dd0c9178297b1e85a79381c3754defb5b67`。没有重建session或确认Unknown。

本轮串行实际执行，均取得进程exit0：

- `python -m unittest tests.test_execution_planning.NativeExecutionPreflightTests.test_actual_allowed_binding_is_refused_after_a_peer_claims_the_same_path -v`
  — 1/1 PASS，24.601s。修正版夹具与硬冲突早拒绝在真实原生门下完成
  checked-within-scope→needs-review；初始累计318、完整累计466子进程，未触500全程上限。
  拒绝明确native_checks_complete=false、dispatch_performed=false，目标session bytes不变。
- `python -m unittest tests.test_workstream_resumption.NativeResumptionTests.test_new_environment_preserves_identity_and_enters_real_planning -v`
  — 1/1 PASS，36.137s。本次确实运行删除自动L2、增加回执worktree ID/branch/binding后缀及
  manifest复核后的最终产品版本，不复用旧108.800s PASS冒充覆盖。
  restore ready累计245、重建host后replay ready累计368、同身份planning reuse累计420子进程；
  600上限仅覆盖恢复/重放/规划阶段，不含前置准备和末端保全reader，不能称全程420。
  尾部单registration、active/released/active绑定链、保全与交付bytes不变、重建host不重复create均通过。
- `python -m unittest tests.test_workstream_resumption.ResumptionRefusalTests tests.test_execution_planning.ExecutionPlanningTests tests.test_coordination_transport -v`
  — 25/25 PASS，1.373s。仅必要拒绝/投影/CLI及真实pending writer轻量回归；
  操作阶段禁止子进程，既有FixtureRun准备允许Git，不将整条命令称Git0。

提交前10个受影响Python文件AST解析通过（不导入模块、不创建子进程），
`git diff --check`通过。测试后的唯一测试文件变化是修正模块说明文字，未改变测试逻辑；
产品代码在上述正向验证后未修改。

本线交付：受控host组合真实Core新环境创建、fresh Scope/attach/route与v2 binding CAS；
保留身份/成果查询与exact预演，失败保全及幂等重放；共享来源有界规划、相关版本复核、
派发前原生拒绝与原正式pending意图对账。复用、等待依赖、缺失输入条件式、派发前冲突及
恢复同身份规划均有分层证据；单元输入不冒充真实所有来源的端到端覆盖。

保留边界：默认CLI execute无宿主仍unsupported，真实Codex restore/launch未实现；
host按身份串行及durable intent/outcome为受信embedding责任，临时host不是生产宿主。
legacy-only迁移未做；消费者完整性Unknown；投影缓存不减少共享来源/Git重新读取。
总CLI __main__接线和State/DEVLOG/全局入口由中央负责，本线不修改。
未做全项目/旧矩阵、跨平台/exact-SHA发布验证、真实任务/授权/清理、服务或模型调用。
本地普通候选供中央审阅，不称冻结、main、生产启用或发布；内存调查不在本次结论内。

## 2026-09-09 恢复实施：E源码与有界验证

沿用基础author `755adb628e908cab9bcbb04eb00027a9a95cce90`、独立推进修订
`9da6934b5e6f22fc322bc1649a97c11e0a736d43` 与D合法新环境组合补充
`a438437e7c9aecdbb8bff98e7ac2fe18d6d708bb`，仍为原11路径。
下方“旧closed不能attach”的接口调查仅为历史停点，已由新目录/new created session组合澄清，
不再作为等待设计的当前阻塞。内存调查配合已结束，不表示排除其缺陷或证明内存问题解决。

Worktree现有E模块实际接入共享`collect_project_planning_context`，提供有界身份/依赖投影、
相关来源fingerprint缓存、原生派发前只读复核和通过原`record_operation`重放已有pending意图；
control_snapshot/coordination_transport/coordination CLI已接线。仅投影缓存复用，
每次仍重新读取共享来源；没有声称减少源读取/Git调用。缺失相关身份、来源冲突、
未确认native依赖保持条件式；legacy空历史不等同读取失败，participation的read-only状态按真实接口处理。
消费者完整性Unknown，无自动派发/批准或新真相库。重复pending请求、布尔revision、
非字符串幂等键和重复CLI JSON键拒绝；CLI在恢复context前先检查输入。

实际定向命令及结果：

- `python -m unittest tests.test_execution_planning.ExecutionPlanningTests -v` 首轮8项中5 PASS/3 FAIL，
  原因是测试把已有隔离夹具的Git初始化一并禁用，未进入重放逻辑；未将失败隐藏或算产品通过。
  修正为允许夹具准备、正式操作阶段继续禁止子进程后8/8 PASS（1.163s）。
  加入缺失依赖/未确认关系和严格重放参数检查后9/9 PASS（1.313s）。
- `python -m unittest tests.test_execution_planning tests.test_coordination_transport -v`：12/12 PASS（1.433s）。
  规划和冲突用例为单元/接线证据，未mock原生门来宣称实际准入成功；pending重放调用真实
  IsolatedOperationHost、正式writer与cursor，fixture prepare使用Git，重放阶段无子进程。
- `python -m unittest tests.test_control_snapshot.PlanningSnapshotSourceTests -v`：首轮FAIL（13.954s），
  实际新登记身份无当前执行观察，原“reuse”预期不成立。保留产品条件式拒绝，修正预期后
  1/1 PASS（12.936s）。临时Git内提交Plan、原生v2登记、真实全部source readers到snapshot wrapper，
  三次读取捕获117个子进程（不含夹具准备），160上限；私有记录前后逐文件bytes不变，缓存fingerprint复用。
  此为真实来源/缺失观察的负向闭环，不能冒充实际派发前冲突或可写准入的正向闭环。

当时剩余（最终定向结果见上节）：D合法新环境host组合/保全恢复及绑定CAS的原生验证；E真实可行→冲突的完整原生
闭环、D恢复同身份进入规划；候选提交与中央审阅。当前仅Worktree实现，不是D/E完整交付、
冻结、真实宿主支持或发布。未运行全suite、模型、服务或真实项目操作。

### D新环境组合源码及拒绝边界（同日续接）

定向currentness维护后本任务Scope25、participation24、HEAD仍9da6934，integration03bf761；
当次fresh findings=[]、local_work_allowed=true、review_ready_blocked=false，原11路径/lifecycle/6条finding历史保持。
Graph一次fresh通过后稳定窗口已释放。此为当时准入证据，不声明后续编辑永远current。

D新增`create_resumption_environment`供显式受控host在持久intent与按身份串行边界内调用；
重建exact预演、拒绝现存目标/未知live session/同身份未结束位置，要求配置integration exact等于
显式recovery-baseline且包含authority和保留HEAD；通过原`create_worktree`初始化新created session，
再声明participation，绝不覆盖旧closed session。CLI preview新增必需recovery-baseline/branch；
CLI execute仍无host/unsupported。当前要求已有可读v2登记，legacy-only迁移不偷偷完成。

execute以确认的精确新Scope走原生门、attach/route、
更新自身participation并按history-v2 CAS追加旧binding released/new binding active；
幂等重放只接受本次exact预演对应的binding后缀，不接受其它身份/结果漂移。host持久化与
按身份串行仍是显式embedding协议责任，不声称安装的Codex支持restore或自动恢复。

`python -m unittest tests.test_workstream_resumption.ResumptionRefusalTests -v`：新增篡改创建拒绝、
binding后缀校验及真实严格schema检查后11/11 PASS（0.033s）；加入真实临时host intent/lock
中断保全、重建host对象不重复create后12/12 PASS（0.048s），全程禁子进程，Git0。
该host测试用故障注入替代create，仅证明持久未知意图不重试，不是原生恢复成功。
追加E末端binding漂移/原生进程超时处理后，
`python -m unittest tests.test_execution_planning.ExecutionPlanningTests.test_native_conflict_before_dispatch_is_not_hidden_by_cached_planning -v`
1/1 PASS（0.002s），仍为负向单元证据。

真实临时原生测试`NativeResumptionTests.test_new_environment_preserves_identity_and_enters_real_planning`
已在Scope26/participation26、integration dad21b4那次fresh通过并由协调台释放稳定窗口后运行：
`python -m unittest tests.test_workstream_resumption.NativeResumptionTests.test_new_environment_preserves_identity_and_enters_real_planning -v`
首轮FAIL（99.010s，进程exit1）。原生restore ready及重建host后replay ready、未重复create断言通过，
最终同身份进入规划却为conditional/task-observation-stale。尾部完整保全/单一registration断言未执行到，
不能将该轮称完整成功；阶段计数未在失败前输出，实际Git总数Unknown，未触发600恢复阶段上限。

静态定位：原`create_worktree`默认新session evidence_freshness=unknown，原Scope刷新与attach
保留该字段，共享Graph正确投影Unknown。D仅在exact恢复基线与fresh Scope已检查通过后调用公开
`transition_workstream_session`，同一新session/同lifecycle记录current观察；不改旧closed记录、
不mock原生门、不硬改Graph状态或宣称验收完成。隔离测试补充全阶段环境屏蔽Git全局配置和阶段计数。
此修复后由协调台重新分配窗口，同一精确单项1/1 PASS（108.800s，进程exit0）。
恢复ready时累计245、重建host后的显式重放ready时368、同身份规划reuse时420子进程，
计数不含前置夹具准备，未触600恢复阶段上限。保全记录逐值不变、交付文件bytes不变、
原目录已回收、registration恰好1个、binding序列active/released/active等尾部断言均通过。
测试退出即把窗口释放给Graph，没有再跑D同组。

**108.800s通过后的收紧未外推为同一受测版本**：静态审阅发现自动L2二次refresh存在
首查无findings、确认时新增Unknown的竞态风险，故删除该自动确认分支；需要额外确认就返回
native-scope-admission-required，不替宿主确认。补充负向单元明确只refresh一次、不得attach。
另加入host回执worktree ID/branch与实际目标比对、本次binding后缀实际位置比对、attach前manifest复核。
`python -m unittest tests.test_workstream_resumption.ResumptionRefusalTests -v`：前项收紧后13/13 PASS（0.045s），
后续exact环境比对收紧后13/13 PASS（0.044s），Git0；该负向补充不冒充最终版本原生正向重跑。
最终exact-SHA/跨平台/真实宿主验证未做，按协调要求不重复未变D组。

E原生可行→实际peer相同路径冲突的单项
`NativeExecutionPreflightTests.test_actual_allowed_binding_is_refused_after_a_peer_claims_the_same_path`
首轮按协调窗口运行：
`python -m unittest tests.test_execution_planning.NativeExecutionPreflightTests.test_actual_allowed_binding_is_refused_after_a_peer_claims_the_same_path -v`
FAIL（87.113s，exit1）。初始真实preflight checked-within-scope通过（累计344子进程）；
第二次peer overlap检查触500全程上限，第501次在创建前拒绝，冲突断言尚未完成。
不是产品放行冲突，不计原生闭环通过；窗口已即时释放。

未提高或拆分预算：E夹具改为标准临时linked目录加原公开write_workstream_session登记新目录，
不重验D负责的create orchestration，所有Scope/participation/attach/实际preflight仍为原接口。
产品对已观察到的硬冲突直接拒绝并明确native_checks_complete=false，停止后续无助于放行的
依赖/末端读取，而非跳过门后称ready。相关负向/CLI命令
`python -m unittest tests.test_execution_planning.ExecutionPlanningTests.test_native_conflict_before_dispatch_is_not_hidden_by_cached_planning tests.test_coordination_transport -v`
4/4 PASS（0.015s），Git0。已修正单项重新申请500全程上限窗口，尚未运行；没有mock原生门为allow或扩大旧矩阵。
测试中的临时目录回收只是fixture刺激，不冒充Maintenance/原生Codex清理回执。

## 历史：2026-09-09 原6178实施中的精确接口阻塞

已在原分支快进导入exact author `755adb628e908cab9bcbb04eb00027a9a95cce90`；11路径Scope22登记后发现两项participation Unknown。协调修复对应来源后fresh findings=[]，仅确认该作者允许的L2范围，Scope23 `local_work_allowed=true`、`review_ready_blocked=false`；integration为`69133b57f5bddac855ebd6744dfd218e04b24f72`，本任务participation22。不是因测试窗口或宿主命令不可执行而暂停。

Worktree-only未提交`workstream_resumption.py`已包含持久身份/保全查询、exact预演及受控宿主结果接线骨架；后续补充CLI查询/预演/明确unsupported返回与轻量拒绝检查，仍无可交付Candidate，不能称D完成，也未开始E/Q4。没有真实环境恢复、旧session重写或服务启动。

D必需的正常接续被现有只读接口交集阻断：

- `schema/workstream-preservation-v1.json`的snapshot.lifecycle_phase只允许integrated/closed。
- `collaboration.py`的`_LIFECYCLE_TRANSITIONS`中integrated只能到closed，closed无后继；`transition_workstream_session`强制该表。
- 同模块`attach_platform_session`拒绝integrated/closed session；恢复旧session后不能直接attach。
- `task_operations.py`的reopen只更新包级closed_coverage/closed/history，不执行原生session恢复；不能把包级重开回执当原生写入准入。
- Codex adapter manifest只有attach=true、launch/rebind=false，且没有可复用的restore执行入口。受控fixture adapter可以模拟环境恢复，但不能靠mock native gate为allow或直接把closed session改成implementing来证明闭环。

需中央明确并提供最小受支持接口：以同一Workstream ID、exact保全引用、显式当前接续授权和新执行绑定建立fresh原生session（保留旧关闭记录，旧Scope/批准不复活），然后走现有Scope/绑定门；或者指出已有等价入口及其合法调用序列。当前11路径不允许改collaboration/maintenance/schema，未自行扩写或新增ADR。已完成的查询/预演骨架保留，重Git窗口释放。失败与成功恢复及幂等验收仍Pending。

### 不依赖新原生入口的进展

新增CLI模块`project_orrery_cli.resumption`提供query、preview、execute；总`__main__`仍由中央接线。预演必须显式给出保全hash、当前authority SHA、精确写集与目标，CLI不会从JSON导入宿主代码或自动创建环境；缺少受支持宿主时execute返回unsupported/非零退出，不冒充成功。输入上限64KiB，拒绝重复JSON键。保全/身份/交付引用只通过既有reader取得。

实际命令`python -m unittest tests.test_workstream_resumption.ResumptionRefusalTests -v`首轮7/7 PASS，0.023s；进程内mock禁止`subprocess.Popen`，Git/宿主调用0。仅验证CLI reader路由、拒绝篡改预演/来源漂移、默认unsupported、未知回执不重试、超时保留引用及有界输入，不把mock reader或host当真实原生正向证据。追加`python -m unittest tests.test_workstream_resumption.ResumptionRefusalTests.test_preview_rejects_scope_patterns_before_any_git_read -v`，1/1 PASS，0.003s；拒绝路径穿越、glob、控制字符、字符串冒充路径数组与空写集。两轮不是整套原生验证；`git diff --check`通过。成功回收→同身份fresh接续、真实保全reader闭环、宿主适配/跨平台仍Pending；旧权限未复活。

Plan: [债务收口](../implementation/plans/2026-09-08-debt-closeout.md)。已有B/Q2/K3成果与D/E余项分开，不以真实启用未做否定已有交付。D验回收后同身份、成果引用与受控接续/拒绝旧权限；E/Q4验真实共享输入、四类安排、相关漂移复核和漏登记安全补齐。仅临时项目与有界模块验证，无真实删除/派发/模型/发布。
