# 范围验收与短过程记录验证（内部 K3）

Status: Isolated implementation locally integrated; real-source adapters and end-to-end feedback pending

中央已阅读完整Core/独立CLI及ff7b73b修正，将b41350a/ff7b73b收录为413d437/a1b525b；总CLI入口feedback已接线，help实际可用，未调用fixture-run或真实writer、未重跑19方法测试。旧task-one误判已修；真实反馈writer仍unsupported，必须模块自有隔离fixture才可写，来源字符串不认证反馈。此为本地基础接线，不是完整自动记录链/宿主/Graph反馈桥接已实现，也非main或发布。

Plan: [K3完整安排](../implementation/plans/2026-09-08-k3-feedback-coverage.md)

覆盖多交付原子记录、幂等/CAS、引用匹配、来源等级、局部失败/新版本/显式替代、冲突并列、损坏拒绝与无通知/生命周期副作用。strict schema/纯结构通过不等于来源认证或真实接受；首段隔离 fixture，真实宿主和通知桥接保持单独待验证。

## 2026-09-08 实施与准入

- 原任务 `01a0671b-3759-7d40-a9f1-0ef6231c2c4e`、Workstream `W8.4-event-driven-execution-coordination`、
  原 6178 linked worktree/branch 延续；开工 HEAD 为 `478186d35b6d5b7e341b79efd8e5e2e4050fbf71`，
  开工 git status --short 为空。
- 读取并消费 authority `4d6aa166390877cb995b2413b7df4afac172839c` 的实际安排、完整矩阵、ADR-0047
  与本 Pending；正式资源只读 authority `17210ffe53c3246562db6c43867a93518d6634ef`。
  运行登记 scope revision 10 为 Plan 的五条白名单，governing docs 为本 Plan 与 ADR-0047。
- 中央最终准入工具回执位于 `%TEMP%/orrery-feedback-admission-final.json`：L0 scope-unchanged、
  allowed=true、hard_block=false、local_work_allowed=true、review_ready_blocked=false、findings=[]。
  已读取该回执；此前 transient Unknown 不作为本次准入。实施期间没有重新执行全局 scope/Graph 扫描。

## 实现与接口

- `feedback_coverage.py` 只读加载正式 schema；strict 对象、嵌套字段、版本/布尔区别、引用、重复 coverage、
  时间、大小、摘要和短 note 输入边界均失败关闭。没有复制另一份 schema 或修改 schema registry。
- 独立 Git-private `orrery/feedback-coverage-v1` store，最多 256 条、每条 64 KiB；固定一层枚举，
  record 和包含 lock/tmp 的总条目在遍历中限额，检查祖先/文件类型/symlink/reparse。
  同一全局独占写锁覆盖跨 feedback ID 的幂等检查与 CAS；单条多 coverage 记录整体 fsync 后原子发布。
  没有可与主记录失配的权威 current 索引。
- `build_feedback`、`validate_feedback`、`append_feedback`、`inspect_feedback` 提供构造、校验、写入、
  重读与归约；幂等比较排除重试时间并归一化集合顺序，同键不同语义拒绝。修订链检查旧 revision/hash、
  source member 变更、缺口/分叉和显式 supersedes 引用/cycle。
- `isolated_feedback_fixture` 只自行创建可回收的临时 Git fixture，不能采用调用者提供的项目目录。
  fixture harness 独立注入交付身份集合，并经 `confirm_feedback` 登记绑定语义摘要的 fixture 证据；
  单一 source.kind、变更后的载荷、另一个目录或另一个 context 均不能获得可信覆盖。
  CLI/普通项目输入没有确认开关；真实写入明确拒绝。
- 归约精确绑定 workstream/delivery/head/scope 四元组；新版本不继承，来源强度与引用解析分开。
  冲突保留所有主张，不按时间或最高 revision 取胜。显式 supersedes 只影响被引用的 exact revision
  和共同覆盖。未验证来源不能取消已验证主张；其矛盾仍显示 reported_conflict/requires_reconciliation，
  不报告完整覆盖。
- 独立 CLI `python -m project_orrery_cli.feedback` 提供 inspect、validate、fixture-run。
  fixture-run 只在自行创建的临时目录运行，外部文件不能自证来源或交付身份；没有真实 append/approve 命令。
  `execution_capability=false`，不调用任务 transition、review/history writer、通知或服务。

## 有界验证证据

仅执行 `tests.test_feedback_coverage` 中的新 owner 用例。首轮 15/15 PASS（46.874 秒）；随后新增及受影响
4/4 PASS（13.295 秒）；冲突投影/输入边界相关 4/4 PASS（10.364 秒）；增强 exact revision/new version
覆盖后仅相关 2/2 PASS（14.952 秒）。共 19 个不同测试方法，后续未机械重跑整组；没有测试失败或缺失尾部。

