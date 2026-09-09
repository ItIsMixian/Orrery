# 自动记录链与包历史：Pending

2026-09-09后继：正式prepare显式组合本机sync已完成下述四路径本地候选验证，待中央审阅整合；无真实服务接线、权限签发或发布。

## 2026-09-09 prepare显式组合本机同步候选

### 中央审阅补验：真实成功签发与原reader

保留`47f1612aabeb8f6dabb6907c0e78d0af5028338b`，通过普通merge `6f84522b4ea620d5f39addf18e58ee0cfdd60ca9`
保全该候选与稳定中央`75c1825415cccee5fdc6889cb6b2d5a9c3f1e74e`双边历史。当前同一四路径授权，补写仅本Validation与新组合测试文件，产品实现不变。
首轮fresh遇中央集成ref变化，被actual identity CAS拒绝，未当产品缺陷；稳定后peer Unknown经owner公开维护解决，
合并后的实际fresh findings=[]、原范围L2本机明确确认、local_work_allowed=true，Scope37/expected23/participation40 current。

仅新增并执行：

`python -m unittest tests.test_operation_prepare_sync.NativeOperationPrepareSyncTests.test_valid_grant_sync_prepare_ready_and_original_reader -v`

结果：**1/1 PASS，35.288s，344/500总子进程**。分阶段fixture20、linked目标与独立作者grant10、公开原生准入135、实际sync+prepare179；原reader读取Git0。
复用真实LocalProject(admit=False)，在其独立临时clone内建单linked目标；临时独立作者分支提供有效grant，本机身份和Scope精确匹配。
公开原生准入后，实际sync_local_execution走already-current/no-op（确认不重复维护写入），实际prepare_operation_context签发ready/write context，
再由原resume_local_context及require_context读取，record与返回descriptor完全一致；执行权限仍为false，不把记录签发当产品执行授权。
未mock prepare、sync或原生门为ready；仅Popen计数与隔离Git环境，无全局配置/hooks/外部远端。临时issuer确实存在于临时Git-private根，随fixture正常清理。
此正例验证真实有效授权成功组合，不新增“脏态同步后成功签发”结论；维护发生后prepare拒绝的保全路径仍使用下方既有独立证据。
未重跑已通过拒绝原生或旧矩阵，500上限未提高，窗口结束即释放；未触用户grant/key/服务或发布。`git diff --check` PASS。

### 原候选实现与验证记录

权威/父基线：`478d9b3c5276609ee7042460ca708c1ca53168b6`，本Plan“后继：准备入口组合本机同步”。
原6178以公开append只新增原段缺失的CLI operations.py、新测试及本Validation，原20 expected/全部历史保留；
append与独立后继fresh均findings=[]，各自L2本机明确确认，最终Scope36、expected23、participation38 current、local_work_allowed=true。
未release或引入scope_release_history；实际产品仅CLI operations.py、Core execution_planning.py、新tests/test_operation_prepare_sync.py及本Validation。

`task-operations prepare --sync-native`是显式opt-in：Core从实际目标取得完整旧session版本、Scope revision及七字段actual identity，
调用既有sync_local_execution(apply=True)，只有status=synchronized且local_work_allowed=true才调用原prepare。
不接受调用者构造条件/owner/确认JSON；无自动L2确认或grant生成。默认prepare、普通record/query保持原路径。
opt-in拒绝非prepare、无显式project、read/history/context/fixture/request组合；缺policy/grant/actor/host必要输入在本机观察前拒绝。
实际已经current时同步不重复写入；prepare本身仍沿原签发语义，不声称连续prepare不会产生新的合法context。

输出保留完整native_sync回执（包括部分/未知及原续接条件），分别报告prepare_attempted/prepare_completed。
同步拒绝/未知不prepare，CLI非零；同步成功而prepare拒绝/异常不回滚维护、不伪造context，报告准备未确认完成。
原生调用异常不能推断未写：保守native_sync.status=indeterminate/writes_performed=null并保留采集的原条件，无自动重放。
prepare仍验证独立作者来源与既有精确grant；同步不是执行授权，未增加持久协议、后台事件或自动调度。

最短调用示例（替换为项目已有批准信息；本轮未对真实项目执行）：

```text
python -m project_orrery_cli task-operations prepare --sync-native --project "<项目路径>" --policy-path "docs/<已有授权文档>.md" --grant-id "<已有grant>" --actor-ref "<member>" --host-ref "<host>"
```

已有执行记录：

- `python -m unittest tests.test_operation_prepare_sync.OperationPrepareSyncTests -v`：首轮9项中8 PASS/1 ERROR，0.050s；原因是新增测试引用LocalExecutionSyncTests.identity而非其fixture.identity，已修测试引用，未放松产品门。
- `python -m unittest tests.test_operation_prepare_sync.OperationPrepareSyncTests tests.test_execution_planning.LocalExecutionSyncTests -v`：17/17 PASS，0.451s；补充默认bind不维护断言后同命令17/17 PASS，0.455s。纯fixture禁止Popen，Git0。
- 唯一原生：`python -m unittest tests.test_operation_prepare_sync.NativeOperationPrepareSyncTests.test_sync_then_real_prepare_refusal_keeps_native_maintenance -v`：1/1 PASS，34.319s，总子进程414/500；临时repo及单linked worktree，无全局Git配置/hooks/远端。
- `git diff --check`：PASS。

