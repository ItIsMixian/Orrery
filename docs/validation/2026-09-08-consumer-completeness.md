# 已登记范围消费者完整性：隔离实现验证

## 中央收拢链整合（2026-09-09）

保全1a1f16a、当前收尾ae139ce、native覆盖e85cf000及未知线索修正73b461d组成的候选链已审阅，合流427924c84bf86859ae9c90083532574f97a6f6ae。中央仅复测当前收尾纯规则、native显示否决、close理由显示门及健康服务参数拒绝四项，4/4 PASS（0.006s），未复跑311秒Graph API链或161秒真实反馈回归。真实证据、各纯规则和UI静态核对保持分层；未进行实际UI体验、真实配置、关闭/删除、长期读取或发布。

## 收尾后反馈有效性补齐：定向验证通过，未启用

中央源码核对task_operations允许closed后的feedback且反馈不清closed，而consumer当前fully_closed未核接受状态变化。新十路径范围补共用的只读收尾有效性判定及真实回归；未验证前不将旧closed布尔外推当前消费者none。cancelled/superseded沿已有停止语义，partial门不放宽，不改变writer/权限。

作者 `8ab79b8370d884b6193d8bae0c2ff78040cf3d97` 已与原八路径候选 `1a1f16a2a19d98b9291bfe7d4c96d23ecb04fb1e` 合并保全于 `8b5ec0239074d7c2619134fea0aa1c5bb1aa1a02`；只有本Validation冲突，保留中央Pending及原候选全部证据。新增两路径为Core operation_consumer_sources.py及其测试，writer/schema未改。无损登记备份 `.before-current-close-scope-2547c64f-dd4b-416e-9cf2-09f9d53976c1.bak`；首轮53706仅两peer Unknown阻断且未确认/写产品，owner维护后91435正常本机确认/最终fresh L0、findings=[]、local_work_allowed=true、review_ready_blocked=false。

当前增量：Core `current_closure` 仅处理原Core receipt replay已验证的状态，不签发能力、执行close或修改生命周期。domain query对自身当次完整cursor前缀复用原 `_states` 取得有效反馈及其supersession，而非从UI状态词推断；这是同一有限前缀的一次额外只读重放，非新provider/后台/Git。来源与read能力在重放后继续核对。完整覆盖/无remaining/完整closed coverage成立后，completed需当前精确接受，并拒绝其后同覆盖的有效负反馈或接受依据替代；cancelled/superseded不要求虚假的accepted，但之后同覆盖有效负反馈仍使旧收尾unknown。旧版本、其它绑定和未核实反馈不触发本规则；新的有效收尾明确重新建立判断界限。

输出每包 `current_closure`（状态、原因，成立时有close操作/修订与reason），消费者状态与Graph producer共享这个Core结果。Graph删除独立close.reason/acceptance解释，只在同cursor、图代际、域来源、唯一有效绑定等原门通过后消费该结果；无该字段的旧结果不能自动收起。旧311秒证据不覆盖此修订。

新增验证命令：

```text
python -B -X utf8 -u -m unittest tests.test_operation_consumer_sources.ConsumerDomainTests.test_current_closure_stop_and_feedback_rules tests.test_graph_operation_pipeline.GraphOperationPipelineTests.test_consumer_close_reason_display_gate tests.test_operation_consumer_sources.ConsumerDomainTests.test_post_close_negative_feedback_requires_new_valid_closure -v -f
```

协调台单项重Git窗口会话 **85340 / exit0 / 3 tests / 161.074s / PASS**，结束即释放。前两项为纯规则/显示边界：三种既有close reason、后续同覆盖rejected/changes-requested、更新close、旧版本/未核反馈忽略、接受证据替代、partial/remaining/closed coverage不足，以及Graph仅消费Core closed结果并保留cursor/版本/域消费者门。后项为真实临时Local项目、真实作者域与read、bind→完整交付/accepted→completed close→同覆盖有效changes-requested supersede旧接受但尚未rework：raw closed仍true，域内上游消费者状态现在unknown，当前producer虽consumer none但current_closure unknown，不能折叠；显式真实临时reopen再cancelled close后恢复none/current_closure closed，原验收仍changes-requested，未伪造accepted。每次消费者普通query禁止subprocess，证明Git0。

