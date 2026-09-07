# W7.4 持久身份Core首段 — 待执行验收

Date: 2026-09-06

Status: Core development candidate ready; integration and consumer validation pending

Plan: [启动修订2](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md#2026-09-06-启动修订2复用w74完成core持久身份首段)

Design: [首段B契约](../design/durable-task-retention-and-resumption.md#2026-09-06-首段b契约限定)

本任务复用W7.4身份但不替代旧fe75fc候选证据。首段仅Core基础，无Graph/CLI集成、真实历史修复或任务关闭事实。

## 预定检查

- v1 schema/records字节不变，既有reader行为保留；v2为独立严格版本。
- stable workstream_id与平台/session/worktree引用独立，清空隔离cache和退出fixture工作树后仍可查询。
- 同idempotency key幂等，冲突key、stale CAS和broken previous hash拒绝。
- malformed/truncated链保持degraded/Unknown，诊断前缀不冒充完整权威，不改写历史。
- source_class不替代证据验证，交付/验证观察不自动关闭或赋权；v1/v2冲突不静默覆盖。
- 禁止Prompt/transcript/source/diff/secret/绝对路径进入持久事件；inspect/catalog不创建目录或写文件。
- 最终记录具体focused命令、exit、测试数量与SHA、代码候选SHA和未覆盖范围；不运行真实模型、Hosted或全量测试。

## 结果

### 2026-09-06 整合者schema bootstrap（仅schema证据）

- Authority：`41f9df648db73fc2c85baaa0c5385ca096adba47`；单产品文件提交：`85da0e1ed63168f3f3b026fafd8376b7420e2274`。
- Schema：`packages/project-orrery-core/src/project_orrery_core/schema/workstream-history-index-v2.json`，Git blob/LF SHA-256 `fbef264c8a06812a84fadc642f404c99a1453bc36b20bd9b0392e94f8c754a01`。宿主checkout换行不应误认为语义变更，核对时以该Git blob为准。
- Draft2020-12 `check_schema` 与启用FormatChecker的4类合法事件样例PASS；17个非法样例全部拒绝：版本/ID/revision/首事件前驱、非法事件/来源/日期、空证据、绝对/URL/父路径/空路径段、额外payload字段、缺省分类理由、交付类型结果错配、绝对binding ID、缺少后继hash。
- 首轮负例发现空路径段 `a//b` 被接受；修正reference pattern后重跑受影响的schema样例并全部通过，原失败保留在此。
- v1 schema工作树SHA-256仍为 `f72ed35d04702021a8cefa80e8ad0756b8b0481abf812a729b415888104808ca`，未修改；diff检查PASS。
- 样例由内存对象校验，没有真实事件写入、模型调用、全量测试或宿主操作。此证据只证明schema结构/样例，不证明Core CAS、存储原子性或隐私语义实现；这些仍由Worker负责。

Worker必须只读消费85da0e1资源，schema路径从expected_writes移除。fresh Scope是否通过尚待协调回执；不能凭schema提交宣称L3已解除。

2026-09-06修订3结果（协调回执）：3735 identity已刷新，旧finding resolved；W7.4仍由schema-migration exclusive gate阻塞，findings=0不是scope通过。产品owner已确认守卫语义并按既有integrator-owned bootstrap路径分离schema所有权，修订4提交后才创建该单文件资源。此时尚无schema/Core验证结果。

2026-09-06准备回执：1192已从78fb445恢复并注册scope revision7，原frozen分支保留；refresh exit5，唯一blocking finding为3735 participation head drift，未唤醒Worker。当前产品owner只读核对3735 clean actual378284a与revision2旧b7d1867，Plan修订3授权精确单目标Local-only刷新。产品测试仍Pending，此记录不把旧Unknown直接标成已解决。

Pending；尚未执行产品验证。完成后在此追加结果和必要State/DEVLOG整合摘要，不填写推测PASS。

## 2026-09-06 Core首段开发结果

本节取代上文Worker未执行的停止点；schema bootstrap历史证据保持原范围。

- Authority/code base：`0dd780e6b333d2530ed980bad3d005b8eb34ecb1`；启动修订4限定三个可写文件。
- 原W7.4平台绑定、1192实际branch/HEAD与scope revision 9已核对；首次写入前fresh refresh exit 0，
  `local_work_allowed=true`、L0 scope-unchanged、findings 0。
- Core源码候选：`bed7bdf963ec83c090dfadfa698b473f3692e00d`。
- 受测history Git blob：`521b40a46c3ec737f91b3e885b3c17717d81ba4f`；最终test Git blob：
  `479b00f325435d8b48d87567ccb07d0fc6bbcb0f`。后续仅追加本文档，不改变这两个blob。
- v2 schema Git blob SHA-256实测为 `fbef264c8a06812a84fadc642f404c99a1453bc36b20bd9b0392e94f8c754a01`，
  与只读bootstrap一致；v1 schema无diff，旧reader函数未修改。

### 检查与范围

所有事件写入均在测试创建的临时Git仓库；没有对真实history、relation、classification追加事件。

| 命令 | 结果 | 范围 |
|---|---|---|
| `python -X utf8 -m unittest tests.test_workstream_history` | exit 0，12 tests，5.331s | 首轮v2开发实现；不是最终全部15项的重跑结果 |
| `python -X utf8 -m unittest` 加下列7个完整test ID | exit 0，7 tests，2.924s | 增加扫描/字节上限及竞争写入测试后的针对性复测 |
| `python -X utf8 -m unittest tests.test_workstream_history.DurableIdentityTests.test_v1_compatibility_and_catalog_conflict_preserve_both_sources` | exit 0，1 test，1.204s | 最终增加status/head冲突断言后的复测 |
| `python -m py_compile packages/project-orrery-core/src/project_orrery_core/workstream_history.py tests/test_workstream_history.py` | exit 0 | 最终Python语法 |
| `git diff --check` / staged diff check | exit 0 | 源码提交前结构检查 |

7项命令的完整ID（均为 `tests.test_workstream_history.DurableIdentityTests.` 前缀）：

- `test_concurrent_writer_cannot_publish_second_registration`
- `test_reader_bounds_and_duplicate_json_fail_closed`
- `test_unsafe_directory_refuses_reader_and_writer_without_leaking_path`
- `test_corrupt_or_truncated_suffix_is_diagnostic_only`
- `test_valid_hash_cannot_hide_broken_predecessor`
- `test_v1_compatibility_and_catalog_conflict_preserve_both_sources`
- `test_identity_survives_fixture_worktree_exit_and_cache_loss`

本段未出现测试失败。最终模块包含15个测试；以上为分阶段开发证据，不宣称一次最终全15项或Hosted验证。
测试验证了v1 records/reader/Graph-node输出在v2追加前后保持相同、四类严格事件、CAS/幂等冲突、
发布前中断与发布后回执丢失重试、竞争writer锁、损坏链有效前缀与degraded状态，以及只读查询零副作用。
工作树退出测试使用临时linked-worktree-shaped Git metadata，证明共享历史定位不依赖执行目录/cache；
它不是Codex宿主真实回收/恢复验收。

### 整合者应同步的State/DEVLOG事实摘要

Core新增 `append_workstream_identity_event`、`inspect_workstream_identity`、`inspect_workstream_catalog` 和
`validate_identity_event`。v2在既有history root的独立identity-events目录保存稳定workstream_id、逐任务
hash/CAS链和四类typed观察；canonical event ID、文件hash、幂等键与前驱绑定均检查。写入先fsync临时文件，
再原子create-if-absent发布，按身份加锁。崩溃遗留锁保持拒绝，需后续显式对账，不自动抢锁/修复。

catalog按workstream_id汇合但分开保留v1/v2来源、label/subsystem/status/head冲突；缺v2不称已迁移。
source_class仅为调用方声明，结果明确evidence unknown、无execution/closure authority。
strict字段和有界引用限制持久内容，额外拒绝可识别凭据及绝对路径；不宣称能从任意短label识别所有秘密。
损坏/超限/不安全存储保持degraded并拒绝追加；reader/catalog不创建目录或修复历史。

后续尚需consumer/CLI/Graph接线、真实证据迁移、宿主恢复、正式CI映射与整合验收。未改共享State/DEVLOG、
W7.5、guard、CI registry或旧fe75fc候选；没有helper/validator、新会话、旧验收重放、全suite、Hosted、
真实迁移/回收、push/main/release。此结果不关闭W7.4，也不宣称完整Graph恢复。

## 同范围审阅返工：合法.lock身份与writer锁碰撞

原候选 `b7da3c9037b00ef1daf9dad9fcbff9de33e62320` 及上述证据保留。任务说明仍为
`0dd780e6b333d2530ed980bad3d005b8eb34ecb1` 启动修订4；本轮首写前实际HEAD/原平台绑定匹配，
fresh scope revision 10、L0、local_work_allowed=true、findings 0，exit 0。

在隔离Git fixture复现审阅问题：登记 `review-task`、`review-task.lock`、`review-task.lock.lock` 均成功，
direct inspect均ready；catalog却返回ready且只包含第一个身份。另独立复现：登记前两个身份后向第一个
追加status事件，在Windows因旧锁路径实际为第二个身份目录而报PermissionError。

首次运行两个新增test ID（均为 `tests.test_workstream_history.DurableIdentityTests.` 前缀）：
`test_catalog_retains_lock_suffix_identities` 和 `test_lock_suffix_identity_does_not_block_original_writer`，
命令 `python -X utf8 -m unittest` 加上述完整ID，exit 1，2 tests / 1 failure / 1 error，1.444s。
这两项失败属于原候选正确性缺口，不撤销其已测其他范围，也不覆盖掉失败历史。

修复源码提交：`a541bd6557ebf027a6fd382caab88714e4539b65`。
history blob `f235a90a69b5b8b9da27adb50b97e044b89840e3`，test blob
`25d9bda0358aa03bb4da75e73f41b78400974ff7`。writer锁改为身份目录内的 `.writer.lock`，reader仅跳过
该真实普通元数据文件；catalog不再凭后缀排除目录。旧布局的普通锁文件仍阻止对应writer，catalog给出
legacy-identity-writer-lock降级诊断并保留可读身份，不自动删除或迁移。部署若仍有旧版本writer须先停止并
显式对账遗留锁；本首段没有混合版本实时writer兼容或真实事件迁移验收。

修复后命令 `python -X utf8 -m unittest` 加以下9个完整ID，exit 0，9 tests，5.872s：

- `tests.test_workstream_history.DurableIdentityTests.test_catalog_retains_lock_suffix_identities`
- `tests.test_workstream_history.DurableIdentityTests.test_lock_suffix_identity_does_not_block_original_writer`
- `tests.test_workstream_history.DurableIdentityTests.test_legacy_lock_remains_diagnostic_and_blocks_append`
- `tests.test_workstream_history.DurableIdentityTests.test_sibling_lock_identity_can_register_while_original_is_writing`
- `tests.test_workstream_history.DurableIdentityTests.test_locked_writer_fails_closed`
- `tests.test_workstream_history.DurableIdentityTests.test_concurrent_writer_cannot_publish_second_registration`
- `tests.test_workstream_history.DurableIdentityTests.test_failed_publication_retry_and_unpublished_temporary`
- `tests.test_workstream_history.DurableIdentityTests.test_lost_acknowledgement_returns_same_committed_event`
- `tests.test_workstream_history.DurableIdentityTests.test_v1_compatibility_and_catalog_conflict_preserve_both_sources`

最终两文件py_compile、diff及staged diff检查exit 0。schema/v1及其他产品文件无变更；没有禁止合法ID、
真实历史写入、全suite或Hosted运行。整合者应在原事实摘要上追加：身份catalog修复合法后缀遗漏，锁与身份
目录命名分离；当前为待审阅Core候选，不是整合/关闭事实。后续文档提交只记录此证据。