| 范围 | owner 测试方法 |
| --- | --- |
| 多交付原子记录、无生命周期/通知副作用 | test_one_atomic_record_covers_multiple_deliveries_without_side_effects |
| 幂等时间/顺序重放与语义冲突 | test_idempotency_ignores_retry_time_and_order_but_rejects_semantic_conflict |
| CAS、旧 hash、成员身份 | test_cas_rejects_stale_revision_hash_and_source_member_change |
| 局部返工与 exact revision 替代 | test_partial_changes_and_supersedes_preserve_unrelated_coverage |
| 并列冲突，无最后写入胜出 | test_conflicts_do_not_use_arrival_time_or_latest_revision |
| 已可用新版本不继承、错引用未验证 | test_new_version_and_wrong_identity_never_inherit_acceptance |
| kind/变更载荷伪造与未验证替代拒绝 | test_source_kind_cannot_authenticate_or_supersede_verified_feedback |
| 真实写入/外来 context 拒绝 | test_real_writes_and_foreign_fixture_context_are_refused |
| 严格字段、大小、隐私与重复 coverage | test_strict_shape_bounds_privacy_and_duplicate_coverage |
| 未知替代引用与环 | test_unknown_supersedes_and_cycle_are_refused |
| replace/fsync 失败，旧历史保留并可重试 | test_atomic_failure_leaves_old_history_and_retry_recovers |
| 中断 tmp/lock 不计生效，旧锁不偷取 | test_interrupted_temporary_and_lock_never_become_effective |
| 发布后回执丢失，精确重试不重复 | test_lost_publication_receipt_replays_without_duplicate |
| 并发全局幂等锁 | test_concurrent_writer_cannot_race_global_idempotency_key |
| fixture 初始化隔离 Git 环境覆盖 | test_fixture_initialization_does_not_inherit_git_directory_override |
| 损坏/残缺修订失败关闭 | test_corrupt_committed_record_and_missing_revision_fail_closed |
| 条目限额、目录深度、模拟 reparse | test_bounded_storage_rejects_depth_reparse_and_count |
| dry-run 零存储变化、输入/临时条目限额 | test_dry_run_and_input_limits_leave_no_effective_record |
| 独立 CLI、外部输入不自证可信 | test_cli_validate_inspect_fixture_and_invalid_input |

Core、CLI、owner test 的 py_compile PASS；git diff --cached --check PASS，staged 路径恰为授权五项。
没有运行旧投递/Graph 测试、真实反馈/批准/通知、服务、网络或发布检查。

## 限制与后续

### 2026-09-08 普通复审修正：合法 task 标识

中央在候选 `b41350a22b3ef92867c20f788cacea6c02ac1430` 复现合法 `workstream_id=task-one` 被凭据
子串 `sk-` 误拒。修复前 HEAD 为该候选、工作树干净；沿同一 authority 与五路径范围处理。
凭据前缀匹配改为 token 起点（前方不能是 ASCII 字母、数字或下划线），保留独立 prompt/transcript
正文限制；只读 schema 未改。`task-*` 身份、来源/交付/范围引用和 task/ask 短说明可用，真正形似凭据
的起始 token 或分隔符后 token 仍拒绝。

新增 `test_task_identifiers_are_valid_but_credential_tokens_are_rejected`，覆盖合法 build/validate、
8 个字段位置的 6 类合成凭据负例，以及 Bearer/prompt/transcript 内容拒绝。与既有受影响
`test_strict_shape_bounds_privacy_and_duplicate_coverage` 定向运行：2/2 PASS（1.636 秒）。
Core/test py_compile、git diff --check PASS。没有重跑全组或旧产品测试，本次只改 Core、owner test、
本 Validation；替代候选 SHA 由提交及中央回执关联。本修正不改变真实来源/写入能力边界。

### 尚未支持的运行范围

可信源和交付解析仅在独立 fixture 上下文中可用；普通项目查询返回 unsupported/unverified 与未解析引用，
不从 Git HEAD、kind 字符串或自由文本推导真实接受。fixture 信任不随 JSON 搬运，不作为持久真实用户认证。
当前模块明确拒绝真实 store 写入；真实宿主验证器、正式入口/Graph 接线与通知桥接仍待各自范围实现。

模拟覆盖进程级原子失败/重试，没有证明掉电持久性或跨平台文件系统行为。残留写锁保持拒绝，未实现自动
偷锁或删除恢复；残缺临时文件不生效，损坏正式记录使查询失败关闭，不悄悄忽略。
State/DEVLOG/全局入口及 CLI 总入口由中央整合者同步；本候选只含授权五条路径。
旧 Q2 候选、两份 stash 与 Graph dirty 未操作；本证据不构成真实验收、任务关闭或发布。
