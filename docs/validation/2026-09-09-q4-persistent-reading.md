# Q4持续读取验收

## 2026-09-16 registry11真实登记与重启读回：完成

后继实际核查：registry12新增SMALL-CHANGE后，8765刷新至generation78，Graph/reader/proof均ready；返回模型中SMALL-CHANGE节点revision12可见，Q4保持eligible=true、“运行待核对 · 已交付（沿用登记v11）”、已交3项/仍未交0项。期间旧缓存刷新短暂待核对/stale，刷新后恢复；未重绑或重写Q4交付。此为新增无关包后真实沿用证据，不是浏览器视觉验收。

代码fe5f4805488189cb9a1e9c73275c9c820dc29410、独立author edce4050adcb50bc879d955a573647fa0652888b、原6178 Scope64；固定intent q4-current-fe5f480-registry11。重启前prepare及前缀query成功（cursor5/pending空），唯一delivery-workflow明确completed/writes=true，cursor7/hash04f74f9ff16c57331fdd86213270dcfb785009e91af5a7c1c7dd2ee3c8210c86，binding:ea3820e8b9ea31b592107d87fc0e318f。随后用户要求暂停，后置query取消，不把该取消当写入失败或重放理由。

用户恢复后中央仅从受支持历史上下文签发ROOT只读能力，独立query确认同cursor7/hash、registry11唯一Q4绑定、coverage3、remaining=[]、三项acceptance unverified、closed=false、pending空。未重放delivery/换intent。控制资料仍仅本机私有文件，不输出凭据。

公开subscription-update预期revision2→3，仅同Q4新binding，include_future原值保留，旧设置原bytes/事件保全。新独立reader ready/fresh。中央正常启动唯一127.0.0.1:8765进程（初始PID2776，仅启动记录，后续须重核），无locator参数、进程级DOCSITE_AI_ENABLED=0、不改保存AI设置；无Team或模型请求。

实际HTTP /api/v1/workstreams/graph返回ready、reader ready/fresh、cursor7、bound_plan_proofs ready。返回的data-wx-source模型中唯一Q4卡片status为“运行待核对 · 已交付”，current_note“已交3项；仍未交0项”；operation_progress eligible=true、delivery=delivered、delivery_scope_count=3、acceptance=unknown、closure=open。consumer-domain仍unknown/can_collapse=false；没有人类验收、close或自动折叠。该证据是实际HTTP/卡片模型，未做浏览器视觉自动测试，也不外推全宿主Hook或其它工作包完成。

理念草稿已原字节恢复（84C2C3021D91FFC9F8EC944CB769C411A41DED18FFFB2742CAD291C35345E2EA），恢复stash保留；不夹带用户未提交正文。此次Q4限定结果完成，后继按维护者指定转小修改快速通道设计/接口核查。

## prepare兼容修复中央整合：16df906

独立源码审阅通过，中央在最终16df90627ce1a786ea54ae5ee17b83ca281c8cc8复跑五类定向55纯测试，55 PASS/1.826秒；diff-check通过，三路径已本地快进整合。17项新测试登记；原生第二次258子进程证据复用，不将首轮未知计数合并称总计500，也不称旧容量夹具或全仓CI通过。

独立作者f7c85c09及b262输入仅保留失败历史，不用于新代码签发。下一步原owner核新实际Scope/版本，中央重新提交最窄当前版本作者/输入，再正常CLI和读回。用户理念草稿经可恢复保全后逐字节恢复，stash d60e55ecb58a4dce9df1d3d9df65d4ef306a403d保留，未夹带提交。

## 当前registry11正式prepare兼容：Pending

当前两次prepare分别拒绝primary participation unknown、fresh native overlap or participation blocked；均未签可用context/写bind或delivery。主树草稿保全后已按hash恢复，stash99a56fca36d08c3f2ca24e8d18b9db15f17f61c8保留。中央真实只读对照本任务L0/allowed、无unavailable/findings，11个peer均有已核实conflict_observation，但adapter仍全量要求current；按activation Plan修订补三路径消费，不放宽自身执行或未知冲突门。待实现及验证。

### 6178兼容候选：纯规则及单临时原生正例通过，待独立审阅

