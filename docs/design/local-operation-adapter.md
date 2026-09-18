# 受控本机操作适配契约

Status: Approved

Date: 2026-09-08

依据：[ADR-0051](../decisions/0051-agent-transcribed-user-acceptance.md)、[操作记录Design](task-operation-recording.md)。本段不增加真人确认界面或远程权限。

## 授权来源

strict task-operation-authorization-v1注解由项目作者维护，policy标识/版本/active或revoked、project_ref、ADR精确引用和grants集合分别记录。每grant绑定执行者/member/host/workstream、可选platform_session、plan/package/registry、Plan SHA/path/anchor、Scope版本及required_scope_refs/review_policy/input_source_refs/permitted kinds。用途只从Plan读取。只看到task_ids或local-owner默认值不能构造grant，Worker无权自己改本项目作者授权。

未部署项目默认无active grant；本仓库初始示例为revoked且grants为空，不自动让Agent对真实任务写入。产品验证可在临时项目写正式格式的受控授权文档，并用真实Local adapter读取，不以IsolatedOperationHost替代本段。

## prepare与跨进程

### 2026-09-18 实施细化：已有交付后续记录

依据 [ADR-0064](../decisions/0064-existing-delivery-recording-admission.md)，仅已核实 historical_binding_target 且 permitted kinds 不含 bind/delivery 的 grant 使用记录专用准备路径。先验证独立作者与已有账本目标，不能凭未验证 grant 或客户端开关跳过准入。

保留目标身份/Scope授权匹配、原交付及来源撤销、显式 input_source_refs/technical_input_sources、选定 native review 输入和期限、签名/作者高水位/存储及 CAS。准备与写入均不依赖无关 peer 的参与链、HEAD、index 或无关项目目录成员。目标身份采用安全原生记录的稳定身份与授权 Scope 字段；普通 head/captured_at/运行观察更新不代表新授权。身份或授权 Scope 变化仍拒绝，不能冒称源码 current。

新交付仍完整 prepare。新路径签名快照明确独立 profile，旧快照检查保持原样。错误说明具体对象和需重新准备/补证据的动作；正常恢复不再次询问相同产品授权。

### 2026-09-18 已确认：按操作及实际关联范围核查

维护者明确同意：源码修改核相关文件/重叠写入者/接口；记录交付或验收核本任务授权、精确版本和证据、账本并发；整合核候选/目标分支及冲突；只读查询核读取权限与来源。中央修改无关交接文档或无关工作树状态陈旧，不应单独造成另一个任务记录失效；相关接口、授权撤销、绑定/证据或存储变化仍必须拒绝。

本目标沿ADR-0053的操作分离细化，不把未观察视为无冲突，不用TTL、mtime或缓存PASS替代当前性/撤销检查。跨会话消息、Scope观察版本和产品授权分别处理，不能把正常内部复核变成新的用户决定。

当前实现仍执行下文现有prepare准入门。本次仅确认目标；后续实现须明确列出保留、缩小或替换的检查及其真实依赖，尤其说明prepare目前完整核查与目标之间的差异，不能直接删除检查或声称已解耦。反例必须成对验证：无关变化不误阻塞，相关变化仍可靠拒绝；不新增常驻监视器或扩大执行权限。

prepare显式执行一次完整目标准入核对并复用结果，签发带mode/read-write、grant hash与相关输入指纹的context-v2。只有受支持本机adapter签发成功才可产生opaque上下文。descriptor不是权限，签名也不是永久权限。

采用每项目Git-common-private的本机issuer密钥（至少32随机字节、不可覆盖创建），HMAC-SHA256覆盖canonical descriptor除signature自身；context_sha256计算时同时排除自身和signature。issuer_key_id为公开不透明标识，不是密钥。密钥不进源码、日志、响应、文档或发布包，目录重定向和安全权限异常拒绝。它仅检验本机签发完整性，不宣称抵御同OS用户可读写全部文件的恶意进程，也不冒充宿主真人认证。临时项目使用隔离密钥，当前用户项目不生成或启用密钥。

resume只从受控项目位置取签发记录，验证签名/hash、mode、期限、撤销、grant当前revision/hash、目标绑定、session/参与记录和相关来源指纹、store实际身份。fingerprints指向命名安全相对文件及内容hash，不接受任意绝对路径；新路径/peer或存储格式无法安全覆盖则needs-revalidation。普通resume/record/query不能隐式调用Git；需要补证据时明确要求prepare，不仅凭TTL/mtime放行。read context不升级write，包退出后的历史读取与当前可写集合分离。