实际superseded stop及其后负反馈为纯规则证据，非另跑真实生命周期；此轮Graph共享结果为纯显示分支和源码复核，未重跑311秒整条Graph/API链。未改变UI源码或运行浏览器/视觉/几何验收，未操作真实用户配置/授权/事件/服务。原候选、历史失败及先前PASS全部保留，本增量为技术复核候选，不是启用或发布。

## 2026-09-09 Graph只读收拢接线：候选实现与定向数据验证完成，未启用

### 同十路径的native依赖来源覆盖补齐

**后续安全收口（取代下述e85cf00初版的新鲜度筛选）**：active depends_on先按当前域输入精确核对覆盖；未覆盖时，即便确认/currentness/head证据不足也仍为Unknown线索并暂留，不能跳过后让局部none成为可收起。已精确覆盖的依赖复用原Core当前消费者结论，不因旧native元数据过期永久保留。只撤销可收起资格，不把未核关系宣布为真实消费者；cancelled/completed/stale生命周期及derived_from仍不当活动需求。显示守卫不再拿native确认/head状态作为忽略线索的条件。

仅重跑同一纯数据用例：chunk4d2c7b / **1 test / 0.003s / PASS**，14组分支；新增“未覆盖+unconfirmed/head漂移”两项暂留，与“已覆盖+完全相同旧元数据”两项仍不阻止收起的对照。没有新真实关系/事件、旧矩阵或UI测试。下文12组初版证据作为历史保留，不能外推本轮修正前已正确处理未核线索。

#### e85cf00初版（历史，按上段修正）

中央同范围复核指出：原 `_consumer_visibility` 仅核显式域/操作记录，未比较图中的native depends_on，因此局部域none可能覆盖另一条已知有效但未登记的依赖。新增显示层 `retain_uncovered_native_consumers` 只撤销可收起资格，不推导none或复制消费者/收尾判断器；在模型完成正式记录关联后、连线聚合前调用。

仅按真实字段识别当前依赖：relation_type=depends_on、lifecycle=active、evidence及dependency_status均confirmed、scope和两端head证据current，且节点current身份/范围/证据及实际head吻合。`effective_active_succession`不能用于此门：Core明确只对derived_from/absorbs接续计算它，depends_on为false不代表无有效依赖。取消/完成/过期边、普通derived_from、旧历史/未核实证据不成为新依赖事实。

native边只绑定workstream端点和required_for，没有package/input身份。仅当两端唯一映射到同plan包、输入文档的SHA/blob/registry版本与当前域吻合，且原package-inputs里端点对及stage精确对应、input_id确实属于Core当前核验消费者集合，才能认为此依赖已被域覆盖。多包host、域外/未映射端点、漏input、无法精确匹配的阶段均给 `native-consumer-outside-verified-inputs`、Unknown及relation_id，暂留上游。不会从任务名/标签/自由文本相似度推断阶段等价；如作者用“交付”描述validation等其它stage，此门不猜映射。已明确覆盖并有效收尾的消费者不会仅因native边仍在而永久保留。源关系和历史不修改。

`python -B -X utf8 -u -m unittest tests.test_graph_operation_pipeline.GraphOperationPipelineTests.test_native_dependencies_veto_only_uncovered_current_consumers -v -f`：chunk8ad0f2 / **1 test / 0.002s / PASS**。12组纯数据关联分支涵盖已覆盖、未映射、漏input、错stage/来源、多包映射、derived、cancelled/completed/stale、未核依赖、head漂移；输入源不变、工作包与节点标记一致、历史保留、Git0。不是native关系签发/真实currentness证据，也未重跑端到端Graph或任何UI测试。该守卫只收紧已成立的显示资格；不声明能发现系统外或未核实需求。

本段取代本段原Pending，不覆盖下文历史证据。依据 exact authority `c59672788078c81aa273e2e4625e40b798722a47` 的八路径Plan/Design；原W7.4恢复树/身份，无Core/schema写入。登记前完整备份Git-private session至 `worktree.json.before-graph-consumer-scope-2029d7b8-4557-4efc-ad6e-a94017d799f6.bak`，保留其余字段及历史。首次fresh仅两个已知peer Unknown阻断，未确认或写产品；协调台取得owner当前性回执后，会话33146 fresh退出0，findings=[]、local_work_allowed=true、review_ready_blocked=false。

### 实现层