代码/任务权威为 `457d5591e52e679472aee3fb07ba90a870919323` 的 activation Plan 本节；只改 local_operation_adapter.py、其既有测试文件及本 Validation。真实源码准入使用未修改 Core 公开入口：正常 L2 按“维护者委托、中央批准”确认，Scope62→63、expected34保留、findings=[]、local_work_allowed=true、review_ready_blocked=false；备份 `dfdc2f5fe5bbf38ac34db538ab8bb8e06d04599e3cc38276e4a4da04bb5c97c1.json`。自身公开 participation54→55，最终 session/participation current。没有确认Unknown/Direct/L3、维护peer或用候选record prepare自放行。

修复只消费 prepare 自己调用真实 `inspect_worktree_overlap` 的返回值，不新增调用方观察/JSON参数。完整成员集合、诊断唯一性/无缺项、无unavailable必须成立。非current诊断仅接收原collector完整的专用只读观察：Unknown诊断/参与来源保留、execution_authority严格false、integration-only原因、实际观察版本及唯一对应peer scope匹配；可用封存父项证据仍限原用途。证据的身份/历史/祖先及前后漂移核验由原Core负责，私有适配检查不是外部字典的真实性验证器。普通current peer兼容；自己session/participation/Scope/指纹/角色/生命周期、primary、实际冲突和独立作者门继续保留，Direct/L3不依赖单个review_ready布尔值放行。不改schema、collector、通用participation状态或任何签发权限。

分层执行（2026-09-15本机日期；UTC部分已为09-16）：

- 首轮 `python -B -m unittest tests.test_local_operation_adapter.RecordingPeerAdmissionTests -v`：14项中1 FAIL，0.134秒。失败为测试外层participation替身遮蔽真实collector竞态；恢复真实reader并断言Unknown/available后14 PASS，0.149秒。后补真实封存父项消费、畸形清单及Direct/L3拒绝分支。
- 最终纯命令 `python -B -m unittest tests.test_local_operation_adapter.RecordingPeerAdmissionTests tests.test_local_operation_adapter.NativeSessionReadCompatibilityTests tests.test_local_operation_adapter.InventoryCapacityTests tests.test_metadata_sync_concurrency.PeerConflictObservationTests tests.test_metadata_sync_concurrency.ArchivedParentConflictObservationTests -q`：55 PASS，1.852秒。16项新适配检查；纯测试禁止Popen，新增检查亦禁socket。真实Core collector配合受控Git观察/真实临时session与参与链，不能冒称完整原生Git验证；不签context或写正式事件。测试模块在打补丁前导入，避免泄漏模拟collector到其它测试。
- 较宽组合另含 `CoordinationReferenceBudgetTests`：58项/3 ERROR，3.953秒；三个旧容量夹具仅写branch/integration_ref/head，不满足既有native session契约。AST对照授权基线确认该旧类及 `_read_native_session`、`_coordination_inputs` 全部未改。此既存迁移缺口明确保留，未为绿灯放宽读取或顺带修改夹具，不称全文件/全仓PASS。
- 单临时原生命令 `python -B -m unittest tests.test_local_operation_adapter.RecordingPeerNativeTests -v`：1 ERROR，45.213秒，fresh native overlap or participation blocked。旧夹具peer复用LocalProject.admit的agent-one/host-one，而真实身份默认local-owner/local-host；原Core专用观察严格核相等并拒绝该组合。失败现场未输出完整collector诊断，不能冒称已拿到逐项现场拒绝原因。原用例Popen有500硬上限但计数打印在成功路径，此次没有精确计数；临时目录按fixture cleanup回收，未操作用户项目。已将新用例peer改为公开session/participation writer默认真实身份，并补失败也打印计数/collector诊断；修正版尚未重跑，已向中央申请同一用例额外一次窗口。不把该修正当原生PASS。
- 后续中央按维护者低风险判断委托明确批准仅修正版同一用例再运行一次，独立本次500硬上限，不准自动第三轮。相同原生命令：1 PASS，44.625秒，258个子进程（包含夹具建立至清理），外网禁止。真实临时Git peer仅integration前进，原生collector返回unavailable=[]、诊断Unknown、专用conflict_observation available/execution_authority=false；既有真实prepare/签名签发成功，source_write_authority=not-granted、execution_capability=false，peer session原字节不变；既有query在禁止Popen下确认events=[]。独立author来自临时夹具，不使用真实旧grant/input，也未写临时bind/delivery。第一轮计数未知，两轮不能合称总计≤500；已无第三轮或旧原生矩阵。该正例为当前候选产品字节，封存父项路径仅纯collector/既有分层证据，不外推为新原生封存场景。
- `git diff --check` PASS。未重跑旧大矩阵、真实prepare/workflow或服务；旧f7c85c09授权/b262 input不再尝试，没有新真实context/bind/delivery、订阅变更、反馈/验收/close。

