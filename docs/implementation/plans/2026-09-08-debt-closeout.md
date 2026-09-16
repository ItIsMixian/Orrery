# 已批准工作债务收口与执行安排

Status: Approved implementation and isolated integration verification

Date: 2026-09-08

维护者要求按逐包核对顺序处理全部债务。依据既有durable-task-retention-and-resumption Design第7/10节、对应Plan的B/D/E、quiet-coordination Plan的Q4及Graph-operation-reader Plan；不新增架构决定、真实授权或发布权。

## 2026-09-16：冻结新增范围，按原承诺收口灰色包

维护者要求立即安排，避免工作越做越多。本轮不新增功能、工作包或顺带重构；已交Q4及SMALL-CHANGE首段不重做，也不把首段当完整快速通道完成。小修改快速通道后续扩展暂后置，优先核清图上C/E/D/Q3/Q5/K6旧包。

先并行、只读、一次性交付三个收口表：原Graph owner核C；原6178核E/D；中央复用只读审阅者核Q3/Q5/K6的真实宿主与验收前置。每表逐项绑定原有效范围/验收条件及已有exact证据，分类为已交可结项、已有结果缺验收、实际未实现、外部能力/权限阻塞、明确不属原包。不用较晚的愿望把原已交范围变成永久partial，不凭回执或绿色卡片判完成。

报告仅列真实剩余项、解除条件与可立即执行的最小后继，已过验收不重问、不重跑旧suite；证据不够时指出具体缺口，不编造宿主能力。总审阅只读不更新native Scope/peer、不测试大矩阵、不改产品或真实交付/反馈/close，不让核对本身再次触发准入维护。

中央收到结果即更新过时作者观察/入口并安排已有授权中真正可执行的缺口；需要产品写入时先收拢到对应旧包的精确范围，不另造“修复的修复”节点。真实宿主能力缺失与无可用安静通道须明确列为外部阻塞，不能用普通消息转发冒充已解决。整包完成与人工验收/收尾分开，不能为全绿删要求或伪造记录。

执行者仅在最终可执行结论或真正需中央处理的阻塞时合并回报，不发送逐项读取/准备回执。用户本次要求安排已解除此前关机停工，但没有再次授权自动关机。

## 先结清已有范围

中央/协调台以已有证据核对B、Q2、K3与EXCL的当前承诺，逐条标已交付、已验证、明确不在本包的真实启用、确实缺失；不因下游没完成让上游永远partial。只读结项审阅不重跑旧suite，不自动接受新范围。中央同步包观察，不由协调台写根入口。

## 实施线一：原6178顺序交付D，再E/Q4

### 2026-09-09 续接：E/Q4关键操作后的无损登记同步

**准入兼容修复：恢复安全的显式范围追加。** b2b8bc3派发暴露原create-only收紧后缺少既有任务expected追加入口。原6178保留当前二十路径，不先缩减；在其中collaboration.py、tests/test_metadata_sync_concurrency.py及本Validation三路径完成此修复，不需要先得到尚未登记的新四路径。原两个后继目标仍有效，但本修复交回并整合之前不写新增文件、不私helper改真实登记。

提供公开、本机显式、追加限定的Scope修订入口，完整旧session/Scope revision/actual identity为条件，复用共同CAS与backup。不得重建对象，原历史/候选/绑定/生命周期/角色保持；只能表达当前已批准Plan对应的精确新增expected路径，不能把调用参数当批准。沿既有Scope Expansion B评价新观察、peer/独占/未知和确认门；L3/Direct/Unknown不写为已允许，L2沿现有本机明确确认语义，不自动确认或降级。旧Scope观察不能覆盖新增范围，返回必须fresh，不能追加即允许产品写入。

复用既有last_scope_expansion、Scope修订及完整bytes备份表达追加；不新增schema或引入scope_release_history，不默默删除旧expected。目标是修复已有本机登记能力被create-only收紧切断的兼容性，不创造新审批/权限体系。历史表达不足以诚实使用现有字段时报具体约束，不塞JSON文本或伪造finding。覆盖并发旧版本、重复/不安全路径、真实保留非范围字段、未知/L3拒绝和正常后继fresh的纯/最小临时原生验证；500子进程上限与既定隔离不变。

本修复后再安排原四路径与Graph两路径登记；先不强制缩减旧expected或在真实session启用释放历史字段。新字段真实兼容部署仍独立待核，不能拿本次追加修复隐式启用。协调台不私写登记、不重复换基线/唤全体，中央保持包含本段的稳定版本至本子结果准入结束。