纯验证覆盖默认路径、参数拒绝、实际完整条件、调用顺序、部分/Unknown不prepare、写后异常保守回执、prepare失败维护保全、CLI退出码/不序列化opaque context，
并复用真实同步器与临时原生元数据验证already-current不重复Scope/participation写入。
最小原生组合先由真实同步器修复临时脏工作树的Scope/participation，再由真实prepare拒绝无授权的临时目标；检查维护仍在、无context/issuer key伪造。
原候选阶段成功签发路径尚未运行，纯测试ready回执来自受控替身；本次中央审阅补验的真实成功证据见上节，不将替身证据外推。
未重跑旧原生审阅、全矩阵或真实服务。
重Git窗口结束即释放。未操作真实grant/key/source/反馈/发布；opt-in不是无人干预自动化，跨存储原子事务/进程中断恢复也不在本次保证内。

Status: Isolated backend implemented and verified; frozen Candidate review and Graph/real-host integration pending

本机适配续段：中央813ca4d仅bootstrap authorization-v1/context-v2/source-v1及禁用示例，未运行资源测试/未生成真实签发密钥或grant；按local-operation-adapter Plan实际派发原6178。旧17方法/P1修正是隔离Host阶段证据，不覆盖新Local adapter、跨CLI恢复或Graph实际消费。

新增待验收：明确用户请求、精确close ID/revision/hash及覆盖子集的reopen，保留close历史；无反馈也可合法重开，但无授权/缺证据不能仅凭payload.reason重开。重复幂等、错误/被替代close、越界覆盖/版本漂移/部分重开冲突拒绝；不重置无关范围或工作树权限。

Date: 2026-09-08

Plan: [完整范围](../implementation/plans/2026-09-08-task-operation-recording.md)

- 单/多会话同入口；同Worker三包仅目标包变化，会话Stop不作交付。
- 部分交付/完整交付/必要技术审阅/明确代录接受分开；来源policy/receipt/hash缺失不升级，模糊反馈先澄清。
- 未定位拒绝不全链回退，定位后只影响明确包/输入，新版本不继承，沿用有证据。
- 每个持久断点、丢回执、CAS/幂等冲突、坏链/残锁、失效context、撤销、路径重定向；失败留成果且不偷锁。
- 普通登记/查询/图刷新Git0模型0；prepare核查单列，目标限定不全树status。
- 新操作→同源可见→明确包收尾→历史用途/交付/验收/连线可读；执行按下游消费者保留锚点，移除必要性后收拢；用户选中暂留。
- 不从registry删除冒充归档、不把底层任务历史测试当包历史闭环；旧事实Unknown不伪造。
- Graph继承用户当前禁测/先视觉阶段，先提供真实入口可看的版本；未授权前不运行UI测试。后端只隔离矩阵，不真实写入项目。

以下后端证据不替代 Graph、真实宿主、用户接受或发布验证；未开启真实代录或发布。

## 2026-09-08 后端实施与准入

原6178/task `01a0671b-3759-7d40-a9f1-0ef6231c2c4e`、W8.4身份/分支/模型续接。最初clean HEAD
`ff7b73b1a135f3487fbb9f96993ce1dfcbba4044`，读取 authority/resource
`c6f2e28ec7ce20616aa5b1bea88149a351b14d9b` 的Design、十路径Plan、ADR0051和Pending。
正常双边历史merge为`76a946dc35f20926f430c5552678507032d5abf8`；唯一冲突是旧反馈Validation的
“待整合”状态与中央实际已整合回执，保留中央新状态及所有证据正文。

初次登记11/refresh12出现两条peer participation Unknown，按门停止；协调定向维护后实际fresh为
L0、local_work_allowed=true、review_ready_blocked=false、无活动finding，才首次产品写入。
随后消费reopen最小修订`6a25be625bd0d5dbe9a16b4f8e1f830b56250ddd`，dirty完整保留并正常merge为
`70071fd8180c73df0428fcd6d532c74c73eabe07`；scope13登记新增资源消费。peer再次Unknown时停止。
协调维护后一次fresh清除全部findings，剩余已授权范围的L2本地确认；正常确认前增加只读拒绝守卫，
若实际出现Unknown/Direct/L3即在确认前报错，不改检查结果。最终工具返回allowed=true、
local_work_allowed=true、review_ready_blocked=false、findings=[]，完成后续写入。没有确认Unknown或
禁用peer检查；没有修改peer产品/登记/服务。

## 冻结消费接口

实现文件为 Core `operation_context.py`、`task_operations.py`、受控适配的`feedback_coverage.py`，
独立CLI `operations.py`、两个新owner test、scenarios fixture及本Validation。原十路径中的
`workstream_history.py`与`tests/test_feedback_coverage.py`无需改动；旧history strict字段、Q2 writer、
schema/schema.py、CLI总入口和Graph保持本段只读。包历史以操作日志为源，不伪造底层任务闭合。