此候选仍需中央独立审阅，随后由中央针对新版本/实际Scope重新准备独立作者输入。源码兼容和临时原生通过不等于本次registry11真实记录或Graph消费已完成，Linux/真实用户服务均未外推。

Status: Current Q4 CLI delivery and persistent Graph readback verified; user acceptance not recorded

最终实际HTTP核验：部署3159238修复及604644a文档基线后，原8765以无locator普通启动，返回reader ready/fresh=true/cursor5、bound_plan_proofs ready；实际返回的Q4卡片模型为“运行待核对 · 已交付”，operation_progress eligible=true/delivery=delivered/coverage3/acceptance=unknown/closure=open。旧作者partial未改写，差异保留。此为真实服务数据与卡片模型核验，未做浏览器视觉自动验收；不将运行待核对改成假运行，也未登记人类接受。

## 2026-09-10 真实registry7交付与读取接续

- 原6178在实际Scope55/participation50、author850b5efa及integration89420d9下，固定请求真实CLI prepare/delivery-workflow/query均exit0。先前primary/自身participation过期拒绝均未签发或写事件；随后通过公开transition补齐，不将旧Scope current误称完整准入。
- 新binding da022af4a4daab05c837be12adea5d81为registry7，bind rev4与delivery rev5追加；中央独立受控读取核cursor5/hash ec329abbf64cd25137da1b5b1a55fc97e42aabfe4f83e1598c36a3911ca0c2f5、pending为空、三个scope complete/remaining为空。验收均unverified、closed=false/consumer unknown。旧1–3前缀保留，没有feedback/acceptance/close。
- 中央按Plan签发ROOT read并公开subscription-update预期revision1→2，仅选择新同包binding，旧选择原bytes在历史保留；无删除重建或范围扩大。独立新进程ready/fresh/cursor5，16:04Z普通无locator启动8765后HTTP也ready/fresh/cursor5、proof ready。
- 实际页面唯一冲突是旧作者partial与正式complete不同，故曾eligible=false。3159238专门修正此来源差异为保留提示而非阻断正式delivery；其它信任/版本/绑定/验收冲突门保持。中央逐读diff，25纯PASS0.083s，已整合d3c4d22；最终部署后卡片显示仍须HTTP核实，不将旧页面当通过。
- input passed仅已有e465160整合功能的分层验证；本段记录随后实际CLI和读取成功，不倒写输入。没有用户人工接受、自动Hook捕获所有会话、其它包全量启用、Linux/真实掉电或main发布结论。

## 正式交付与旧作者观察差异：6178候选

exact任务说明 `b7c8e4657b07f854de5c5b3084ecfcfb79c53c9a` 的formal-delivery-projection Plan已读；代码起点 `89420d9838d9831fc0633a14afd2391abd3bea24`。仅task_operation_projection.py、tests/test_graph_operation_http.py与本Validation。公开refresh(False)为L0/allowed、findings空、review_ready_blocked=false，既有Scope55/expected36保持；备份 `0bcf00c4e1ee37f2c061fb51ea28c3d418a9c628cee30dda3e70468d9b3a7c0f.json`。未维护peer、确认Unknown或变更作者观察。

中央报告真实cursor5/registry7新binding已ready/fresh/proof ready，正式complete被旧作者partial的author-delivery-observation-differs阻止；本候选只用匿名纯输入重现并修复，不冒称Worker再次核真实HTTP。唯一已验证current binding且来源ready、未显式fresh=false时，只将交付观察差异降为非阻塞。原conflicts保留，新blocking_conflicts明确剩余拒绝项，source_differences保留完整author_progress（含原source/observation）及正式binding/delivery，卡片current_note提示差异仍在详情。作者原字段/展示快照不改，不宣称作者来源已同步。

接受/拒绝冲突、author源未核实、绑定歧义/未验证group、真Plan/proof不匹配和过期仍不eligible；无正式记录继续作者fallback，有无效记录继续Unknown。交付状态不改变runtime/验收/消费者/close。旧内部snapshot仅有status而无fresh字段时沿用ready契约；显式fresh=false不允许正式摘要。

