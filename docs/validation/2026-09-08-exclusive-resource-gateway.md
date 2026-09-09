# 本机独占通路 Pending Validation

## 2026-09-09 E20：三项持久化故障验证

EXCL Worktree 已完成本轮三项限定故障测试，**3/3 PASS，69.851s，exit0**；中央整合仍待候选审阅。
本轮复用既有Core实现，无产品缺陷修正；不重复此前30项矩阵，不外推完整E20、真实掉电/POSIX或用户项目启用。

任务说明/代码基线为`392ff6eb3a83ff26277bc28ed2cb753baa03bc8c`，原6a37/分支/身份延续，正常FF保留
此前提交。当前session完整备份后，按既有窄维护方式登记四路径并逐值核对其它字段未变；不重建session，
不补此前缺失历史。首次两peer participation Unknown阻挡后停写，协调台取得稳定观察后才一次fresh/必要L2，
最终Scope17、HEAD/integration均为本任务说明SHA，findings=[]、local_work_allowed=true、
review_ready_blocked=false，participation35。产品/测试写入在该准入之后。

执行命令（协调台分配串行小Git窗口，结束已释放）：

```text
python -m unittest tests.test_exclusive_resource_ownership.ExclusiveOwnershipTests.test_prepared_record_fsync_failure_preserves_unpublished_evidence tests.test_exclusive_resource_ownership.ExclusiveOwnershipTests.test_target_replace_failure_recovers_old_bytes tests.test_exclusive_resource_ownership.ExclusiveOwnershipTests.test_result_record_fsync_failure_recovers_new_bytes -v
```

| 场景 | 故障注入位置与实际结果 |
| --- | --- |
| prepared记录持久化失败 | 实际`publish_record`已写临时envelope并flush，在fsync注入ENOSPC。apply抛错、不返回成功，目标仍不存在，正式事务前缀不变；未发布的prepared临时文件及artifact保留。新Gateway实例忽略未发布envelope，不将其当有效操作；旧claim跨实例apply被拒绝，recover明确无已发布未决操作，证据未删除。 |
| prepared后目标替换失败 | prepared正式事务已经发布，在目标`os.replace`注入EIO，记录indeterminate且writes_performed=null；已有目标旧字节不变，目标临时文件保留。未决重试拒绝；新Gateway实例恢复为observed-not-applied，观察hash等于旧字节，恢复不调用apply_file。正式事务前缀、临时证据及artifact保留。 |
| 目标已写入而结果持久化失败 | 仅对applied及紧随的indeterminate结果事务fsync注入ENOSPC，目标保有预期新字节，返回indeterminate/writes_performed=null；两个未发布结果envelope保留，正式操作仍prepared。未决重试拒绝；新Gateway实例恢复为observed-applied，观察hash等于新字节且不调用apply_file；原prepared事务、临时证据及artifact全部保留。 |

测试复用原Fixture：仅系统临时边界内真实小Git repo、Gateway及平台文件IO；没有用户项目grant/claim/apply、
服务或额外子进程矩阵。重启证据为同一临时存储上的新Gateway实例，不冒称本轮运行了OS重启/掉电。
ENOSPC/EIO为定点模拟，不是真实磁盘耗尽；POSIX、目录fsync、任意故障时序与全部设备耐久保证仍Pending。
第一种未发布prepared不升级为正式记录，后两种已发布prepared绝不删除；失败回执与恢复时观察必须分别解释。

本轮只修改测试owner和本Validation，四路径中两Core文件无需修改。没有新增schema/CLI/服务/协作writer，
没有弱化持久化门；diff检查通过。全局State/DEVLOG及Graph观察由中央在整合时同步，不由测试回执冒称真实图已更新。
账户codex周窗口开工检查19%、测试结束20%，未消费reset或购买额度。

## 中央本地接线收口

中央已将候选f0c8f84选择性收录为1b9ef5a，保持其隔离实现/矩阵限制；没有据30测试回执宣称安全全面验收。定向检查W7.5 CLI总入口dirty仅为classification注册，未修改其树或导入该未验收功能。根CLI新增exclusive-resources分发到独立模块，Core增加可选exclusive-fixture依赖组jsonschema>=4,<5，基础安装仍无强制新增依赖。

实际仅运行根CLI help、新子命令help、TOML可选依赖/基础依赖检查、source schema资源存在性及diff检查，均通过；未重跑221秒测试、未安装包/网络访问、未产生真实grant/claim/apply。wheel/发布包、POSIX、真实activation仍未证明。当前是本地隔离候选接线，不是用户真实项目可启用的安全放行。

