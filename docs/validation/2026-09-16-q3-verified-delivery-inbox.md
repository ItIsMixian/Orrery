# Q3核实交付待处理查询验证

## 2026-09-18 真实查询降级已执行

由当前会话直接使用已有公共read prepare取得原6178同项目/member/host只读来源，未借用旧写凭据。精确核Q4既存delivery operation-6ed6b85bc0a708567bae7ba492a64b0a，queue_verified_delivery预演preview/14.933s，apply返回queued、completed_steps为event/queue/readback、queue_revision1。最终load_coordination_deliveries读回唯一item，action仅queued；总33.913s。item_key verified-delivery:cedfa6a876337fd6b9334fd5365f8d79f6c12330862c5f8c242aa52a7a4bb6f7。

notification_sent=false、acceptance_written=false，目标固定execution-coordination，无网络/模型/聊天投递。当前只是“结果可在本机角色箱查到”，不是主动宿主安静通知。Q4原交付与cursor10未重写、旧订阅不改；没有写用户已读/接受。新上下文仅只读且不在输出暴露locator。

## 2026-09-18 真实本机查询降级：Pending

按维护者本轮明确要求，由当前会话自行调用既有公共只读来源和唯一角色箱入口；仅原Q4已存在交付，未完成前不声明真实排队可用，更不称主动安静通知已实现。

Status: Candidate implementation validated locally; central review/integration pending

Authority: [Approved Plan](../implementation/plans/2026-09-16-q3-verified-delivery-inbox.md)

## 范围与准入

2026-09-16，原 6178 / W8.4 owner 在 authority/code base `07dd39353d5599aff6fae51f189a77287e548fe5` 上完成 Plan 修订限定的五路径实现。固定目标是 Git-common 中的 `execution-coordination` 本机逻辑角色箱，不是中央聊天任务；没有 sender、模型、系统通知或真实项目启用。

原身份 Scope 69 / session version `5b3ecfce05fc2396c31e2c5708e7d552d77856f9cad2a485347f3f1f2d0ab170` 的 findings 为空，纯 L2 暂未允许写入。中央针对上述 exact authority/身份授权五路径追加及必要 L2。公共接口保留原 36 条 expected writes，追加到 41 条；随后原身份 refresh 到 Scope 71，findings=[]、local_work_allowed=true。

- append 后 session version：`5c3b1a7c1788cfe4538be9eed1d9652f00b1139974426aeb8468b9346ba7b205`；Git-private backup digest：`6eb29e86258d579b9871b3ac9496556823410aab72f7117b9c9a8784987f5cc4`。
- L2 refresh 后 session version：`63c1d52cf9721019c7e9301a60be16bc96342cfef82e0b4c8b00857188cf916f`；backup digest：`1f767d90ce75a300916bb7e4014df69311834b9fb46ed358efbbe3ffdbbca1c0`。

没有借用 E/Q4 写权、维护其他 worktree 或变更 schema。State、DEVLOG、测试登记和全局入口由中央整合者维护。

## 实现和证据层级

`coordination-delivery queue-verified` 默认只预演，`--apply` 才核验并追加。复用原 context、完整 query prefix、issuance/catalog 和签名 validation reader，核同项目/worktree/member/host、原绑定/包/registry、操作 hash、HEAD/coverage/remaining。新事件绑定摘要有用途域，原 `binding:` 保留在来源引用中，不代表平台身份或执行权限。

真实事件/队列存储支持同源去重、版本替代与历史保留。事件已写但队列失败时返回阶段信息，只允许调用者查询后明确重提原意图；没有自动重试或回滚。发布前后复查 event tip，遇竞争保守返回 indeterminate。包级完整形状仅分流生命周期为 `await-delivery-inspection`，普通 validation-passed 仍 request-integration；投影明确不执行来源认证，所有 grants 保持 false。

### 纯测试与既有投影回归

最终命令：

```text
python -m unittest tests.test_verified_delivery_inbox.VerifiedDeliveryInboxTests tests.test_platform_session_binding.PlatformSessionBindingTests.test_platform_status_is_independent_from_workstream_axes tests.test_platform_session_binding.PlatformSessionBindingTests.test_candidate_frozen_binding_is_historical_not_active_ownership -q
```

结果：15 PASS，0.569 秒。其中新类 13 例使用真实临时事件/队列存储，但 owner/context/签名来源 reader 是明确的测试替身，且禁止 Popen/socket；不把这些替身当作真实来源认证证据。覆盖伪 passed、错误来源/覆盖/绑定/游标/hash、固定目标、partial、预演零写、重复去重、版本替代、CAS/取消/丢失确认/分阶段恢复、竞争 readback、查询零副作用及旧生命周期兼容。

### 临时原生链路

命令：

```text
python -m unittest tests.test_verified_delivery_inbox.NativeVerifiedDeliveryInboxTests.test_verified_delivery_preview_apply_and_new_process_inspect -v
```

最终结果：1 PASS，unittest 41.365 秒，计数区间 41.354 秒。真实临时 linked worktree、原合法绑定/签名交付 → 历史 read context → CLI 预演 → apply → 新 Python 进程 inspect → 重复 apply。新进程看到唯一 queued 项；重放不增加事件/队列，原操作记录与 native session 字节不变、未 closed，未通知或写验收。

计数 305 次 Popen 创建调用（不是 Git 数或内存测量），包括独立查询解释器及其 2 次子进程调用；同一场景共享 500 上限：fixture 30、初始 fixture admission 135、真实交付来源 54、preview/apply 48、新解释器 1、该解释器子进程 2、重放及原来源不变检查 35。子解释器显式接收隔离环境，禁网络，Git 外部配置/hooks/template 隔离。未运行全 suite、服务或真实中央交付写入。

该场景调试期间有两次未通过的尝试，不能隐去或计作通过：

1. 第一次在历史 read context 的测试夹具准备中缺少 policy_path/grant_id，216 次创建调用、25.562 秒；未到 Q3 入箱，补齐原 API 必填参数。
2. 第二次已到 preview/apply，新查询解释器退出 1，31.958 秒；当时 traceback 未保留 stderr，原因未确证。父解释器已知计数 268，子解释器没有返回计数，故不能把 268 称总量。随后做了一次不读项目的 CLI import 检查（通过），为子解释器显式传入隔离环境并保留失败 stderr，再运行上述最终场景通过。不能据此反推第二次错误根因。

500 是单次场景的代码预算，不是三次调试运行的累计预算；这些记录不属于已结束的内存调查，也不证明资源泄漏有无。

## 边界与未验证事项

- 当前入口只支持单一签名 validation source 及 40hex HEAD；不泛化到多来源或其他对象格式。
- 队列来源可回溯原 binding、operation/hash/revision、validation ref/receipt digest；完整 coverage/remaining 摘要由再次来源核验的预演/调用返回，旧 inspect 不展开全部包摘要。
- 标记/摘要不是凭据；同 OS 账户进程认证、任意外部事件真实性、自动中央接收/查看/验收均不在本次声明内。
- 原生例只覆盖临时本地完整交付；partial 与异常组合主要是上述纯例。没有真实项目部署、系统通知、网络、模型、跨主机或全 suite 证据。
- 候选尚待中央独立审阅、测试登记和整合；本记录不宣称 Canonical、发布、真实服务消费或整个 Workstream 完成。