纯回归命令：`python -B -m unittest tests.test_graph_operation_http.CurrentBindingSelectionTests tests.test_graph_operation_http.CachedPlanProofRulesTests tests.test_graph_operation_http.RuntimeDeliverySummaryTests -v` 最终25 PASS，0.039秒；测试内无Git子进程，绑定测试显式禁止subprocess.run/Popen。覆盖旧partial→正式complete、作者delivered→正式partial、来源差异及作者展示保留、无源fallback、接受冲突/过期/证明/歧义等门，以及既有运行/交付独立性。首次25项0.045秒有1 FAIL/1 ERROR，均新增测试输入问题：complete未清pending、无记录用例复用了要求operation_records存在的辅助断言；修正测试后本组通过，未为此放宽产品判定。git diff --check通过。

无新prepare/CLI/source/事件/订阅/服务/作者progress或input改动，无原生HTTP/UI矩阵。待中央审阅整合后使用已有cursor5核实际页面，不生成重复交付；此纯候选不代表用户体验/验收或Q4关闭。

## 原生session读取容量兼容：6178候选

2026-09-10精确任务权威 `ba2ea3260ad6a969560bc433fe45f9c698f50800`，已读取其native-session-read-compat Plan及activation Plan返工节；代码起点/integration保持 `812a20429a9b884f9001e836d9e4a637d302840a`。仅adapter、其测试及本Validation三路径。公开refresh(False)为L0/allowed、findings空、review_ready_blocked=false，Scope54/expected36保持；备份 `32dc7fb10247752e459a0d3e8e8da57025daf89649cbfd17e0a0c42274cc9476.json`。无Unknown确认、无追加路径/peer维护，State和全局入口由中央整合。

此前实际步骤3失败：独立author `73e30ee137e44a8f3555b00e95deab8fdebd03f3`、policy6/grant5/registry7/Scope54核对后，一次CLI prepare返回exit2/rejected/invalid stored JSON（包装shell exit1）；未进入delivery-workflow/query，无合法新write locator。只读读取本任务210929字节session复现底层record byte limit：operation_context通用128KiB与原生session的1MiB契约错用。旧grant、固定意图/input和事件未修改，不将此次拒绝算为真实交付。

本候选新增adapter内部专用读取器：限定orrery/worktree.json、复用原生1MiB常量与collaboration schema校验、重复JSON键/错类型拒绝，读取前后检查祖先/重解析点/普通文件及打开文件与路径身份、大小和修改时间。两处JSON读取（coordination输入采集、签发前session相等核对）统一切换；指纹读取对Git命名空间中精确primary/linked session路径同样使用该契约，但仍哈希原始完整字节，未规范化或截断历史。其它输入指纹与operation JSON限制不变。

未调用公开status/session入口完成普通文件读取：这些入口会触发Git定位/全树观察；复用schema/常量并仅做文件检查，读取器自身不执行Git、写入、签发或维护。合作式竞态身份检查不是抵御任意同用户攻击的完整文件系统隔离。

验证：`python -B -m unittest tests.test_local_operation_adapter.NativeSessionReadCompatibilityTests -v` 最终7 PASS，0.075秒，测试内subprocess.Popen和socket.socket均禁止，子进程/网络0。临时合法220000字节及恰好1MiB记录完整读回/字节不变；1MiB+1拒绝且原文件保全；畸形JSON/重复键/错类型/错schema拒绝；非规范路径/目录拒绝；文件身份变化和重解析标志通过受控stat替身验证拒绝（不冒称真实Windows junction竞态）。coordination采集使用真实大记录、仅成员枚举/指纹用替身；另直接验证真实指纹原字节SHA及超限拒绝。同份大JSON通过operation_context.read_json仍拒绝且MAX_BYTES保持131072。首次6项通过0.059秒，追加指纹分支后仅重跑该定点7项；git diff --check通过。

未重跑真实prepare/workflow、原生仓库/HTTP/旧大矩阵；未创建新context/input/source/bind/delivery，未更新订阅、grant或服务。Linux/真实文件系统竞态未验证。此候选仅修兼容缺口，不声称真实prepare或Q4完整接入通过；中央整合后须再核实际Scope及后续明确授权。

中央已逐读97bcbe3产品diff，复跑30纯检查PASS0.156s并整合e465160；真实选择仍旧v1，未更新，旧服务未因源码合流自动升级。下一步按2026-09-10-q4-normal-workflow-activation Plan处理registry7与精确独立作者后再真实调用。此前选择更新候选阶段说明保留为历史。

## 同包显式选择更新：6178候选证据

