# Graph响应可靠性验证

## 2026-09-16 真实请求饥饿：返工候选，待真实读回

旧55纯PASS没有证明慢校验最终交付ready。实际Graph145/162ms均checking；原owner用户权限query9.674s ready/fresh/packages1/cursor7，check_current161ms；中央独立query8.369s同cursor7且pending0。订阅enabled rev3，不重签/重建/重放。需按Plan本次修订让同请求有界获得校验结果，保留撤销门；旧“有界可响应”通过不能替代正式数据可达。

### 本轮实现与界限

基线/authority `0124c99469848556e62a9db60a52e904f91743fd`。原七路径内实际修改 reader、graph cache、两个定向测试及本 Validation 五路径，root/template 服务无需变化。没有修改颜色、前端协议、权限源/schema、订阅 rev3 或 Q4 记录。

- 同一次请求的总校验等待最多 3 秒，其中 read_gate 排队最多 1 秒，二者共用原始截止时刻而非相加；原前端 `build_unified_observatory.py` fetch 超时 10 秒，服务为 ThreadingHTTPServer，health 仍不等待 reader。此预算只界定 reader 等待，不冒称网络/渲染总耗时保证。
- 校验超过旧 50ms 后仍能在本次请求拿到 ready；完成 job 不供后续请求复用，每次仍真实 Core check_current/require_context。来源、generation/epoch/revision、关闭及撤销门保持。
- 排队超时返回 `operation-source-busy`，校验总时限到返回 `operation-validation-delayed`，均 checking/fresh=false/无合格记录。超过截止的 ready 不发布；迟到的 stale 等否定结果仍可撤回旧观察。未结束 Core 调用不会被强杀，但最多一条在途 HTTP 校验，后续请求不会增加无限校验线程。
- 后台订阅读取的 5 秒间隔从实际完成时计起，避免约 10 秒的 query 耗尽自身间隔后立即再次占满读通道。未到期调用不滑动间隔。
- 既有浏览器仅在 health key 变化时请求 Graph。原 health 忽略 operation 发布，可能在 checking 后不再取图。本轮 health 仅读取预计算的发布摘要/证明观察序号；延迟时提供 5 秒分段的重试提示以唤醒既有约 20 秒轮询。提示仅通知“再核对”，仍 read_currentness=not-checked，不携带记录、能力或旧 ready，不改变撤销语义。无新 endpoint/轮询协议或 TTL 授权缓存。

### 准入与验证

干净 FF0124c99、part78→79 公共 CAS 同步自身观察，七路径已登记无需追加。一次 fresh 得无 finding 纯 L2，中央受托确认后公开完整 CAS 通过：session `757038f2df6625d517600306d58c70cb4d86e13b45f0b447702f93602bb03d85`、local_work_allowed=true（chunkbe8396），backup `bbd6dba1b138b7ab5ca0471e825046199f457ba44e110e23943a7200b3531cea.json`。未改 peer/扩大范围。

最终命令：`python -B -X utf8 -m unittest tests.test_unified_observatory.ResponseReliabilityTests tests.test_task_operation_projection.ResponseReachabilityTests tests.test_task_operation_projection.DeliveryEquivalenceProofTests tests.test_graph_operation_http.CurrentBindingSelectionTests tests.test_graph_operation_http.CachedPlanProofRulesTests tests.test_graph_operation_http.RuntimeDeliverySummaryTests tests.test_task_operation_projection.TaskOperationProjectionTests.test_out_of_order_preparation_cannot_replace_latest_proof_or_retry -q`

**62 PASS / 1.457s / exit0（chunka72ffd）**，`git diff --check` PASS。新增 7 例：稀疏请求各自 120ms 校验均取得 ready、慢后台排队后本请求成功、排队超时有界及后继恢复、校验超时单飞/迟到 ready 拒绝、慢查询完成后间隔、health 发布/证明/重试提示变化、与现有浏览器超时兼容；继承原 7 个响应安全例，复用已有 48 例。首轮修正超时与来源失效判定优先级；完整回归发现 health 的 time import 遗漏，已修后上述全部通过。

未跑全套、浏览器或真实原生矩阵；实施阶段未访问实际 HTTP、启停服务、签发或更新记录。部署前的诊断读取证据不能当本候选恢复证据。需中央独立审阅后受控部署，实际 Graph 返回原 cursor7/package1 且来源证明核实，才能宣布正式数据可达；底层 Core query 成本未被优化，持续超过预算仍会诚实报延迟并触发后继核对，不承诺任意慢源必然 ready。

## 首次候选历史

中央后继：exact462942df2f0dcd0d64e5f0f0e1d39b84ed411b1a独立审阅无阻断，中央复跑下述55纯测试PASS0.714s/exit0，已本地整合4eced3e2532b4646324b372505dbd298ede8648d。真实服务未重启或验收；16新测试登记待补。下文Candidate是原交付时点，不外推真实部署。

Status: Candidate implemented; pending integration and real service readback
Authority: [Approved Plan](../implementation/plans/2026-09-16-graph-response-reliability.md)

## 2026-09-16 原Graph七路径候选

代码/权威基线 `f4b9f78f8e24f91f455910163d2c3faca4df301c`，integration观察固定 `c751c0c8f9859814f2cbcc81ddf940b425281926`。原W7.4恢复树与身份不变，只有Plan七路径修改；颜色和个人工作台后继未混入。

