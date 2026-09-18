# Graph多来源与责任收尾消费验证

2026-09-18后继：单字段标题在运行未知时仍保留明确的“尚未开始/部分交付”，不伪造正在执行或受阻。个人验收数据更新后，原测试假设项目永远至少两个pending导致1FAIL；改为仅在测试内明确构造两个pending样例，保留不误判用户验收请求及模型不改输入的原断言，不修改生产记录来迎合测试。

## 2026-09-18 中央直接恢复单一顶部状态

按49c5d94范围由当前会话直接修正，不委派。渲染顶部只使用experienceCardStatus从已有visual取单一短标签；不解析任意n.status来产生验收事实，不改颜色、后台多轴记录、详情和历史。可靠暂停/离线沿已有单个runtime label，模块总览保留计数。原多轴串仍可在详情及可访问说明中读取，不再挤入卡片顶行。

PackageColorLegendTests 5PASS/0.208s，新增Node实际行为检查包含8种主状态、unknown不因文本“已验收”升级、只读对象不变、模块总览与离线兼容，并断言真实顶行改用新函数、详情仍消费原状态。遵守用户禁止浏览器自动化限制，未声称浏览器截图验收；真实服务载荷检查另续。此修正不登记其他包验收，也不改Q4 cursor10。

## 2026-09-18 顶部单一状态恢复：Pending

用户明确指出已确认预览只有一个顶部状态，当前render把完整n.status多轴串直接绘制导致溢出与噪声。本会话自行修正，仅标题行展示与相关JS行为检查，不改正式事实/颜色，详情保留多轴。未将其他包状态伪改为完成；后续按既有证据继续收口。

## 2026-09-18 中央审阅与整合默认单源发布隔离

候选e239181已独立审阅无阻断（独立32限定PASS/1.788s），中央候选53PASS/1.846s，owner提交后Scope66/session current/part87/findings空且clean后快进整合；整合53PASS/1.832s。保留每请求Core当前性、source/epoch/revision/cursor拒绝，无超时预算上调/TTL替代。新增4测试已映射；复用原候选真实Q4并发只读证据，不重跑原生重链。用户草稿hash一致恢复，stash14dfa2498b7f031c28a8b3087b065cf39310d48a保留。实际可见8765服务部署与页面核验在本段之后另记，不把本地合入作实际生效。

## 2026-09-18 真实已关闭Q4显示饥饿：Pending修复

原Q4最终账本cursor10/close有效、三技术范围通过，8765仍连续checking/operation-source-busy。原owner只读3次GET约1.46/1.18/1.22s；后两次UTC15:02:47.553/15:03:29.417均generation150/provider_runs2/refreshed_at14:48:23.047，证明不是等待底图生成。进程CPU约42s增长38.46s，未取栈或逐阶段耗时，不能断言具体Core函数或永久死锁。已定位默认单源后台长持读门和重复验证路径，按原Plan限定修复；未改源码、生产记录或订阅，不将诊断当修复完成。

## 2026-09-17 中央审阅与合入902e9d1

中央审阅候选4ecde882的公共证明/范围/游标关联、唯一选择、消费者同对象与native veto、决策及代录来源展示，未发现该限定变更阻断；普通delivery等价不携带验收仍保留。连同两Skill候选a3c4a4e合入902e9d1。中央命令`python -B -X utf8 -m unittest tests.test_task_operation_projection.MigrationProjectionTests tests.test_task_operation_projection.CollectionGraphTests tests.test_task_operation_projection.ResponsibilityProjectionTests tests.test_task_operation_projection.DeliveryEquivalenceProofTests tests.test_workstream_relation_graph_observatory.PackageColorLegendTests`：候选39PASS/0.322s，整合39PASS/0.316s。

未把整模块测试标通过：先前过宽选择包含原生测试，已中止；另一次57项有4失败/3错误，涉及旧页面token断言、test_workstream_delivery_conditions导入及Node15秒超时。相关旧页面模块不在此候选diff内，但未在旧基线重跑，不能断言所有失败均为既有问题。当前仅限定39项通过；真实Core迁移串联尚待后端P1返工复审，不部署或生产写入。

## 2026-09-17 ADR0062 Graph 公共证明接线候选

