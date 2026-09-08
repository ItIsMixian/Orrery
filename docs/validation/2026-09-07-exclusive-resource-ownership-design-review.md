# EXCL-DESIGN：独占资源授权设计审阅

Status: Design review completed locally; product validation Pending; central acceptance Pending

Date: 2026-09-07

Task reference: `EXCL-DESIGN / EXCL-DESIGN-exclusive-resource-ownership`，仅引用，不声明已登记运行身份。

Authority/source revision: `ab54e71139b2a6625d55d051f5e0b26afb071a21`。
授权输入为该提交的 `docs/implementation/plans/2026-09-07-exclusive-resource-ownership-design.md`，
及直接链接 ADR-0007、ADR-0018、ADR-0044。源码也按同一提交读取。

输出：[Proposed decision](../decisions/proposals/PO-DEC-EXCL-DESIGN-exclusive-resource-ownership.md)、
[Draft design](../design/exclusive-resource-ownership.md)、本审阅记录。

## 1. 范围与读取证据

宿主提供的本任务独立 worktree 初始 HEAD 为 `dc21ef74a8f2b4b479ba40f810ad880eeade1b04`，
起始无 tracked/untracked 修改且处于 detached HEAD。已在原目录创建本任务文档分支
`codex/excl-design-exclusive-resource-ownership`，保留初始源码基线。未导入新产品树或操作中央工作树。
更新的权威和源码通过 `git show <exact-sha>:<path>` 定向读取；旧 checkout 缺少文件不构成重写需求理由。

读取范围为 AGENTS/HANDOFF/PROGRESS/principles、相关 project-structure/documentation-system State、
三份 governing ADR、授权 Plan、authority-first 活动 Plan、内部协调 Plan 的 W8.1 bootstrap 条款，
以及下表直接相关源码/schema/tests。长入口只作为路由及历史背景，不将其旧历史停点当成本任务权限。
未读取聊天历史、其他 worktree 内容、私有备份或真实 scope/claim store。

以下 Git blob IDs 可用 `git rev-parse <source-sha>:<path>` 重现；它们证明定位到的对象，
不证明模型精确读取了全部内容，也不构成已执行产品验证。

| exact Git 路径 | Blob OID |
| --- | --- |
| `docs/implementation/plans/2026-09-07-exclusive-resource-ownership-design.md` | `47798ce2522cf069a352a0d33d1ad73e0c0040b0` |
| `packages/project-orrery-core/src/project_orrery_core/collaboration.py` | `9d17dca0bd6455c3e15a6c6bca1c5ea520b92edf` |
| `packages/project-orrery-core/src/project_orrery_core/worktree_participation.py` | `7797da5792aa41a54e90b6fdf4090e98a544fa15` |
| `packages/project-orrery-core/src/project_orrery_core/workstream_relation_execution.py` | `778b480cf99a7e1772f94084ab22b43de98682a2` |
| `packages/project-orrery-core/src/project_orrery_core/schema/worktree-participation-v1.json` | `c2ca7ba2af7c1d9ded38f7875132b075694ce890` |

## 2. 静态源码定位与结论

行号针对上述 exact 提交，不针对本工作树旧产品基线；可用 `git show` 与函数名复核。