Status: Worktree candidate — 30 isolated Windows tests PASS; integration and actual-project activation Pending

## 2026-09-08 Worktree implementation candidate

当前 EXCL 分支已实现隔离通路，完成两个新owner的本机验证；本节覆盖下方历史 Pending 停点，不宣称中央整合、
真实项目启用、main 或发布。authority 为 `12c782fbd172f78ce1e955a423916f5f95bbe46d`，起始实现
HEAD `56b7f731e4a034aa8749d696afd331756273ec80`，正式 schema 只读依赖
`e169e3ead21511795579807479cf932104df52a3`。

首写前定向读取本任务 Git-private session：Scope7、14项 expected writes、findings=[]，对应
HEAD/branch 与 participation6 active 一致。协调台提供 local_work_allowed=true/hard_block=false。
随后复核 `platform_session={adapter: project-orrery-codex, session_id: 01a07e62-62d0-75e3-919c-b68ead2138f1}`；
它是 caller-provided attach 映射，不是 runtime bridge 自动登记或宿主 cwd/平台身份强证明。
本轮未重跑全量 Scope、维护 peer、变更登记或操作 W7.4/W7.5。

用户暂停并重启后，协调台按标准流程更新 session 与 participation7，取得 Scope9
allowed=true/hard_block=false/findings=[]。恢复首写前只读独立核对 stored session/participation：
HEAD仍 `56b7f731...`、14项写集与平台绑定不变，integration观察为 `55a0e66...`，产品authority仍
`12c782fb...`；没有读取或导入 Graph 新方案。Worker未重跑全工作树 Scope/provider 或 peer Git扫描。

### 实现与实际边界

- Core 注册正式 schema；新 owner/platform 模块提供 strict 结构/字节/深度检查、exact authority
  Git blob 对照、实时 Git 身份和资源映射对照、独立执行评价、整笔 JSON envelope、revision/hash/CAS/
  epoch、持久高水位检测、claim、续期/重观察/释放、撤销、prepared/applied/indeterminate 和恢复。
- 同域 kernel lock 包住记录/撤销/claim/apply；多重资源映射必须完整取得。初版仅 schema 文件
  create/update，保留旧 Scope L3 输出；credential/release/非schema/未知观察拒绝。
- 恢复核对 old/new/other，保留操作 artifact 和现场；只报告恢复时观察结果，不推断完整崩溃历史。
  不确定存储/高水位不一致失败关闭；没有删除锁、自动接管过期claim或抹去旧结果。
- 独立 `/exclusive-resources` 与 `/api/v1/exclusive-resources/*` 在 root/template handler 接线，
  不进入 Graph/Personal 导航。默认 panel=None 返回404/default-off。没有真实项目 activation 开关；
  仅由临时目录边界验证后的显式 FixtureContext 注入短时测试服务。
- 页面采用服务持有的 HttpOnly/SameSite cookie、exact Host/Origin、nonce CSP、single-use challenge、
  session/request/action hash 绑定。CLI 只有 request/inspect/acquire/apply/transition，不暴露 approve
  或自报human入口。Python fixture capability 不是恶意同OS进程的认证/隔离。
- 显式 transfer 需新 grant、本机动作确认、当前旧claim/CAS、无未决操作、clean且观察对齐的同worktree
  保全边界；旧claim释放和新epoch整体发布。跨worktree/跨主机转移因缺少独立保全证明仍 unsupported；
  不通过TTL推断可交还。
- 独立CLI模块可 `python -m project_orrery_cli.exclusive_resources` 使用；总入口 `__main__.py` 仍只读、
  待中央末端注册，不宣称完整分发入口已接通。新组件/依赖打包及CI registry接线未擅自扩入。

### 真实执行记录

仅运行两个新 owner，未跑现有全项目 suite 或 schema 自检。Python 为当前本机运行时，Windows。
小型 fixture 使用系统临时目录 `orrery-exclusive-fixture-*`；真实Git repo和字节变更均在该边界，
不调用真实项目 grant/claim/apply。临时证据保留，HTTP server 在每项测试结束后 shutdown/server_close/join；
进程测试显式 join，不操作用户工作树。没有性能压测；以下秒数仅为测试耗时。

