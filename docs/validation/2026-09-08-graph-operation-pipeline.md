# 正式记录到Graph隔离联调

## 2026-09-16 图回退修复实际读回通过

6ecad67修复经独立审阅及中央39纯PASS后部署至同一8765入口。检查时旧runtime PID41672已不在、端口拒绝连接，未强杀其它进程；正常启动新实例（启动PID327412仅为记录，后续须重核），本进程AI生成关闭、保存配置不改。

实际HTTP返回Graph/reader/proof ready，Q4为“运行待核对 · 已交付（沿用登记v11）”、eligible=true；C→D/E/Q4/K6、Q4→Q5/SMALL-CHANGE/SKILL-WORKFLOWS均显示“已有可用记录”。这是当前服务数据和卡片模型读回，不是自动浏览器体验验收。共享Q4范围正文与原绑定fe5f480一致；新证明只区分observation和要求定义，未重放cursor7交付、改grant、验收或close。

## 输入观测修复中央整合

6ecad674634c623e64f8274d920c465509a6c37b经独立源码审阅无阻断；中央相同五类39纯回归PASS/0.059秒，已本地快进整合，4项新增测试登记。共享Q4绑定Plan仅迁出纯调度段，内容与原fe5f480一致；输入观察按已有接口交付证据对齐，真正Q3/Q5缺项保持不可用。未改正式cursor7/交付/验收/close。实际服务更新和读回仍待本轮核实，不以代码合入代替。

## 2026-09-16 输入观测与交付要求分离：候选已实现，待整合读回

代码与权威基线 `2e796d11e14cb07277a57629d2842f501196a644`，范围为 current-binding-version-selection Plan 最新三路径段。原恢复树从 c48291e 正常快进，未维护 peer。中央通知6178自身观察同步完成后，本任务公开完整身份/版本条件 refresh：findings=[]，原范围 L2 依中央受维护者委托批准正常确认；最终 Scope52、local_work_allowed=true，participation73。确认备份 `95e4d9d52570f84c3d283b73ca0445fdd912c37fad8ebdd4cedd185a147c6210.json`，此前未确认 refresh 备份 `6b6abd7e4c512c00ec0397cb3fc17461bacc658e41ed6bd3c5e0b5ac0187afb2.json`，均在原 Git-private session-backups；expected 写集未增加，未确认 Unknown/Direct/L3。

Core `_delivery_equivalence` 只在比较相关输入的要求定义时移除每个 input 的 `observation` 字段，保留其它字段、成员、顺序与全部证据引用/blob严格比较；不忽略 Plan 正文或猜测章节语义。原组不变，证明仍保存完整当前输入组的摘要，来源失效/预核和 query Git0 不变；当前输入闸门继续消费当前观测。交付显示沿用不授予输入ready、执行、验收、close或消费者资格。

定向纯验证：

- 修复前新增观测组合测试 `2a1c22`：1项/0.015s/exit1，16组合中12种观测变化稳定报 related-inputs-changed，复现回退。
- 修复后38项PASS/0.061s（954a51）。补充真实显示模型的纯输入闸门检查时，夹具初缺必需source，39项/0.060s失败（98cd51）；仅补夹具来源，不改显示产品代码。
- 最终 `217816`：**39项PASS/0.059s/exit0**。命令为 `python -B -X utf8 -m unittest tests.test_task_operation_projection.DeliveryEquivalenceProofTests tests.test_graph_operation_http.CurrentBindingSelectionTests tests.test_graph_operation_http.CachedPlanProofRulesTests tests.test_graph_operation_http.RuntimeDeliverySummaryTests tests.test_task_operation_projection.TaskOperationProjectionTests.test_out_of_order_preparation_cannot_replace_latest_proof_or_retry -q`。

新增4项覆盖16种观测组合不撤销交付/不改原数据、10种输入定义与证据引用变化拒绝、证据blob变化拒绝、后台准备保留当前来源及完整摘要、当前unknown/available/unavailable/rejected仍各自显示原闸门。复用已有测试覆盖Plan证明缺失/变化、映射/依赖/来源失效、多候选、负反馈、旧验收与close不晋升、乱序及缓存；纯证明接缝有mock，不冒充新Local签发。纯测试禁止子进程；没有重跑原生/HTTP矩阵、UI/浏览器/几何/lint或启动服务，没有真实grant/事件/交付/反馈/close写入。实际页面更新由中央审阅整合后受控读回，本候选不宣称已部署。

