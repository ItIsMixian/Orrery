# 验收责任与多包读源接线验证

## 2026-09-18 中央整合容量修复

62bad9c已由中央限定审阅（仅512枚举常量/说明及对应完整session夹具/边界测试），候选36PASS/8.624s后合入6177cb0，整合36PASS/8.611s。验证记录追加冲突保留双方原文；用户理念草稿hash84C2C302…原样恢复，stash1978d5685aa2b93cf2d3ee7464d1c5a01c3dbf76保留。两个新增/改名测试已登记，未重跑原生重链。当前仍未真实补登：作者309c4ab的Scope84不能直接套用新准入；中央核新实际Scope后仅更新批次授权，再用原幂等key续接，旧cursor7保全。

## 真实Q4补登入口容量：Pending

独立本地作者309c4ab已冻结Q4三scope政策与中央决定，原Scope84准入通过。实际prepare在participation枚举280>256处拒绝；未签新context或写policy/source/technical/close，cursor仍7、pending空、订阅rev3/hash96b96d7c…保持。原Plan新增有界512枚举适配修正，最终inventory512/字节与安全门不变；不得从本段声称实际补登成功。

## 中央复审与整合90a7dbe

独立复审确认原P1关闭：签名快照覆盖旧bind/delivery的context/catalog/snapshot/撤销/事件/receipt与原输入；写前与技术当前性共用Git0检查，缺依赖清单时完整重验。独立纯seam验证旧bind撤销、delivery撤销、catalog漂移分别拒绝写前并使技术来源失效，未重跑重链。复用Worker最终13类原生证据，不声称生产迁移完成。

中央在原候选复跑81纯限定PASS/0.505s；合入3e6f629后与Graph迁移/集合/责任/图例组合为110个不同限定用例PASS/1.570s。新增11项测试已登记，原生用例单独promotion/heavy/600秒预算，不把合作式子进程护栏当全测试硬超时。用户理念草稿指定路径保全恢复且hash不变，stash6d77f0f80ae9663ba4f97dd405f64ee27e1a0685保留；未公开push、真实grant/验收/close或服务启动。

## 2026-09-18 参与历史枚举容量兼容修复（6178 Candidate）

Exact authority：`4ae218e22f898745f09f089f9d58a1a39a45226e` 的原 Plan 容量段；从原候选 `90a7dbe50fa9bcec51d92c14e9ca20a5a2951ae8` 接续，未 FF。中央本轮 pure L2 完整 CAS 后 Scope85/session `916ba60b499761e3adf279eeff3ec1107571fe163493b87e9fff743cb124ae26`、participation76、findings=[]、local_work_allowed=true；仅自身登记，原 expected 不扩。

实际 Q4 上次 prepare 在 `_coordination_inputs` 签发前因24链目录+256子条目=280超过旧256预算而拒绝，未生成新 context/source/操作。此次只把参与目录总枚举预算改为512，derived refs沿原公式变为 `2+512+5*33=679`；32 linked、最终union512、签名JSON128KiB/native session1MiB、路径/重解析点、当前性、冲突与权限门未改。不删参与历史、不截断、不仅取最新事件；既有快照仍按冻结 inventory 校验。最大成员数与最大枚举数组合仍可能超过union/字节上限，不能据此声称必可签发。

纯验证先在旧产品代码以24链/256子条目夹具复现精确 `controlled directory entry bound`。最终在 `CoordinationReferenceBudgetTests.test_observed_280_layout_old_rejection_and_full_current_collection` 使用完整 native session 格式、真实目录/文件/hash与受控成员映射，保留旧256预算拒绝→新预算完整402 refs/256历史子文件→加固定输入恰512保留/513拒绝/同ref不同hash拒绝。它复现实际规模，不冒充真实项目身份、各链分布或正式prepare成功。

`test_real_collector_512_513_enumeration_boundary` 验证33成员/512总条目产生完整679 refs，最终union拒绝；再加一个子条目到513，枚举自身拒绝。原259/423派生样例、512 union和128KiB边界、native格式/1MiB/重解析点、Unknown/冲突门回归保留。collector夹具禁止Popen/socket/create_connection，未签发issuer/context，不跑Git或原生重链。