**后继接线：显式本机同步入口，不复用记录凭证授权。** 中央已核ADR0053及operation_context.currentness_claims：not-granted表示该记录凭证不授源码/原生执行权，不能将其当授权；也不意味着既有本机原生维护入口被取消。本轮复用公开refresh_workstream_scope、transition_worktree_participation以及已整合完整CAS，提供coordination CLI显式sync/预演入口，沿既有Personal本机owner/member/host/exact root语义与实际检查，不增加HTTP/Team远程能力、后台可信事件或签发新权限。入口接受当前目标、旧完整session版本、Scope revision、已核实际identity及本次维护理由；这些是并发/目标条件，不是权限凭证。不能接受外部对象自己声称owner；实际本机配置/身份/绑定及原生门决定是否可执行。

只刷新可由真实本机来源机械验证的观察，保留原expected、角色、历史、候选、生命周期；缺唯一身份/未授权范围变化/冲突/Unknown拒绝并保全。普通本机提交后显式调用或接续前调用此封装，不承诺自动捕获全部外部Git、宿主事件完成或自动写交付/验收。未验证为current的旧观察不可被当已授权执行依据；原生检查应重新评价，遇到需人工L2确认不自动确认。旧会话停止或HEAD变化不是交付/授权事件。

先Scope条件更新，再participation条件追加，分别返回真实版本/已完成步骤；部分失败可用当前记录与原意图核对后续接余步，不重放Scope或伪造全部成功。最终fresh检查未通过就明确不能产品写入。若既有原生本机语义仍无法支持这一受控维护入口，应以具体门/反例给中央，不再仅用record的not-granted字段推导所有本机维护不可做。

精确产品路径沿原二十：execution_planning.py、CLI coordination.py及原对应tests和Validation；collaboration/participation仅已授权必要同范围修正，schema/服务/Hooks不增写。首轮纯验证，最小临时原生正例受原500子进程上限/串行；不部署或改真实session、不重跑全矩阵。此交付只解决已批准的显式同步封装，日常操作自动调用与真实启动接线仍单列，不借名字声称全部自动化。

#### 本轮接口缺口修订：原生条件更新与共同写入保护

##### 2026-09-09 审阅续接：旧测试夹具兼容迁移

###### 已完成写面的逐路径释放接口缺口

**中央格式资源补齐（兼容候选已整合后）。** 为实现本段已要求的历史保全，中央唯一bootstrap collaboration-v1.json的可选scope_release_history严格字段；旧无该字段的记录仍合法，不修改lifecycle/角色/权限。每项保存old/new scope revision、released_paths、old_session_version、reason、occurred_at、backup_digest；new必须old+1、释放路径为旧expected严格子集（可全部释放）、实际只删该集合，备份digest绑定真实原bytes，语义等值由原生入口验证。历史最多128项/每次128路径/单路径1024字符/理由512字符，超过上限拒绝不截断历史；session总1MiB保护不变。字段不是授权，不接受调用方构造历史绕过控制。

原6178只读消费中央资源，沿现有collaboration.py、新并发测试及Validation实现正规入口，不扩产品写集或新增writer/schema.py。兼容边界必须显式验证：新reader读旧session；旧strict reader拒绝含新字段记录，不宣称双向兼容。尚不在真实session写入此新格式，也不发布/自动迁移；真实格式启用前须统一相关reader版本，未支持方保持拒绝，不能为兼容丢字段。中央资源结构检查不替代入口语义/安全/当前本机权限与并发测试。

**2026-09-09维护者明确允许一次性自举修正。** 此条仅覆盖下文“禁止直接私写”在本次两路径转交上的例外，不是常规绕门权限。唯一操作owner为原Graph W7.4（恢复树D:/coding warehouse/project-orrery-recovery/w7-4-20260908），目标为其已交付session的expected_writes，仅移除tests/test_task_operation_projection.py与tests/test_operation_consumer_sources.py。原6178仍保留二十路径，修正后通过正常fresh继续兼容迁移及受支持释放入口，不能声称其二十路径已缩三路径。