## 2026-09-16 收口回退修复：Pending

实际ready/generation86/reader ready、cursor7，但Q4绑定Plan blob由2d2efea变de373d9；Git diff仅新增2026-09-16收口调度段，包范围未改。中央把该段完整移至独立调度Plan后，工作文件与原绑定fe5f480的debt-closeout diff为空。另已核输入观察未与C/D等交付对齐。待原Graph修可用性观察不影响交付范围等价比较，并审阅/部署/实际读回；不重放Q4交付，不把输入ready与历史交付混同。

## 当前registry11交付重新核对：Pending

维护者要求先完成Q4，再推进小修改快速通道。按正常workflow activation Plan的2026-09-15修订核旧三范围与E输入变化、独立作者授权、正式bind/delivery、同包读选择及真实Graph一致性。当前尚未新增授权或正式记录，不提前计为通过。

## 中央审阅、整合与实际来源核查

c48291e37ce7ea3f35d311d4b789d14578b06289五路径经独立源码审阅无阻断；中央复跑34项纯回归PASS/0.062秒及单项乱序回归PASS/0.021秒，合计35项（不累加Worker次数）。旧临时原生328 Git进程证据复用，未重跑。已本地快进整合；整合前两份非候选作者改动暂存保全，后逐字节恢复，stash b4aebfb3b13618e83939390a429e3a44a985cad0保留，product-philosophy未夹带提交。

实际只读订阅refresh成功，ready/fresh、Q4 registry7。新Core proof ready，但旧5/6/7的delivery_equivalence均拒绝related-producer-mapping-changed；只读诊断保留原异常，不改结果。Git对象比较确认registry7→11期间E.scope_ref由2026-09-08-debt-closeout.md改为2026-09-15-peer-conflict-observation.md，属于本规则要求拒绝的相关生产者映射变化，不是仅新增无关包。未把旧验收/close升级，也未更改正式记录。

因此代码范围已交并整合，不能称当前Q4已获得跨版本显示资格。8765未运行，未部署或做浏览器验收；后续如需当前版本正式绑定/交付，必须先按独立作者授权流程核范围与证据，不借只读订阅签写权限。当前阶段禁止真实操作写入的边界保持。10项新增测试登记；全仓既存CI欠项仍未结清。

## 2026-09-15 未变包跨登记版本：候选与定向证据

任务说明为 `9e10761a05461860d2e00cc1c05e0f1111582840` 中 current-binding-version-selection Plan 的精确五路径段；最终代码基线 `1f0fcda08438de6db08aef98007448c058d2a4c1`。原恢复树快进保留旧候选；原6178通过公开释放入口交出三路径，Scope56/expected33及原bytes备份 `8b9779b4ac83018f4ba36cef51393dabde732e9ba939b739c6e29cb5e28dae6f` 已核。先前Unknown未确认，等待对应修复和自观察后，本任务fresh findings=[]。

中央受维护者委托明确批准原五路径正常L2；实际确认理由记录该来源，不冒用E确认。公开确认、追加三路径、后继fresh确认完成，最终 **Scope51/expected11/findings=[]/local_work_allowed=true**，会话48962/chunk da8b00/exit0。原8条声明和释放历史保留；本次仅五路径写入。初次confirm漏传必填reason被公开入口拒绝，未写确认/追加；补齐理由后正常执行。原bytes备份依次为 `fe685c8fb05268bba7169e0ceeede6ea04fa246155c88565379d3d4ac94b9f87`、`09eba51315591ee98094f671f63c774418f040918f374e9baf2d0e6bd0dae0d7`、追加 `999ad2b038287707191089d96acaf794b46eacbbc5cbccd9dde5aba2a81ca9c4`、fresh `0da7de0d4ba82cda57c21bac70ceff075bef8eeeb97453cf4de53c4665966330` 和最终 `bed095e1f58cfe878b684dfb53b3441cb6b0d18700b91547b989dff679b7f5c8`，均位于原Git-private session-backups；refresh备份逐字节核对。

### 实现边界

Core在现有opaque `PreparedBindingPlans` 中增加独立的 `delivery_equivalence`，只从真实同项目已完成bind前缀、现有服务 `planning_input_paths()` 配置及精确提交对象准备；不接受HTTP参数或caller自报相同。核唯一旧/新登记来源、同包完整条目/task映射/scope_ref/依赖、相关输入组、直接producer登记以及输入证据blob；Plan一致仍需原证明。无关包新增不改变本包证明；缺失/重复/不支持来源、不同版本/路径/内容保持unknown。新增读取复用每文档256KiB边界，累计130个版本/路径槽，失败也计预算，不递归追链接；缺证据只禁本次额外交付沿用，不伪造consumer-domain。