Authority/code base：`e2dc7c4b8b04813cefc432fd111cf98ed728ef9f`，原恢复树和原工作身份。中央协调稳定窗口后，一次正常续核获得 `findings=[]`，公共 exact-CAS L2 确认返回 `local_work_allowed=true`，准入版本 `a59f67229402ffd683a9e8bf0c16212b8488ee5aca317ee8862b601f0c77164b`。此前 Unknown 均未绕过，未改他人参与记录。本次仅改两处 Observatory 产品文件、原两测试文件及本 Validation；不改 Core、schema、缓存接口、颜色、启动器或真实来源。

- 新增独立 `migration-applicable` 角色。读取 Core 冻结公共 `migration_applicability`，核同当前 read cursor、准备前缀、source fingerprint、当前 registry/path/blob/字节摘要、Plan anchor/blob、包定义摘要、完整 coverage/policy/历史目标与显式任务审阅替代关联；输入证据项完整、无重复，reviewed changes 恰为发生变化的 blob 对。Core 仍负责独立作者/签名/撤销及输入内容真实性，不由 Graph 造适用证明。
- 保留原 registry、Scope、binding、delivery 和历史事件；当前唯一绑定优先，歧义不按最后记录取胜。迁移适用只允许展示 Core 实际逐范围结果，不等于技术 passed、用户 accepted 或 closure valid。普通 delivery equivalence 继续剥离验收与收尾。
- 收起仍需完整同游标 consumer domain、原 Plan/source 栅栏、实际有效 closure，并要求 consumer binding 中的迁移对象与该条 Graph 记录所消费对象完全一致。原生未覆盖消费者 veto 保持。
- 原详情分列中央技术验收 / Solo 自验、授权来源、实际决策时间/会话/主机、记录执行者/会话/主机、决策文件及摘要；明确 independent-author-attested 不代表人工签字或独立审阅。无当前资格时仍标历史，不用历史 close 冒当前效力。用户反馈轴不改。

验证为严格公共输出夹具，字段同时只读对照后端候选 `62a58d5` 实际输出；**不是独立作者签名权限或真实迁移成功的证明**。新增 `MigrationProjectionTests` 11 项及详情来源检查 1 项；复用原 72 项纯定向组，共 **84 个不同用例 PASS**。组合调用最初误把 `ResponseReliabilityTests` 指向 HTTP 文件，73 项通过、1 项加载错误；随后在正确的 `tests.test_unified_observatory` 下运行余下 11 项 PASS（0.061 秒），不是产品断言失败，不重复累计。原前八组加迁移组的 73 项用时 2.093 秒。Node `--check` 对实际页面脚本通过；`git diff --check` 通过。

新增反例覆盖每个必要公共证明字段缺失、状态/来源/游标失配、审批与政策/范围失配、撤销/冲突/精确 blob 对、部分集合与失效 token、缺人工范围结果、技术条件未齐、原消费者 veto、歧义和当前版本优先。纯投影夹具禁止 subprocess；未运行重复原生链、未开真实服务、未触碰真实订阅/验收/close。

尚待中央合入后端候选后安排真实 Core 串联与部署读回。当前为候选实现与定向自检，未取得本轮正式 delivery 写入凭据，记录待补；不声称真实 Q4 迁移完成、用户已验收或页面已更新。

## 2026-09-16 中央审阅与整合

候选c4764f07085bbb4cd0f6f30ee1d75242f23919cc已本地合入36f7fd92cfd599ce78f777d59ffacf068c58cf7e。独立审阅三个产品文件及10项受控检查无阻断，最终提交clean且三文件SHA256与审阅时一致；中央候选72定向PASS2.011s、整合树72 PASS2.031s。复用Worker两条隔离HTTP及旧单源证据，未重复重原生链；17项新增测试已登记，JSON/唯一ID检查通过。用户草稿hash一致恢复，stash e8e8f864ff76833a7f82ae02f3dad1a9649f8b55保留。

部署前实测旧runtime声称ready/PID241352，但进程不存在、8765无监听且health连接失败；不能把该记录当服务可用。实际新部署与Q4/多包正式源读回仍待后续记录，未写真实反馈或close。

Status: Candidate self-checks; integration and real-source activation pending
Authority: [Plan](../implementation/plans/2026-09-16-acceptance-and-read-source-contracts.md)

## 范围与准入