### 准入记录

原范围公开L2确认后Scope53/11expected，备份 `69fd39e4ca78448b5f2fa139cd8c213f2ea3cfa7006365856607d4d3c9ad7547`。新增范围首次确认请求被“仅L2可确认”拒绝；随后不确认的预演明确暴露原6178对root服务和graph cache的Direct/L3，未追加、未产品写入。中央安排owner公开释放两精确claim后，首次不确认追加仅剩纯L2/findings=[]/未写入，再按中央受托批准正常确认追加四条；原11条和历史保留。追加备份 `5dacc8188696aa7f8faa3d4594c664f013a844c1786efb1238474745fa5c5dfa`，后继refresh备份 `521de427b92560c421c417244830f2ef13bd21c07e7aa160d4bec68b46cda203`，最终L2确认备份 `a86abba944b3f518e1a4dcef857d72b2316f5b244e01b2ae874dbc51e2d84e05`。均为原Git-private session-backups下公开完整CAS产物。最终 session35042/chunkc3f729/exit0：Scope55、15expected、findings=[]、local_work_allowed=true。未处理peer或覆盖Unknown/Direct/L3。

### 实现与保守边界

- root/template统一响应发送捕获header/body阶段的OSError及关闭流ValueError；关闭该连接，只记录安全路径、阶段、异常类型和耗时，不再次发400。已开始响应的继承路径同样不会补第二个状态行；发送诊断失败不再次写socket。业务错误在尚未响应时仍为400，正常200/cookie保持。请求日志去除query串，错误日志不包含异常正文或凭据。两处handler AST相同；原CLI帮助文字的既有差异保持，不顺带修改。
- Graph health改为非等待读取已发布缓存状态，不调用完整snapshot或Core校验；明确 `observation_only=true`、`read_currentness=not-checked`、消费者unknown，不把健康当正式读取资格。
- TaskOperationReader昂贵读取在独立候选对象上执行，以独立read gate串行验证；短publication锁只捕获状态和条件发布。Core权限源、require_context、订阅禁用/撤销/到期检查均保持。原同步内部snapshot仍可等待完整验证，HTTP明确选择有界response模式。
- 每个reader至多一个在途HTTP校验任务，daemon线程只执行既有只读验证，不建立调度器、模型或写权限。请求只等待50ms；校验忙/失败/超时返回checking、fresh=false、空正式记录及unknown证明，而不是旧ready。完成任务不被后续请求当ready缓存重复使用；每次响应必须取得本次检查结果。显式一次性locator也在响应前重新核验当前能力。
- 发布核reader revision、实际来源和响应代际token；A→B→A、来源替换、关闭、更新证明或较新发布使旧结果失效。返回还核对应发布revision，避免等待中的旧响应覆盖较新观察。关闭使在途结果失效，不强杀Core调用；在途只读调用可能继续至自身返回，但不会再发布/发响应。慢源持续慢时正式进度可能持续checking，这是明确保守边界，不能声称已经解决底层全部读取成本。

### 定向证据

新增 `ResponseReliabilityTests` 9项及 `ResponseSnapshotTests` 7项均为纯handler/并发/故障夹具，禁止子进程，handler不启动listener；没有真实授权或新Local签发证据。覆盖headers/body首次断连仅一个响应、正常200/业务400、400自身断线/关闭流、继承路径已响应、日志失败/去query、轻量health/锁忙立即返回、实际Graph响应选有界reader；慢验证single-flight且不持publication锁、完成结果不跨请求沿用、校验期间撤销、旧generation与A→B→A、切换来源、关闭和线程启动失败保守。

首轮12项中11PASS，模板全文件字节比较发现既有CLI帮助文字不同（dbfd8f），改为本次handler AST一致性检查并保留原文。扩展50项时一个既有代际测试的snapshot接缝因改名未被调用（97ef2c）；保留原snapshot入口、显式response模式后50PASS（b03bdd）。最终增加边界并核发布revision：**55项PASS/0.694s/exit0（5ab961）**；`git diff --check`通过。

最终命令：`python -B -X utf8 -m unittest tests.test_unified_observatory.ResponseReliabilityTests tests.test_task_operation_projection.ResponseSnapshotTests tests.test_task_operation_projection.DeliveryEquivalenceProofTests tests.test_graph_operation_http.CurrentBindingSelectionTests tests.test_graph_operation_http.CachedPlanProofRulesTests tests.test_graph_operation_http.RuntimeDeliverySummaryTests tests.test_task_operation_projection.TaskOperationProjectionTests.test_out_of_order_preparation_cannot_replace_latest_proof_or_retry -q`。

保留并复用原绑定/等价显示/负反馈/验收close不晋升/乱序/缓存纯规则；没有重跑原生或HTTP大矩阵、UI/浏览器/几何/lint/模型/全suite。未启停真实8765、改真实Q4记录/订阅/权限或push/release。本候选不是现场已部署、用户体验接受或正式delivery/acceptance/close；中央负责独立审阅、测试登记和获准后的单实例服务读回。实际底层耗时点仍未用现场栈确认。

## 初始Pending（历史）

已有只读诊断：health/graph超时而404快速；二次400响应缺陷源码确认；订阅校验/锁为疑似共同慢路径而非已证实现场栈。无修复候选或测试结果。后续分别记录断连故障、并发/代际/撤销边界、实际服务读回，不用隐藏异常日志代替修复。