查询复用原真实read capability、完整游标、来源内容和版本失效核验；额外核服务输入路径配置及已读关系指纹。普通查询不调用Git。证据仍经既有后台、attempt token、Graph generation与精确来源hash关联；无新线程、数据库、授权类型或服务接口。保守限制：输入证据只接受现有安全docs Markdown精确路径，缺失/片段或其它不支持引用拒绝；输入关系指纹变化需重新准备，不能用此前证明继续沿用。

Graph保留全部原record/events/history。唯一有效当前绑定仍优先；没有当前绑定、没有未验证/未来记录时，唯一完整证明的旧交付才能显示“沿用登记 vN”。证明同时匹配当前registry路径/hash/版本及完整package映射，不能只比较版本数字。旧负反馈拒绝沿用；旧accepted/close只保留历史，当前摘要验收和收尾均unknown、accepted_scope_count=0。运行轴、消费者完备、收拢门和真实写权限不修改。

### 本次执行证据

- `DeliveryEquivalenceProofTests` 与 `CurrentBindingSelectionTests`：首次18项中2项夹具失败，原因是纯夹具英文label被既有中文标签parser拒绝；改为有效中文夹具，未放宽产品parser。随后 **18项PASS/0.037s**（249255）。
- 最终纯回归：上述两类加 `CachedPlanProofRulesTests`、`RuntimeDeliverySummaryTests`、`test_out_of_order_preparation_cannot_replace_latest_proof_or_retry`，**35项PASS/0.059s/exit0**（488ae3）。覆盖唯一当前优先、单旧/多旧/未来及事件顺序置换、registry/Plan/hash/映射/依赖/输入证据缺口、配置和关系失效、预算、opaque拒绝假对象/深复制、旧验收/close不晋升、运行状态/缓存与乱序保护。纯证明测试明确mock内部提交读取与capability接缝，不冒充真实签发；真实边界另见下一项。
- 最小代表原生单项 `DeliveryEquivalenceNativeTests.test_real_binding_survives_unrelated_registration_but_not_plan_change`：**1项PASS/60.457s/exit0**（会话69552，c25c09），**328个Git子进程**。使用临时Local真实bind/delivery；只新增无关包并推进registry后，由实际reader后台准备证明和Graph模型显示旧版本交付。Plan未提交变更立即使opaque查询unknown，提交后新代际仍拒绝沿用。查询/失效检查阶段禁止子进程；其余进程只许临时目录Git且硬上限500，禁止socket连接。临时项目正常清理，无HTTP listener或用户运行配置变更。

未跑浏览器/UI/几何、旧HTTP矩阵、全suite/lint/compile或公开发布；未重启真实服务、写真实grant/bind/delivery/反馈/close。候选自检不代表当前用户页面已修好或已验收。按本阶段明确边界未进行真实正式交付写回；候选与本文件供中央审阅，State/DEVLOG/全局入口和部署由中央后续处理。

## 2026-09-15 待修复：未变包跨登记版本显示

实际8765 generation71读取global-execution-registry revision9／0594604、15包；正式操作reader ready，Q4记录registry7且remaining_scope=[]。只读Git对象比较确认Q4登记项相同、scope_ref Plan blob相同。代码_binding_role仍将较旧版本全部视为historical，当前摘要因此待核对；不是交付成果丢失。维护者截图已确认新Skill包可见。

下一步按对应Plan后继段只读准备可信等价证明与精确写面，Pending。未运行新测试、修改旧事件、部署修复或将原验收迁移为当前验收。

## 2026-09-09 当前绑定与历史版本选择：纯投影验证

独立任务说明 author：`230d1b39be006a16b57e2def596701c8ead67982`，`docs/implementation/plans/2026-09-09-current-binding-version-selection.md`；最初产品 base `581fb466ada9763adeff4920d631ba974aa700e6`，中央同内容登记后的最终 base 为 `44462a6b5fb1049abd3bd83c4db8afdb80b7387a`。没有将独立 author 分支合入 integration。原恢复树快进保留全部候选，原 expected 已覆盖三路径，未追加/释放。旧基线准入会话 38254 因 integration 推进被 CAS 拒绝；最终基线下本人 currentness 完成后，11 个 peer Unknown 由协调台另行处理，本人没有维护他树或确认 Unknown。随后会话 **96895 / 9ac024** 正常本机 L2 准入：Scope **41**、expected10 原值保留、findings=[]、local_work_allowed=true、review_ready_blocked=false。首写前读取上述 exact 说明并登记。