基线 `6a90a2a32bcc0d65c0d54ce9523e9b24d739abf9`；原 Graph/C 工作树实施。Scope 63，expected writes 17；新增本独立证据路径，Core 写面已交还。产品写入前纯 L2、无 finding 准入版本 `624366cf8a3c3f34372bb99b59a902ddce8c1eacebfa589e7c7d7963bbb88e66`。不修改 Core、CLI、schema、真实订阅/操作或用户服务；中央负责全局 State/入口及正式启用。

## 实现

- 无一次性 locator 时使用 Core 公共 `selected_read_collection_id` 选择显式 active 集合；无集合仍走旧默认订阅，一次性 reader 优先。已选择集合失效不退回较窄默认源。
- 现有 Graph 后台调用集合 `refresh`，共享 60 秒预算；HTTP 每次一个公共 `check_current`，总预算最多 8 秒，不启动 Git、不等待后台读取锁、不复用跨请求 ready。跨图版本刷新 single-flight，发布/读取均检查版本边界。
- 按源保留订阅 revision/hash、ledger、独立 cursor、状态/原因及完整 Core Plan 证明；必须同 token、同源和同游标。partial 中健康源仍可展示，失败源不消失；不同游标不合成最大/最小游标。重复包/绑定冲突不按最后一个来源覆盖。
- 全局收起仅消费 Core 实际共同前缀 consumer proof，并继续经过原 registry/blob、域完整性及未覆盖原生消费者 veto。共同前缀本身不证明无消费者。
- 来源失效后的旧记录仅在同一订阅身份下保留为 stale history（独立内存总上限 2 MiB）；不注入 Core bundle/token，不沿用 Plan/consumer 资格，更换订阅不串历史。
- 逐范围消费责任、技术结果、用户结果、close eligibility 和当前 close 效力。明确技术责任不伪造用户接受；旧版本、局部范围、未配置、撤销、冲突及失效 close 均不能据此折叠。详情分列技术证据、用户反馈、交付/责任版本和历史收尾效力。
- 未新增颜色、布局或动效，未修改生成 HTML。只扩展原正式记录详情及来源状态。

## 分层验证

Python: `C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest`。

纯规则/投影 focused 组：**72 PASS，2.030 秒**（2026-09-17 UTC）。组为 `CollectionGraphTests`、`ResponsibilityProjectionTests`、`ResponseSnapshotTests`、`ResponseReachabilityTests`、`CurrentBindingSelectionTests`、`PackageColorDisplayTests`、`PackageColorLegendTests`、`ResponseReliabilityTests`，所属文件为本 Plan 精确测试白名单。历史详情收尾措辞区分“当前效力”与“历史快照结论”后，`PackageColorLegendTests` 另复核 **3 PASS，0.159 秒**（与前述组重合，不重复计数）。

覆盖逐源 partial、独立 7/19 游标、重复绑定、token/subscription/ledger/Plan/全局栅栏失配、80 ms 真实检查不被旧 50 ms 门误拒、无 HTTP Git、每请求复核、后台锁隔离、刷新 single-flight、订阅失效旧记录只读保留、责任范围/版本/撤销/负反馈及原颜色/并发兼容。不把纯输入当签名权限证据。

两条真实隔离 HTTP 链：**2 PASS，143.345 秒**。命令目标：

```
tests.test_graph_operation_http.SubscriptionHTTPTests.test_active_collection_technical_close_and_consumer_fold
tests.test_graph_operation_http.SubscriptionHTTPTests.test_active_collection_background_increment_and_disable
```

- 技术责任链：临时作者 v2 政策、两范围冻结技术输入、实际 Local prepare/bind/source/delivery/technical-acceptance/close；公共显式集合、实际后台 Core proof、Graph HTTP 和模型。游标 4，close valid，用户反馈仍 unverified；完整域无消费者时 `can_collapse=true`，正式历史仍在 HTTP 模型。420 个隔离 Git 子进程，92.565 秒。
- 增量链：实际默认槽经显式 active 集合读取，bind→delivery 游标 1→2；租约到期由后台续接，HTTP 获取新增正式回执；禁用立即失效，无完整消费者证明不折叠。394 个隔离 Git 子进程，48.655 秒。
- 每条保持原 500 子进程上限；HTTP 请求子进程 **0**，外部网络 **0**，仅测试独占临时回环端口；listener、Graph worker 和临时树由 fixture 关闭清理。未打开浏览器、未重启真实服务。