- `IsolatedOperationHost(catalog)`自行创建独立临时Git项目。catalog来自独立fixture harness，保存明确
  package binding/required scopes/review requirements/input refs与政策/执行者；不能接管任意真实目录。
- `prepare_operation_context(fixture=host, actor_ref=...)`单列有界定位检查，验证受支持host/actor与目录，
  保存正式context descriptor及原registry快照；返回模块登记的进程内opaque `OperationContext`。
  普通JSON、自行构造的同类对象、CLI context_ref均不签发权限。有效期、撤销、政策/registry改变、
  descriptor篡改、store/evidence重定向使使用失败关闭/needs-revalidation；普通路径不隐式跑Git。
- 共享入口`operations.execute(context, action, **arguments)`调用Core `record_operation`或`query_operations`。
  记录参数为workstream_id、kind、payload、idempotency_key、expected_revision、binding_ref；bind的
  binding_ref为空，由Core基于受控registry中的精确binding产生稳定引用。原Plan/package/registry revision、
  authority SHA/path/anchor、用途与scope版本全部保留。单会话/多Agent使用相同入口。
- `record_operation`支持bind、delivery、technical-review、feedback、rework、acceptance-carry-forward、
  close、reopen。strict shape读取正式两资源；额外语义检查覆盖实际交付版本/完整与剩余范围、必要独立
  review结果引用、代录actor/policy/source receipt/可定位明确用户依据与exact coverage hash。
  缺证据的反馈保持unverified；不从kind/boolean/reason或自由文本直接升级。
- 同一store全局revision/hash链与全局幂等锁：先发布稳定意图，固定反馈record幂等键调用原owner，最后
  发布绑定operation hash的回执。已落盘丢回执按原键返回/补齐，不重复写原feedback；pending意图挡住
  后续新请求。查询不补写，损坏/断链/中间回执缺口失败关闭，残锁不偷取，tmp不计成功。
- `query_operations(context, cursor=None, selected_packages=())`返回`packages/history/relations/events/cursor`
  与`pending_operations`。cursor是`{revision,event_sha256}`，只推进到已完成回执的持久前缀；
  `intent_revision`另列。pending修复后可通过同cursor重新取得完成结果；外来hash/超前cursor拒绝。
  每次查询均返回同源包投影，零Git/模型/写入，不依赖UI当前可见边或旧provider刷新。
- package投影包含稳定plan_id/package_id、registry_revision、authority_sha、binding_ref、操作revision、
  delivery、acceptance（含conflicted）、closed、closed_coverage、rework与来源。delivered/accepted
  不会自动closed。显式close记录用途/Plan exact版本、所有当时交付/反馈/验收和输入关系快照。
  registry移除后，经新prepare仍可从原签发快照和操作记录读回历史；不是删除registry冒充归档。
- `reopen`必须引用当前有效close的operation_id/revision/hash和非空coverage子集，并解析与政策/执行者、
  该close、coverage和reason绑定的独立明确请求。无需负面feedback。部分重开只移出对应closed_coverage，
  保留原close历史；错误/旧hash/已替代close、范围漂移、重叠冲突拒绝，同键重放幂等。反馈驱动rework
  仍单独要求明确负面反馈与定位输入，不伪装纯重开。
- 消费者判断遍历整个受支持registry的input refs，输出关系依据与consumer_status=present/none/unknown。
  显式active=false不保执行锚点，来源不全保Unknown及锚点；closed包无消费者且未选中时收拢，选中暂留。
  当前关系可失效，close时的历史关系快照不被当前问号改写。
- 原feedback只增加opaque操作上下文的零Git存储与来源/交付resolver；旧fixture行为兼容。投影来源为
  agent-transcribed，原feedback-v1持久source.kind仍是unverified-external，独立回执赋予受控fixture语义，
  不偷改旧schema。真实调用无受支持context仍拒绝。

## 有界验证

全部运行均在模块自有临时项目；无真实反馈/批准/close/remove、网络、服务、Graph/UI测试或全仓suite。
首次12/12 PASS（12.479秒）；原registry历史与跨Agent等受影响3/3 PASS（5.804秒）；反馈受控适配/
断点恢复及两个旧fixture边界4/4 PASS（7.734秒）。上下文/来源全局绑定加强后新owner受影响14/14
PASS（17.302秒）。消费reopen修订后只跑新增和受影响4/4 PASS（7.542秒）；补完整registry来源未知/
失效与反馈冲突后仅2/2 PASS（4.015秒）。共17个新owner方法；旧反馈只复用/运行两个实际受影响方法，
没有重跑原反馈或保全整组。各测试均有Ran/OK/exit 0；没有测试失败被隐藏或原样重试。

