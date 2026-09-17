# 验收责任与独立读源：实现契约

Status: Approved implementation design under ADR-0060/0061; not implemented
Date: 2026-09-16
Decisions: [0060](../decisions/0060-explicit-multi-package-read-sources.md)、[0061](../decisions/0061-explicit-acceptance-responsibility-and-closeout.md)

## 1. 责任与证据

### 2026-09-17 中央/Solo责任及旧Q4显式迁移（ADR0062）

本节修订下文“原requires_review一概独立生效”的任务收尾限制，仅限具有显式迁移授权的精确旧目标；未配置迁移的旧记录和原生源码审阅/整合门保持。程序必须先区分中央技术决策与执行者代录：由可信独立作者源指定项目内具体中央会话/验收者及适用范围，代录只能消费冻结的精确决策证据，不能因member相同或标题含中央就获得验收权。Solo明确绑定当前授权会话，记录self-review，不填human或independent。

历史目标须使用当前真实Scope/身份准入，另以签名归档和完成bind receipt核精确旧binding、delivery/version及原requirements。原binding和required scopes/input refs/requires_review不改写；新增技术输入独立列白名单和摘要，不能因加证据改变旧requirements。明确迁移记录关联原要求、ADR0062批准来源、替代的技术验收条件及实际复核时间；只对该目标的task close使用新条件，不生成虚假的native technical-review事件。

用户体验范围仍需真实反馈。新责任/旧目标/迁移批准任一缺失、身份不匹配、归档损坏、未完成bind、仍适用于当前覆盖且未按既有规则明确解除或替代的原否决、条件未满足均拒绝；当前授权可撤销，旧凭据不复活。不得全局删除native-review检查或把新建binding当旧补登。Graph须能区分中央技术验收、Solo自验与用户接受，颜色规则不扩展。资源字段/公共inspect与正常写入口先经有界蓝图冻结，再由中央bootstrap；不另建权限服务或通用角色系统。

独立作者grant的acceptance_policy精确绑定Plan/anchor/完整required scopes。每scope恰有一条responsibility=technical/user/both；technical配置含assessor_refs、condition_ids和evidence_modes（author-verified-input/native-review），user责任的technical为null。质量检查是该结果的conditions，不另拆需用户再验收的产品。policy摘要计算规范化内容但排除自身sha256，全部原scope恰覆盖，不允许多余或缺失。

delivery validation、technical acceptance和user feedback三轴独立。技术assessment绑定binding_ref、delivery_ref、version、scope_ref、policy_sha256及condition_id；保留assessment_id、assessor_ref、passed/failed/revoked、evidence_refs(ref+sha256)和精确supersedes。author-verified-input必须吻合独立作者冻结的input_source_refs及内容/摘要，native-review必须核真实review mapping，不由请求内自述passed授予权力。反馈继续ADR0051原格式，不将技术结果写入human accepted。

新bind使用catalog_version=2及完整policy。旧bind不重写，通过显式acceptance-policy操作绑定previous_policy_sha256、policy_sha256、requirements_sha256、reason_ref；政策从已核当前作者grant取，payload不传自由规则。保持原required scopes/input refs/native review门一致及双CAS。旧无配置返回legacy-unconfigured，历史close保留，新completed-close不得自动采用技术默认。

技术证据新增technical-acceptance事件及verified-local-record source；全局账本CAS/幂等/签名/撤销保持，未显式替代的矛盾结果为conflict，跨版本/政策不沿用。

## 2. completed-close

### 2026-09-17 ADR0062字段冻结：历史目标、决策与代录

沿现有authorization-v2/source-v2增加可选对象，旧省略路径行为不变；不新增事件种类，不改task-operation-v2。资源使用strict object、现有token/40或64位版本/64位摘要限制，所有引用非空且至多512字符。跨字段和权限条件由Core核验，schema通过不等于授权。