## 持久来源

task-operation-source-v1收据绑定source类型、source_ref、actor/policy/grant、payload_ref及payload_sha256、相关authority和时间，具备issuer签名。payload在受控证据库中有界保存，按具体delivery/validation/review/user-feedback/reopen/carry-forward类型语义验证；拒绝未知字段/路径及未经检查的声明。用户反馈只存规范化决定/覆盖和不透明原反馈引用，不收集完整聊天；标agent-transcribed，不把任意explicit/authorized布尔当授权。

receipts的record_sha256排除自身和signature；signature覆盖含record_sha256但不含signature的canonical对象。签发只由已有有效操作上下文允许的入口完成，受policy/kinds/exact范围约束，recorded_at与幂等请求稳定。原feedback-v1 source.kind不增human，真实信任由独立签发/范围验证产生。技术review依旧需既定有权review记录，不能用代录替代。

## 2026-09-08 补充：技术审阅策略的精确解析

本补充只具体化既定“独立审阅按任务要求”，不改变ADR-0051、原生审阅/合并门或授权代录边界。

`grant.review_policy_ref` 是项目内 `docs/` 下安全相对 Markdown 路径加 `#policy_id`，不是任意URI、角色名、布尔或特殊免审字符串。目标文件由项目作者维护，以 `<!-- orrery:task-operation-review-policy:v1 -->` 紧邻一个JSON代码块，其完整对象满足中央资源 `task-operation-review-policy-v1.json`。每文件一个对象；片段精确匹配policy_id。prepare从已提交作者版本核对；对象plan_id/package_id/plan_sha/plan_path/anchor必须与grant一致，策略文件路径/hash进入context相关指纹。路径、大小、重定向与版本校验沿受控来源规则，缺失/重复/冲突拒绝，不能降级为免审。作者只在临时项目建立验收策略，本项目不新增active grant。

- `mode: not-required` 是作者对该任务“不要求独立技术审阅”的显式表示，mappings必须为空；只免除这一项，不免必要自检、用户验收、Scope、发布或原生整合门。无策略与required下空mappings都不表示免审；单会话不必因此创建Reviewer任务。
- `mode: required` 要求覆盖既定范围的有效技术审阅。mappings可以暂空，表示证据尚未交付，不阻止登记绑定/交付；不得记为审阅通过或满足close条件。每项由作者精确映射delivery_ref、candidate_head、coverage到原生review_package_id/content_hash及decision_ids。映射只是范围依据，不是新的审阅决定。对象政策或映射变更必须显式prepare，旧context不持续生效。
- 当前支持的来源是既有原生review-package及其review-decision。prepare复用原生loader、freshness和既定decision-policy核查；必须核对workstream、Scope、candidate_head、package content hash和全部现行决定（不能只挑选approve而忽略后续拒绝/失效），不得由调用者的actor_capabilities或passed声明签发。交付head必须与映射和原生candidate_head完全一致；coverage必须是交付实际覆盖和任务既定范围的子集。缺少显式映射不能从changed_paths、同一Worker或整树PASS推导包级coverage。artifact-only交付或其他review来源尚无安全映射时明确unsupported，不伪造支持。
- source receipt的technical-review payload必须精确对应已核实映射，review_ref/review_sha256指向被核实原生review-package及内容hash，decision引用随受控证据保留。签发与消费均检查当前策略、来源和映射；独立审阅者等既定原生风险要求照常适用，Agent代录用户反馈不能替代原生Reviewer决定。
- 原生freshness核查可能调用Git，只在显式prepare计入成本。prepare固定相关来源的受控快照/指纹，包括决定集合的变化检测，后续resume/record/query仍Git0；不能有界确认集合或新决定/撤销/期限变化时返回needs-revalidation，不使用旧快照假装当前通过。本轮不修改review.py或原生决策API。历史查询可保留当时证据，但不恢复当前写权。

对应Pending：[审阅策略映射验证](../validation/2026-09-08-operation-review-policy.md)。

## 2026-09-08 修正：独立作者来源与版本循环

依据[ADR-0052](../decisions/0052-independent-operation-authority-source.md)。本节具体替代上文未指定的“已提交作者版本”来源及新Local context-v2签发；其他签发、审阅和授权边界保持。旧v1/v2仅保留兼容读取，不能自动升级写权；新Local签发使用中央context-v3资源。

### 唯一来源锚