任务权威与代码起点均为 `ceb2b31b88e8dce938df35f0ac3c5776c57f0fac`，落实本Plan的2026-09-10实施修订。当前结果仅候选，不代表真实订阅已更新、服务已部署或Q4已验收。只改Core订阅、CLI、两个既有测试文件和本Validation；既有Graph后台/快照接口足以接续，不改其产品文件。State及全局入口由中央整合同步。

恢复时11条participation Unknown先阻止产品写入；协调台完成一次定向维护后，本树公开refresh(False) findings空，再正常明确L2至Scope53/expected36，local_work_allowed=true、review_ready_blocked=false。实际模块来自本树且schema支持scope_release_history；备份 `f2986c0adaa91544d205f459c31eacbba3111a1d791fd7a656f387b1e97fde02.json`。未自行维护其他树、确认Unknown或循环维护。

实现边界：

- `subscription-update --project ... --context-ref ... --request ...` 接受新当前有效read context及 `{selection: [...], expected_revision: N, include_future?: boolean}`。从真实签名source/catalog和已完成bind核对同一plan/package/workstream、实际root/common/store、actor/host和anchor/issuer边界，required scopes只可保持或缩小。不接受调用方声明同包；本接口保守拒绝任何false→true的include_future提升。
- v1继续可读；更新采用v2、签名previous_sha256和精确旧字节历史，不以丢字段兼容旧reader。最多16次更新，每份签名订阅不超过128KiB，完整连续历史核验，不裁剪或删除。任一前驱来源被撤销也停止读取，不能通过更新洗掉撤销证据。停用为终态，旧revision/已停用不能更新。
- 复用平台锁，在锁内重新核对current、有效context和停用证据，先保留前驱再原子替换current。中断返回indeterminate/writes_performed=null；未确认历史或临时发布证据保留并阻止fresh，不自动清理/重试。仅保证合作式写入，不声称抵抗同用户直接绕过私有目录的修改。
- 新revision立即使旧lease失效；现有后台下次刷新使用新签名选择并建立进程内lease。HTTP snapshot只返回stale旧投影，不调用query/续签/Git。没有新增线程、常驻服务、context schema或依赖。

分层执行（全部临时夹具；未改真实订阅、grant、事件或用户服务）：

1. 初始纯规则组合23 PASS，0.115秒；新增发布保全3 PASS，0.025秒。覆盖同包/错包/身份/信任/范围边界、历史链、CLI路由、旧revision、次数/字节限制、锁冲突和中断保全；源/准入替身明确不冒充原生证据。
2. 首次 `python -B -m unittest tests.test_read_subscription.NativeSubscriptionUpdateTests -v`：1 FAIL，44.628秒（夹具44.442秒），299个本地Git子进程。更新返回indeterminate而非updated；保留此失败记录。
3. 随后零Git的 `SignedSubscriptionHistoryTests` 用真实issuer/HMAC/私有文件编解码定位：Windows普通mkdir(0700)生成的history目录ACL被现有权限检查拒绝，1 ERROR，0.061秒。改用项目现有私有目录创建函数后，与SubscriptionUpdatePublicationTests合跑4 PASS，0.125秒。未修改adapter权限规则。
4. 同一个原生用例修正后重验：1 PASS，53.966秒（夹具53.806秒），299个本地Git子进程，500硬上限，外网0。真实临时签发/绑定从revision1推进到新Scope/registry binding；未更新前仍只读旧binding，显式更新后旧lease立即stale、后台刷新选新binding，新delivery实际进入cursor3并可见。核对旧字节保留、旧revision/次数上限/旧源撤销/停用后拒绝；快照路径禁止Popen，实际0。fixture finally关闭临时资源。没有重跑其它原生或旧HTTP/proof矩阵。
5. 最终纯规则命令：`python -B -m unittest tests.test_read_subscription.SubscriptionUpdateRulesTests tests.test_read_subscription.SubscriptionUpdatePublicationTests tests.test_read_subscription.SignedSubscriptionHistoryTests tests.test_read_subscription.SubscriptionRulesTests tests.test_read_subscription.PublicationRulesTests tests.test_read_subscription.SubscriptionSourceRulesTests tests.test_graph_operation_http.SubscriptionProjectionRulesTests -v`：30 PASS，0.166秒，测试内子进程0。包括新选择尚未被后台消费时不得标fresh。最后两项退出0的结果从原执行记录恢复确认，没有因会话输出缺失再跑原生测试。