修改只涉及当前 summary 选择：先保留全部 operation_records 及各自回执/历史，按当前 registry revision、显式任务映射、真实 bind 引用匹配、Plan path/anchor、来源 ready 及内容证明区分 current/historical/unverified。可验证较旧 registry 的原 Plan 内容不必等于今天；它只作为历史，不能覆盖当前摘要。唯一 current 且没有未核实版本才可选；同当前版本重复、未来版本、缺必要证据、全旧、来源过期保持 Unknown。当前正式验收冲突和当前作者观察冲突仍阻止 eligible。不按数组位置、时间或最大 Scope 选版本，不把历史读取提升成写授权。消费者完整性与收拢函数未修改；保留全部历史 entry 也保留既有保守多 entry 门。

新增 `CurrentBindingSelectionTests` 为明确的纯投影输入测试；类内拦截 `subprocess.Popen` 和 `subprocess.run`，不签发 Local context、不调用 HTTP、socket 或真实服务。首先在修复前运行顺序置换正例，**chunk 3ba5b9：1 test / 0.001s / exit1**，旧+唯一当前仍 eligible=false，复现旧 blanket 多绑定判断。修复后初始四项 **62a09e：4 tests / 0.007s / PASS**；追加兼容单绑定与 Unknown 组顺序置换后最终运行：

```text
C:/Users/1/anaconda3/python.exe -B -X utf8 -u -m unittest tests.test_graph_operation_http.CurrentBindingSelectionTests -v
```

**chunk db2720：6 tests / 0.009s / exit0，PASS**。覆盖旧+唯一当前及反序、两份当前、未来/全旧及反序、bind/revision/Plan状态/SHA/path/anchor/任务映射缺口、跨提交匹配内容证明及三个错证明分支、正式验收/作者交付与验收冲突、作者来源未决、过期、单当前及相容作者部分交付。每次核对输入不变、全部 record 仍附着、已关联 history 未丢、current/runtime 身份不变、未获收拢能力；旧版 complete 不能覆盖当前 partial，原作者显示与只读来源维度保留。

本轮没有重跑下方 HTTP/真实 Local/旧矩阵、UI/浏览器/几何或 lint；没有改 Core writer/schema、消费者门、真实 grant、服务、模型、订阅或发布新 bind/delivery。纯输入 PASS 不能外推当前用户服务已经消费新逻辑。State/DEVLOG 与全局入口由中央整合者同步，本分支仅三路径。

2026-09-09后继：独立 HTTP 单项隔离验证已通过，实际请求/响应证明交付增量与引用拒绝；不重跑原直接数据方法矩阵、不触用户服务、不做UI自动验收。两路径边界见Graph reader Plan。

## 2026-09-09 HTTP 后继：限定两场景通过

读取 `478d9b3c5276609ee7042460ca708c1ca53168b6` 中原 b2b8bc3 的 HTTP 后继段及父 Plan/Design。原恢复树无冲突快进、全部原候选保留。公开追加接口在 peer current 后正常本机 L2 登记两条新路径，独立 fresh 会话 86218 返回 Scope 40、findings=[]、local_work_allowed=true、review_ready_blocked=false；原 8 条 expected 保留为 10 条，不恢复已转交的两个测试占用，也不引入 release 历史格式。当前实际写入仍仅本文件和 `tests/test_graph_operation_http.py`。

新测试用一个临时 Local 项目、一个临时 loopback listener 共享两场景：真实 bind/delivery 增量经 `UnifiedServer` / `UnifiedHandler` 的 `/api/v1/workstreams/graph` 返回；不存在及 write locator 均不能提供操作记录，HTTP 参数不能替换服务所有者的读取来源。真实 reader 的五秒读取预算不改，核回执游标、binding、交付、HTTP JSON 与 panel_html 内容；不把返回 HTML 当浏览器体验。

安全边界：只允许临时目录内 Git，两个场景合计最多 500 子进程；HTTP 请求线程禁止子进程；连接仅允许测试自有随机端口，禁止外部 DNS、UDP 和其它进程。保留真实 Graph provider/cache/read adapter。与本范围无关的 legacy AI shell 使用无 AI 的测试 HTML 注入适配器，避免其导入时 bootstrap 已配置 Broker；不覆盖正常启动器、完整页面组装、模型或真实启用。测试负责停止并核对自身 HTTP listener 与 Graph workers，不触用户端口或运行登记。