调试中发现旧 HTTP 夹具固定历史 SHA、main 未包含其 Plan，不能代表当前集成源；已改用真正 committed-integration-ref。技术场景初版在后台反复重建消费者证明时触及 500 上限，未提高上限，改为先完成签名收尾再单次通过真实 HTTP 消费；增量行为由另一条真实链单独覆盖。面板 HTML 与脚本分离，技术说明用源文本契约检查，HTTP 检查其真实数据，未冒充浏览器交互验收。

旧单源实际记录兼容：`TaskOperationProjectionTests.test_card_exact_sources_missing_compatible_conflicting_and_wrong_binding` **1 PASS，59.936 秒**。保持真实 delivery、两范围用户反馈、作者观察差异、错误 registry 不能取得当前资格等断言；过期的整卡文案/颜色断言迁移到当前独立显示轴，旧绑定按既有规则明确为 historical，不冒充当前版本。此检查未扩展到整套 native suite。`git diff --check` 通过。不同用例合计 **75 PASS**（72 纯检查 + 2 HTTP + 1 旧单源），重复调试与重合组不累计。

## 尚未证明/交付边界

### 2026-09-18 默认单源长读与HTTP发布隔离（限定候选）

Authority: `af26b571399dc02d640a2788936287b1f449151b`，原Plan的“真实Q4已关闭后的默认单源发布饥饿修复”；原恢复树、原身份，首次产品写入前自身Scope66准入允许、findings空，participation86。未改Core、缓存协议、协作流程、颜色或真实账本/订阅。

- 旧实现纯复现：持后台读门时请求约64ms即返回`operation-source-busy`，Core当前性检查调用0次（用例缩短排队预算，不作为生产耗时）。
- 实际Q4只读分段：原`SubscriptionReader.query`26.042秒，2次`query_operations`合24.572秒、2次技术源currentness合0.976秒；随后单次`check_current`0.577秒、true。两阶段均原cursor10/hash`889d16ab6eb6d9eed073f6603099b8ee7aeba36c3089d45a28a5ca2579109856`；只对进程内调用计时，没有写Q4或刷新其native。
- 修复：后台在隔离的订阅读取器上查询/续租，连同快照原子发布；HTTP对配对的已发布订阅每次运行Core当前性校验，不等长读门。成功只读不改发布revision，不反复取消后台结果；失败仍可降级。来源/epoch/revision/图target变化和超时结果仍拒绝。无新增线程/无增加3秒预算，无旧ready/TTL替代验证。未变化的已准备默认单源proof跳过watcher重复snapshot，后台每次新读取仍查询Core证明，一次性locator路径保持原行为。
- 候选代码实际只读Q4：初读26.888秒、准备真实Core proof54.741秒，首响应0.520秒ready；后台长读取同时进行时两次响应0.873/0.875秒ready，cursor10及proof ready不变，后台最终正常结束（从第二次请求起49.107秒）。这是候选进程消费真实来源，不是运行中8765已部署或用户视觉验收。
- 纯规则与并发组：`SubscriptionPublicationTests`、`ResponseSnapshotTests`、`ResponseReachabilityTests`、`CollectionGraphTests`共32 PASS；原`CachedPlanProofRulesTests`、`SubscriptionProjectionRulesTests`、`CurrentBindingSelectionTests`共20 PASS。覆盖发布订阅隔离、轮询不取消后台、换源/换cursor/关闭/图代际/撤销/停用/过期/迟到结果拒绝、默认和集合兼容。
- 实际HTTP传输+纯Core输入：`SubscriptionBusyHTTPTests`1 PASS，长读门持有时返回当前cursor，下一请求撤销立即stale；0子进程，仅独占临时回环listener，已关闭，无浏览器。首次夹具因UnifiedState初始化尝试Git被安全门拒绝；隔离非本测对象的私有路径发现后通过，未放宽安全门。

本段共53个限定检查通过，不重跑全仓或原生大链；真实8765部署/HTTP/页面模型最终读回由中央在审阅整合后进行，不以候选只读结果替代。自身候选观察与交付登记结果在交付回执中另列，不伪造正式验收/close。

本候选不等于原 Q4/C/DOC-DEMO 的真实作者批次已启用，也不等于旧服务已消费新版本。真实多独立来源授权由后端证据覆盖；本候选的多包/partial/不同游标组合使用公共 bundle 纯投影，真实 HTTP 正例为单成员显式集合。真实多包部署、用户页面效果与正式 delivery 记录由中央按对应授权完成；不得由此文件声称用户验收或正式收尾。