- root/template服务显式可选 `--consumer-domain-path`，默认None保持Unknown；健康旧进程拒绝静默采用新参数。仅转发服务已有read context，不签发、续签、持久化locator或更改真实配置。
- 复用现有Graph后台及Core opaque prepare/query。后台prepare以图代际/来源/绑定前缀定位，独立attempt token阻止旧结果发布；普通snapshot/query仅核对，cursor不一致、图代际切换、当前Plan/registry/input来源不一致或失效均暂留。原缓存不保存正式操作/域证明。
- 显示资格另外要求唯一有效绑定、ready无作者冲突、完整交付覆盖、无remaining、当前有效完整close及域内none。`completed`仍核对accepted；正式`cancelled`/`superseded`允许有效停止收尾，不修改验收状态，不放宽完整覆盖/版本/cursor等门。
- 模型只添加可收起标记，身份、边、正式记录与历史未删。执行视图按标记收起；选中、搜索、显式链路展开暂留，历史视图不折叠。关闭按钮两处绑定与Escape统一走closeSelection，清理临时node/edge焦点并重绘；显式链路展开仍保留。

### 分层证据与限制

命令前缀：`python -B -X utf8 -u -m unittest`，仅隔离受影响数据/API；重Git窗口由协调台串行。

1. 会话12960运行 `tests.test_task_operation_projection.TaskOperationProjectionTests.test_consumer_reader_keeps_active_consumers_and_rejects_missing_domain` 与 `tests.test_graph_operation_pipeline.GraphOperationPipelineTests.test_consumer_folding_requires_complete_close_and_matching_current_evidence`：2 tests / 43.355s / exit1。前项PASS，真实已提交域+真实read+活跃消费者保留、缺域/坏域Unknown、普通查询Git0。后项在fixture部分交付时被真实授权门拒绝：缺少exact prepared validation；并非放宽门后通过。
2. fixture补显式partial-validation源文件、准备前登记及真实record_source后，仅重跑后项：会话13591 / 1 test / 311.225s / PASS。真实临时项目普通当前源→Core读取→Graph后台→UnifiedState数据/API→模型，覆盖partial保留、完整交付未close保留、完整accepted close+none可收起、pending reopen暂留、正式reopen恢复、Plan变化Unknown、read撤销stale、请求线程Git0、provider仅1次、磁盘缓存无操作证明、节点身份/边/历史保留。cursor、域authority、多binding为真实结果的负向关联破坏探针，非另发多个真实binding；错误图代际/无当前target为reader数据断言。
3. `tests.test_graph_operation_pipeline.GraphOperationPipelineTests.test_consumer_domain_option_requires_owner_restart_of_healthy_service`：chunk084706 / 1 test / 0.013s / PASS。纯CLI控制分支，模拟健康身份，禁止bind server/打开浏览器，不是运行服务证据。
4. `tests.test_graph_operation_pipeline.GraphOperationPipelineTests.test_consumer_close_reason_display_gate`：chunk863d6b / 1 test / 0.001s / PASS。纯post-query显示分支构造数据：completed待验收不折叠、accepted可折叠；cancelled/superseded不篡改原pending验收且可折叠；partial/remaining/覆盖不足/pending/cursor/版本不一致/present仍保留。不是签发能力或真实cancelled/superseded操作证据；无真实close，未重跑耗时链。

交互暂留、关闭一致性与动效仅源代码核对，未跑UI自动测试/浏览器/几何/字符串验收，实际视觉体验仍待用户。未启动或改动用户服务，未生成真实域/coverage/grant/key/操作，未改任务执行状态、删除身份、发布或推送。不得把隔离PASS写成当前真实项目已启用；中央负责整合后的State/DEVLOG及全局入口同步。

Date: 2026-09-09

Status: Plan-version targeted verification passed; prior five-case evidence retained; not enabled

## 中央整合（2026-09-09）

候选ad729b5fd6f3b0692cf0ec890798560d9c20bb1f经协调台及中央限定源码/接口复核后，合流d8eb13bbd06368edd8a27a6b99f08389fc379736。仅本Validation合并冲突，保留中央历史Pending与Worker全部失败/最终证据并明确历史标签；产品文件无冲突，保留中央较新的Plan解析器。整合树正式anchor纯检查与Plan换行回归共9项PASS（0.002s），未复跑175秒定向链或旧五项矩阵。没有真实域/授权/服务启用，也未实现Graph自动收拢。