| 源码定位 | 本轮观察 | 对设计的约束 |
| --- | --- | --- |
| `collaboration.py:35` 配置键及 `DEFAULT_EXCLUSIVE_RESOURCES` | credentials/release/schema-migration 由 patterns 映射 | 默认分类不改；初版不让所有独占类别自动 opt-in |
| `collaboration.py:1815` `_exclusive_resources_for_path` | 单路径返回全部匹配 resource IDs | alias/多重命中必须整体仲裁，不能任选一个 ID |
| `collaboration.py` `collect_scope_observation` 指纹构造 | 指纹包含身份、HEAD、scope/路径等；排除 captured_at | grant 边界与运行 fingerprint 分离；旧指纹不作永久 permit |
| `collaboration.py` `_finding_material`、`compute_overlap_findings` | direct 或共享 exclusive 为 L3；不可用 peer 生成 Unknown | 不把 peer L3 改成可确认；旧历史过滤沿现行规则 |
| `collaboration.py` `acknowledge_overlap_finding` | source/member/Workstream revision 校验；Direct/L3 拒绝确认 | grant 不代替 L2 finding 确认，更不产生 L3 waiver |
| `collaboration.py:2570` `evaluate_scope_expansion` | 任一 observation exclusive 即 L3；无 owner/claim 参数 | 不能删分支；新增受控执行评价与旧 Scope 输出区分 |
| `collaboration.py` `refresh_workstream_scope` | 主 worktree 拒绝；根据观察作 L0/L1/L2 接受并更新 session | scope refresh 只写运行元数据，不是包住真实文件写入的事务 |
| `worktree_participation.py:234` `_append` 及 CAS helpers | 每 participation chain 的 O_EXCL lock、revision/previous hash、追加事件 | 可借鉴 CAS/有界读取，但每身份锁不是跨资源仲裁或恢复协议 |
| `worktree_participation.py:352` `inspect_participation_identity` | HEAD/branch/dirty/currentness 不符为 Unknown | participation 是身份观察，不直接授权；无租期字段 |
| participation v1 schema | strict fields，active/released 与 primary/auxiliary/operational 分开 | 不扩成 RBAC，不把 capabilities 数组误读成独占权限 |
| `workstream_relation_execution.py:665,706,731` | token_hash 绑定 exact plan/project/actor/expiry 并消费 | 借鉴 exact binding/重放状态；API actor 字段本身不是可信用户认证 |
| `coordination_transport.py:119` revision 校验 | code/task_description 与 authority_paths 只做引用运输 | notice 可导航，不产生 grant |
| `tests/test_collaboration_contract.py:1120,1691` | direct/authority/semantic/unknown 与 partial local acknowledgement 的测试定义 | 只读测试源码；未执行，不引用历史 PASS 作为新能力证据 |
| 内部协调 Plan scope revisions 3–4 | exact bootstrap `cc2cc0e...`；Worker 只读导入并移出写集 | 当前可行替代保留；新设计不追溯扩大 Graph/Worker scope |

## 3. 纸面场景矩阵

以下全部为 **Pending 产品测试**。期望结果经过设计静态推演，没有运行并发、崩溃或性能测试。
后续批准实现时固定测试 ID/owner/environment；矩阵不是现有测试清单。

| ID | 输入/交错场景 | 期望结果与需要留下的证据 |
| --- | --- | --- |
| E01 | 合法唯一 owner、current 身份、有效 grant、无 peer 冲突 | gateway 一次 create/update，receipt 绑定 exact old/new hashes、epoch、authority；其它路径不写 |
| E02 | Worker 自填 owner/integrator/caller_kind，伪造 receipt 或未受信批准源 | 无 grant；L3 保持；拒绝原因有界且不泄露 token |
| E03 | 两个 owner 同时请求同资源，CAS 同 revision | 只有一个 claim；另一个 conflict；无部分多资源占用 |
| E04 | 第二 owner 自称已获相同 Plan 授权 | 两份 grant 也不解除资源竞争；不能 last-write-wins |
| E05 | 旧 owner 有 dirty/staged/untracked 或 prepared operation | recovery-required，不因 offline/过期抢占；旧文件/patch/history 保留 |
| E06 | grant 到期、claim 到期、撤销 generation 变化 | 分别拒绝；到期不自动移交；只有同 owner 合法恢复可换 epoch |
| E07 | acquire→revoke→apply / apply 持锁→revoke | 前者零 apply；后者顺序完成后撤销；撤销回执不早于已持锁操作结束 |
| E08 | 普通自有 commit 导致 HEAD/dirty fingerprint 变化 | 停用旧观察；按批准边界及操作证据重核后继续同 grant，无新作者 Plan |
| E09 | reset/rebase/外来 HEAD 或任务/host/worktree/执行实例变化 | needs-revalidation；新 owner/环境须新本机绑定/确认，旧 token 不继承 |
| E10 | 有效 authority 替换、grant 撤销；仅无关作者提交推进 | 前两者旧 grant 不用；无关提交且批准 blob/有效指针未变可重核继续 |
| E11 | 资源映射改变/清空、未知 schema version/字段、损坏库 | fail-closed，不读默认空 store，不 fallback 到无 exclusive |
| E12 | 不同项目同名资源；同项目不同类别标签指向同一资源 | 前者各自 local domain；后者统一 key/路径重叠阻断，不能用名字绕过 |
| E13 | 两个不相交 schema 文件但同旧 resource category | 初版仍串行；精确路径 grant 不细分类别锁 |
| E14 | 大小写/Unicode/Windows 短路径/ADS/尾点、symlink/junction/hardlink/路径越界 | 正确归并或明确拒绝；原路径/目标父身份在 apply 前复核 |
| E15 | acquire 后 peer 新增 expected write，或目标文件/父路径被换 | 受控注册 CAS 使旧观察失效；apply 拒绝；不合作写入作为明确能力边界 |
| E16 | Unknown/离线本地 peer；已有 Unknown partial L2 ack | 新独占通路阻断；不把 partial acknowledgement 当无竞争；review 门不变 |
| E17 | 已冻结 committed-only provenance，另有真实 active L3 | 精确旧规则处理历史；active L3 仍阻断；不广泛丢弃 committed 数据 |
| E18 | 同 op ID 重放；同 ID 改 patch；旧 epoch/旧 store generation | 已完成只返回既有结果；异内容和旧 epoch 拒绝，零二次写入 |
| E19 | prepared 前/后、replace 后/receipt 前强制崩溃 | 无静默恢复空闲；对照 old/new/other，分别核清或 quarantine；不重复 apply |
| E20 | fsync/磁盘满/SQLite busy/锁进程挂起/库截断或回滚 | 有界等待或 indeterminate；保留 patch/现场；禁止删除锁/库强行抢占 |
| E21 | 正常 release/新 owner transfer；旧 claim 尚有 in-flight | 前者需保全并原子切 epoch；后者阻断；释放不证明 integrated/closed |
| E22 | 进程重启/时钟回退/租期临界点 | 旧 monotonic lease 不跨 boot 使用；deadline 前再检查，恢复不自动授予另一 owner |
| E23 | Team 离线或分区、两 clone 各取本地 claim、中央发执行/撤销请求 | 初版远端执行 unsupported；显示 Unknown/待本机确认；无全局排他或远端撤销完成声明 |
| E24 | 旧 consumer、无可信宿主入口、feature off、降级时仍有 active operation | 保持旧 L3/bootstrap；无静默 owner bypass；先核清操作再停用 |
| E25 | 多资源请求只一部分可取；多文件/rename/delete request | 前者全有或全无；后者首版 unsupported；禁止“已原子应用全部”虚报 |
| E26 | 合法 grant 与独立 Authority/Semantic L2/validation/release 门并存 | 仍要求原确认/验收，grant 不放宽其它门 |
| E27 | 同 OS 用户直接 shell 写文件或篡改私有库 | 不能承诺强阻止；适配器边界测试不得冒充 OS 隔离验收，发现漂移就停止受控通路 |
| E28 | 满预算 peer inventory/1MiB 文件/大量历史/重复拒绝 | 超预算拒绝而非截断放行；记录各阶段 p50/p95/max；无无限重试或重复通知 |