执行前核实际唯一worktree/session身份、两路径仍为expected且没有dirty成果、完整旧对象/bytes版本；保全原始bytes及hash。允许本次使用已审阅候选b12b462所含完整对象条件原子helper（或等价经核对的同一CAS实现）对显式Graph根执行，不能调用旧无条件helper、重建session或以写前检查冒充锁内CAS。代码装载位置与数据目标根明确分离，不能因此改6178或其它session。持锁版本有变化即拒绝，备份与原候选/Scope/验收历史保留。除expected_writes中两精确项外其余字段逐值不变，不改角色/生命周期/权限、批准或claims来源；后续必要Scope/participation维护走正常入口，不能把旧观察改成已验证的新观察。

已经不含两路径时核对既有操作证据后报告无需重复写入；不自动重放或扩大目标。结果包括前后hash、实际字段差异、备份定位和正常后继准入结论。发现dirty/版本冲突/未知或不安全路径时停止，不确认Direct/Unknown。此操作不删除代码或任务，不授权真实grant/key/Graph reader订阅、服务重启或发布。短稳定基线为包含本段的提交，中央在本次修正与准入完成前不追加提交。

两迁移路径仍被Graph旧Scope38的expected_writes持有；公开participation整条released不被primary overlap采集消费，不能解除此Direct；refresh/transition亦无逐路径缩减入口。禁止为本次修复直接私写或重建Graph session。原6178先在已获准的collaboration.py、tests/test_metadata_sync_concurrency.py及本Validation内补公开本机Scope缩减入口，再恢复那两测试路径迁移。准备此子结果时实际expected写集仅上述三路径，不声明/写入仍冲突的两测试路径，其余二十路径授权保留为后续，不能把不声明却实际写入当规避。

入口只允许当前目标session中明确列出的expected_writes非空子集释放，不增加或改写剩余路径、不扩角色/claims/生命周期；要求完整旧session版本与当前Scope revision、真实目标身份、当前本机调用前提，使用候选共同CAS/备份保护。新增修订保留旧范围与释放理由/原修订的可追溯事实，不改旧候选或验收版本；有目标路径dirty成果时拒绝，未能证明路径安全、唯一目标、当前权限或版本一致时拒绝。不得接受任意JSON冒充权限，不通过改为auxiliary/整任务closed解除冲突。正常Scope采集必须实际不再声明已释放路径，后续产品写入仍需fresh，不把缩减本身当allow。

复用现有严格session可容纳的修订/历史字段；若无法表达历史，不私扩schema，由中央核最小字段需求。原生只做临时项目最小正例及并发/未知/添加范围拒绝纯例，不重跑全部peer或长矩阵。中央先审阅该独立候选，再安排Graph owner通过已整合公开入口释放两条已交测试claim，成功后6178扩回合法当前写集继续迁移。此次暂停的是有冲突的测试写面，不应暂停可独立交付的该入口修复。

条件更新候选2f915db及reparse修正b12b462已交回，中央核对产品diff，前版纯并发15项PASS0.382s；尚未合流。原生writer禁止重建后，旧夹具的覆盖/重复初始化已定位，不能以注释宣称回归兼容。本轮只追加五个测试文件：tests/test_local_operation_adapter.py、tests/test_operation_consumer_sources.py、tests/test_task_operation_projection.py、tests/test_workstream_relations.py、tests/test_workstream_relation_capture.py。总允许写集二十路径；新增的只有测试，不增加产品权限或schema/CLI/Hook写面。test_workstream_history.py的首次初始化仍合法，不改。

原6178保留两个候选并在原分支续接。区分第一次创建与后续更新，后者使用真实原生更新或明确旧完整对象与真实身份条件的测试夹具写入；不得删除历史/冲突/版本断言或恢复盲写。capture/series重复调用测试改调用对应幂等API，不以session重建替代被测动作。fixture修改仅修调用兼容，不伪造fresh、权限或真实平台结果。

先静态核对所有受影响调用，运行原纯并发及可无Git执行的受影响测试。确需原生回归时选择每种变更调用路径最小代表单项，与EXCL经协调台串行，单项全程最多500个子进程、超限明确失败，不反复重跑长矩阵/全suite；未运行项如实列出。交完整exact候选及兼容矩阵，整包自动同步可信入口仍未解决，不外推已交付。此次无需新Worker或ADR，正常exact范围准入、不重建真实session，保留全部dirty/历史。

中央定向源码核对确认：collaboration.refresh_workstream_scope从完整session读取到_write_private_session无条件replace存在并发覆盖窗口；participation只CAS自己的事件链；review.py还有三处session写入消费者。现有Design5.1已经要求revision/CAS、无损与部分失败恢复，本修订落实该既有条件，不改变权限来源、生命周期或文档架构，不新增ADR。旧十一路径不足以修此缺陷，扩大为十五路径：原十一加Core collaboration.py、worktree_participation.py、review.py，以及新tests/test_metadata_sync_concurrency.py。仍为原6178唯一产品writer，Graph/EXCL不写这些文件。

