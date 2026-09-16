# C：Graph响应可靠性修复

## 2026-09-16 实际数据饥饿返工

用户要求整图恢复真实自动进度。现场两次Graph145/162ms均checking；既有订阅rev3有效，单次query9.674s ready/fresh/cursor7，随后check_current161ms。中央独立query8.369s同cursor7/pending0。response每次只等50ms且完成job不给下一请求复用，导致普通稀疏请求持续错过完成结果。不得把checking当功能正常、重建订阅或重放交付。

在原七路径内立即返工：单次Graph请求可在明确有界预算内取得属于本次请求的校验结果，保留single-flight和generation/epoch/revision/关闭失效门；health继续不等待。分别处理后台read_gate排队与实际校验耗时，核当前前端/服务请求超时兼容，不能只改一个常量且忽略后台约10秒查询。只读源的即时撤销/禁用/到期校验保持；不得跨请求复用旧ready/引入TTL授权缓存。若采用秒级等待，总请求等待须有明确上限且到期诚实报来源延迟，不阻塞发布锁、不能无限线程或重试。

补定向真实时间顺序的纯并发例：校验耗时超过旧50ms，正常间隔请求能最终取得本次ready；有后台慢query排队也必须有界且后继可恢复，不靠密集轮询碰运气；撤销/关闭/更换来源期间结果仍拒绝。复用原测试，不跑全suite/浏览器/原生大矩阵。候选后中央实际HTTP验证原cursor7/package1可达，再评估来源证明/进度投影；未真实通过前不宣称数据通路恢复。

精确写集仍为本Plan原七路径，不新建端点/前端轮询协议/schema/writer；无法在该范围安全完成则报具体必要接口，禁止隐式更改授权缓存语义。原Graph owner单独候选，中央独立审阅/部署，原Q4记录和rev3选择保持。

Status: Approved implementation scope
Date: 2026-09-16
Package: C; original W7.4-workstream-history-relation-decision-ux
Validation: [Pending](../../validation/2026-09-16-graph-response-reliability.md)

## 已核实问题与结果

维护者已同意按排查建议修复。现场health/graph分别4秒超时，轻量404路由0.051s返回；源码health调用完整snapshot并进入订阅校验/锁，疑似共同慢路径，尚无现场线程栈证明精确耗时点。do_GET捕获响应OSError后再次发送400为确定缺陷。不得将推测写成确定死锁或重复原生压测。

先修响应断连后二次发送及health耦合，再处理后台读取阻塞；完整结果是慢订阅不拖住健康接口/快照响应，同时过期、撤销、禁用或验证未完成不能假称ready。沿既有授权、只读投影和发布代际规则修复，不修改信任契约。

## 精确写集与边界

- scripts/docsite/serve_orrery.py
- skills/project-orrery/assets/project-template/scripts/docsite/serve_orrery.py
- packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_cache.py
- packages/project-orrery-observatory/src/project_orrery_observatory/task_operation_projection.py
- tests/test_unified_observatory.py
- tests/test_task_operation_projection.py
- docs/validation/2026-09-16-graph-response-reliability.md

原Graph owner在实际恢复工作树隔离实施，先读并登记范围；中央处理全局入口/测试登记。Q3继续，无路径竞争时可并行；重Git原生测试不并行。低风险L2中央受托判断，Unknown/Direct/L3不绕过。

## 实施要求

请求校验/业务错误与发送I/O分离；客户端断连结束请求，不向同socket重复发400。限制正常400/200语义不变，root/template保持一致。仅日志记录安全路径（不含查询串）、错误类型/阶段/耗时，不记录凭据或正文。

health只读取有界已发布状态，不调用昂贵完整snapshot或订阅校验；健康仅表示服务/缓存观测，不授读取资格。若fresh无法即时证明，状态准确标checking/stale/unavailable，不重用旧ready伪装最新。

昂贵订阅读取移出TaskOperationReader锁，以原代际/attempt token等条件短临界区发布，旧结果不得覆盖新禁用/选择/代际。HTTP无需等待后台长查询；无法立即确认有效性时保守返回无合格正式投影或明确历史状态，不越权返回过期数据。不得简单删require_context或延长lease绕过撤销；read_subscription/operation_context等权限源只读复用。如这些约束无法在本写集满足，返回具体失败序列再审，不扩大schema/权限。

纯并发/故障例覆盖end_headers/body首次断线只发送一次、正常200/400、后台阻塞时health/快照可返回、旧generation不覆盖、禁用/撤销/到期保守。复用定向夹具，不跑全仓/浏览器自动化/模型/压测。真实服务重启部署另由中央核单实例与权限后安排；本次Worker不启停服务、不触真实Q4记录或订阅、不清理工作树、不push/release。交回exact候选及分层证据，普通进度不跨任务转发。