| 执行 | 结果 | 说明 |
| --- | --- | --- |
| 首次单 create/update 用例 | FAIL，fixture 缺 `.project-orrery.json` | 已保留原失败输出；补齐 fixture manifest，未改产品门 |
| 修正后同一单用例 | PASS，1项，23.879s | 真实 create/update、原 Scope L3 保留 |
| `python -m unittest tests.test_exclusive_resource_ownership tests.test_exclusive_resource_gateway -v` | PASS，22项，337.872s | 当前已完成首轮语义/HTTP/CLI/负面 owner |
| 新增 process exit、双进程claim、尾部回滚/未确认转移拒绝、输入限额四项 | PASS，4项，67.161s | 真子进程 exit17后恢复、同资源race仅一方acquired；之后补齐显式确认转移，相关用例继续复验 |
| 暂停前多资源/显式转移四项 | FAIL，4项，45.470s | submit_request资源集合校验拒绝：fixture根`schema/`未被默认`**/schema/**`匹配；保留失败，不修改旧匹配器或正式schema |
| 恢复后上述四项 | PASS，4项，43.612s | fixture显式配置`schema/**`，多资源必须完整占用，转移需新页面确认 |
| 最终 `python -m unittest tests.test_exclusive_resource_ownership tests.test_exclusive_resource_gateway -v` | PASS，30项，221.575s | 最终产品/测试源码；包括prewrite漂移、进程崩溃/竞争、真实fixture HTTP与独立CLI |

代码复核补齐 prepared 后的二次观察等值检查；新增故障注入用例在 prepared 后修改另一个作者文件，
要求目标不写入、记录不确定状态并可恢复为 observed-not-applied。由于基础fixture映射与共用apply路径
发生变化，最终复验仅限这两个新owner，以覆盖受影响行为；未扩大至全项目测试。

结构收口：13个变更路径全部落在已登记14项写集内；所有变更Python文件AST解析通过、
`git diff --check`通过，root/template字节一致用例通过。正式schema的HEAD/blob与bootstrap
`e169e3e`均为 `7ae2880c559d7ef6fed7a3da70ace6e608464d08`，未修改资源。

不是每个矩阵格都有完整集成证据。Fixture observer 明确注入 participation/currentness/peer 测试输入，
并消费原 Core evaluator；Gateway另外核验真实Git/authority/资源映射。它没有跑全 worktree扫描，
不能称已在真实协作现场证明全部 peer 可见。实际平台只执行 Windows，POSIX 路径代码尚未运行。
`jsonschema` 为严格校验所需运行库，缺失时显式 unsupported；本轮未安装依赖或改发布manifest。

### E01–E30 覆盖映射（方法名均在两个新 owner 中）