只允许给现有原生登记边界补完整session版本条件、共同写入保护与目标身份核验，并将已有session写入消费者接入同一约束；不能只在新wrapper加不被旧writer遵守的锁。锁顺序统一、有界占用/错误返回，不自动删除未知持有者锁；不在未检查版本时覆盖别人的字段。read-modify-write必须以实际读取的旧完整对象/版本为依据，候选/验证等历史保持，旧CLI调用的安全拒绝语义明确。participation提交核对预期session及目标身份，同时保持自身链CAS，部分失败可检查且不虚报成功。普通inspect依旧无副作用；不可声称合作锁能阻止任意外部Git/恶意文件写入，外部漂移通过真实复核拒绝，只有最终fresh通过才允许继续。

授权不从read-only operation context、JSON local-owner布尔量或较新HEAD推导。显式工具封装只能沿既有本机原生入口的权限/Scope语义执行，不能自行签发新的协调能力或扩大claims；如果既有调用链没有可证明的当前调用授权，保留该自动接线缺口，先交可独立验证的条件更新修复并向中央给出缺少的确切信任入口，不能伪造授权闭环。条件更新修复是完整可验收子结果，但不代表整包自动同步完成。

新增定向验证：两个原生writer从同旧版本竞争，仅一个可提交，另一方明确冲突且winner字段不丢；review写入与Scope写入共享保护；participation自身revision或关联session/identity漂移拒绝；中途失败/重放不重复事件。先纯测试，必要原生临时单项仍沿前段限额，不跑全suite。中央提交本修订后保持integration短期稳定，由协调台仅处理已发现的Graph/EXCL peer准入漂移，完成立即释放，不反复全树同步。

维护者要求继续完成实际自动链。既有Design quiet-coordination-and-current-context第5.1节及对应Plan已要求提交/接入版本/绑定后自动同步；当前reconcile_execution_records仅重放pending task-operation，不能作为本结果完成证据。本次沿原E/Q4身份、原6178目录/分支/模型续接，不新建任务或ADR。对应全局索引E/Q4属于“自动记录与Graph进度”线，C消费其结果；中央维护登记与进度，原Worker仅写产品/验证。

完整结果：提供并接入已有coordination CLI的显式受控收尾/接续前同步操作；读取可信的本机操作/身份及授权依据，保留完整session对象与旧candidate/validation/findings历史，通过公开的Scope与participation接口更新真实观察，最终返回fresh门的实际结果。无可靠宿主完成事件时明确要求调用该封装，不声称自动捕获任意外部Git提交。inspect保持只读，不把字符串角色、请求JSON或过期能力当授权。

精确写集沿本Plan十一文件，允许实际需要的execution_planning.py、coordination.py及对应tests/Validation修改；collaboration.py、worktree_participation.py、schema、Hooks和服务配置仍只读。先定向核实公开refresh_workstream_scope与transition_worktree_participation及调用权限/版本条件；不得调用write_workstream_session重建已有session，也不得以私有写入代替缺失的并发门。需要L2人工确认或Unknown/新范围/所有权冲突时保留并返回，不自动confirm。受支持接口若无法提供所需安全原子性或恢复能力，交具体符号/失败序列/最小接口修订给中央，继续独立可完成部分；仅返回unsupported骨架不算本结果交付。

同步须验证唯一目标、当前本机权限、已授权操作证据及记录revision；保留全对象备份和可核查的逐步结果，部分成功后只在版本仍有效时幂等续接剩余步骤，不回滚用户提交、不重复创建身份/事件或迁移旧验收。测试覆盖合法提交后同步、绑定变化、字段/历史保留、并发漂移拒绝、Scope成功而participation失败后恢复、重复调用及Unknown不自动确认。先纯测试，真实原生仅临时项目有界单项，重Git与其它Worker串行，不扫真实全部工作树，不改真实grant/key/session或启动用户服务。完成交exact候选、已测/未测与实际入口，不反复发送过程消息。

### 排程纠正：局部阻塞不暂停独立范围