命令：`C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest tests.test_local_operation_adapter.CoordinationReferenceBudgetTests tests.test_local_operation_adapter.InventoryCapacityTests tests.test_local_operation_adapter.NativeSessionReadCompatibilityTests tests.test_local_operation_adapter.RecordingPeerAdmissionTests -v`：最终36 PASS / 10.378s；两Python文件AST与`git diff --check`通过。首轮36项有5 ERROR，原因是旧collector夹具只含branch/integration/head三字段，不符合现有native session读取契约；仅将夹具补为完整有效session，未放宽产品validator。该失败与最终结果分别保留。

测试路由交接中央：新增 `CoordinationReferenceBudgetTests.test_observed_280_layout_old_rejection_and_full_current_collection`；旧 `test_real_collector_still_refuses_257_enumerated_entries` 改为 `test_real_collector_512_513_enumeration_boundary`。本Worker不修改CI/schema/全局入口。原作者309c4ab及固定幂等真实批次保持暂停，未重试prepare或写policy/source/technical/close；候选须独立审阅/整合，中央再按实际Scope更新作者授权。

## 2026-09-18 P1：历史来源在 prepare 后撤销／漂移（6178 返工）

中央独立审阅候选 `62a58d595e4732292af6c5a1447be09cb8e90c69` 指出：旧目标只在 prepare 检查；随后撤销旧 bind/delivery context，新 context 未改变时写前与当前技术投影未拒绝。此为原 ADR0062/Plan 范围缺陷，不新增接口、schema 或产品规则。原候选保留，不 FF/整合其他成果。中央精确确认 integration `1c33c86` 的本轮纯 L2；实际 CAS 后 Scope83、participation73、findings=[]、local_work_allowed=true，未改 peer。

修复在 local_operation_adapter/task_operations 两文件：prepare 完整核验旧签名 context/catalog、原输入快照、原输入内容、精确 bind/delivery 事件与完成 receipt、各自撤销标记；核验前后检查依赖指纹稳定，将依赖清单放入已有签名内部输入快照。写前检查与当前技术投影复用同一 Git0 指纹核验；旧快照没有清单时回退完整核验，不默许有效。订阅的既有技术当前性 stamp 和 Core applicability 消费同一失效集合，不另改公共接口。旧 expiry/Scope/session 不恢复执行权，也不以旧整个 inventory 的必然过期否决合法迁移。历史 close 保留，当前效力单独失效。

定向测试折叠在既有 `NativeAcceptanceReadSourceTests.test_historical_scope_migration_central_proof_and_preservation`：旧 bind 和 delivery 使用不同签名 context。分别撤销，以及各自 snapshot/context/catalog/event/receipt 漂移，加原 input 漂移，共13类；prepare 后检查真实 require_context、writer 授权 seam、source 签发拒绝；close 后检查当前性 helper、invalid_sources、close eligibility、applicability 和订阅 request-side stamp。catalog 损坏先由既有 high-water 拒绝整个读源，错误转换为 NeedsRevalidation，不要求此时还能返回有效投影。撤销/snapshot/catalog 六类另做完整 query（invalidated 或 unavailable，不冒称 fresh 有效），其余检查 request-side 不沿用缓存。故障只注入一次性夹具文件并恢复，不操作生产。校验段禁止 Popen；恢复后旧 write context 仍不可用，旧历史/订阅字节保全。

本轮实际证据：

- ResponsibilityTests、CentralDecisionInputTests、NativeSessionReadCompatibilityTests、RecordingPeerAdmissionTests：44 PASS / 0.366s。
- 六组订阅纯规则/签名历史测试及 DeliveryEquivalenceProofTests：37 PASS / 0.218s；与上一组不重叠。
- 最终代码复跑以上两组：81 PASS / 0.548s。
- 第一版完整重验实现：原生中央链11类故障 PASS / 426.671s，667子进程；耗时偏高，因此改为签名依赖指纹方案并补 catalog 两反例。该结果不替代最终版复核。
- 中间指纹版13类全重放：667子进程 / 444.109s，4个subTest ERROR，均为损坏 catalog 经 high-water 调用 validate_catalog 泄出 KeyError；非旧撤销获准。已在签名归档读取边界转换为 NeedsRevalidation，并明确读源整体不可用与验收当前效力失效的不同断言；未放宽拒绝条件。
- 最终指纹版原生链：`C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest tests.test_acceptance_read_source_local.NativeAcceptanceReadSourceTests.test_historical_scope_migration_central_proof_and_preservation -v`，PASS / 356.905s，667子进程；13类写前/当前性反例与六类完整订阅读回全部通过。最终3个Python文件AST及`git diff --check`通过。
- 未重跑 Solo 原生链或全仓 suite，未改 native review/collaboration/schema/Graph/全局入口，无生产授权、订阅、账本写入或公开 push。独立复审及整合仍 Pending。