- grant.historical_binding_target：必填binding_ref、binding_sha256、bind_operation_id、bind_revision、bind_event_sha256、bind_receipt_sha256、source_context_ref、source_sha256、catalog_sha256、requirements_sha256、original_inputs、deliveries。original_inputs为完整原input_refs的{ref,sha256}数组（0–64）；deliveries为1–64个{operation_id,revision,event_sha256,receipt_sha256,delivery_ref,version,coverage_sha256}。引用唯一、事件/完成receipt/签名归档/项目root与store/issuer/member/host/同workstream须匹配；receipt摘要本身不是签名权威。历史模式不得bind/delivery，不能用当前Scope重建原binding。
- grant.technical_input_sources：{ref,sha256}数组，0–64，摘要按规范化JSON；历史目标模式须显式提供（可空），原input_source_refs仍保持原requirements含义。只授权technical-acceptance及其决策来源，不扩其他操作证据来源。
- acceptance_policy.technical_authority：authority_id、mode（central或solo）、assessor_ref、decision_host_ref、decision_session_ref、approval_ref、approval_sha。每技术scope的assessor_refs与授权一致。Solo必须匹配当前grant的member/host/非空platform_session_ref；central可由另一会话代录，但只消费独立作者冻结决策。同member、标题和Skill都不授中央权。
- acceptance_policy.task_review_migration：migration_id、historical_target_sha256、original_requirements_sha256、original_requires_review=true、replaces=generic-native-review-required、replacement=authorized-technical-acceptance、applies_to=completed-task-close、coverage、approval_ref、approval_sha。coverage沿原五字段，1–64条，必须完整匹配获准迁移的旧delivery/version/scopes；必须同时有technical_authority与历史目标。原requires_review保留，新条件仅用于明确迁移的任务close；用户范围、否决/返工/撤销和源码治理门不移除。
- technical_payload.decision_provenance：authority_id、mode、decision_host_ref、decision_session_ref、decided_at（RFC3339）、decision_source={ref,sha256}。有新technical_authority的policy要求该对象，旧policy省略兼容。payload.assessor_ref为决策者，source receipt.actor_ref仍为实际代录者；不得继续机械要求二者相等。只有显式Solo同会话可称self-review，central也不自动声称independent。

冻结决策JSON为完整payload移除decision_provenance.decision_source后的对象；每条依据和该决策文件均在technical_input_sources中逐项匹配。摘要顺序：不可变历史材料→target摘要→policy（排除自身sha256）→依据与决策JSON→decision_source/payload→grant/context/source/event。policy不含决策文件摘要，决策文件不含自身及未来grant/context/event摘要；approval_sha指已存在的批准提交，不制造自引用。来源标为independent-author-attested，不冒称Harness认证模型发言或账号。

公共只读inspect_historical_acceptance_target(project_root, *, binding_ref, delivery_refs, expected_cursor)及CLI historical-acceptance-inspect仅提取待批材料，返回status/reasons/cursor/historical_binding_target/material_sha256/original_requirements/current_acceptance_policy_sha256/coverage/blockers及writes_performed=false/execution_capability=false；无issuer创建、凭据签发或私密locator输出。写入复用prepare→acceptance-policy→source-record→technical-acceptance→close。新schema字段旧程序无法识别时必须失败关闭；旧记录不自动迁移。

三处task-close门（close_eligibility、_authorize_write、close reducer）共同消费同一精确迁移判定；不可只改展示。公共query保留原验收轴，新增technical的授权/模式/决策会话/实际时间、代录身份、决策ref/hash与信任类别，以及task_review_requirement（原要求、迁移ID/批准、原生满足或显式替代状态、coverage、拒绝原因）。close evidence_digest覆盖迁移和决策来源；新技术输入漂移/证据撤销不得继续宣称有效closure。Graph接线只消费经过Core核验的结果及当前范围证明，不把旧交付等价无条件升级为验收/收尾。

须完整当前delivery及完整coverage，每scope满足所配置责任；原requires_review仍独立生效；当前覆盖无未解决负反馈、返工、冲突或撤销，保全证据齐。close事件绑定policy摘要与验收证据摘要，写前再核作者/权限/CAS。历史返工按确切版本和明确替代消解，不能因数组有历史项永久阻断，也不能静默忽略负反馈。

close后新负反馈/撤销使closure_current=false并给原因，保留原close，不伪造用户reopen。图收拢另核consumer，不直接删除工作树。原acceptance.decision只保留用户反馈语义；新增逐coverage acceptance_state含responsibility、technical状态/缺条件/证据、user状态/反馈及总体satisfied/pending/conflict/revoked/legacy-unconfigured，close_eligibility由Core计算。

## 3. 旧Q4授权锚点保全

### 2026-09-17 当前包适用证明：与历史验收分开

真实Q4 fe5f480到9e73dea的旧delivery-equivalence仅因C Plan证据blob变化拒绝：aa4680b8442bc0eae3f17f85b665fc4f64daf6ad→c78f7ae3e5123421b3425100b02a2a76971f253c，是7d28907添加归一化头块，原正文保留。Q4自身Plan未变，package/输入定义/producer映射比较已通过。不得全局忽略这个变化，也不得仅靠文字“归一化”自动允许当前验收。