原durable-task-retention-and-resumption Plan已明确D/E无必须整包串行的依赖。本Plan的“D再E”只是同owner的默认工作次序，不构成E实施门。D合法恢复入口存在当前写面无法解决的缺口时，保全其改动/证据，继续已授权E/Q4实现，仍用下方相同11路径，不扩权、不新ADR。D的查询/预演/unsupported不计完整交付；中央负责其明确接口差异，不能让E等待重复解释。重Git测试仅按窗口协调，不阻止已获准的独立源码开发。

### D既有入口的合法组合（保持原写集）

ADR0038第2/3/7项已区分持久任务身份与执行环境。D不要求把原closed session改成implementing，原转换表/attach拒绝规则保持。对“同一未完成目标的接续”采用既有公开collaboration.create_worktree在**不存在的新目标目录**建立新的执行环境和created session（同Workstream ID）；该函数内部的write_workstream_session只初始化新环境，不覆盖原finished session。原closed保全/绑定历史只读不改。已完成目标后的独立bug/需求仍按原ADR登记关联新任务，不借D复活旧目标。

受控host.restore_once可在已确认的exact恢复请求内组合该原生环境创建入口；目标已存在、已有session（包括closed）、同身份有未结束执行位置、保全/授权/目标基线不匹配或Unknown时拒绝，不直接reset/覆写/删目录。恢复基线须包含当前明确authority与保留交付，不能自动猜合并版本。能力回执明确是受控adapter调用Core环境入口，不冒称Codex原生restore/launch已支持；默认CLI无host保持unsupported，真实启用不在本轮。

环境创建后按支持的participation声明、fresh Scope和既有attach/plan_adapter_session_route准入，默认无旧Scope/批准继承；新旧binding通过现有history-v2 binding-observed/CAS保留，必要恢复意图/结果沿host既有协议持久化与幂等处理。失败保留可检查结果，不新增closed普通转换、不直接调用_private_session覆写旧记录、不mock native门通过。

在模块临时项目验证上述真实Core序列，可只读复用create_worktree/write_workstream_session/participation/attach/history APIs，不新增Core安全入口或schema。此为既有D目标的实现组合，不新增ADR或扩大原11路径。若create_worktree在合法新环境中仍被原生规则拒绝，报告该新序列具体失败点；不要继续以“旧closed不能attach”作为新环境初始化不可行的证据。E/Q4独立实现不受此验证影响。

基线906b555（已含后端多worktree和Graph reader）；原目录/分支/模型/stash保持。D完整结果：回收后同一任务与交付/验证引用仍可查询，从保全记录建立恢复方案，经既有受支持恢复/绑定/Scope入口接续，旧授权不复活，不重新创建任务身份；提供CLI查询/预演/受控执行结果及失败保全。只使用临时Git/linked环境与显式受控宿主adapter验证，实际Codex任务创建、用户目录清理不授权；宿主不支持如实标限，不以裸Git动作假称宿主回执。复用workstream_history、maintenance和collaboration既有接口，不改原strict schema或原生批准门。

E/Q4完整结果：统一规划入口实际消费已有身份/记录/关系/Scope来源，输出有界安排依据与缺失/过期原因；接入既有coordination CLI的规划/派发前复核路径。复用同一来源，不复制规划器或真相库；输入版本未变复用，相关变化重核；漏登记补齐通过既有正式操作/支持入口，拒绝无授权推断。覆盖复用、等待依赖、缺失输入条件式安排、原先可行但派发前冲突四例，以及D恢复后同一身份进入规划。完整消费者否定判断尚无已接受完备声明，不在本轮私造complete:true；Unknown保守。

精确写集11路径：Core新增workstream_resumption.py、execution_planning.py，修改control_snapshot.py、coordination_transport.py；CLI新增resumption.py、修改coordination.py；tests新增test_workstream_resumption.py、test_execution_planning.py，修改test_control_snapshot.py、test_coordination_transport.py；docs/validation/2026-09-08-debt-closeout.md。__main__总入口由中央后续接入；其它Core/history/review/maintenance/schema只读复用。已有接口确实不能表达时给最小证据与所需变更，不能新增ADR或修改原门。

D与E按上述自然结果顺序提交候选，不为每个机械步骤重开作者修订；都归同一原owner，协调台不能再把“待准备”作为最终交付。测试仅受影响新模块和必要回归，串行有界，不全项目/Git压测/模型调用，不真实派任务/清理/批准。

## 实施线二：原Graph完成正式记录隔离联调