测试中的1000子进程/240秒是每次启动子进程时检查的合作式上限，不是整个 Python 测试的硬超时；第一版在最后一次子进程之后仍进行了读回矩阵，因此总时间超过240秒。不把该护栏称为硬墙钟限制，也不把两次耗时当严格性能 benchmark。

## 2026-09-17 ADR0062 历史目标与中央/Solo接线（6178 Candidate）

Authority/code baseline：`e2dc7c4b8b04813cefc432fd111cf98ed728ef9f`；资源由中央在`b3e3aec`冻结，原生review/collaboration/schema及生产记录均未修改。原6178公开CAS只追加`tests/test_operation_source_evidence.py`；刷新后Scope82/session `3a7dbb07f3941c4ee2e9d05efe7af3d2665d4ae3880df043d39d6efbd41b515c`、participation71 current、findings=[]、local_work_allowed=true。该准入不是持续授权或其它peer维护。

实现：只读historical-acceptance-inspect从现有issuer/签名归档、完整账本与完成receipt提取精确旧目标，不创建issuer或发布context；内部临时只读能力不可用于writer。prepare保持当前Scope/身份，另核旧binding/requirements/输入指纹、精确交付与同项目/actor/host/worktree；新增技术输入不改变原input_refs。当前独立作者冻结决策，中央验收者与代录者分离，Solo必须同一已授权会话；旧凭据不复活。原requires_review保留，三处close门共同消费精确task migration，不生成native-review事件；用户/both责任、负面反馈/返工/撤销保留。历史Plan按已签精确commit读取并统一CRLF，不要求工作树回退。

公共query：`acceptance_state[].technical.technical_authority`与`technical.decisions[]`（assessment_id、decision_provenance、recorder={actor_ref,host_ref,session_ref}、trust_class=independent-author-attested）；包级`task_review_requirement`含original_requires_review、migration_id、historical_target_sha256、policy_sha256、coverage、approval_ref/sha、status/reasons。中央模式不声称独立人审或Harness认证。

Core在既有opaque Plan proof通道提供独立`migration_applicability`，保持delivery_equivalence原delivery-only拒绝；精确核当前registry canonical digest、包定义、输入要求、producer和全部实际blob对，适用决定有独立supersedes、不last-wins。consumer同对象挂`binding_plan_versions[ref].migration_applicability`，只有真实当前完整domain等全部门通过才解释旧registry；适用不等于技术passed/user accepted/可折叠。原close历史保留，技术文件变动或中央授权来源变化时当前效力保守失效；后者需重新核验，不承诺跨作者修订自动沿用。

### 已执行检查（解释器 `C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest`）

- `tests.test_acceptance_responsibility.ResponsibilityTests`、`tests.test_operation_source_evidence.CentralDecisionInputTests`、`tests.test_local_operation_adapter.NativeSessionReadCompatibilityTests`、`tests.test_local_operation_adapter.RecordingPeerAdmissionTests`及原SubscriptionRules/PublicationRules/SubscriptionSourceRules/SubscriptionUpdateRules/SubscriptionUpdatePublication/SignedSubscriptionHistory：71 PASS / 0.502s。
- `tests.test_task_operations`、上述ResponsibilityTests/CentralDecisionInputTests：39 PASS / 34.478s；含旧操作历史/幂等回归。
- `tests.test_task_operation_projection.DeliveryEquivalenceProofTests`及ConsumerDomainTests的current_closure_stop_and_feedback_rules、formal_plan_anchor_rejects_fenced_and_headingless_blocks：12 PASS / 0.031s；未改Graph测试。
- `tests.test_acceptance_read_resource_schemas tests.test_read_source_collection`：46 PASS / 0.515s；只消费中央资源，未修改schema/CI。
- 最终规则复核ResponsibilityTests/CentralDecisionInputTests/DeliveryEquivalenceProofTests：31 PASS / 0.074s；以上集合重叠，不相加冒充独立测试数。
- 隔离原生`NativeAcceptanceReadSourceTests.test_historical_scope_migration_central_proof_and_preservation`最终 PASS / 164.237s，619个子进程，硬计数上限1000/合作式240秒。真实临时Git、旧bind+delivery、原required review、Scope1→2、作者分支单调推进、旧write失效、公共inspect→prepare→policy→中央代录→close→原订阅读回→Core当前适用证明；中央和代录会话不同。旧binding/requirements/订阅及旧事件逐字保全，错误cursor/决策会话拒绝，证据改变后closed历史仍在且closure_current失效。delivery equivalence仍unknown，迁移适用matched；独立消费者域缺当前coverage时仍unknown，不假称可折叠。query/consumer query以禁止Popen检查Git0。
- 隔离原生`NativeAcceptanceReadSourceTests.test_historical_scope_migration_solo_self_review` PASS / 142.996s，575个子进程；显式同会话Solo旧目标完整技术收尾与Core证明通过。该次在最后添加公共inspect错误cursor/consumer域拒绝断言之前执行；新增断言由最终中央链覆盖，未重复跑Solo。
- 原生调试中四次失败分别为独立clone夹具不支持公共attach、夹具作者提交非单调、历史Plan新增读取未归一化CRLF、测试误读SubscriptionReader包装层；均保留失败事实，修正对应夹具/读取代码后才记以上PASS，未放宽原产品门。
- AST解析与`git diff --check`通过。没有运行全仓suite、用户服务、真实Q4授权/订阅/验收或close；不是生产启用或Graph真实联调通过。夹具的session/Scope设置沿既有LocalProject完整CAS构造，真实adapter/签名/receipt/读取不mock；不是生产账户或模型发言认证。