协调台交接独占窗口后实际运行（Windows / Python，原恢复树）：

```text
C:/Users/1/anaconda3/python.exe -B -X utf8 -u -m unittest tests.test_graph_operation_http.GraphOperationHTTPTests.test_real_http_increment_and_rejected_locators -v
```

会话 **84495 / chunk ed5a1a / exit0：1 test，33.683s，PASS**。两个场景合计 **402 个 Git 子进程，HTTP 请求线程 0 个子进程，外部连接 0**；未触发 500 上限或其它 I/O guard。测试结束时所有自有 Graph worker/watch 线程已停止，HTTP listener 已 join、socket fileno=-1，临时项目清理正常；随后释放重 Git 窗口。

四次真正 GET 响应均 HTTP 200、JSON、Cache-Control=no-store。第一次仅有 bind 完成前缀；第二次已出现同 binding 的真实 delivery operation ID、递增 cursor、complete 交付和“记录：已交付”可见 HTML。source_fingerprint 与 browser_delivery.projection_hash 改变，Graph generation/provider 次数不变，磁盘底图缓存不含 task_operations。后两次分别配置不存在/write locator，JSON reader_status=unavailable，packages/events 空、cursor=null；即使 URL 传入有效 read 引用也不能替换服务来源。200 不表示授予引用访问能力。返回体均未包含 read/write locator。

实际响应体 SHA256（依上述顺序；仅本次运行字节证据，不是跨运行稳定值）：

1. `87e7c2911b5c4ff760ed74e63023a4d8a0303a4a40644b2a216281255833dbd7`，1,752,228 bytes，ready。
2. `6e21ab9cb0eca7d79d09ccd069b7deb5c8b85f5dc39eff718a7ad0a7b6346b74`，1,756,466 bytes，ready。
3. `17d195c2b11cda69d1e28455538ed2754459f9e2aa32835a8223d9e6723154d8`，1,747,316 bytes，unavailable。
4. `17d195c2b11cda69d1e28455538ed2754459f9e2aa32835a8223d9e6723154d8`，1,747,316 bytes，unavailable。

首次运行即通过，无失败轮或产品修改。此测试固定临时项目的已提交 Plan 来源，不能外推正常启动器、跨提交重新核验、UI/动效、完整页面启动或真实部署；旧跨提交/数据/API 证据仍归属各自版本。State/DEVLOG/全局入口由中央整合者更新，本分支不扩写两路径之外的文档。

## 当前来源与乱序保护中央整合（2026-09-09）

中央核对2d89971主体和d40026b后续乱序修正，整合为ea5aae928c6b9b146436ec03952bae0170c7d4a5；产品与文档均无合并冲突。中央实际运行乱序调度单项（四子例），1项PASS/0.019s，未重跑106/94秒真实Local用例或旧矩阵。真实数据证据仍绑定2d89971主体，后续token保护由纯并发回归覆盖，不混称整套同版重跑。未配置/续签真实read能力、启用服务或自动收拢。

## 2026-09-09 当前来源跨提交：限定实现与定向证据

Exact author：`505fdda1353d4f998ea2eeb67e67f86ef2f9dddb`，父Design的绑定内容证明与graph-operation-reader Plan六路径。恢复树FF到该版本，保留ad729b5/45e2aca/CRLF基线。完整Git-private session字节备份后仅维护准入字段、六路径与定向验证登记，非相关字段逐值保留；初次fresh因两peer participation Unknown阻塞，没有确认Unknown。原owner维护后会话68210正常fresh返回L0 allowed=true、findings=[]、local_work_allowed=true、review_ready_blocked=false。未重建session、写旧历史或更改真实操作授权。

真实负例会话90314：`tests.test_graph_operation_pipeline.GraphOperationPipelineTests.test_normal_current_source_keeps_progress_across_unrelated_commit`，**1 test / 37.894s / exit1**。临时Local真实bind/delivery后仅增加无关文件并推进配置的integration ref；没有固定SHA覆盖，实际provider来源模式为committed-integration-ref、Plan内容不变，卡片却是“记录：待核对”，断言预期“记录：已交付 · 验收未核实”失败。此前固定SHA六项PASS不能覆盖这个问题。