冻结task_review_migration可选scope_applicability_target：plan_id、package_id、workstream_id、registry_path、registry_revision、registry_sha256（解析registry JSON的canonical摘要，不含Markdown说明）、package_sha256（完整包定义）、input_requirements_sha256（按现有规则只排除observation）、producer_mappings_sha256（相关producer按package ID排序后的完整对象数组）、plan={path,anchor,bound_blob,current_blob}、input_evidence和reviewed_changes（各为{path,bound_blob,current_blob}数组，0–64）。必须完整枚举所有相关证据；reviewed_changes恰等于实际不同blob项，不通配、不漏列。Q4自身Plan bound/current blob仍须相等，当前registry/包/输入/映射须符合冻结摘要；不能借此承认新scope或新交付。

technical_payload可选scope_applicability={target_sha256,decision,reason,evidence_refs,supersedes}：decision为applicable/not-applicable/revoked，reason为1–512字符技术复核简述，不存聊天或凭据；evidence_refs沿{ref,sha256}1–32项并受technical_input_sources约束；supersedes沿{assessment_id,source_sha256}0–32项，只能明确替代同binding/policy/适用target的已有决定，不使用last-wins，也不替代独立技术条件。该对象进入冻结决策JSON及摘要，授权/决策人/时间复用technical_authority和decision_provenance。

Core保留_delivery_equivalence原语义，新增独立migration_applicability证明，只在旧目标签名/完成receipt、当前批准、完整中央适用决定与当前精确源均核实后matched；未知/冲突/撤销分别标明。该证明绑定migration/target/policy/coverage/assessment与决策ref/hash、当前registry/Plan/输入/producer/证据源、账本cursor；集合仍沿同snapshot_token、订阅版本/摘要与ledger配对。scope适用不等于技术passed或用户accepted，不向未来不同内容自动继承。

复用prepare/query_binding_plans公共opaque通道，不接受Graph自造证明。consumer仅在同证明成立时允许旧registry原绑定解释为当前包，仍核完整domain、全部相关绑定、无pending、current_closure、原生消费者veto及Plan/输入来源。Graph新增精确迁移适用分支，保留旧registry/Scope身份并展示实际Core结论；普通equivalent-delivery仍剥离acceptance/close。证明无效时保留历史详情，不变绿、不收起。没有新增endpoint/schema文件/事件种类，HTTP不得启动Git。

公共输出字段冻结：bindings[binding_ref].migration_applicability含status（matched/unknown/conflict/revoked）、reasons、migration_id、historical_target_sha256、applicability_target_sha256、policy_sha256、coverage、assessment_id、decision_source_ref、decision_source_sha256、cursor、current_registry={plan_id,revision,path,blob,sha256,canonical_sha256}、plan={path,anchor,bound_blob,current_blob}、package_sha256、input_requirements_sha256、producer_mappings_sha256、input_evidence、reviewed_changes；末三权限提示固定acceptance_carried=false/execution_capability=false/consumer_status=unknown。current_registry.sha256为实际Markdown源字节摘要，canonical_sha256为解析JSON摘要，二者不混用。未知证明仍携身份/原因，不能以缺字段假matched。顶层既有Plan proof保留authority_sha/source_fingerprint/prepared_operation_cursor；consumer绑定返回实际采用的migration_applicability关联，Graph逐项核同target/policy/cursor与当前来源，不能只看status字符串。

旧默认订阅rev3/历史/选择/原grant和archive字节不改。新review策略白名单若需扩展，先部署支持reader，再在旧锚点有效时显式prepare/apply保全receipt，最后由中央CAS更新锚点。receipt绑定旧/新锚点完整hash和revision、相同project/anchor_id/author_ref/issuer/authorization_path、原白名单完整子集、精确保全source/context/catalog/grant及subscription摘要/绑定、独立作者授权commit/ref和幂等签名。

只允许核实过的白名单加法；禁止撤销复活、换issuer/root/store/author/授权路径、删除旧review路径、扩大旧grant/selection、恢复撤销context。集合/receipt不是新grant。新reader必须核当前锚点等于receipt目标且旧材料未被改，历史链最多16，不跨撤销。中断时不自动修复或重试；没有合法receipt的新锚点使旧源明确不可用。旧二进制在锚点变更后仍fail closed，必须先升级reader，不承诺旧程序无感。

## 4. 命名订阅与集合

### 2026-09-16 真实启用公共入口补齐