| 场景 | 当前证据与边界 |
| --- | --- |
| E01 | create_update_and_original_scope_stays_l3、full_real_http_fixture_flow：实际单文件create/update与分离Scope |
| E02 | forged_confirmation_and_cross_request、cross_origin_host_session_and_forged_actor_refused |
| E03 | two_process_claim_race、process_lock_serializes_domain：实际spawn进程竞争 |
| E04 | two_grants_same_resource_conflict：两有效grant不等于两claim |
| E05 | prepared_crash_recovery_old_and_new、diverged_recovery_preserves_bytes；真实历史peer脏成果采集Pending |
| E06 | lifecycle_renew_release_and_expiry、revoke_blocks_without_reverting_result；grant截止全部时间边界Pending |
| E07 | full_real_http_fixture_flow验证撤销后拒绝；锁互斥已测，撤销/apply交错的完整故障点矩阵Pending |
| E08 | create/update后重观察续接；自有commit/外来commit过滤实现，完整Git提交场景Pending |
| E09 | new_instance_requires_revalidation；跨worktree/host迁移unsupported，rebase/reset完整矩阵Pending |
| E10 | epoch_content_and_authority_drift验证批准边界漂移；无关作者commit及有效authority替换集成Pending |
| E11 | strict_input_and_hash、history_gap_and_partial_record_fail_closed、tail_rollback_fence；损坏/缺版本关闭 |
| E12 | default_off_and_fixture_boundary拒绝跨fixture目录；同名独立clone全局仲裁unsupported |
| E13 | two_grants_same_resource_conflict验证同类别排他；不同文件不缩小类别锁 |
| E14 | path_alias_and_hardlink_refusal、case_alias_and_lease_input_ceilings；真实junction/symlink竞态完整矩阵Pending |
| E15 | epoch_content_and_authority_drift、prewrite_observation_drift_preserves_target与实时旧字节核对；恶意同OS绕工具不在保证范围，完整重解析交错Pending |
| E16 | peer_unknown_and_direct_conflict、team_and_unknown_fail_closed：明确fixture peer输入 |
| E17 | 旧 collaboration.py字节未改，Core原scope evaluator保持L3；freeze/lineage真实拓扑复合用例Pending |
| E18 | replay_never_rewrites、challenge_wrong_session_and_request、HTTP重复challenge拒绝 |
| E19 | prepared_crash_recovery_old_and_new、actual_process_exit_preserves_prepared：进程崩溃；掉电耐久Pending |
| E20 | 本文2026-09-09三项定点持久化故障3/3 PASS：prepared fsync、目标replace、结果fsync及新实例恢复；真实磁盘满/掉电/POSIX与全面故障矩阵仍Pending |
| E21 | lifecycle_renew_release_and_expiry、confirmed_transfer_fences_old_owner、http_explicit_transfer_requires_fresh_page_confirmation均PASS；跨worktree转移unsupported |
| E22 | new_instance_requires_revalidation、租期到期；时钟回退的完整跨重启矩阵Pending |
| E23 | team_and_unknown_fail_closed；真实双机/分区unsupported，不宣称本机锁覆盖Team |
| E24 | default_off_routes_and_template_parity、default_off_and_fixture_boundary；真实启用/降级未运行 |
| E25 | overlapping_resource_domains_acquire_whole_set PASS；delete/rename/多文件apply不属于schema action，拒绝而不部分写入 |
| E26 | create_update保留旧L3，peer/Unknown不豁免；真实review/release集成Pending |
| E27 | 仅cooperative工具保证；same-user恶意进程无法由此方案强阻止，无OS隔离PASS声明 |
| E28 | strict输入/限额与有限进程等待；性能及大规模负载未测、未承诺 |
| E29 | gap、tail fence、prepared/new/old恢复；派生索引未引入，不以缺失索引证明空闲；全故障点Pending |
| E30 | ADR45已选择JSON，SQLite不引入；本轮无两方案benchmark，比较研究不构成本机切片前置 |

State/DEVLOG及全局入口不在当前14路径中，未写；当前实现事实集中本Validation与授权三文档，中央
按其整合权限同步。最终 clean Candidate SHA、实际末段结果和结构检查由收口回执绑定；不创建额外任务。

## 历史准备与 Pending 来源

中央bootstrap已完成：`e169e3ead21511795579807479cf932104df52a3`仅新增正式schema资源，12个顶层contract分支，JSON/Draft2020-12自检与diff检查通过；依据原EXCL只读建议由中央落实资源上限/nullable动作约束。无模块/真实grant/claim/文件apply，功能/并发/崩溃/平台测试仍Pending。草案文件不再由Worker写，不额外复制JSON；实际许可仍待fresh非独占范围检查。

重启握手后EXCL fresh无Unknown/Direct，仍被预期草案JSON的schema-migration映射L3阻断；owner接管草案及正式schema，Worker只读返回结构建议。未改名避门或waive，尚未产品写入；下一步先完成中央资源bootstrap，不重复同样Scope。

2026-09-08执行前fresh：协调台报告Direct/L3为EXCL expected __main__.py与W7.5 unstaged+expected重叠（finding-5dc058556cf4245164c9），未写产品/waive；Plan改为Worker只写独立CLI模块、中央负责末端总入口整合。另一Unknown peer需定向currentness核对，不当作已证明无冲突。模块测试不能代替总入口验收。

Date: 2026-09-08

Plan: [完整实施安排](../implementation/plans/2026-09-08-exclusive-resource-gateway.md)

检查默认关闭、严格输入、确认来源/请求绑定、禁止自报human批准、路径/文件身份、同域多资源CAS、epoch/revision漂移、锁内撤销/apply、单文件原子替换、prepared恢复、重放幂等与矛盾拒绝、旧L3及peer门保持、无Team全局锁误报。E01–E30逐条映射到真实测试或Pending/unsupported，禁止用纸面检查替代执行结果。

验证只在隔离临时repo/文件、短时loopback fixture进行，不能给当前项目颁发grant或写独占文件。Windows/POSIX未运行的一端保持Pending，性能值未测不承诺。schema资源由唯一整合者bootstrap，产品不从作者草案载入。Graph Worker路径保持隔离。