后续：中央独立审阅与Graph按实际字段联调，真实独立作者批次及原Q4 rev3保全另行执行。生产当前输入/registry/blob仍须到时重核，不把本隔离结果当正式历史补登。

## 2026-09-17 ADR0062接续：Pending

中央按9e73dea/7599cfb冻结字段bootstrap authorization-v2/source-v2两现有资源，未新增资源/事件种类、未改旧必填字段。18静态检查PASS0.120s，独立三路径审阅无阻断并复跑18 PASS0.122s；authorization hash b4fa06761e615ae491b916eb0fcb1607f881560b37f09726dab2e7843272cd96、source hash 79e586fc9f93822221a6d0dba436720dab93979a2867fd5eab00b044fb5ff651。新增8项已登记。角色、签名、完整覆盖、差异集合、替代与撤销仍由后继Core实现验证，不能由结构通过外推；新数据必须等代码/读者升级后启用。

独立只读语义审阅确认：0062相对0061新增中央/Solo职责及旧Q4任务收尾要求显式迁移，不是重复立项；未放宽体验/源码治理/发布删除。已按建议把原否决限定为仍适用且未明确解除/替代的否决，避免永久阻断合法返工历史。编号唯一、ADR相对链接与diff检查通过；不把文档检查当程序能力验证。

维护者同意旧Q4技术范围显式迁移，并确认后续中央授权会话技术验收、Solo当前会话自验。新决定/Design/原Plan登记已准备；旧Scope与目标binding、原requirements与新增技术输入及原native审阅要求须一并处理。当前没有新的产品资源、历史补登或迁移通过证据；既有110PASS不能证明本修订已实现。明确用户范围仍不能由技术结果替代。

## 2026-09-16 公共启用补漏中央整合

b03188bdaaadfa5b8b88c8a1d0baf90a59e5cb50已本地FF整合。两个产品文件最终SHA256与独立预审相同（continuation 6d9559ef…、CLI 1307a095…），独立预审无阻断；中央在正常隔离目录权限下复跑最终110项PASS38.529s。复用Worker公共inspect→独立作者批准→receipt→apply/幂等→双源读回的真实隔离链PASS72.935s/343子进程，未重复原生重链。12项新增回归已补CI登记，旧共享FixtureRun默认legacy保留。尚未操作真实Q4/生产anchor或补登验收，不把本节当真实启用完成。用户草稿恢复hash一致，stash b18ca15630d4b028e24f30e945d075c6f738e04f保留。

## 2026-09-16 中央整合检查

真实启用检查另发现公共链未完整：prepare仅发布receipt，测试用私有_preserved和直接write_anchor模拟外部步骤，不能证明公共材料预演/anchor CAS。已在原Design/Plan明确补齐原续接结果，尚待实施，先前81定向PASS不覆盖该缺口。Graph已在6a90正常准入开始接线，不因该独立补漏重复其接口核查。

d20dc2b7d60ba190a22465990b649a376144c675经原独立审阅者复核，原三项及59.4秒失败/161ms复核的反例均关闭，另9项纯边界PASS；中央候选81项PASS0.545s，本地合入66636cf602cc1af9b76ef91a0fffc52f88e533bc后同组81 PASS0.612s。没有重跑旧两条原生链或宣称真实部署。47个新测试（含两条原生与PolicyUpgradeJournal）分低成本/原生阶段登记，JSON与ID唯一性通过；全仓既存CI债务未清除。

