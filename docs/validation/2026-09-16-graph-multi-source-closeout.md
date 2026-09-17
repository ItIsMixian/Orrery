# Graph多来源与责任收尾消费验证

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

本候选不等于原 Q4/C/DOC-DEMO 的真实作者批次已启用，也不等于旧服务已消费新版本。真实多独立来源授权由后端证据覆盖；本候选的多包/partial/不同游标组合使用公共 bundle 纯投影，真实 HTTP 正例为单成员显式集合。真实多包部署、用户页面效果与正式 delivery 记录由中央按对应授权完成；不得由此文件声称用户验收或正式收尾。
