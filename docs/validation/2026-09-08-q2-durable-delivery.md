# Q2持久投递状态验证

## 2026-09-08 中央本地收录与CLI接线

中央读取59c13e1完整Core及薄CLI并指出发送异常、必填类型、无界rglob三处问题。修正版25046bd已逐项源码复审，协调台独立确认clean；本地整合为86a6ff6＋3b20ea5。中央新增总入口coordination-delivery路由，顶层/子命令/append help与mocked委派参数检查PASS，无真实记录写入，未重跑Worker隔离组。mock首试因PYTHONPATH缺Observatory依赖未进入测试，补齐路径后PASS。现为本地source接线，不是Q3真实宿主通知、K3验收、main或发布。

Status: Review corrections verified in Worktree — replacement Candidate review/integration pending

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

## 2026-09-08 Candidate review corrections

中央复核未接受 `59c13e141c8774844cfb19547ce31d8973acd404`：sender 抛异常可能发生在实际发送后，
必填标识/null 与 schema_version/bool 校验不严，以及递归枚举先遍历后限额、缺少目录安全检查。
以下是在同一 authority、原六条白名单内对该 Candidate 的修正；旧测试通过不代表这三个缺陷不存在。

- 恢复时 HEAD 为上述 Candidate，工作树干净；session revision 7 仅 integration-oid-changed。
  按授权机械刷新至 `cecc60f450b859a270a2915ce77b6e757eaada59`，比较前后 path_entries、
  declared/derived subsystem、governing docs 与 validation surfaces 均相同，保留既有 findings/history。
  实际 evaluate_scope_expansion 返回 L0、allowed=true、hard_block=false；没有跳过安全门。
- sender 异常追加 delivery-unknown/outcome-unknown；只有明确失败返回才记录 failed。
  send-then-throw 回归验证重新读取后仍为 unknown，第二次发送被拒绝，sender 总调用数为 1。
- 四个必填标识明确要求 string，schema_version 明确要求非 bool 的整数 1。负例重新计算正确 ID/hash，
  确保拒绝原因是 schema 类型而不是摘要失配；正式 schema 资源没有修改。
- 存储读取只枚举 root/item/record 两层，枚举过程中限制 item、record 和包含 lock/tmp 的总条目数。
  任意更深目录被拒绝；读取前检查所有祖先、root、item 和 lock 目录的 symlink/reparse 标记。
  不递归任意子树；断链路径使用 lexists 检查。目录测试包含早停计数、非法深度及模拟重解析点。
- 新增测试：test_required_identifiers_and_version_reject_schema_invalid_values、
  test_sender_send_then_throw_persists_unknown_and_rejects_retry、
  test_storage_enumeration_is_bounded_and_rejects_illegal_depth、
  test_storage_rejects_unsafe_ancestors_items_and_lock_directories。
  与受影响既有 test_fixture_sender_persists_success_failure_and_unknown、
  test_append_is_cas_ordered_and_exact_replay_is_idempotent 一起运行：6/6 PASS，8.516 秒。
  补充 tmp 总数上限和 lexists 后仅重跑两个 storage 用例：2/2 PASS，1.148 秒。
  原 11 项整组未重跑；其余未变测试复用此前 Candidate 证据。
- 修改的 Core/test 文件 py_compile PASS；git diff --check PASS。
  coordination-delivery-v1.json、schema.py、CLI __main__.py 对 bootstrap diff 为空。

本次仅修改 delivery Core、owner test 与本 Validation。提交后的 exact Candidate SHA 由 Git 和中央回执
关联本节；仍待中央复核与整合，不产生真实投递、验收、关闭或发布事实。