## 4. 本轮静态核对与证据上限

设计覆盖检查：授权 Plan 的六组问题均映射到 Design 第 1–9 节；至少三种可行方案已比较；
Proposed/Draft/Pending 明确；无正式 ADR 编号；原 Graph、bootstrap 与 L0–L3 边界保持独立。

文档机械核对范围仅为新增三文件：相对链接、状态标记、差异空白、路径白名单。
实际结果：三文件状态标记检查通过，9 个相对链接均解析到现存文件；`git ls-files --others
--exclude-standard` 在暂存前只列出三份授权文档，暂存后 `git diff --cached --name-only` 精确相同；
`git diff --cached --check` 返回 0、无输出。此处 PASS 仅指文档机械检查。
内部链接只连接本候选三文档及本基线已有 ADR；较新 authority/source 路径以 exact Git 对象引用，
不伪造在旧 checkout 已存在的链接。文件候选的提交 SHA 由最终回执提供，不在文件里自引用其自身 SHA。

未执行：产品/schema/config 修改、真实 scope refresh/participation/claim 写入、服务/模型、全项目或
focused tests、浏览器/压力/内存复现、网络、子 Agent、push、合流、发布、清理。
Git 分支/文档提交仅保存候选，不是运行授权或 Canonical 状态。本 Plan 明确只许三文档，因此未更新
State/DEVLOG/PROGRESS/HANDOFF；全局收口归中央整合者。

## 5. 审阅结论与下一责任

本设计建议采用“保留 bootstrap + opt-in grant/claim/受控 apply”。仅写入前 preflight 不足以防止
TOCTOU；必须把实际 apply 纳入同一事务边界。租期不等于释放，角色不等于批准，本机 claim 不等于
Team 全局锁。源码依据支持这些设计问题的定位，不能证明提议实现已经安全。

待中央审阅的真实取舍：受控工具而非强 OS 隔离是否满足首版目标；可信本机确认 adapter 的具体 owner/
入口；保守类别级互斥是否可接受。建议保留这些默认限制，批准后一次派发完整本机 schema 最小链，
而非多次机械许可。后续实际实现 owner/file 面与效能指标见 Design 第 9 节，测试 E01–E28 全 Pending。
不自动接受提案、分配 ADR、迁移旧 claims 或继续产品实现。现有 Graph 无依赖且不必等待。