实现：Core在既有operation_consumer_sources提炼共用的绑定Plan版本核验，并提供独立opaque `PreparedBindingPlans`。路径/旧版本仅来自同ROOT/common/project真实Local read能力的完整bind前缀；当前版本只取配置integration ref；核regular blob、正式Package anchor及内容一致，当前文档128/历史版本128/单份256KiB有界。原始commit内容hash与工作副本CRLF/LF字节hash分开保留，不改作者字节。普通query重核opaque/read/source/prefix，Git0；输出仅为内容一致证据，消费者继续Unknown，不产生收拢能力，也不要求consumer-domain声明。

Observatory仅在现有Graph后台刷新/失效检查生命周期准备证明；失败沿该后台最多每30秒重试，不新增线程/服务/轮询器，交付/反馈不因其receipt变化重建整个provider。慢Git阶段不持有Graph或reader锁；普通快照按原5秒read预算查询且不调用Git。证明绑定Graph generation、来源fingerprint、当前Plan SHA，合并期间代际变化即移除；固定预览不使用当前证明。卡片继续保留原registry revision、task mapping、path/anchor、ready与作者冲突门，跨提交还需精确内容hash；原同SHA分支不变，执行/整合维度和Unknown消费者锚不变。

会话15466：以下两项 **2 tests / 106.826s / exit0**。全部在既有临时Local夹具中用真实签发/记录及Git提交；没有用户项目事件或服务配置变更。

```text
python -B -X utf8 -u -m unittest tests.test_task_operation_projection.TaskOperationProjectionTests.test_binding_plan_proofs_require_real_context_and_prepared_completed_binding tests.test_graph_operation_pipeline.GraphOperationPipelineTests.test_normal_current_source_keeps_progress_across_unrelated_commit -v -f
```

- Core：新绑定未预核保持unknown；伪造版本表、consumer-domain对象与write能力不能冒充绑定证明；撤销read后unknown；修改返回dict不污染opaque状态；query与拒绝非法能力期间拦截subprocess，Git0。当前文档/历史版本预算用缩小为0的阈值证明拒绝，不冒充实际128/129矩阵。
- Graph：真实正常来源冷启动已有旧绑定，无关提交同Plan恢复正式卡片进度；故意让真实committed-document读取在后台阻塞/失败，快照在5秒断言内返回并保留交付记录/待核对；后台重试恢复而provider仍仅1次。实际UnifiedState数据方法生成的卡片状态与panel_html一致，普通请求线程禁止subprocess；非HTTP/浏览器验证。
- 相同registry/IDs下只改Plan内容后证明unknown，原交付记录保留；合并快照时模拟代际发布竞争会丢弃旧证明；真实固定旧版本预览不混用当前证明。磁盘Graph缓存不含task_operations/read能力。

最后追加已验证磁盘缓存再次启动与错内容hash的分支，单项复验会话22271：**1 test / 94.574s / exit0**。实际cached-current启动后后台重获证明，provider_runs_since_start=0；仅篡改投影中的内容hash时卡片待核对。该次同时重过上述Graph正常来源/失败在途/变更/代际/固定旧预览分支；Core定向项沿15466结果，产品源码未在两次通过之间改变。不重复旧411秒六项或消费者全矩阵。未运行UI/浏览器/几何/lint/compile/全suite，不启动loopback服务，不调用模型或改真实grant/key/read locator，不解决一小时read失效/长期续读/生产启用，不执行自动收拢。

## 2026-09-09 中央卡片候选整合

### 跨提交候选的乱序发布复核

中央审阅2d89971指出：两个不同target准备重叠时，旧请求晚完成可能覆盖新proof，且新attempt的无限重试预算阻止恢复。此次在相同六路径内仅改reader发布/失败重试门、测试和本记录：每次真正开始准备生成独立attempt token，成功发布与失败重试时间更新均须仍是最新token；A→B→A也不能误认第一次A为最新。Git/核验仍在锁外，普通snapshot接口和后台生命周期不变。

轻量调度用例 `tests.test_task_operation_projection.TaskOperationProjectionTests.test_out_of_order_preparation_cannot_replace_latest_proof_or_retry` 用Event精确控制乱序，mock仅限准备/查询接缝，所有subprocess拒绝；不冒充真实Local签发证据。修复前chunk b199f3：1项0.015s/exit1，实际断言旧proof覆盖新proof失败。修复后最终chunk262491：**1项0.017s/exit0**，含旧请求成功/失败以及A→B→A共四子例；新proof、target、成功后的无限重试预算保持，重复新target不再准备。之前0.016s通过为前两子例的中间结果。