既有`prepare_authority_continuation`只发布保全receipt，不等于更新anchor。真实启用必须提供只读`inspect_authority_continuation`，按显式slot选择和新anchor文件核来源，返回独立作者批准所需精确旧/新hash、revision、preserved_sources及材料摘要；不要求先有该批准，不签发、创建issuer或写任何配置，不暴露locator/签名秘密。缺来源/撤销/非法白名单变化明确拒绝，不用私有字段拼接代替公共入口。

显式`apply_authority_continuation`接收exact receipt身份/摘要、author_sha、expected旧anchor hash/revision和新文件摘要；在同一受控锁内复核独立作者批准、已发布receipt、原来源未撤销、订阅及归档仍一致、严格白名单加法。原字节保全备份完成后才原子替换anchor，禁止改旧订阅/grant/archive/账本。重复相同已应用目标只读确认，不同目标/CAS漂移拒绝；部分失败返回indeterminate及可读回依据，不自动重试。CLI提供对应inspect/apply入口，apply必须明确，不把低层replace_fence当权限检查。隔离真实正例必须经过该公共链，不能直接覆写anchor后冒称启用流程通过。此为第3节已批准中央CAS步骤的实现补漏，不增加信任主体或权限。

旧SubscriptionReader(root)及无slot参数CLI保持原路径/行为；slot_id=None表示legacy默认引用，不复制覆盖。命名槽在独立read-sources-v1空间，严格token校验，不接受路径穿越；仍单grant/单包受控更新。集合成员钉slot_id/subscription_revision/sha256/binding_refs，配置变更显式CAS，不自动追随槽更新、不自动发现来源。

序列化约定：API slot_id=None对应集合成员slot_id="legacy-default"；该字符串只引用原默认订阅，不能创建命名槽，"default"也禁止作命名槽。服务无显式one-shot时仅检查已显式配置的固定集合ID "active"，不扫描发现其它集合；configure指定active即明确选用该集合，未配置则沿原默认，有配置但损坏/禁用/版本不支持则明确不可用，不隐式回退。其它集合ID只供显式CLI/API使用；公共Core选择器负责这一检查，Graph不自行猜私有路径。one-shot参数仍优先。

Core公共入口：enable/inspect/update/disable_subscription增加可选slot_id；configure_read_collection(root,collection_id,members,expected_revision,expected_sha256,idempotency_key,enabled)；inspect_read_collection；CollectionReader(root,id).query()/check_current()。另提供受支持逐源Plan证明与opaque ReadCollectionContext给consumer，不让Graph访问私有capability。所有writer拒绝该只读集合能力。

MAX_SOURCES=16，集合总binding不超过32，单槽原32限制保持。集合完整bundle总上限2MiB，超限明确不可用，不能截断后声称完整；公共事件可在已证实共同前缀时按id/hash去重。公共输出不含locator、签名秘密或本机绝对路径。公共类冻结为ReadSourceCollectionReader，refresh默认60秒合作式总预算，耗尽后保留未完成成员且后继公平续接；不因每轮从第一项开始饿死后源。HTTP复核共享最多8秒预算（低于现10秒fetch），不能用已证实不足的50ms，不能等待后台9秒query持有的成员锁或publication锁。合作式deadline不承诺能中断挂起OS调用；无无限线程或遗留任务，无跨请求TTL-ready。失败成员必须保留状态/原因，不能过滤成不存在。

公共refresh返回snapshot/currentness/plan_proofs/consumer_proof/budget_exhausted的同snapshot_token bundle；公共check_current、prepare/query_plan_proofs、prepare/query_consumer_proof不泄露内部能力。后台独立准备可做既有有界Git，HTTP方法不得做Git。每源证明配对订阅revision/hash、ledger/cursor和binding；token不一致不能贴旧证明。部署验收必须覆盖>50ms复核与>3s后台读取最终可达ready，不以短mock假证当前真实源。

作者authorization-v2额外可选read_authority_continuations列表精确绑定continuation_id、操作member/host、旧新锚点hash/revision及preserved_sources；这是显式保全批准，不从维护命令字符串授予。receipt引用该已核独立作者policy/commit。新增source-v2仅technical-acceptance，具体技术payload严格定义在该资源$defs；旧source类型仍用v1。所有语义等价、子集、hash计算及签名门由Core真实校验，schema结构通过不是权限通过。