作者依据：8f9416767fcf1bd65ec0f5694a74c55484989017；[消费者核验Plan](../implementation/plans/2026-09-09-consumer-completeness.md)、[Design](../design/consumer-completeness.md)、[ADR-0054](../decisions/0054-bounded-consumer-completeness.md)。原 W7.4 恢复树/分支，author 合入基线39b648de；真实 fresh 清除 peer Unknown 后，原生本机 L2 确认 Scope37 / local_work_allowed=true / findings=[] / review_ready_blocked=false。只写新 Core 模块、定向测试、一个隔离 fixture 及本文四路径，中央 bootstrap 的两个 schema 只读。

## 中央先前待验证记录（历史，不代表下文最终状态）
依据[ADR-0054](../decisions/0054-bounded-consumer-completeness.md)。待精确实现范围：明确登记域/任务集合/来源版本，全部必要来源有效才可给域内none；漏包/未知/过期/冲突不收拢，新增需求/重开使旧结论失效。长期产品代码使用不等于任务永久留图；收尾、未完成范围、用户查看与历史保留沿既有设计。当前没有产品实现或测试PASS，不启用真实配置，不把局部read结果提升完整。
### 2026-09-09 绑定Plan内容有效性：当时Pending

原Graph真实Local负例51052报告1项65.933s/exit1：无关提交且Plan blob未变仍none为正确对照；Plan用途/范围变更而registry revision/path/IDs未变时，旧close仍返回none，未满足版本有效要求。中央源码复核确认旧prepare缺少绑定版本输入，已在Design/Plan限定原四路径补显式已有read_context及绑定Plan blob预核；新正负例未完成，旧五项PASS不能抵消此缺陷。没有接受新的权限政策或启用真实项目。
## 实现与接口

- `prepare_consumer_domain(project_root, domain_path, *, read_context=None)` 只从项目配置的 integration_ref 读取指定 docs 域、registry、package-inputs 和各 scope Plan。核验 committed regular blob、源文档字节、ROOT/common、ref 前后一致；以当前配置和源 hash 保存在模块内部 opaque 对象中，不落盘能力/缓存。cf9025f 补充允许显式已有同项目 Local read context，为实际绑定定向预核旧 Plan blob；未提供/未预核不能使用旧收尾解除需要。
- `query_consumer_domain(prepared, read_context)` 只接受同 ROOT/common 的真实 Local read context。每次调用真实 query_operations 取得当次完整 receipt 前缀，并在前后核对域来源；普通 query 的 Git/模型调用为0。历史 read 的 `historical-not-revalidated` 仍单独保留，不升级为当前 grant。
- 完整性来自全部包的严格 coverage 声明与实际输入ID精确匹配；listed-only、unknown/ready观察字段不授予完整性。缺声明/重复/额外包/悬空端点/版本不一致阻止 none。包状态缺失、旧registry binding或多 binding 保持 unknown；明确仍需者 present，完整域内全部消费者明确完整收尾才 none。
- 来源变化后旧 prepared 对象永久失效，即使旧字节恢复也必须显式重新 prepare。操作 close/reopen 通过下一次真实查询更新，pending 前缀不能提前给 none。输出带域/registry/authority/source版本、cursor和原因；展示证据不关闭、删除或授予执行权。
- 上限：每文档256KiB、去重文档130份、总输入1024；外层包上限128，复用既有 registry parser 的更严格64包规则，不私改原注解契约。源读取先核大小再读blob；只支持受控 conventional/reciprocal Local layout 和直接 loose integration ref，packed/symbolic/越界/非普通文档失败关闭，不在 query 偷用Git。

## 隔离证据

命令（仅此模块，协调台串行重Git窗口）：

```text
PYTHONPATH=packages/project-orrery-core/src
python -B -u -m unittest tests.test_operation_consumer_sources -v
```

临时 LocalProject、真实提交的作者文档、真实 Local prepare/read、正式 bind/delivery/feedback/close/reopen。未使用 mock complete/ready 或假的操作 projection。普通 query 用 subprocess.run 禁行断言；故障仅在临时项目注入。

首轮5项通过，224.945秒。随后补齐 pending reopen、多真实binding、registry版本恢复后旧binding仍Unknown、缺整个coverage注解及非普通源文件场景；最终会话40838退出0，5 tests / 267.863s / OK。