本修订未重跑原生长测试；15466与22271仍是2d89971主体的真实Local数据/API证据，本次新增证据仅覆盖乱序调度修复。没有UI/服务/真实权限变更。

usage中断后确认所有相关旧turn已终止，不再沿用旧稳定窗口等待；中央保全两份自有待提交文档后，将45e2acab5ab786efda28e5b559b717fbf7f48a26合流为7cacae6915c38b122de4500ffbd001e8ecedccb3。协调台与中央已分别审阅限定产品/测试变化；复用Worker会话89094六项411.444s/exit0证据，不重复长批次。未启动/重启服务、配置真实locator、运行UI自动测试或生成用户操作记录。LF测试输入边界与CRLF缺口继续保留，不将源码合流称真实启用。

Date: 2026-09-08

Status: Isolated data/API verification passed; production activation not performed

Plan: [债务收口](../implementation/plans/2026-09-08-debt-closeout.md)。本次明确授权隔离数据/API联调，UI自动测试仍禁。真实Core记录/签发只在临时项目，读only context到reader和Graph交付变化；覆盖completed/pending、幂等/失效/越权/多binding/close-reopen，未知消费者不收拢。证据不足不称生产已启用，禁止调用模型和用户服务。

## 范围与准入

Exact author：`755adb628e908cab9bcbb04eb00027a9a95cce90`，实施线二。原恢复树合入为 `39642d00ac557f0d35ab21374c25b856eca4831a`，保留已验收的 `fc71b42` / `f16169f`。登记5路径Scope34；两个peer Unknown经协调台机械维护后，fresh/confirm会话88321返回findings为空、review_ready_blocked=false、L2 allowed=true，Scope35。未确认或豁免Unknown。

实际新增两个测试文件与本记录；没有修改允许范围内的reader/cache产品源码，也没有修改experience、Core、schema或服务配置。此前正式记录链是“未配置”，本轮使用真实临时签发与记录填补隔离联调证据，不把现有用户项目强行配置为ready。

## 实际执行

Windows / `C:/Users/1/anaconda3/python.exe`，原恢复树运行：

```text
python -X utf8 -m unittest tests.test_task_operation_projection tests.test_graph_operation_pipeline -v
```

最终会话90922：exit0，**5 tests，104.348s，OK**。由协调台分配独占重Git测试窗口，结束后立即释放。所有Git仓库、授权锚、签发密钥与正式操作记录均由既有LocalProject夹具建立在系统临时目录，使用真实Core API；夹具正常清理临时项目，Graph后台worker注册close清理。没有mock ready来源或修改任务状态取得成功。

| 检查 | 实际边界与结果 |
| --- | --- |
| 完整链路 | 真实prepare write/read、bind、delivery、规范化接受反馈、close、reopen，经TaskOperationReader和WorkstreamGraphDelivery进入实际UnifiedState.graph_delivery_payload数据方法；实际Core relation provider与projector生成底图，API指纹与browser_delivery projection_hash随记录变化。PASS |
| 未完成与幂等 | 仅在临时文件原子发布后注入OSError，保留真实pending intent；完成cursor停在bind，delivery未提前出现；同key恢复与再次重放不重复事件/指纹。PASS |
| 失效来源 | 撤销临时read locator后保留之前packages/events，状态变stale且指纹变化，不授予执行能力。PASS |
| 越权隔离 | write locator、异项目root和不匹配common均返回unavailable；正常read为ready，事件不泄漏context_ref，页面不包含read locator。PASS |
| 多binding | 临时独立作者修订与Scope2正常登记后，保留同一包两个真实binding；各自scope_revision和binding_reference完全匹配，显示多绑定冲突而非任选；消费者仍unknown。PASS |
| 不回写缓存信任 | 正式操作仅在服务内存投影叠加，底图与持久化缓存projection不含task_operations；close后Graph保留unknown锚点，reopen保留两段历史。PASS（完整链路用例内） |

## 中间失败与限制

首轮5项中3项通过，2项夹具错误：修改grant scope_revision未同步临时Scope登记；反馈note非空被Core“仅规范化决定”规则拒绝。修正夹具后，完整链路通过；第二次绑定仍携带旧binding_ref被Core正确拒绝，修正bind调用后单项通过。最终使用修正后的完整两文件重跑5项全通过；未放宽任何产品批准或strict schema门。