限制：中断留下不完整历史时停读并保全，本次无自动恢复或历史清理API；达到16次上限需另行明确处理，不能删订阅重建。多包旧选择不支持本“同单包”更新。Linux权限/锁与真实掉电未在本机验证；不是用户HTTP/浏览器或生产完整验收。中央仍须技术审阅/整合，独立作者先提交下一registry/current grant和对应真实验证input，再实际调用正常workflow及显式选择更新、核实8765消费新记录；不得用旧实现证据覆盖后续代码，或先写不可见事件再称完成。

## 中央审阅与首次真实启用

2026-09-10约01:35Z真实8765经普通无locator启动、沿已有设置恢复后，HTTP reader ready/fresh/cursor3、bound_plan_proofs ready、Q4 eligible=true/partial/open，卡片跨提交修复实际通过；无新事件。前一次进程退出原因日志未明，不归因于凭据过期。

新增Pending：同包显式选择更新修订。实际normal-recording只读准备发现Scope推进会新建binding，当前不可更新选择，不能直接登记新事件后声称Graph已消费。尚无选择更新代码、真实迁移或新delivery；测试和真实启用按Plan新增节分层。

后续中央事实：2026-09-10T01:08:20Z已超过旧临时引用01:07:45Z及多次300秒lease，8765实际HTTP仍ready/fresh=true/cursor3、execution_capability=false，无手工续签。但卡片缺少内容证明，故未把reader存活称为完整通过。

定点候选84a1837经中央逐读两个产品diff和新增测试，复跑CachedPlanProofRulesTests/CurrentBindingSelectionTests/SubscriptionProjectionRulesTests共13纯PASS0.034s，复用Owner单次原生72.482s/297Git证据、不冒称中央重跑。已合流f5015e81d3d4bebf2dcd06f54f6ff49e0c151bae。01:19Z受控重启原8765，无临时locator、无重新启用订阅、无新事件；待冷缓存完成后核实际卡片。

候选83403dfc2d2e61989d4210b6ebccbae583452d0d经中央逐读订阅模块、adapter/CLI/Graph/启动器改动及分层证据；复跑19纯规则PASS0.061s，未重复两项原生测试。本地整合6e8d598e6123413025db89077a9085a3fa03d964，不代表main发布。

2026-09-10T00:51Z：经已接受ADR0055/Plan的首次启用授权，中央核本机尚未配置、现有Q4当前binding确实存在且pending为空，再通过enable_subscription仅选择该Q4绑定，include_future=true仅含此绑定未来事件，不含新包/新绑定；返回enabled/revision1/execution_capability=false。未写正式交付/反馈/验收/close。

中央受控停止原8765、确认旧listener消失，以普通serve_orrery.py --port 8765 --no-browser启动，无--operation-context-ref，保存AI设置未改，仅进程DOCSITE_AI_ENABLED=0。独立Python进程实际读取本机设置ready/fresh=true/cursor3/1包；用户服务初始冷加载not-configured，须等Graph后台实际接入后再判断。真实五分钟lease恢复及超过旧01:07:45Z引用期限尚待后续观察；不在用户进程注入时钟、停用真实订阅或制造新交付。

本版停用是终态，无重新启用接口；仅原绑定范围连续读取，不自动接新binding。完整normal-recording真实工作流仍未验收，下文Owner候选限制继续适用。

## 定点返工：缓存底图与当前绑定证明版本分离

任务权威仍为 `d014e1c9b9195bdde3555c3f86b6ac9ac7209431` 的本Plan；代码起点解析并ff至 `0614373a508bec5d8317f07fd79877f622dc540b`。中央实际运行发现reader可读但卡片缺少bound_plan_proofs，返工仅改两个Observatory文件、既有HTTP测试文件和本Validation。没有修改Core证明接口、作者Plan、真实配置/服务/事件、State或根入口。

恢复准入首次出现11条participation Unknown，未确认、未写产品；协调台完成定向维护后，原任务公开refresh(False)为findings空，再正常明确L2确认至Scope52/expected36，local_work_allowed=true、review_ready_blocked=false。实际进程的collaboration/schema来自本树且正确`$defs`支持scope_release_history；备份`5d01ce010a42e3688da9be4d7f0f2e3b4085c8d37db105308d79871a597671de.json`。未自行维护其他树或循环准入。

确认问题与修复：