| 验证面 | 用例/证据 |
| --- | --- |
| 单/多Agent同入口、三包隔离、用途/版本/交付/验收/关系历史 | test_single_and_multi_agent_chain_has_zero_git_and_package_history |
| registry移除仍可读、全registry消费者/未知/失效 | test_registry_removal_preserves_package_history_and_global_consumers |
| 缺来源/技术review不升级close | test_unverified_source_and_missing_review_cannot_close |
| 新版本不继承、明确未变证据才沿用 | test_new_delivery_and_carry_forward_require_exact_evidence |
| 定位返工、重开保旧历史/其它包 | test_explicit_local_rework_reopens_without_erasing_close_history |
| actor伪造/缺来源回执 | test_missing_receipt_fields_and_actor_spoof_never_upgrade_feedback |
| 并列冲突、跨包coverage拒绝 | test_feedback_conflicts_remain_visible_and_do_not_target_other_packages |
| CAS/幂等/cursor/Stop不是operation | test_cas_idempotency_cursor_and_unknown_kind_reject_without_side_effects |
| intent/feedback owner/receipt各发布后丢回执 | test_each_publication_boundary_recovers_same_intent_and_child |
| fsync失败/残锁不偷取 | test_prepublication_failure_pending_and_stale_lock_fail_closed |
| strict schema/坏链 | test_corrupt_chain_schema_and_unsafe_store_rejected |
| 明确无反馈部分reopen、错误/旧close与冲突 | test_explicit_partial_reopen_without_feedback_preserves_other_scope_and_history |
| pending不提前推进完成cursor | test_pending_intent_does_not_advance_completed_cursor |
| prepare单列一次Git、普通路径Git调用拦截、JSON不授权 | test_prepare_is_separate_and_serialized_or_fake_context_has_no_power |
| 撤销/registry/policy/descriptor/locator失效 | test_revocation_registry_policy_and_descriptor_tamper_invalidate |
| 过期与模拟reparse、零Git失效返回 | test_expiry_and_reparse_boundary_need_revalidation_without_git |
| 政策成员/真实CLI无适配拒绝 | test_policy_identity_and_cli_fail_closed_without_host_adapter |

普通操作及查询测试把subprocess.run替换为失败断言；prepare单列实测一次调用。六个受影响Python文件
py_compile PASS，git diff --check与git diff --cached --check PASS。最终staged为上述8个文件，均在授权十路径内。

## 尚未验证/支持的边界

### 2026-09-08 普通复审修正：当前写入授权与历史权限分离

中央对`9c13524e36f273d532fa5bb89cf019f1da6428fc`复现P1：新context的registry已移除包A，仍可凭
旧binding写新delivery。原候选因此尚未复审通过。原issuance快照应只支持历史读取，不能延续写权限。

修复在原十路径/authority内：新增操作意图发布前、未完成步骤恢复前、最终回执发布前核对当前有效context
的exact workstream/package/binding/scope及全部原requirements，操作政策也必须仍匹配。包移除、权限
收窄、scope/authority变化或重绑定均拒绝。受控feedback owner的直接入口同样逐coverage核对当前授权，
不能绕过操作层。查询和已完整落盘结果的幂等回读不要求恢复旧包写权限；反馈executor检查只约束真正的新写
或未完成步骤，允许新合法只读context读回另一个执行者已完成的原结果。

恢复边界：仅有intent或已成功feedback owner但尚无完整回执时，恢复仍会执行新持久步骤，必须有当前精确
授权。授权不足保持pending，已写入的owner记录原样保留；恢复相同授权后只补未完成步骤。完整回执已存在时
只验证并返回原结果，不再次调用owner或发布回执。原registry快照、原close历史和只读查询保持可用。

新增定向用例：test_current_registry_grants_gate_new_writes_but_preserve_historical_reads（6种变更）、
test_pending_owner_and_receipt_steps_require_current_grants（intent后与owner后两断点）、
test_completed_feedback_can_be_replayed_read_only_after_grant_removal（含直接owner绕过拒绝）。
与受影响test_each_publication_boundary_recovers_same_intent_and_child、
test_single_and_multi_agent_chain_has_zero_git_and_package_history合计5/5 PASS（16.854秒）。
未重跑原完整矩阵。修复前HEAD为上述候选且clean；本次仅修改task_operations.py、feedback_coverage.py、
test_task_operations.py和本Validation，正式资源未变。修复候选exact SHA由Git提交及中央回执关联。

### 未支持的真实运行范围

本候选是**隔离后端**：真实项目/宿主/Scope/source的prepare适配尚不存在；跨进程descriptor恢复明确
needs-revalidation，真实CLI prepare为unsupported，其余命令不签发能力。fixture政策/来源由独立测试
host提供，不代表真实授权或宿主认证。真实Graph必须先取得受支持只读context/adapter，再按冻结接口
接线；本候选不是完整自动记录链上线，未执行真实图刷新、工作树移除后恢复、跨机器或掉电可靠性验收。

原registry快照和包历史在Git-private store中持久保留；跨进程签发/撤销来源重新验证仍须真实adapter，
不能把fixture进程内来源登记当永久认证。当前consumer完整性仅指受支持registry；外部未接入关联保持
Unknown，不能据此宣布真实全图无消费者。Graph消费/视觉验收/真实历史整链由中央及原Graph阶段接续。
没有关闭/回收原任务或工作树，没有修改资源、权限、根入口或发布；旧候选和两份stash保留。