最终批次运行期间维护者调整优先级：正式来源到Graph卡片进度先行，消费者自动收拢后移。按中央dad21b4顺序修订，正常结束已有测试后停止新消费者实施，四路径原地保全为dirty，未作为已审阅/已整合候选提交；不等待此包结项再做卡片进度。重Git窗口立即交回协调台供6178单项使用。

## 未覆盖与启用边界

未修改/配置真实项目domain或coverage，未写真实grant/key/反馈/close，未启动服务、模型或网络调用；未改Graph、UI、现有reader、其它Core/CLI或schema。未运行视觉/浏览器/几何、全项目suite或平台矩阵。文件目录替换与unsafe路径有定向例，不冒称穷尽所有OS级并发重解析攻击。此模块提供域内消费者证据，不实现Graph折叠；producer有效收尾/未完成范围/用户选中搜索展开/历史保留仍由既有Graph规则另判。普通候选不是正式Freeze、真实启用或发布。

## 恢复后的绑定 Plan 版本负例（未通过）

中央恢复原四路径后，无损恢复 session 的 expected_writes/验证面；原生会话 56494 exit0，Scope38、L0、findings=[]、local_work_allowed=true、review_ready_blocked=false。未重建 session 或丢弃原历史，未重新运行旧 5 项矩阵。当前只新增下列获准的真实 Local 回归，产品模块和接口未修改。

```text
python -B -X utf8 -u -m unittest tests.test_operation_consumer_sources.ConsumerDomainTests.test_changed_plan_cannot_reuse_closed_binding -v
```

协调台重 Git 窗口中会话 51052 正常结束：**1 test / 65.933s / exit1 / FAIL**。临时项目真实 bind→delivery→feedback→close，随后每步重新 prepare 消费者域；所有普通 query 均以 subprocess.run 禁行断言保证 Git0。

- 对照组：无关提交推进 integration，但 Plan blob 不变，仍返回 none；这一步通过，说明不能用整个仓库 SHA 必须等于绑定 SHA 作为修复。
- 缺陷组：仅把 scope Plan 的 Purpose 改为扩大的工作范围，registry revision=1、包/任务 ID、scope_ref/Plan path 全部保持，操作 cursor 仍为 revision4 的原 close。新 prepare 后实际仍为 none，而应为 unknown，断言失败。
- 实际绑定 Plan SHA：`70d98662fa77c76208fe5a780a5415113c4075f7`；Plan blob 从 `b8b02aeac6bdace068d2282642cafcf16b7d84b4` 变为 `2d0913f92c2e588d71a4e1b4a8eb2a91492e29e6`。真实临时 close cursor event SHA 为 `f8d96549622a13f5d68b17bfd4a79c49d605ef81155e6d1f2dae20edef6ae8d9`。没有变更当前用户项目的事件。

最小接口缺口：`prepare_consumer_domain(project_root, domain_path)` 只有当前作者文档，不知道真实操作绑定的旧 Plan SHA；`query_consumer_domain(prepared, read_context)` 才获得签发记录和完整 receipt 前缀，当前仅比较 registry revision/task ID/Plan path。真实 binding 含 authority_sha/path/anchor，但无对应 Plan blob/hash；历史 read context 的 snapshot.inventory 为空，不能把当前工作树 hash 当成旧绑定 Plan 的内容证据。普通 query 禁 Git，不能临时补 Git 读取，也不能扫描私有上下文猜授权。

待中央选择的最小方案：允许 prepare 显式接收已有同项目真实 Local read context，按其完整前缀中的绑定版本定向预核 regular Plan blob，并在 opaque 状态内保存 binding→已核 blob 证据；query 比较内容而非全仓 SHA，新出现且未预核的绑定返回 Unknown/需重新 prepare。该输入扩展尚未实施，不擅改 Design、schema 或签发记录。本新增失败证据使整个消费者结果仍未完成；旧五项 PASS 不覆盖或抵消本缺陷，四处改动继续保全，不宣称可启用自动收拢。

## cf9025f 绑定版本补齐（后续定向验证通过）