- 原prepare阶段要求当前Core proof.authority_sha等于缓存target SHA，projection join又要求current_sha等于缓存source SHA；无关提交导致SHA不同便无法利用同内容证明。现在保留Core原始current authority_sha，另附graph_authority_sha标识当前缓存目标，不改写任何源SHA或签名。
- 复用必须仍是Core真实当前proof，且原binding authority、当前proof版本、缓存目标版本、exact path/anchor/content hash一致；跨版本还必须有相同的非空bound/current blob。Core原有root/common/config、integration ref、工作内容及历史绑定核验均未删减。
- 当前proof为Unknown、缺失/冷准备失败、或Graph代际竞态时显式保留Unknown，不能退回旧exact-SHA快捷路径。仅无live proof target的旧兼容投影保留原exact-source行为。消费者完整性仍Unknown，不增加执行权。

分层执行：

1. 修改前 `python -B -m unittest tests.test_graph_operation_http.CachedPlanProofRulesTests -v`：4项用例复现失败，0.026秒（含12个失败断言及1个缺失proof错误），子进程0。覆盖当前/缓存SHA失配及原exact-SHA对未知/被改proof的错误放行。
2. 修改后最终纯规则与相关回归：`python -B -m unittest tests.test_graph_operation_http.CachedPlanProofRulesTests tests.test_graph_operation_http.CurrentBindingSelectionTests tests.test_graph_operation_http.SubscriptionProjectionRulesTests tests.test_task_operation_projection.TaskOperationProjectionTests.test_out_of_order_preparation_cannot_replace_latest_proof_or_retry -v`：14 PASS，0.037秒，测试内子进程0。含Graph代际竞态保留Unknown、旧/新异步证明不能乱序覆盖。
3. `python -B -m unittest tests.test_graph_operation_http.CachedPlanProofNativeTests -v`：1 PASS，72.482秒（夹具内72.324秒），297个本地Git子进程，500硬上限，外网0。使用真实临时LocalProject签名订阅、绑定与delivery；保留真实已提交planning输入原样，再提交无关临时State并推进integration：当前proof SHA变化、cached SHA不变、真实binding proof matched且卡片delivery=delivered；再修改临时Plan并推进integration：proof binding=unknown、即使cached SHA仍等于原binding SHA也不eligible，操作cursor未变。snapshot与卡片投影路径禁止Popen，实际0。只运行这一个定点原生用例，未重复原生全矩阵。

这项原生证据明确验证真实缓存输入/当前proof/卡片数据的join，不冒充缓存守护器自动失效/重建政策或用户HTTP/浏览器上线验收；测试只推进reader调度预算，未伪造ready源、签名、身份、内容或正式操作。未复跑旧HTTP套件；真实服务由中央在修复整合后继续核验。原Q4 normal-recording与真实长期到期观察仍按中央记录，不据此验收/close。

Plan: [完整交付范围](../implementation/plans/2026-09-09-q4-persistent-reading.md)

用户已接受ADR-0055。以下是6178候选工作树的分层证据，不是Canonical、真实服务上线或Q4整体结项。任务/代码起点均为 `d014e1c9b9195bdde3555c3f86b6ac9ac7209431`；原Graph四文件已公开释放并通过原生接续检查（Scope51、expected36、findings空、local-work allowed），State由中央独占同步，本候选不改根入口或State。

## 候选实现与限制

- 新内部Core订阅模块；CLI显式 `subscription-enable / subscription-inspect / subscription-disable`；启用请求必须含actor_ref、host_ref、精确binding selection、include_future，另传当前有效read context。缺省不读正式源；write context不能启用。显式一次性 `--operation-context-ref` 优先，不自动升级。
- 项目root/common/store身份、原签名来源/catalog/snapshot、issuer、撤销标记、当前anchor身份及有界签名high-water历史持续核验。允许同一author ref向前变化，但不加入新binding；这是原范围历史读取，不声称当前执行授权。原context记录及签名保持不变。
- 本机设置在Git-private受保护issuer目录。初始签名订阅与终止停用记录均不可覆盖，条件revision加现有平台锁；停用是本版本终态，没有自动重启用。正常恢复仅替换进程内300秒lease，不再prepare、不写context或snapshot档案、不新增服务/线程。
- Graph现有后台按5秒预算调用，失败2–60秒退避。HTTP只核验当前lease/订阅、读取旧投影，不续期或启动Git；停用/撤销/过期不可恢复时保留旧快照且fresh=false。读取事件/包/历史输出只含选择的binding，locator不进入浏览器；消费者仍Unknown。
- 基础引擎仍核验有界共享journal后过滤输出，不改变旧事件或旧schema。include_future=false时任意全局cursor变化均保守停止fresh；不隐式扩大范围。未完成操作也保守停止。选择外事件不会加入订阅投影。
- 写中断返回indeterminate；已有 `.prepared-` 证据阻止后续发布与读取，不自动清理或盲重试。续期不产生临时文件；人工停用/启用中断的故障证据留待明确处理。

