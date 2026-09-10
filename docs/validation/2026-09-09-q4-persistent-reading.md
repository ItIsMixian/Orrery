# Q4持续读取验收

Status: Locally integrated; current Q4 subscription enabled; live service acceptance in progress

## 中央审阅与首次真实启用

候选83403dfc2d2e61989d4210b6ebccbae583452d0d经中央逐读订阅模块、adapter/CLI/Graph/启动器改动及分层证据；复跑19纯规则PASS0.061s，未重复两项原生测试。本地整合6e8d598e6123413025db89077a9085a3fa03d964，不代表main发布。

2026-09-10T00:51Z：经已接受ADR0055/Plan的首次启用授权，中央核本机尚未配置、现有Q4当前binding确实存在且pending为空，再通过enable_subscription仅选择该Q4绑定，include_future=true仅含此绑定未来事件，不含新包/新绑定；返回enabled/revision1/execution_capability=false。未写正式交付/反馈/验收/close。

中央受控停止原8765、确认旧listener消失，以普通serve_orrery.py --port 8765 --no-browser启动，无--operation-context-ref，保存AI设置未改，仅进程DOCSITE_AI_ENABLED=0。独立Python进程实际读取本机设置ready/fresh=true/cursor3/1包；用户服务初始冷加载not-configured，须等Graph后台实际接入后再判断。真实五分钟lease恢复及超过旧01:07:45Z引用期限尚待后续观察；不在用户进程注入时钟、停用真实订阅或制造新交付。

本版停用是终态，无重新启用接口；仅原绑定范围连续读取，不自动接新binding。完整normal-recording真实工作流仍未验收，下文Owner候选限制继续适用。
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
