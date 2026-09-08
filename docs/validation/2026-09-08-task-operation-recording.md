# 自动记录链与包历史：Pending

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