## 2026-09-08 本机适配工作树阶段记录（未冻结）

Authority：813ca4dd8a06a2c6f36411edd4508998152ab279；随后导入审阅策略补充
391d287ff09e38154f09970f20605d651d3c18ef。导入补充时两个peer Unknown导致确认前停止；
协调台修复后一次fresh准入返回local_work_allowed=true、review_ready_blocked=false、findings=[]，
继续原12路径。该阶段为未提交工作树实现，不替换上方隔离候选及历史验证。

已验证的临时本机路径：真实Local adapter读取临时项目作者grant、Plan用途、Scope和participation；
独立CLI进程依次prepare/bind/source-validation/delivery/授权代录/close/reopen/read-query。
没有使用IsolatedOperationHost替代本机链；普通子进程内拦截subprocess.run，调用即失败。
prepare成本单列且未精确计数；普通record/query/resume的Git0由拦截验证，不外推为所有平台或布局。

分阶段结果（仅对应执行时文件版本）：

- LocalIssuerTests两项PASS，0.226s：Windows原生DACL、32字节独占密钥、跨独立进程验签、篡改及替换拒绝。
- real_prepare_resume_bind_query_and_read_mode PASS，9.504s：真实准入/绑定、只读重放、新增来源使旧writer失效。
- independent_cli_complete_lifecycle_and_revoked_writer PASS，32.305s：五个操作完整落盘、close/reopen历史保留、
  授权撤销后的旧writer拒绝和已签发历史reader读取。该用例显式not-required，不冒充技术审阅映射通过。
- SourceEvidenceTests两项PASS，7.835s：持久收据/原时间幂等回读、收据与payload篡改、越权来源/错误head/
  越界coverage/伪造authorized声明拒绝、read context不可签发。
- pending-intent恢复与required空mapping/缺失策略两项PASS，24.542s：授权不足不补pending，恢复精确来源后仅补一次；
  required无证据仍要求审阅，缺失策略不降级免审。
- 旧隔离后端受影响8项PASS，6.887s：完整链、pending owner当前授权、撤销后只读重放、carry-forward以及原context四项。

后续改动仍须对应验证。当前原生required审阅的非循环作者版本定位问题已提交中央：原生freshness要求候选HEAD
不变，提交含candidate_head/content_hash的后置mapping不能直接推进该HEAD；不得绕过原生检查。该段尚非完整候选。
本机consumer查询仅覆盖当前grant，完整消费者保持Unknown。当前支持有界standalone Git布局，linked/bare/peer布局
明确拒绝；不冒充真实Graph已接通、工作树删除后任意定位或完整仓库支持。真实项目未创建issuer key或激活授权，
未启动Graph/端口、真实反馈、原生审阅决定、通知、收尾、删除、网络或发布。所有测试key仅在自动清理的临时项目。

本阶段后续定向验证：

- 跨进程完整链补入feedback owner发布后故障，下一进程query保持completed cursor、显式pending；
  相同请求恢复只补剩余回执，随后close/reopen正常。撤销后read context对feedback owner精确回读不创建锁。
  该受影响用例PASS，40.068s；未重跑无改动的两项issuer基础测试。
- 来源库增加独占writer lock和payload/receipt数量上限，保存原锁而不抢占；签发在持久收据前复核当前context。
  两项SourceEvidenceTests PASS，7.580s。
- 追加本机签名descriptor篡改、有效签名但过期、context撤销标记、store替换、peer布局新增，以及来源锁保留负例；
  对应两项定向测试PASS，8.421s。未授权actor提前失败且没有创建issuer目录。
- git diff --check PASS。以上仍非正式freeze、发布门或native required-review正向验收。

停止点：其余有界本机链已写入并取得上述分阶段证据；原生required-review正向映射仍待中央明确“不改变候选HEAD的
exact committed author revision”读取契约。版本循环最小反例已同时送协调台及唯一整合者；未自行新增特殊版本语义、
放松freshness、提交候选或调用真实审批。恢复时保留全部当前改动和旧Validation，读取中央exact补充后继续余下映射与验证。

## 2026-09-08 独立作者来源补齐与重启续接

本节更新上述工作树停止点，不改写历史测试证据。作者补充exact
`218f0af02c9c746565f73497dc1d4a88b5a43681`（ADR-0052、Design、Plan及中央anchor-v1/context-v3资源）
已正常导入，执行树HEAD为`66b8a2340e8893630d1a912ee225d0619f40d00a`。原12路径准入Scope 18；
后续仅维护integration-oid当前性，没有导入Graph产品或扩展写集。重启后原10dirty仍在；
本任务定向refresh返回L0/scope-unchanged、allowed=true、local_work_allowed=true、
review_ready_blocked=false、findings=[]。全局其他peer之间的提示不冒充本任务冲突，也未代其确认。