- 固定位置为已核实Git common dir下 `orrery/operation-authority-anchor-v1.json`，满足中央task-operation-authority-anchor-v1资源。它不是工作树manifest的新字段，不修改collaboration配置契约。仅项目维护者的显式本机配置可建立/修订；普通prepare、record、grant和消息不能创建或改变它。测试仅在模块拥有的临时项目写入。实际项目缺失/撤销即unsupported，不自动生成默认ref或退回候选文档。
- 字段绑定anchor_id/revision/status/project_ref、author_ref、minimum_authority_sha、唯一authorization_path及review_policy_paths白名单。ID/版本相同内容不同视为冲突。所有路径是规范化docs相对Markdown文件，无空段、点段、反斜线、驱动器、URL、通配、symlink/reparse；ref须另经安全完整Git ref语义检查，schema正则不足以放行。资源/文档不得包含真实凭据或绝对本机路径。
- author_ref必须在同一仓库，且不同于当前candidate branch和原生review binding.target_ref；未建立review时也与已配置integration_ref区分。不能通过换工作树或改变原生target来满足此条件。只读prepare解析该ref当前commit；可选author_sha参数是expected值，不同即拒绝，不能覆盖锚。授权文档和review_policy对象只读该commit中白名单内regular blob，单文档256KiB、最多65份，拒绝重复键/注解及schema错误，不需要checkout。
- grant.plan_sha仍表示任务范围的exact Plan版本，不偷换为作者来源版本；核对Plan及其锚点沿既有逻辑。context-v3保留原authority_sha含义，新增author_source记录anchor_ref、anchor_id/revision、anchor_sha256、author_ref、author_sha。anchor hash采用原始文件字节SHA-256；整个descriptor仍按原规则hash/HMAC签发。来源快照绑定这些字段及实际blob内容hash，不以客户端传入JSON替代。

### 当前性、撤销与回退

- 首轮仅支持Git files ref backend下实际存在的安全regular loose直接ref；不支持symbolic author ref、packed-only、reftable、重定向目录或不明确的布局。prepare用有界Git核实common dir、ref解析值和commit，与直接文件读取值一致；发现ref仅在packed-refs不自行unpack或重写，返回unsupported/needs-revalidation。Git0是普通resume/record/query的要求，不是prepare豁免目标检查。
- prepare在既有受控私有存储中使用锁与issuer签名保存已观察到的锚版本/hash和最后接受的作者commit（高水位）；第一次核对当前commit是minimum_authority_sha或其后代，之后还必须是上次接受版本或其后代。低版本锚、同版本变内容、回退/分叉不能靠再次prepare洗白；不提供自动重置高水位、清空存储或改ref绕门入口。高水位与已存在context不一致/丢失时失败，不把已有存储当首次启用。显式新授权仍不免除此首轮回退限制。
- 普通操作仅检查已固定的锚安全路径、字节hash/状态、受控loose ref当前OID、已签发来源快照、高水位及原有相关输入。锚/来源变化时旧写context失效，要求prepare；新prepare重新解析当前政策，已撤销grant不能重获写权。不用Git、模型、网络或全工作树扫描。执行owner步骤/回执提交前沿原有重核点复查；prepare在读取源前后检查锚/ref一致，竞争变化拒绝本次签发。
- 原生review的candidate_head、target_oid、Scope、全部现行决定和期限照常检查；prepare必要Git单列。映射只提交到独立author_ref，不动candidate/target，从而不形成循环。来源变化不伪造review通过，已被原生拒绝/过期的记录仍拒绝。
- 历史只读不依赖当前包仍有写grant：已签发且安全身份可核的read路径可展示旧来源版本及其历史性质，不升级成当前可写。撤销后的写重试只能回读已有完整回执；未完成操作须保全并报告授权失效，不能靠旧上下文补写。无法确认布局/集合/身份变化时失败关闭，不为了历史查询重新启用grant。

### 完整验证边界

临时真实Local项目：在candidate及native target不动的条件下，生成原生review并在独立作者ref登记exact映射，prepare→technical-review→后续操作成功；再由独立CLI进程resume/read。同时验证任意expected SHA不能切换来源、anchor缺失/撤销/错项目/越界文档、author ref等于candidate或target、ref更新旧context失效、新prepare遇grant撤销拒绝、已观察到的回退/同版本锚冲突、packed-only/symbolic/ref竞争拒绝。只复用原bounded测试文件，不运行真实项目操作或UI测试。

## 2026-09-08 后续：有界多工作树适配

本段扩展首轮standalone/单linked的支持布局，不改变ADR-0052作者信任或原生Scope、overlap、exclusive门。不得简单删除_layout的额外peer拒绝或提高256上限后称完成。

