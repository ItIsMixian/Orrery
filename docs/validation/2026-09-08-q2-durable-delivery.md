# Q2持久投递状态验证

Status: Worktree implementation verified — clean Candidate/integration pending

Plan: [完整Q2安排](../implementation/plans/2026-09-08-q2-durable-delivery.md)

检查原事件真实存在与引用一致、item/revision/hash CAS、幂等重放、乱序拒绝、事件新版本不丢历史、稳定目标/attempt、发送成功/失败/不确定、未知结果不盲重发、查看与验收分离、旧ack不升级。仅隔离临时记录和fixture发送器，无真实消息/新常驻服务或项目状态回写。资源bootstrap、实际派发、各focused结果分别记录，未派发不能写实施完成。

## 2026-09-08 Worktree evidence

- 原 W8.4 task 在 code/bootstrap merge `4babca75b009121597e6a7844f5c928ec29abf6d` 上续接；产品 authority 为
  `2de3efcf1dd8c16f076d6328395a028f5a7031da`，bootstrap/code 输入为
  `d09c88331b6105614cab01dc8a7b358b5fdddc66`。pre-write session 为 current、Scope revision 6、0 findings，
  expected writes 仅本 Plan 的六条路径。
- Core 新增独立 delivery item ledger：每条记录绑定实际 inbox event 的 ID/revision/hash/workstream/event_key，
  固定显式 route target；按 item 做锁内 CAS 复查、临时文件原子发布、确定性 record ID/hash、精确重放幂等和
  16 次 attempt 上限。事件新版本必须在旧记录 `superseded` 后重新 `queued`，历史不删除。
- 尝试先持久化 `attempt-started` 才调用机械标记的 fixture sender；success/failure/unknown 分别持久化，缺少可信
  receipt 或不明结果降级为 `delivery-unknown`。unknown 必须先解析原 attempt，不能直接开始新 attempt；崩溃后
  可只追加 unknown 记录。`viewed`、delivery 与 acceptance/closure 字段完全分离。
- 既有 ack 仅增加真实 inbox event 存在性检查；shape-valid 的虚构 event ID 被拒绝。独立 CLI module 只提供
  bounded inspect/validate/append，不接入只读的全局 `__main__.py`，也没有真实宿主选择或发送命令。
- 新 owner 首两轮分别因 fixture `binding_ref` 和 `validation_status` 不符合既有 event schema 而 0/11；第三轮在
  deterministic record ID 门后暴露一个测试构造顺序问题而 10/11。所有失败均保留语义且只修隔离 fixture/测试。
  hardening 前 11/11 PASS（33.049 秒）；hardening 后一次调用缺少终止尾部而保持 Unknown，当前树的完整重跑为
  11/11 PASS（37.667 秒）。
- 四个相关 Python 文件 compile PASS，正式 resource import 与独立 CLI help PASS，`git diff --check` PASS。
  `coordination-delivery-v1.json` canonical Git blob SHA-256 为
  `654f1e6dcde2ee8b92730c1b00d404ce09d2d8b0bc1d10a108605169956a7a85`；该 schema、`schema.py` 与 CLI
  `__main__.py` 相对 bootstrap byte-identical。

这些结果只证明隔离 Worktree 实现。尚无 clean Candidate、中央 CLI 注册、integration、真实宿主投递、Q3、
K3、网络服务、main、Promotion、release、closure 或 cleanup 事实；两份历史 stash 未消费。