中央在8b81bce独立运行旧TaskOperationTests.test_single_and_multi_agent_chain_has_zero_git_and_package_history：因未声明责任而拒绝completed-close，符合新门但旧夹具需迁移，已在原Plan追加唯一测试路径给原owner，不放宽产品门。用户草稿精确stash 397995b380767dc6d20f3abe08100db11911a3c5保留，恢复后SHA256一致。真实授权/订阅/验收记录未改变，Graph接线继续。

Status: Backend candidate self-check complete; integration / real activation pending
Authority: [Plan](../implementation/plans/2026-09-16-acceptance-and-read-source-contracts.md)

## 2026-09-16 公共启用链补齐与旧收尾测试迁移

当前原6178候选基线为中央稳定作者/代码`03cfd14519af9e927adb48cc264f61f954e62bea`，包含f24b7f0的同名Design公共inspect/apply补漏及Plan唯一追加`tests/test_task_operations.py`。公开append只追加该测试路径；其余原写集保留。无finding纯L2按中央本次精确条件CAS确认，最终Scope80/session `356be37598c2fc1a5226a54f263bcaa14b3f101d14bf4d76a5a1cc8fea8138dd`、备份`c92ff9c98c7d03a174d3743249a78908b04f5c37cf9848375a27372b4e06612e`，local_work_allowed=true/review_ready_blocked=false；自身part68指向03cfd14，active身份/claims未释放。该确认不是持续L2批准。

### 实现与调用边界

- `inspect_authority_continuation(root, continuation_id, new_anchor_path, actor_ref, host_ref, slot_ids)`（除root外均keyword）返回`approval`与`material_sha256`，供独立作者后续批准；不预要求已有批准，不签名、不创建issuer、不发布receipt，不暴露签名或私有文件路径。默认槽显式用`None`。原`prepare_authority_continuation(..., apply=True)`仍只发布独立作者精确批准的receipt。
- 新`apply_authority_continuation`要求continuation_id、receipt_sha256、author_sha、expected_old_anchor_sha256/revision、新文件及new_anchor_sha256、actor_ref/host_ref、slot_ids；`apply=False`默认只读预演/核查，返回ready或applied且writes_performed=false。只有显式`apply=True`执行。核已发布签名receipt、独立作者当前批准/祖先与high-water、精确项目/身份/来源/白名单、旧新版本和文件字节hash；receipt锁及有序订阅锁内再次复核，旧anchor原字节先备份，再用平台身份/hash fence原子替换。备份后与替换后均复核；错误/中断返回indeterminate、writes_performed=null及精确readback摘要，不自动重试。相同已应用目标只读确认，漂移/撤销/不同目标拒绝。
- CLI新增`task-operations authority-continuation-inspect`和`authority-continuation-apply`，沿`--project`与`--request` JSON传keyword；apply写入仍须request显式`apply:true`。没有修改集合API、Graph、旧strict schema、产品收尾门、真实订阅/grant/archive/账本或用户服务。
- `tests/test_task_operations.py`仅对本文件迁移后的收尾场景设置v2显式user责任，并从公共close_eligibility取得政策/证据摘要；原技术review门、单/多Agent、负反馈、幂等、消费者、重开/历史与无Git断言保留。共享FixtureRun默认仍legacy，避免影响外部import；旧registry漂移测试仍覆盖legacy。新增旧无配置completed-close明确拒绝且原事件历史不变的回归。负例同时核精确reason/eligibility，不因报错提前到责任门而删除验证。

### 本批实际验证

解释器`C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest`；没有运行全仓suite。