prepare复用已有collaboration.inspect_worktree_overlap、Scope及participation支持接口，核对当前目标reciprocal gitdir/commondir与common身份，以及本次实际依赖的peer身份/claims/冲突；Unknown、Direct和L3等既有阻断照常有效，不用本方旧findings代替新准入。明确列出实际支持的布局和界限，未知定位不忽略；无自身有效Workstream的primary不能凭local-owner获得写权。

输入快照区分成员集合/定位变更哨兵和本次准入确切依赖记录。只保留目标session/index/branch、作者ref/锚/政策、native target及选定review package/现行decisions、所需peer记录和要求来源；不得继续递归整个refs/participation/reviews再称按需。成员/claims相关版本变化要求prepare，无关源码、独立历史追加不无故使写context失效；关联性不能证明时失败关闭。目录成员在枚举过程中限额，普通resume/record/query仍无Git/模型调用，无新scheduler或第二准入器。

本段不扩大消费者覆盖：relation_scope仍bounded-grant-only，Unknown继续保留锚，不从空数组推出none。不启用真实项目锚/grant/key、真实反馈或清理。Graph消费仍待独立exact接口安排。

## 2026-09-08 修正：记录操作当前性边界

依据[ADR-0053](../decisions/0053-operation-scoped-currentness.md)，本节取代上节可能被理解为“普通记录实时发现任意未登记peer源码变化”的要求，不改变原生执行安全门。

1. 新签发记录上下文在受签名快照中写入 `currentness_profile: metadata-recording-v1`，不是客户端任选开关。缺该标记的旧快照不得自动获得多peer新语义：沿旧窄支持读/写限制，或明确needs-revalidation后prepare。context-v3格式不加无关字段，快照hash已经受签名保护。
2. prepare对当前目标复用实际Scope/participation/overlap/exclusive检查，Unknown/Direct/L3仍按原门阻断。只签发已批准的task-operation kinds，不允许将context交给源码写入、原生review决策/整合/清理入口。准备时实际源码观察作为来源保存，不宣称之后一直current。
3. 普通record/source继续核当前锚/ref/高水位、grant/mode/kind、目标session/Scope/身份、绑定Plan、受控账本CAS/锁、精确交付和验证输入，以及所消费原生review的candidate HEAD、target ref、Scope、决定集合与期限。已有本目标相关文件hash/集合检查保留，不能借分层删掉自身验证输入漂移检测。原生review按现支持入口prepare核验，后续与它直接相关的证据失效照常阻断。
4. 对peer仅监测签发实际依赖的显式身份/参与/claims/Scope记录、必要refs、gitdir/commondir和有界成员集合变更；不读取peer源码正文或推断未登记改动不存在。无关peer unstaged/untracked改动不影响一个不消费它的既有交付/反馈记录；与当前验证来源或native target直接有关的变化仍按相关证据检查。要写源码或重新声称当前无冲突，回原生准入，不复用此元数据context作为证明。
5. query/prepare结果明确附 `currentness_scope: metadata-recording-v1` 和 `source_write_authority: not-granted`（旧上下文用明确legacy/historical标签），保留execution_capability=false。现有authority_currentness=validated-current只指受声明范围约束的记录权限；read仍historical-not-revalidated。Graph或调用方不得将这些字段解释成“当前所有peer无冲突”；包close不等于原生Workstream closed或remove。
6. 不新增watcher、journal、后台服务、平台依赖或第二准入器；多peer普通路径Git0。临时测试应同时证明：无关peer新增未登记文件仍可登记不相关元数据；显式prepare能发现新实际冲突并拒绝源码相关准入；grant/相关输入/native review变化仍拒绝旧记录context。不能只测“不误失效”而漏掉真实相关拒绝。

## 完整交付

### 2026-09-18 读回保全补漏

独立作者追加其他任务授权不能单凭全局author_source不同抹掉已完成的技术验收。读回时允许消费同项目、当前精确作者来源与签名高水位相符的已验证prepare快照作为当前policy证明；原grant必须唯一、active且摘要/版本完全不变。没有可信当前证明或有冲突仍Unknown/invalidated，原context撤销和证据失效仍检查。写上下文的精确author_source校验完全保留，不用这份只读证明续旧写权。

在临时本地项目跨独立CLI进程走真实adapter，安全失败与恢复、包close/reopen及历史查询可用，普通路径Git0。Graph随后只读context消费正式query/cursor，不拉旧provider作“刷新”。本机启用、实际用户反馈和Graph运行体验仍独立记录；不能把fixture通过直接写成真实项目已启用。