以上接口等待已由 exact author `cf9025f65fc4092376db48a075ffe4211ebe90b9` 的 Design/Plan 修订解除，原四路径不变。首次 fresh 5163 遇到两 peer Unknown 时未确认或写产品；两 owner 同步并稳定在 integration `3b3794a273453fe374275c7e7ffb39afc17f79ee` 后，最终 fresh 1864 exit0、Scope38、L0、findings=[]、local_work_allowed=true、review_ready_blocked=false。未用旧确认豁免新 Unknown。

实际实现：prepare 校验传入的真实同 ROOT/common/project Local mode=read 能力，调用完整 query_operations 前缀，仅对域内映射的实际 bind 按 `(commit, path)` 去重预核 regular Plan blob 与大小，并保留 anchor/包映射、binding_ref 和当次 cursor。历史版本独立上限128，每份256KiB；只读 Git 元数据，不必重复读取历史正文。未核实/不可读版本不能解除消费者。普通 query 重读真实完整前缀，只复用已核绑定且 Plan blob 与当前作者 Plan 相同的状态，前后保留来源和能力校验；Plan变更/新绑定返回 Unknown 和 `consumer-binding-plan-needs-revalidation`，不比较整个 integration SHA 是否相等。准备证据与 cursor 纳入指纹和可追溯返回字段，不保留能力 locator。

后续仅运行两个受影响定向用例，命令为：

```text
python -B -X utf8 -u -m unittest tests.test_operation_consumer_sources.ConsumerDomainTests.test_changed_plan_cannot_reuse_closed_binding tests.test_operation_consumer_sources.ConsumerDomainTests.test_prepared_binding_context_and_version_budget -v -f
```

协调台串行窗口中会话 **7127 / exit0 / 2 tests / 175.786s / OK**；结束立即释放窗口。

- 原失败反例改为通过：相同 Plan blob 跨无关提交仍 none；Plan blob改变但 registry/path/IDs不变，旧 close 现在 unknown。操作 cursor仍revision4，普通查询Git0。
- 未传read context、prepare后新出现而未预核的binding保持unknown；显式新prepare后active为present，后续close无需重新prepare即可none。返回的绑定版本映射是副本。
- write context、foreign Local read context拒绝；在历史Git读取后撤销真实临时read能力，prepare拒绝发布对象。
- 默认历史版本上限断言为128；在缩小的0/1阈值下，0预算于历史读取前拒绝，1预算接受实际单份绑定版本。未构造128/129份完整原生历史矩阵，不把这一机制证据写成已运行该全量边界。

旧5项267.863s保留为补齐前证据，没有重跑整批；旧生命周期用例已按新binding必须重新prepare的约定更新相应断言，其对应行为由新增定向用例覆盖。未增加schema、签发/续签/写权限、真实配置/事件/服务或Graph收拢。失败反例与中间准入结果保留在上文；普通四路径候选供独立技术审阅，仍不是当前用户项目完整性声明、正式Freeze或启用。

### 正式 Package 段落语义收口

中央同范围源码审阅指出宽松的 anchor + Package ID 搜索可误认围栏代码。后续改为复用 `planning_context._plan_blocks` 的正式用途块解析，并要求绑定 anchor 唯一；围栏伪块、缺正式 Package 标题、旧宽松标题、重复/错误 anchor 均不能授予版本有效。临时 Local Plan 同步使用正式 `### Package package-a: ...` 与 `package-package-a` anchor，不用宽松夹具冒充该语义。

最终命令：

```text
python -B -X utf8 -u -m unittest tests.test_operation_consumer_sources.ConsumerDomainTests.test_formal_plan_anchor_rejects_fenced_and_headingless_blocks tests.test_operation_consumer_sources.ConsumerDomainTests.test_changed_plan_cannot_reuse_closed_binding tests.test_operation_consumer_sources.ConsumerDomainTests.test_prepared_binding_context_and_version_budget -v -f
```

会话 **59460 / exit0 / 3 tests / 175.003s / OK**，对应上述正式段落修正后的产品版本；7127两项PASS保留为修正前证据，不混称同版。最终真实负例的 Plan blob 从 `1e8ff4d0a612215bbae4d54369a7e1153f3dd8b8` 变为 `14c981e6edd938265474feea0f738d2159f58cf7`，无关提交仍none、Plan变更为unknown、query Git0；另外两项确认正式段落与能力/预算边界。结束立即释放重Git窗口，未跑其它矩阵/浏览器/服务，未消费reset或购买额度。