当前工作树实现：固定Git-common-private维护者锚与独立author ref；新Local签发context-v3，绑定
原Plan SHA以及单独的author_source；签名追加高水位拒绝已观察回退/分叉、低版本锚、同版本不同内容、
已签发历史丢失。expected author_sha只作断言，不选择来源；普通prepare不创建锚或默认作者ref。
grant/策略只读当前author commit的白名单regular blob，不改candidate/原生target。

原生required-review正例已不依赖版本循环：临时项目真实生成review-package和原生review-decision，
在独立作者分支提交精确包级映射，candidate/target保持不变；真实Local prepare、validation、delivery、
technical-review、授权代录、close，以及独立CLI只读query可串行执行。原生loader、freshness、Scope、
content hash、全部现行决定与期限检查保留，后续reject使旧writer失效、新prepare拒绝；历史reader保留当时闭合记录。

分阶段有界证据（只对应各次执行时工作树版本，不是immutable SHA/公开发布验收）：

- native required-review完整链、错hash/decision/head/coverage拒绝，加锚/来源回退与撤销矩阵，2项PASS，249.386s。
- descriptor签名/存储、旧v2兼容读取与失去高水位，以及source两项，合计3项PASS，33.880s。
- 签发尾部ref竞争、pending恢复、缺失策略/required空映射，3项PASS，62.316s。
- 历史query显式author_source/context_mode/historical-not-revalidated，1项PASS，26.277s。
- 独立CLI context-v3完整链（含owner已写但回执未写故障、下一进程pending查询与只补一次、
  close/reopen、撤销后历史读取、feedback owner只读回放不建锁），1项PASS，67.808s。
- 重启后修正最后新增竞态测试插入位置，补跑related-input竞争拒绝、ref布局/签发竞争拒绝、
  prepare/resume/bind/query/read三项，3/3 PASS，40.762s。暂停时中断的测试不计PASS。
- 最终签发前后检查下，native required-review完整正负链定向重跑1/1 PASS，101.591s；
  8个受影响Python文件内存compile PASS（未生成bytecode），git diff --check PASS。

签发前后比较相同的已定位输入集合，防止原生审阅/验证输入在检查与快照间变化后被签成当前。
普通resume/record/query只读固定文件hash及已知目录集合，不做全工作树递归或Git调用；上述普通路径
在实际执行子进程内部拦截subprocess.run，调用即失败。prepare允许必要定向Git，成本单列且未精确计数。
未重跑无变化的issuer基础测试或全部旧隔离矩阵，沿用上节分阶段证据，不作性能/掉电可靠性保证。

当前窄支持：standalone files-backend Git，或同一common dir下primary与一个具有双向gitdir/commondir
验证的linked candidate。author ref必须安全regular direct loose ref；symbolic、packed-only、reftable、
重定向、不明确布局及新增额外peer失败关闭。受控输入/目录/历史有数量与字节界限，超界需要重新验证或明确不支持。
旧v2仅保留兼容读，旧writer不自动升级；新reader可持有原签发历史，不因当前grant撤销恢复写权限。
read不补pending、不调用owner写步骤；完整精确回执可只读重放。消费者范围仍为bounded-grant-only，
未接入消费者Unknown；物理删除工作树后的任意定位恢复、跨机器、Linux真实运行与Graph体验没有据此通过。

真实项目仍default-off：未创建本项目锚/ref/grant/key，未执行真实反馈/审阅/close/reopen/remove、
通知、端口/UI、网络或发布。所有原生审阅、密钥和linked helper仅位于模块拥有的自动清理临时项目。
本分支只维护本Validation；State、DEVLOG与全局PROGRESS/HANDOFF交唯一整合者同步，原stash原样保留。

## 2026-09-08 候选复审：目录枚举超限早停

中央对`4ee6eba4e8afe8e534dba0f4c61aa65aa6fc2c2c`定向源码复审指出三处先全量枚举再检查上限：
`_layout`的peer列表、`_ContextArchive.store`的上下文目录、`authorize_feedback_append`的receipt glob。
该发现来自源码审阅，不能记作中央动态复现。本次沿原12路径普通修正，不增加作者修订或产品权限。
续接定向准入仍为L0/scope-unchanged、local_work_allowed=true、review_ready_blocked=false、findings=[]。

三处改用已有`_entries`受控scandir枚举，在发现首个超限项时抛needs-revalidation并关闭迭代器，
不先分配完整列表。standalone只允许空peer集合，linked最多一个正确peer；上下文目录保持第512项拒绝；
feedback来源目录在第257个总目录项拒绝，再筛选JSON收据，隐藏/未知/锁项不会通过文件名过滤逃过总量上限。

新增`DirectoryBoundTests`四项使用惰性模拟迭代器：一旦消费超过拒绝项就直接AssertionError，
同时核对实际消费数与scandir退出；无海量实际文件。覆盖空peer正常、linked单peer正常、额外peer早停、
context第512项早停且不publish、非JSON来源第257项早停且不load。测试中的codec/context替身只用于定位
枚举边界，不证明准入或授权。三处受影响Python文件内存compile与git diff --check PASS。