集合输出schema_version1/kind=operation-read-collection，collection id/revision/hash，sources逐项slot版本/绑定/不可反解ledger_id/status/fresh/cursor/过滤snapshot/proof/reasons。单源失败仅降级对应包，集合partial。配置重复slot/binding直接拒绝，运行冲突不last-wins；公共事件只在id/hash一致时去重。

只有同ledger且全部相关源当前、完整前缀revision和hash一致，才给common_cursor与共同snapshot；否则保留各自cursor，不能取max/min拼造一致性。共同前缀仅eligible-for-domain-check；消费者none仍需原域/覆盖包含全部必要绑定，未订阅不等于无消费者。

集合选用由显式本机配置/CLI给collection_id，无集合沿原单包默认；明确选择却缺失/损坏时不能默默回退Q4并称完整。HTTP不启动Git或模型，health只读已发布观测。

## 5. 版本与上线顺序

### 公共Python接口与派生结果冻结

以下是已有决定的实现细节，不新增决定或权限。`ReadSourceCollectionReader(project_root, collection_id)`使用已冻结上限；`refresh(*, budget_ms=60000, prepare_plans=True, consumer_domain_path=None)`返回同token的bundle，`query(*, budget_ms=60000)`返回仅数据snapshot；`check_current(*, snapshot_token=None, budget_ms=8000)`无Git复核已发布快照。若指定token已失效，必须stale而非改验最新token却声称原请求有效。`prepare_plan_proofs(*, budget_ms=60000)`/`query_plan_proofs(*, snapshot_token=None, budget_ms=8000)`、`prepare_consumer_proof(domain_path, *, budget_ms=60000)`/`query_consumer_proof(*, snapshot_token=None, budget_ms=8000)`沿相同边界。refresh内部共用一个deadline，不累计多个60s；prepare可后台有界Git，query/check不做Git。`selected_read_collection_id(project_root)`仅返回已显式配置的active或None；明确存在但无效/禁用的active不伪装不存在或回退旧源。one-shot优先由调用者先选择。

bundle固定键为snapshot/currentness/plan_proofs/consumer_proof/budget_exhausted。snapshot含schema_version=1、kind=operation-read-collection、status(ready/partial/unavailable)、fresh、snapshot_token、collection{id,revision,sha256}、sources数组、consistency、snapshot（共同projection或null）、consumer_completeness、limits及只读能力声明。每source含slot_id、status、fresh、reasons、subscription{revision,sha256}、selection{binding_refs}、ledger_id、cursor、intent_revision、pending_operation_count、snapshot；失败项仍保留，未知值null，当前snapshot=null。consistency含status(common-prefix/independent/conflict)、ledger_id、common_cursor、reasons；不得制造min/max游标。

currentness含snapshot_token、status(ready/checking/stale/unavailable)、fresh、collection_current、sources[{slot_id,current,status,reasons}]及reasons。plan_proofs含snapshot_token、status、sources[{slot_id,subscription_revision,subscription_sha256,ledger_id,cursor,status,reasons,bindings}]；binding证明沿原query_binding_plans真实结果。consumer_proof沿原验证结果或null，不能由Graph拼JSON冒权限。

query_operations每package新增acceptance_state数组；每项coverage沿原五字段，policy为{policy_id,revision,sha256,authority_sha}或null，responsibility为technical/user/both或null；technical含status(passed/pending/failed/revoked/conflict/not-required/unconfigured)、assessment_refs、evidence_refs(ref+sha256)、missing_condition_ids；user含status(accepted/unverified/changes-requested/rejected/conflict/not-required)、feedback_refs、source_classes；总体status为satisfied/pending/conflict/revoked/legacy-unconfigured并带reasons。旧acceptance用户decision不变。package另有close_eligibility{eligible,reasons,policy_sha256,evidence_digest}和closure_current{status:none/valid/invalidated/unknown,close_operation_ref,reasons}。缺配置不会自动技术通过，负面用户证据不因not-required被吞掉。

中央bootstrap六个新增资源：task-operation-authorization-v2、task-operation-v2、task-operation-source-v2、read-subscription-slot-v1、read-source-collection-v1、read-authority-continuation-v1。旧strict资源不扩枚举；v2 catalog由新validator严格验证，context-v3形状保持，registry摘要覆盖新增内容；旧feedback/review/consumer-domain格式不改。

v2账本事件启用前先部署新reader；旧程序不识别v2必须unsupported，不能跳过事件假current。历史七条不改写。精确JSON字段/限制以中央bootstrap资源为准，代码实现不自行加字段。产品写面/测试分配在Plan，资源未提交前不产品写入。