基线906b555，保留其fc71b42/f16169f模块展示交付，不重做已验收页面。结果为临时受控项目正式prepare/read签发→真实task-operation记录→TaskOperationReader→Graph交付projection/browser_delivery变化，含delivery/feedback/close/reopen、pending不提前完成、幂等重放、来源失效保留stale、拒绝write locator与异项目，完整关联binding_ref。

本次维护者明确要求处理全链验证债务，授权上述隔离数据/API定向测试；不解除视觉tests/lint/自动浏览器禁令，不重跑UI/几何/全suite。使用实际Core与reader，不mock来源为ready或人为改图状态；服务层需要短时loopback时仅模块临时项目、禁外网/模型/雷达，结束后停止自身进程。不得使用当前真实项目grant/key/反馈/close做测试，不启动或重启用户8765/原43872/43871来试验。

精确写集5路径：Observatory task_operation_projection.py、workstream_graph_cache.py；tests新增test_graph_operation_pipeline.py、test_task_operation_projection.py；docs/validation/2026-09-08-graph-operation-pipeline.md。只允许联调发现的同范围修复，不动正在交付的experience.py/服务配置/Core/schema；跨边界缺陷交中央具体处理，不掩盖。完成交ordinary exact候选和已测/未测边界，不伪造全平台freeze或生产启用。

## 中央保留事项

<a id="package-Q4"></a>
### Package Q4

Package ID: Q4
Purpose: 按需读取相关任务变化并安全核对登记，使正式记录可以进入当前观测台。

registry6具体范围见[真实部分交付Plan](2026-09-09-q4-partial-delivery.md)：已交scope-q4-source-capacity，仅c978a91容量修复；scope-q4-normal-recording和scope-q4-persistent-reading仍未交。首次registry5试绑定不表达此完整范围，保留为历史。

当前原生同步/正规登记入口已收录；真实绑定及读取按[最小接入Plan](2026-09-09-real-operation-activation.md)顺序执行，仅bind/read阶段，不补造交付验收。此锚点为已有Q4范围定位，不新增任务或扩大其它操作权。

### 后续UI收尾（前一Worker交付后顺序接续，不占第四名额）

既有维护者已认可正常入口应明确当前来源、Personal不重复全量任务表；这是显示职责细化，不改authority模型或引入新事实。实施范围在下次实际派发前提交本段：Observatory workstream_experience.py、active_task_projection.py、unified_observatory.py及本次UI Validation（docs/validation/2026-09-08-entry-and-personal-simplification.md），共4路径。只读现有source_mode/版本/缓存状态，固定SHA时醒目标“固定版本预览”，不能冒称当前；正常模式显示最新已发布来源，刷新期间明确正在更新和旧快照，不暴露端口要求用户识别版本，不私改启动参数/服务或缓存来掩盖问题。

Personal以本机工作入口/明确需人处理的事项为主，不再默认四项统计大数字、全量历史长列表和重复计划映射；现有技术信息折叠保留，Graph提供完整任务视图。只能展示已有可靠当前来源明确指出的待处理事项，不能将所有Unknown或作者acceptance pending自动提升成用户待办；没有可靠待办来源时说明未提供，不推断全完成。保留原可用技术详情/刷新/导航，不修改真实记录、分类、授权或模型配置。受影响数据API保持兼容，前端可有渐进布局，不以CSS隐藏唯一必要诊断入口。

继续用户视觉先行/禁自动UI检查，允许必要正常生成并由原Graph owner协调既有预览，不另启服务或修改用户根入口配置。最终交可看页面/源码及未验证边界；新事实来源或新安全选择超出本段，先向中央提出再由维护者确认。

### 维护者并行上限调整：最多3个Worker

维护者明确最大并行Worker为3，要求可安排工作实际派发。本轮两条原产品线保留，第三条为原DOC-DEMO已批准离线交付的续接，只写visualizations演示资产，不建立managed工作树、不占用Core/Graph产品源码。具体边界见DOC-DEMO Plan最新续接段；协调角色不替代产品实施。重Git测试仍串行，闲置任务不为凑数量唤醒。

更新离线演示旧快照、正常入口/固定预览的明确标识、个人工作台精简分别按已讨论范围收尾，不吞进D/E。Q3真实quiet能力缺口、全图消费者完备声明若需要新的架构选择，先显式告知维护者再接受ADR。真实启用/发布、危险操作仍单独授权。两执行线不并写同路径，重Git验证串行协调，保留所有dirty/锁/stash；不新增managed执行树。