这里验证的是API交付数据方法与其生成的browser_delivery内容，不是HTTP路由覆盖、JavaScript执行、浏览器视觉或真实用户反馈验收。没有运行旧UI/几何/全suite/lint或自动浏览器检查；没有启动loopback测试服务，未操作8765/43872/43871，未调用模型/雷达/外网。真实项目grant/key/反馈/close与生产启用仍未执行、未授权；普通源码提交不是正式跨平台Candidate Freeze或发布。
# 2026-09-09 卡片进度覆盖复核

中央读取task_operation_projection.py的attach_operation_records与GraphOperationPipelineTests：前者附正式记录和说明但未投影卡片status/visual；后者验证receipt数据、hash、历史与Unknown锚点，未断言卡片交付/验收进度自动变化。原五项PASS仍有效，但不能证明当前卡片自动进度完整结果。graph-operation-reader Plan追加后续五路径收口范围；待原Graph当前消费者候选交付后顺序执行，本段尚未实现/测试，也未修改真实来源配置。

## 2026-09-09 优先接入卡片进度（隔离数据验证通过）

维护者最新优先级以 exact author `dad21b4856125bcec60dd7015263e0a656bc7761` 为准：消费者四处未提交改动与已结束验证保全，先完成本段五路径。原恢复树 HEAD `4537af67baddd11c005ad51f47dbeaeec7082832`；fresh 原会话 79464 正常结束，findings=[]、local_work_allowed=true、review_ready_blocked=false，正常 L2 确认后 Scope 38。没有重启或豁免 Unknown。

实现把唯一、精确当前绑定的 ready 完整回执前缀投影到卡片 status/visual 与短摘要，明确使用“记录：”维度。分别呈现交付、局部/完整验收、收尾、重开；验收逐项匹配交付版本与 coverage，不以少量 accepted 行推定全包验收。作者观察独立保留，缺少反馈不等于拒绝作者观察；明确冲突、过期、多 binding、错版本的卡片显示待核对。不更改运行身份、运行观察、整合轴、消费者判断或节点 ID；不修改布局/动效/缩放/聚焦代码。

测试夹具扩展为真实临时项目的已提交 Plan、注册文档与独立作者观察，真实受控 Local bind/delivery/feedback/close/reopen，经 reader 和既有 API 交付；断言卡片 status/visual 和 panel_html 中对应可见文案。补充缺失/相容/冲突观察、局部 coverage、pending、stale、错注册版本和多 binding；accepted + changes-requested 混合范围显示待返工，与作者 accepted 的冲突显示待核对并保留双方。

在协调台后续独占重 Git 窗口运行 `python -B -X utf8 -u -m unittest tests.test_task_operation_projection tests.test_graph_operation_pipeline -v -f`，会话 89094 正常 exit0：**6 tests / 411.444s / OK**，结束立即释放窗口。完整链路断言卡片依次显示“记录：已交付 · 验收未核实”“记录：已交付 · 部分验收”“记录：已交付 · 已验收”“记录：已收尾”“记录：已重开”，相应 visual 为 ready/ready/accepted/accepted/review；同一 planned identity、current=false、Unknown 消费者锚点保持。来源过期或错绑定降为待核对，不用最后一份 binding 覆盖多版本汇总。

没有更改真实 grant/key/read locator、用户项目记录、服务启动配置或自有 43872 服务。UI 自动测试、浏览器与几何检查继续未运行；真实启用由中央另行准备，这里不声称当前用户页已消费正式记录。

首批会话 38077：6 tests / 262.223s / exit1，越权和多绑定通过，4 项卡片进度断言得到“记录：待核对”，未达到本段通过条件。静态定位新夹具的 Windows 文本写入将 Plan 变成 CRLF；已把本测试文件内的临时作者文档写入明确限定为 LF，再排队复验，没有修改产品绑定门。

兼容限制：Core `planning_context.py` 的 `_plan_blocks`（Package ID 抽取第 41 行与 `ids != [identity]` 精确比较第 44 行）使用 `[^\n]+`，对最小 `Package ID: package-a\r\n` 会保留尾部 CR。若正常作者 Plan blob 同样为 CRLF，严格段落提取也可能报 `plan-purpose-ambiguous-block`，使当前绑定缺少 anchor。本段 LF 夹具的 PASS 不能证明 CRLF Plan 兼容；这是五路径外的 Core 兼容缺口，已报协调台，不在这里扩大修改或放宽版本匹配。