最终定向命令：`python -m unittest tests.test_local_operation_adapter.DirectoryBoundTests
tests.test_local_operation_adapter.LocalAdapterTests.test_independent_cli_complete_lifecycle_and_revoked_writer -v`
（同一命令行），5/5 PASS，44.037s。独立CLI真实Local完整链再次覆盖prepare/source/bind/delivery、
授权代录owner故障恢复、close/reopen、撤销与历史只读及普通路径Git0；未重跑全suite、native审阅完整链
或无变化issuer矩阵。前候选证据保留，不扩大消费者/多peer支持，不进行真实项目启用、服务或发布。

## 2026-09-08 来源收据库两处枚举遗漏修正

中央复核`266ff23e9dfb314e0830507c47f587daab3ac6f6`指出`_SourceArchive._store`的source根目录与
payload目录仍先`list(iterdir())`再判限。用户恢复正常工作后沿原author
`218f0af02c9c746565f73497dc1d4a88b5a43681`和12路径修正。恢复准入曾出现两个peer participation Unknown；
产品写入前停止，协调台机械修复后fresh findings为空，再按原范围完成L2确认，
local_work_allowed=true、review_ready_blocked=false、findings=[]，没有确认或豁免Unknown。

两处复用`_entries`：source根目录使用limit 256，在第257个总目录项拒绝，计入本次`.writer.lock`、
payloads目录及隐藏/未知项；payload目录使用limit 255，在第256项拒绝。原拒绝阈值未放宽，
幂等已存在收据/payload逻辑未重写。只修改来源模块、对应测试和本Validation。

定向执行下列三项（同一次`python -m unittest ... -v`）：

- `tests.test_operation_source_evidence.SourceEvidenceTests.test_source_root_stops_at_257th_total_entry_without_publish`
- `tests.test_operation_source_evidence.SourceEvidenceTests.test_payload_directory_stops_at_256th_entry_without_publish`
- `tests.test_operation_source_evidence.SourceEvidenceTests.test_signed_persistent_codec_stable_retry_and_tampering`

结果3/3 PASS，0.137s。新增两项使用惰性模拟目录项，消费超过拒绝项即AssertionError；核对精确消费数、
scandir退出、不调用publish和本次writer lock移除。只建少量临时目录，不生成海量文件；三项的受测存储
调用均拦截subprocess.run，不执行Git。既有codec回归继续验证签名、稳定重放、篡改拒绝及不抢占原锁。
两份受影响Python源码内存compile PASS，git diff --check PASS。

原12路径内定向检索iterdir/glob/scandir：产品相关枚举只剩`_entries`、task_operations._load和
feedback_coverage._read的迭代中限额实现，未发现其他先全量list(iterdir/glob)再判限的同类遗漏。
此结论不覆盖范围外模块或全仓库；不是进程对象/内存泄漏的复现或修复证明。没有重跑native审阅、
完整CLI链或全suite，也未改变消费者、多peer、真实项目启用、服务、删除或发布边界；旧证据与stash保留。

## 2026-09-08 有界多工作树续接：准入与当前性证据缺口

已读取并导入作者 `106816b0950e3516cf028c877773e5a9c115884b`，登记本段五个精确路径。
协调台修复 peer currentness 后，本方 fresh findings=[]，L2 confirmation 的 local_work_allowed=true、
review_ready_blocked=false，participation revision 11。没有豁免 Unknown，未运行本段测试。

源码核查发现普通路径失效范围需要明确：`collaboration.collect_scope_observation` 不只使用声明，
还读取实际 committed/staged/unstaged/untracked 路径；`inspect_worktree_overlap` 以这些 Scope 计算冲突。
`worktree_participation.inspect_participation_identity` 将事件中的 dirty_fingerprint 与调用方传入的
fresh identity 比较，本身不提供无 Git 的实时路径变更版本。peer 在未更新 session/participation 的情况下，
可以产生新的 unstaged/untracked 路径；这些文件变化也不保证改动 Git index、HEAD 或 ref。

因此只监视选中的私有记录，尚不足以证明普通写路径能发现所有未登记的实际 Scope 漂移。
本段同时禁止普通 Git/全树扫描/第二准入器，且要求无关 peer 源码变化不误失效；不能未经作者明确，
把“相关记录变化”自行解释成“只检测显式登记的 claims，实际路径漂移只在下一次 prepare 检测”。
已提交以上最小缺口与两种契约边界，等待作者明确；这不是原生接口普遍不可用的结论。
首次按旧 HANDOFF 中的中央 ID 发出后，当前任务元数据却将其标为辅助会话，另有不同 ID 的中央任务。
已转交既有执行协调台核实唯一整合者并路由，未据标题推定新的作者授权。

开始的布局/选择性快照草稿未接通完整 native 准入，已仅撤回本次自己的该文件改动，保留原有安全拒绝。
没有冻结多工作树候选、签发真实项目上下文或创建测试资产。当前仅本 Validation 新增上述事实；
前序候选和验证不重跑，未把多工作树支持或进程对象问题记为通过。

## 2026-09-08 ADR-0053：有界多工作树记录适配完成