1. 最终selectors：`tests.test_acceptance_responsibility.ResponsibilityTests tests.test_read_source_collection tests.test_read_authority_continuation tests.test_read_subscription.SubscriptionRulesTests tests.test_read_subscription.PublicationRulesTests tests.test_read_subscription.SubscriptionSourceRulesTests tests.test_read_subscription.SubscriptionUpdateRulesTests tests.test_read_subscription.SubscriptionUpdatePublicationTests tests.test_read_subscription.SignedSubscriptionHistoryTests tests.test_acceptance_read_resource_schemas tests.test_task_operations -q`：**110 PASS，36.579s**。其中continuation模块15项：原4规则+11公共入口/签名存储/CLI测试；旧task_operations现18项。未运行PolicyUpgradeJournalTests或其它原生链。公共入口测试的source/author边界是显式隔离seam，真实签名、备份和平台替换不mock；不能以该层代替原生授权正例。
2. 单独运行`tests.test_acceptance_read_source_local.NativeAcceptanceReadSourceTests.test_legacy_preservation_and_two_independent_package_sources -v`：**PASS，72.935s，343个子进程（含夹具）**，限定750进程/240秒。已改为公共inspect取精确tuple→真实独立作者提交→prepare/publish receipt→公共apply预演/应用/幂等→真实双源读取；不再调用fixture.write_anchor模拟切换。原默认订阅字节保全且禁用另一源仅partial。该夹具是默认rev1，不冒称真实Q4 rev3/生产anchor已操作。
3. `git diff --check`通过。早期旧测试出现policy配对/公共输出字段及旧错误文案断言失败，已迁移并保留原负例语义；一次21项检查8错误，后一次17项仅缺review文案断言失败，最终上述110全PASS。continuation初次12项中2失败来自沙箱禁止Windows父目录pin句柄，保守返回indeterminate；获准隔离环境运行12/12及新增后的15/15 PASS（1.234s），未放宽平台门或mock掉替换。

状态仍为candidate self-check，不是独立审阅、生产部署或正式交付账本写入。中央维护State/DEVLOG/测试路由并安排后续独立作者生产批次；本任务result prepared、recording pending。下文保留先前阶段证据；其“缺公共CAS、测试直接改anchor”的描述已由本节候选实现与新原生证据补齐，不能倒写为早期已通过。

ADR0060/0061已由维护者确认。下列阶段记录分别说明资源准备、后端候选与尚未执行的真实启用；没有创建本项目新授权、反馈、close或订阅集合。原Q4单包成功不能替代本批多包与收尾通过。

## 2026-09-16 中央资源bootstrap

六个新增JSON Schema已完成，旧strict schema未变。中央10项静态结构/新旧拒绝测试PASS0.098s（jsonschema既有exclusive-fixture依赖；缺依赖环境明确skip，不增加默认runtime依赖），独立只读审阅无阻断；按建议明确None与legacy-default映射。测试已登记至CI映射，不声称全仓CI或签名/CAS语义通过。初次定向patch因JSON尾逗号未匹配拒绝，无文件修改，修正上下文后通过。

该bootstrap阶段尚无产品语义实现；后续实现证据如下。实际启用v2前须先部署新reader、保全旧Q4，再执行独立作者批次。

## 2026-09-16 原6178后端候选

基线/六资源为`f54beb498ac2f3edc1d798ac35c2c5ceb90c61b0`；公共Python接口补充读取自作者提交`08a543594388d6a1b4758b405bd99782b5fb62d0`同名Design，不FF覆盖现场、不改变资源。15路径准入已通过，local_work_allowed=true/findings=[]；最终session version为`e82dcabbb7168c470e0faa1f7e39afdfd21a3424be0fe64bc1633866701ed06a`，备份为`39e4c62b4a3d19a2d634dbb91eccfdd63a6d62b894bd3f9111c75eea238e1475`。中央负责State/DEVLOG/全局入口与测试路由；本候选没有改这些文件或六schema。

### 已实现边界

- v2独立作者policy完整原scope/责任/condition/assessor精确核验；legacy显式policy升级保持原requirements与bind历史，双CAS/幂等继续走原账本。技术来源须独立冻结输入或已核原生review，不能将自述passed提升成验收。
- 用户反馈与技术验收独立；completed-close绑定policy与证据digest，原native-review门继续生效。新负反馈/技术证据失效影响当前有效性，不删除历史close。订阅读取还复核技术输入/撤销依赖，不能只因账本cursor没变沿用旧结论。
- 命名槽与签名/CAS集合保持原默认路径；`inspect_subscription`补充可用于集合CAS的sha256。active存在但失效/禁用/遗失主文件且仍留history/lock时不隐式回退。集合不授写权；opaque ReadCollectionContext只有内部真实来源登记才可用于consumer。
- refresh共享60秒合作式deadline，HTTP currentness共享最多8秒、不等待成员refresh锁、不启动Git；Plan后台prepare的Git受剩余预算约束。成员与Plan proof均公平续接；失败保留源；16源/32bindings/完整bundle 2MiB；精确token不匹配拒绝旧请求。仅全体当前、同ledger/完整cursor且无pending才形成共同投影，consumer仍走原完整域门。
- 白名单加法保全receipt核作者commit/祖先关系、精确旧新anchor和原订阅材料；只写新receipt、不写anchor或旧订阅。链上限16、签名和精确身份/选择保全，不复活撤销。真正anchor切换仍由中央按其授权执行。