## 分层执行证据

在临时目录运行，不操作真实订阅、grant、正式事件或用户服务，不启Team/模型/外网，不运行浏览器/UI测试。

1. `python -B -m unittest tests.test_read_subscription.SubscriptionRulesTests tests.test_read_subscription.PublicationRulesTests -v`：最初12 PASS，0.095秒，测试内子进程0。覆盖lease替换、不修改原签名记录、到期HTTP不续期、查询中停用、退避、过滤含无binding字段历史、缺省关闭、pending、future限制、回拨及CLI输入。后追加locator重定向纯规则，最终复核另记。
2. `python -B -m unittest tests.test_graph_operation_http.SubscriptionProjectionRulesTests -v`：2 PASS，0.006秒，子进程0；请求不调用query/续期，停用即stale；一次性locator不实例化订阅。
3. `python -B -m unittest tests.test_read_subscription.NativeSubscriptionTests -v`：1 PASS，29.715秒（夹具内29.666秒）；174个子进程，其中一个独立Python读进程，其余本地Git，350硬上限。真实LocalProject签发/签名启用，跨进程并越过原短期到期恢复，三次恢复不增加磁盘材料，新增真实delivery被读取；签名篡改、密钥移走、撤销、停用拒绝fresh，write拒绝。结束时所有创建的子进程均已退出。没有重跑该原生用例。
4. `python -B -m unittest tests.test_read_subscription.SubscriptionSourceRulesTests -v`：4 PASS，0.009秒，子进程0；源核验边界用受控替身，覆盖身份/actor/host/catalog/hash/选择越界、anchor替换/撤销、丢失high-water和snapshot身份。不能冒充真实权限/磁盘竞态证据。
5. `python -B -m unittest tests.test_graph_operation_http.SubscriptionHTTPTests -v`：1 PASS，56.119秒（夹具内54.44秒）；379个本地Git子进程，500硬上限；实际UnifiedHandler/HTTPServer、Graph provider/background、真实签名记录和原生读取。无locator启动该临时Graph，控制时钟越过300秒lease，新增delivery令HTTP cursor1→2；停用后的下一次GET为stale/fresh=false。HTTP请求线程子进程0、外部连接0；fixture listener/Graph workers结束时关闭。仅legacy HTML/AI入口用隔离替身，未验证正常桌面启动、用户端口或真实AI设置。没有重跑该HTTP用例。
6. 最终仅纯规则复核：`python -B -m unittest tests.test_read_subscription.SubscriptionRulesTests tests.test_read_subscription.PublicationRulesTests tests.test_read_subscription.SubscriptionSourceRulesTests tests.test_graph_operation_http.SubscriptionProjectionRulesTests -v`：19 PASS，0.058秒，测试内子进程0。含补充的存活reader common locator重定向拒绝；该补充晚于两项原生测试，未重跑原生矩阵。Native测试启动器另兼容exact `sys.executable` 路径（含Linux版本化解释器名），Linux未执行。

## 尚未声称完成

中央尚需技术审阅、整合、State/全局入口同步，随后由中央在当前Q4原选择内首次启用及部署并验证正常启动/真实到期恢复。未部署8765、未改保存AI设置；未做用户视觉体验、未写验收/close，也未完成Q4的normal-recording剩余。Linux平台锁/权限继承尚未在本机执行；同用户绕过私有目录权限直接删除停用证据不在合作式写入保证内。

## 临时恢复（不代表持续订阅）

2026-09-10 UTC：用户明确允许后，中央通过既有历史读入口取得ROOT短期读取，期限01:07:45Z；原8765已启动，健康接口ready、operation_reader_status=ready。仅本进程DOCSITE_AI_ENABLED=0，保存设置未改。实际GET /api/v1/workstreams/graph返回正式cursor revision3、execution_capability=false，新Q4卡片模型“运行待核对 · 部分交付”；没有新增交付/验收/关闭，不代表当前全部计划已自动记录。未做浏览器/UI自动验证。