本节覆盖上一节停止点。已完整读取并快进导入作者 `266c141976310440146872d38134b78693f86c82`：
ADR-0053、Design记录当前性边界、Plan七路径修订和中央Pending。作者同时在HANDOFF明确当前中央身份，
不再以旧标题/preview推断角色。七路径实际登记后，首次fresh因两个peer Unknown停止；协调台与Graph
自行维护完成后，fresh findings=[]，合法L2准入为local_work_allowed=true/review_ready_blocked=false，
Scope21、按实际前序事件CAS得到participation14。没有确认Unknown。随后响应Graph稳定窗口时，仅维护
本方实际dirty观测及participation15；范围、Scope、分类、claims、ack/history保持，未替代新的准入。

当前Worktree实现：

- files backend的常规primary加最多16个双向定位linked；第17个registry条目即拒绝。验证安全路径、
  commondir、reciprocal gitdir及根/目录身份；不忽略额外peer。裸库、自定义primary定位、重定向及
  非规范participation链定位不支持，不能外推为任意Git布局兼容。
- prepare调用实际native overlap/Scope/participation，拒绝Unknown、Direct/L3及既有审阅阻断；
  补查有显式session的primary，不能凭local-owner获得权限。native所需participation目录在进入其
  reader前按总256个目录/文件条目早停，支持canonical worktree-id链；这不是实时后台变更监测器。
- 签名快照采用metadata-recording-v1，分开保存有界成员/定位哨兵、当时的Scope观察、目标相关文件、
  活跃成员显式session/participation/claims和必要refs，以及选定native package/决定集合/target。
  不再递归整个refs/reviews保存快照；非成员独立participation历史正文不进入普通快照。
  新participation链定位仍是保守失效边界；选中链追加、成员变更要求prepare。
- 普通resume/record/source/query继续验证作者锚/ref/高水位、绑定/相关输入与账本安全，Git0/model0。
  不读peer源码内容；未登记源码变化不是“当前无冲突”的证据。prepare/query明确返回
  currentness_scope和source_write_authority=not-granted，execution_capability=false；旧fixture标legacy-isolated，
  历史read标historical-not-revalidated。新历史prepare也签入profile；旧无profile写context必须重准备，
  旧read只保持原窄布局，不能直接扩展到多peer。包记录close不关闭原生Workstream或删除工作树。

定向执行记录（每行均为同一次 `python -m unittest ... -v`，不含未执行用例）：

1. `tests.test_local_operation_adapter.DirectoryBoundTests` +
   `tests.test_task_operations.TaskOperationTests.test_query_never_grants_source_write_authority`：5/5 PASS，0.953s。
2. `tests.test_local_operation_adapter.MultiWorktreeTests.test_real_multiworktree_metadata_and_fresh_native_rejection` +
   `tests.test_local_operation_adapter.LocalAdapterTests.test_real_prepare_resume_bind_query_and_read_mode`：2/2 PASS，153.173s。
3. `tests.test_local_operation_adapter.DirectoryBoundTests.test_participation_preflight_stops_before_native_scan` +
   上述query声明用例：2/2 PASS，1.049s。
4. `tests.test_local_operation_adapter.LocalAdapterTests.test_native_required_review_from_independent_author_ref` +
   上述multiworktree用例（补入成员移除）：2/2 PASS，326.274s。
5. `tests.test_local_operation_adapter.MultiWorktreeTests.test_legacy_reader_requires_explicit_multiworktree_prepare` +
   上述query声明用例（补入prepare声明）：2/2 PASS，35.675s。

真实临时primary+3linked正例没有把native准入mock成allowed，覆盖实际prepare、bind/query、独立CLI进程resume，
普通路径拦截subprocess.run。无关peer新增未登记文件及独立review包不误失效；目标验证输入、peer session/
participation内容、错误双向定位和成员增删拒绝。随后新增与目标expected path重叠的真实untracked文件，
先因参与证据过期拒绝，再经原生peer登记仍被fresh overlap门拒绝，不复用旧无冲突结果。
受影响native链验证精确候选ref/target ref/package变化拒绝，以及实际后续reject决定阻断旧context；
原生required-review、完整包记录链、独立历史CLI与Git0成功。新增legacy测试用真实已签发历史记录，
证明旧read扩展布局须显式prepare，重准备后仍只有历史读取权限。

边界测试使用惰性模拟目录项检查精确早停及scandir关闭，不制造大量文件；这些替身仅测试枚举，
不冒充正向准入。此次仅Windows本机临时仓库证据，未运行全suite或未变来源全部矩阵，未进行新的进程采样。
上述PASS不证明进程对象或内存泄漏已经排除。真实项目锚/ref/grant/key、用户反馈、原生关闭/清理、
Graph消费/服务、模型、网络、push/main和发布均未启用；消费者仍bounded-grant-only/Unknown。
七路径允许范围内实际修改六文件，fixture JSON无需改动。全局State/DEVLOG/PROGRESS/HANDOFF由唯一整合者同步。
最终五份受影响Python源码内存compile PASS，git diff --check PASS；未生成编译产物作为发布资产。