### 定向证据

解释器统一为`C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest`。没有跑全仓suite、启动用户服务、调用模型或网络。

1. 规则/私有签名存储/兼容/资源联合检查：以下selectors共71项PASS，2.979s；其中`PolicyUpgradeJournalTests`使用原isolated fixture的Git初始化/prepare，其余采用无进程规则或存储验证，不能统称全部Git0：
   `tests.test_acceptance_responsibility tests.test_read_source_collection tests.test_read_authority_continuation tests.test_read_subscription.SubscriptionRulesTests tests.test_read_subscription.PublicationRulesTests tests.test_read_subscription.SubscriptionSourceRulesTests tests.test_read_subscription.SubscriptionUpdateRulesTests tests.test_read_subscription.SubscriptionUpdatePublicationTests tests.test_read_subscription.SignedSubscriptionHistoryTests tests.test_acceptance_read_resource_schemas`。
2. `tests.test_acceptance_read_source_local.NativeAcceptanceReadSourceTests.test_signed_technical_close_named_slot_collection_and_revocation -v`：隔离真实签发/来源/账本/签名持久化链PASS，79.772s、179个子进程（含fixture设置）；正常技术passed不写human accepted；篡改独立技术输入后closed历史仍在、closure_current=invalidated；命名槽禁用后不可用。读取段显式禁止Popen，未以mock替代授权正例。
3. `tests.test_acceptance_read_source_local.NativeAcceptanceReadSourceTests.test_legacy_preservation_and_two_independent_package_sources -v`：另一隔离真实链PASS，81.583s、313个子进程（含fixture设置）；真实作者提交批准receipt、幂等保全、fixture模拟后续anchor切换，旧默认订阅原字节不变；两个独立grant分别bind/read，集合共同cursor可达ready，禁用第二槽仅它降级、第一源仍ready。读取段禁止Popen。这里的旧默认为rev1，不冒称操作过真实Q4 rev3；实际anchor CAS/用户服务部署不由fixture模拟证明。
4. 慢源公平性用受控时钟模拟每源9秒查询及每源161ms currentness（不是实际墙钟性能测量）；实际原生正例耗时另列。API精确token、证明shape/绑定过滤、缓存失效、无成员锁等待、总输出失败、签名篡改/CAS/history/禁用和不能伪造集合能力均有定向检查。

迭代中的失败不隐藏：首次原生链76.096s/179进程在测试传入未归档close证据时拒绝，修正为签名回执引用；第二次70.172s/179进程暴露无新账本事件时技术输入变化仍复用旧结果，已补依赖时效复核；第三次80.197s/179进程已通过失效检查，但测试误传disable身份参数失败，修正为既有签名后最终通过。另有纯夹具字段/旧mock兼容、升级后feedback仍比较旧policy的问题，均定向修复，不把早期失败计为通过。

### 保留的验收/迁移事项

- 未创建本项目新grant/continuation/slot/collection/反馈/close，未改真实Q4 rev3/历史/选择/原grant/原archive，未启用L2，不push或发布。正式交付操作记录仍待中央独立作者批次与合法绑定，不能以本页冒充正式账本写入。
- Graph组合投影/HTTP/完整Plan与consumer-domain联调、真实reader先部署和真实Q4 rev3保全/其它包正式补登，由中央与Graph原owner继续；本候选的无域状态保持Unknown，不宣称整轮真实接线完成。
- 旧测试中“无acceptance policy仍可新增completed-close”的正例需按ADR0061迁移为显式policy或历史replay验证；旧strict schema和历史事件仍保留。不为让旧正例继续通过而恢复隐式验收，也未越权修改Plan白名单外旧测试文件。
- 合作式budget不能硬中断挂起的OS读取；本实现不为超时另生线程/进程。不是内存调查结果，也不将这些功能检查推断为进程对象/内存问题的根因。

## 2026-09-16 独立审阅后三项返工

原候选`65c8278a92de2f4a027d0e37ba06ca495aa27d9b`保留，不冒称已整合。本次仅修改read_source_collection.py、对应测试及本Validation；其余产品/资源不变。自身公开准入确认已通过，findings=[]、local_work_allowed=true、review_ready_blocked=false；session version `54c8cb2a51c8aff7deaa0fcd00fd2bd67943b1afa4c58bd510a64d23855ae397`，原对象备份`2e07e21430ff0bd45b0044fe425c694a61770c865c4d7b2bb5cacd8b710760ba`。没有重新维护其它peer。

- 每源独立核数据与对应Plan当前性；一源失效不跳过其它源Plan核验。最终配置、账本、publication身份、请求token和总预算失效均撤销所有逐源current，不只撤销aggregate；异常不能留下此前的true。
- 公共Plan查询保留所有成员与健康源证明，失败源单独降级、总体partial。保留Core原始proof及authority_sha/source_fingerprint/prepared_operation_cursor/evidence_kind，绑定仍按授权选择过滤；失效证明清空，不由Graph合成来源。
- 证明调度从最后尝试源之后续接。真正失败且耗尽预算的源有60秒有界失败退避，使其它源能发布partial；这不是正面当前性TTL，HTTP每次仍复核。退避按slot/订阅/cursor分键、配置变化清空并随当前键裁剪。成功prepare仅因预算未能query的情况不退避，下轮复用prepared继续查询；失败源保留且退避到期会再尝试。

新增10项受控时钟/无进程回归覆盖逐源Plan失效与异常、撤销后健康证明保留及来源字段、最终配置/账本/读取异常/publication竞态、错token、总预算失效、慢失败让位与到期重试。已有成功prepare跨轮公平性测试继续通过。迭代曾出现25/26通过：成功prepare越过deadline被错误视为失败退避；现仅真实异常或非ready结果触发失败退避，修复后26/26通过0.328s，随后加入总预算回归。

最终命令：`C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest tests.test_acceptance_responsibility.ResponsibilityTests tests.test_read_source_collection tests.test_read_authority_continuation tests.test_read_subscription.SubscriptionRulesTests tests.test_read_subscription.PublicationRulesTests tests.test_read_subscription.SubscriptionSourceRulesTests tests.test_read_subscription.SubscriptionUpdateRulesTests tests.test_read_subscription.SubscriptionUpdatePublicationTests tests.test_read_subscription.SignedSubscriptionHistoryTests tests.test_acceptance_read_resource_schemas`：**80 PASS，0.537s**；`git diff --check`通过。本轮不运行PolicyUpgradeJournalTests或两条原生重链，不重跑全suite；旧原生证据仅复用，不能称本次新版本原生重验。

结果准备完成；正式交付记录仍待合法绑定/作者批次（recording pending），后续由中央独立复审、维护State/DEVLOG与测试路由。没有真实服务部署、grant/订阅/操作账本写入、用户验收/close、push或release。

### 近deadline失败的后继返工

独立复审对`8b81bce7141223468bfb419e7f4dd4080e1ccfeb`补充反例：data cost=0、每源currentness=.161秒，源one的prepare耗59.4秒后失败，失败当时未超时，旧退避条件未触发，后续轮次最终核验持续耗尽预算。新增`test_near_deadline_failure_does_not_starve_final_currentness`先在原代码FAIL（0.038s），准确失败于budget_exhausted断言；全部耗时由受控时钟模拟，不实际sleep或启动子进程。

修复将60秒有界退避应用于每个实际异常/非ready证明结果，而非只在异常当刻已超deadline时应用。成功prepare仅暂缓query仍不触发退避；每次HTTP复核、全局失效门、缓存键/上限与到期重试保持。新例连续五轮均partial并保留two/three的ready公共证明，one不重复抢占。与上一节相同selectors共**81 PASS，0.568s**，diff检查通过；没有重跑原生链或全suite。

本次先停在Skill旧参与观察引发的Unknown，未确认Unknown或改peer；对应owner完成同步后，一次refresh(False)得findings=[]，中央精确一次条件确认仅用于HEAD8b81bce/integration6a024e07d25e7167c0ca8d5ee6255c85c31d8555、原expected不扩且clean。公开CAS确认结果local_work_allowed=true/review_ready_blocked=false，session `1941d35eefe9715e09c3eaafb88d59b329d18f8bf6c3ffed931b93e5d084a155`、备份`0fbaa46393b1ce473838b546c20f58224f0520ff239ffe7bde51b94c95eb102e`。这不是L2持续批准或新产品权限。只改原三路径，旧test_task_operations责任迁移由中央另行处理；正式recording/真实启用仍pending。
