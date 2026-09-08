# 独占资源可验证写入授权设计

Status: Draft

## 2026-09-08 隔离实现对照

EXCL Worktree 按 `12c782fbd172f78ce1e955a423916f5f95bbe46d` 实施选择，消费中央
`e169e3ead21511795579807479cf932104df52a3` 正式 schema。新增 Core owner/platform、独立 CLI
和默认关闭的 loopback 确认页面；JSON envelope、锁、受控 create/update、撤销和恢复在临时 fixture
验证。显式转移目前仅支持同 worktree 且已保全的边界；跨 worktree 转移 unsupported，POSIX 尚未实测。
实际覆盖、失败及限制见[实施验证](../validation/2026-09-08-exclusive-resource-gateway.md)。
这不改变下方历史候选的批准状态；真实项目启用、总 CLI 入口整合和发布未完成。

## 2026-09-08 实施选择（本节已批准，历史候选讨论保留）

依据[ADR-0045](../decisions/0045-opt-in-local-exclusive-write-gateway.md)，选择B本机完整通路进入隔离实现：JSON事务envelope+平台锁，不使用SQLite；确认入口是现有Orrery loopback服务的独立本机页面/路由，不猜测Codex官方插件确认能力。Core负责语义/记录/受控apply，CLI只能请求/检查/提交，不能公开以actor=human自签批准入口。页面确认与服务会话、exact请求和本机能力绑定；无有效上下文失败关闭。保证仅覆盖合作受控工具，不对同OS恶意进程宣称不可绕过。

入口默认关闭，不接入Graph批准按钮，不需要修改Graph或Personal分类面。首次演示/集成测试只在临时隔离仓库和文件上形成grant/claim/operation，明确标fixture；不能给self-host工作树发真实grant。参数用显式输入和有界合法范围，未实测的时长/性能数字不变成默认阻断指标。

先将schema作为纯文档草案交唯一整合者bootstrap，Worker不写schema资源路径；这是一个完整实施安排内的既定分工，不为每个内部步骤新增产品授权。产品不能从文档草案路径加载schema绕过独占门。平台锁、规范路径、CAS/epoch、撤销与apply、崩溃恢复、旧门兼容必须一起测试；平台能力不支持时显式unsupported，不降级到裸路径写入。

现有root/template serve_orrery路径与Graph Worker写入面分离；不得触碰build_unified_observatory/Graph呈现的并发写入面。确认页可从明确的独立路由进入，不需先改全壳导航。细节与验证/运行权见[实施Plan](../implementation/plans/2026-09-08-exclusive-resource-gateway.md)。

Date: 2026-09-07

Scope: EXCL-DESIGN 文档候选；design-only，无产品或运行变更。

Decision: [PO-DEC-EXCL-DESIGN](../decisions/proposals/PO-DEC-EXCL-DESIGN-exclusive-resource-ownership.md)

Reference revision: `ab54e71139b2a6625d55d051f5e0b26afb071a21`。
授权 Plan 为该提交的 `docs/implementation/plans/2026-09-07-exclusive-resource-ownership-design.md`。
源码位置与纸面验证见[Review](../validation/2026-09-07-exclusive-resource-ownership-design-review.md)。
本设计中的接口/字段均为拟议契约，不能作为当前 CLI 指令或有效 claim 使用。

## 1. 目标与保证范围

目标是允许被批准的唯一 Worker 在完整交付范围内多次修改指定独占文件，且在真实竞争、未知状态、
授权失效、路径漂移或旧操作未结束时停止受控写入。默认继续现有 L3 和 schema bootstrap。
近期交付 A 不增加授权平台，只预先安排现有整合者 bootstrap；后续交付 B 才讨论 Worker 独占写入。
下文第 2–8 节的新 grant/claim/apply 契约均属于 B，不是 A 的前置。B 的拟议初版
只覆盖一台机器、同一 Git-common 协调域、显式启用、严格 schema 文件编辑；每次 apply 一个文件。
不运行数据库迁移，不处理 keyring/发布，不提供通用 shell 执行或全团队 RBAC。

安全不变量：

- 同一规范资源域至多一个 current claim；同一文件跨资源别名也只能一个写入事务。
- grant 批准范围、claim 占用范围、实际 patch 写集三者逐层收窄，不可反向扩大。
- 写入前实时核对 authority、claim epoch、身份、路径和目标字节；历史 `allowed` 不是执行权。
- 过期、撤销、未决恢复或不可见竞争只停止新写入；不删除、reset 或覆盖已产生的成果。
- grant/claim、写入完成、Candidate 验证、整合、发布是独立事实。

恶意同 OS 用户不在本机 cooperative gateway 的强隔离保证内。其可绕过 gateway 写文件或伪造本地库；
不能用 SHA/token/`member-local` 字符串声称已验证操作者本人。宿主必须明确提供可信确认事件与
绑定的执行调用；未支持宿主只显示建议和拒绝原因。OS 强隔离若成为验收目标，应新增独立范围。

## 2. 批准者、证据及身份

维护者或由其在项目上明确授权的唯一整合者在本机可信交互入口确认 grant。该入口展示 exact
authority、owner、目标文件、操作类型、交付有效期及受控工具保证。批准完整交付一次，不要求每个
commit 再点确认。Core 从已配置的入口接收不可由普通 Worker 请求字段替代的确认上下文；
issuer 的信任配置需人显式建立，不能通过当前任务自注册或项目分支里的自签名文件建立。

确认入口验证的是“该本机用户批准了这组 exact 引用/边界”；Core 验证 Git 对象存在、路径安全、
内容哈希匹配以及执行绑定；人审负责确认文档确实表达批准。Core 不从 Markdown 中出现
`Accepted` 或“我是 owner”推理出授权。仓库 SHA 证明内容，不能证明谁批准、Agent 实际读了哪些内容。

| 输入 | 可用于什么 | 不证明什么 |
| --- | --- | --- |
| exact Git blob/commit | authority 内容、基线和 ancestry 对照 | 批准身份、当前有效性、已运行验证 |
| 可信本机确认事件 | 在受支持入口内批准 exact grant | 对同 OS 用户的抗篡改隔离 |
| Core 实时 Git/文件句柄观察 | 工作树身份、当前字节与可见 peer 状态 | 不可见机器没有写入 |
| participation v1 及 session | 当前参与身份、parent、claim-release 线索 | 独占 grant；其 capabilities 也不是 RBAC |
| 原始 Agent receipt/任务标题/口述 | 导航/请求 | owner 权限、排他性、测试 PASS |
| UI/cache/Team snapshot | 有界只读展示 | 可重用的执行权限 |

执行主体绑定至少包括 project-local coordinator ID、成员 ID、Workstream ID、participation ID、
host ID、worktree ID、分支和受支持 adapter session 实例。conversation ID 只作 Local-only
导航，不独立定义 owner。换会话但不换任务/工作树须经可信本机执行绑定恢复并更新实例；不能复制 token
自动继承。未知/多条 participation、缺 session、released/consumed 状态不能获取 claim。
participation v1 没有 TTL 字段，现有有效性以身份/currentness 为准；新 claim 租期单独建模。

## 3. 拟议数据契约

所有新对象采用 strict versioned schema、拒绝未知字段/版本、限定长度/条数。事件、token 哈希、
运行字节哈希只存 Git-common-private；不得放到作者文档、release 或 Team 同步。以下是设计字段，
本轮不创建 JSON schema。

| 对象 | 关键字段及约束 |
| --- | --- |
| Grant | grant_id、revision、issuer evidence ref、owner binding、authority commit + path/blob hashes、approved boundary hash、resource-map hash、精确路径/允许操作、有效期、max lease、status、previous hash |
| Effective authority | 每个 grant 的有效 authority revision 与 revocation generation；由同一可信确认入口维护；Worker 分支不拥有此指针 |
| Claim | claim_id、grant_id/revision、resource keys 全集、owner binding、epoch、CAS revision、store generation、lease deadline、当前 scope fingerprint、participation revision/hash、observed HEAD/integration OID、state |
| Operation | operation_id/idempotency key、claim epoch/revision、grant/effective-authority generation、目标 file key、expected old hash/不存在、new hash、输入 patch hash、identity/scope snapshot hash、prepared/applied/indeterminate 状态、结果证据 ref |
| Resolution event | 原 claim/operation、核验者来源、现场哈希、保留成果 ref、处理结果、递增 revision；保留历史，不删除旧 epoch |

授权按结果固定 `approved boundary hash`，Scope fingerprint 按运行观察变化。不要把当前
HEAD 写死在永久 grant 中：每次操作绑定当前 HEAD，普通本任务 commit 通过有界 ancestry/变化路径
校验后自动更新 claim 观察；只改变 dirty fingerprint 也必须核对，不复用旧 permit。
如果 rebase/reset/外来提交无法由已有操作回执及批准变化范围解释，停在 `needs-revalidation`。
重新观察成功可继续同一 grant；改变批准范围/owner 必须新确认，旧记录留存。

批准边界不接受无界全仓库 glob。第一版 grant 仅列 exact 文件，rename 必须同时包含源/目标并另行
支持；第一版 rename/delete/multi-file apply 拒绝，create/update 可用。只读 dependency 路径不自动变写集。
批准期限耗尽需要续批准；claim 短租期续期可在未过期 grant 内自动完成。

## 4. 资源规范化与排他范围

资源 key 使用 `(coordinator_id, resource_domain_id)`，不使用显示名或 worktree 绝对路径。
不同 linked worktree 的同一 repo-relative path 指向同一逻辑资源。不同仓库同名 `schema-migration`
不互锁；同一协调域的同资源别名统一为同一个稳定 domain ID。独立 clone 即使 remote URL 相同也
不是同一协调域；未做显式跨域仲裁前不得宣称两者互斥。

保留现有 `exclusive_resources[].resource_id/path_patterns` 的分类语义。新 grant 精确限定可以写
哪些文件，但初版仍按整个原类别取 claim：两个不相交 schema 文件同属 `schema-migration` 也串行。
这样不以新路径 claim 偷偷缩小旧独占门。后续要细分为单文件域须明确资源映射变更与重新批准。

规范化应在读取配置、获取 claim、每次 apply 三处一致执行：

1. 解析 Git-common 身份、repo-relative 路径和当前受信资源映射。映射取有效批准版本，拒绝 Worker
   通过修改 `.project-orrery.json` 清空类别来绕过；不明映射或多个不可合并 ID 阻断。
2. 对大小写折叠（按文件系统真实语义）、分隔符、Unicode 别名、Windows 短路径、ADS、尾点/空格、
   `..` 和绝对路径做确定性拒绝/规范化；初版拒绝 symlink/junction/reparse/hardlink 目标与非普通文件。
   不能仅做字符串 prefix 检查，须定位 root 及全部已存在父目录的真实身份；新文件绑定父句柄和文件名。
3. 任一路径命中多个资源类别，就一次获取所有 domain keys；类别别名归并，同时检查规范路径重叠。
   patterns 相交不能确定时保持 Unknown；不能因字符串不同判定安全。
4. 路径/映射哈希改变，旧 claim 不能继续；不自动沿 rename 迁移授权。

现有扫描会发现 active expected/staged/unstaged/untracked 与历史 committed。旧未完成写入不因
`offline`、TTL 或仅有 Candidate commit 自动消失。保留既有精确 freeze/lineage 证据规则；
历史记录不删除，仍供 integration 使用。独占通路不自己发明更宽的历史过滤规则。

## 5. 原子协调与写入流程

### 存储候选：JSON 优先评估，SQLite 未选定

本项目已有 Markdown 权威文档及 Git-private JSON 运行记录，优先评估延续 JSON 的最小改造。
参考源码 `worktree_participation.py::_append` 已有按链 O_EXCL 锁、revision/previous hash CAS、
JSON 追加及 fsync；`workstream_relation_execution.py` 已有原子 JSON confirmation 记录。
这些是复用依据，但未证明多资源原子性、跨进程崩溃恢复或把实际文件写入包含在事务内。
不能直接把多个现有 JSON writer 串起来称作一个事务。

| 维度 | JSON＋既有原子记录模式＋平台锁 | SQLite＋平台锁 |
| --- | --- | --- |
| 与现有项目契合 | 延续可读 JSON、strict schema 和哈希/CAS；作者权威仍为 Markdown | 新增二进制私有存储与 schema migration/诊断工具；不替代 Markdown 权威 |
| 多资源原子转换 | 同一锁内把全部资源变化写入一个不可变事务 envelope；不能逐资源发布独立文件 | 一个数据库事务写入多 claim，唯一约束辅助排他；数据库外文件仍非原子 |
| 发布/崩溃 | 临时文件完整写入、fsync 后原子发布一个 envelope；序号/previous hash 为 CAS，残缺/分叉拒绝；平台目录持久性须验证 | 事务日志承担库内恢复；须选定并验证 journal/durability 配置、busy/损坏/回滚处理 |
| current 索引 | 从已提交 envelope 重建；可用带末端 hash 的派生 checkpoint，不可把 stale 索引作为执行权；历史增长有读放大 | 查询/索引与唯一约束更直接；仍须核验 generation 和实时输入，不能缓存 permit |
| 复用与新增成本 | 能复用编码/校验/安全路径思路；仍需共同平台锁、跨资源事务 envelope、恢复和 checkpoint 测试 | Python 标准库入口可用不等于零成本；需库版本兼容、维护、导出和恢复策略 |
| 文件 apply/撤销 | 共同锁＋prepared/applied 记录关闭合作 writers 的窗口；JSON 本身不提供 fencing | 同样需要共同锁＋prepared/applied；SQLite 本身也不关闭文件系统 TOCTOU |

JSON 的具体候选协议：锁内读取已验证的最后事务 revision/hash，将一次获取/转移的全部 resource
keys 和 epoch 变化放进一个有界 envelope，校验后以 create-only/原子发布方式写入唯一下一序号。
读者只折叠连续、完整、哈希相接的已发布 envelope；临时文件不是已提交事实。派生索引丢失可从
记录重建，日志缺段/损坏不能当空闲。prepared 与 applied 分别是持久化事件，目标文件仍按下述恢复协议处理。
现有 per-participation 锁需提升为同一独占协调域的平台锁；不是删除旧锁即可获得新能力。

SQLite 只作为比较候选：如果后续有界基线表明 JSON 的历史读取/重建成本或跨资源恢复复杂度不可接受，
再用相同场景比较 SQLite 的收益与迁移成本，由中央选择。当前无两方案的性能/故障实测，不宣称
SQLite 更快、更安全或已确定为默认，也不在本轮构建原型。两个候选均限定单机本地文件系统。

### 与存储选择无关的串行与恢复契约

拟议共同边界使用稳定锁文件上的 OS kernel lock 串行化独占操作。锁文件不按 TTL 删除，
进程退出由 OS 释放锁；PID 不是 fencing。这个短时锁只围绕独占控制事务和 apply，不锁普通仓库开发。
库与锁位置由 Core 解析，拒绝外部传入任意路径。平台锁/durability 适配必须单独验证。

所有 grant 撤销、claim 获取/续期/转移及 gateway 写入都经过相同串行边界；多资源请求整体 CAS，
无部分获取。JSON 由单 envelope 发布并在锁内验证 current-domain 唯一性；SQLite 候选由一个
`BEGIN IMMEDIATE` 事务及唯一约束实现对应检查。两者均核对全局 store generation；检测存储损坏/
历史截断/不支持版本即失败关闭，不重建“空闲”存储。两者均不能使目标文件与运行记录天然原子，
因此需要以下 write-ahead operation 和恢复协议。

```mermaid
sequenceDiagram
    participant H as 可信本机确认入口
    participant C as Core gateway
    participant S as 私有事务记录
    participant F as 指定工作树文件
    H->>C: 确认完整 grant 与 exact authority
    C->>S: 串行写入有效 grant
    C->>S: 获取资源集合 claim（CAS）
    Note over C,S: Worker 每次提交 patch proposal 触发独立 apply
    C->>S: 加锁，重读 grant/claim/epoch
    C->>F: 核对身份、路径、旧字节和 peer 观察
    C->>S: 持久化 prepared operation
    C->>F: 原子替换一个文件
    C->>S: 写 applied receipt 和新观察
    Note over C,S: 崩溃留下 prepared 则阻断并恢复
```

具体执行步骤：

1. Worker 提交有界 patch proposal 与 expected old hash，不持有长期 bearer 写权限。gateway 从可信
   adapter 调用上下文识别当前执行实例，不接受 JSON 自报 owner。proposal 只可存本任务允许的草稿区。
2. 加锁后检查有效 grant/revocation generation、claim epoch/租期、strict schema、任务/执行绑定、
   current participation、scope/HEAD 和资源映射；检查可见 peer 的真实未完成写集及未决操作。
   首次获取需完整但有界本地 inventory；无法观察任何可能触及资源的 peer 则独占通路阻断。
3. 每次 apply 都作当前有界复核。相关 writers 的 claim/participation/expected-set 变更也必须遵守
   同一注册边界；旧 writer 不能约束时不可启用独占通路。任何安全输入超出预算/失效都返回 Unknown，
   不能截断 peers 后放行。源代码树或 UI 缓存不能缓存执行权限。
4. 在锁内重新解析并以安全文件句柄核对目标/父目录身份和旧字节，构造新内容；create 要求目标仍不存在。
   持久化 prepared（包括 old/new hashes 和保留的有界 patch/结果路径），fsync 后才尝试替换。
5. 紧邻替换再次检查期限和身份。原子单文件 replace 后核对 new hash，写 applied receipt 并更新
   claim 观察，持久化再返回。运行记录回执失败则返回 indeterminate，保留成果并停止下一次写入。
   不能声称多文件原子；一个 operation 一个文件是首版明确限制。
6. grant 撤销和 apply 的线性化顺序由相同锁决定。撤销成功返回之后无新 apply 可以生效；若 apply
   先持锁并已进入不可分的替换边界，它可先完成，随后撤销生效。撤销请求不是已撤销回执。
   崩溃/挂起使撤销等待时向人显示“待生效”，不得虚报已阻止正在进行的写入。

受控 writers 间 TOCTOU 被串行边界关闭；对不合作 shell/编辑器，没有普通 preflight 可以消除
check→write 窗口。初版启用前必须确认 host gateway 覆盖；仅 CLI Scope refresh 不够。对恶意路径
替换的强防护需平台 handle-relative 操作/隔离；平台能力不足则拒绝该受控 apply，不退回裸 path 写入。

## 6. 生命周期与恢复

| 动作/状态 | 前置条件与转换 | 失败后保留 |
| --- | --- | --- |
| 获取 | valid grant、current identity、无竞争/Unknown/旧 unresolved，CAS 全资源取得新 epoch | 失败不取部分 claim；请求摘要可重查 |
| 续期 | 同 owner/grant/epoch、无撤销、未过 grant 截止，重新观察安全输入；追加 revision | 不增加路径；租期失败停止使用 |
| scope/HEAD 更新 | 有界检查当前差异及 prior operation receipts，仍在完整交付内则更新 observation | 漂移保持 needs-revalidation；原成果保留 |
| 释放 | 没有 in-flight/indeterminate；显式结束预期写集；成果保存且有 exact handoff/freeze 或明确保留记录 | released 是不再写，不是已整合/已验证 |
| 到期/崩溃 | claim 转 unusable/recovery-required；OS 锁释放不等于 claim 释放 | 旧 epoch、脏成果、prepared record 原样留存 |
| 转移 | 旧操作已核清、旧 owner 停写、旧成果精确保全；可信本机确认新 owner/grant；原子失效旧并创建新 epoch | 不用复制 session/token 迁移；无法核清则待人工 |
| 撤销 | 可信入口在同一锁中递增 revocation generation；claim 不再可用 | 不回滚已完成文件；旧 history 留存 |
| 重放 | 同 operation ID 与相同内容返回既有结果；同 ID 不同 patch 拒绝；旧 epoch 不执行 | prepared 返回 recovery-required，不再 apply 一遍 |

恢复拿同一锁，读取 prepared 的 old/new hashes 和实际目标：等于 new 则记录“恢复时观察到新字节”
并闭合事务，不重复应用；等于 old 则记录未应用，重新申请新的 operation；两者皆非则 quarantined，
由 owner 审阅本地成果。此观察不能证明崩溃前是否发生过写入后又被恢复，receipt 必须保留这种证据限制。
缺少可靠旧字节/目录身份、库回滚或未知 epoch，一律要求显式本地恢复，不能因为空库自动重新授权。
启动时 store generation/boot identity 改变使旧 lease 不可用；时钟回退、跨重启使用单调时钟值均拒绝。

claim 租期长度与续期时点均待基线/待选择：10 分钟、剩余 1/3 是未实测的讨论样例，不是默认值或
既定产品门。后续须结合正常操作/暂停时长、恢复成本与撤销语义选择并批准；近期 A 不引入租期。
闲置不轮询续命。选定后的租期参数由 grant 上限约束，
用于防止旧实例继续使用，不用来自动抢占。过期但 owner 未变的恢复可机械核对后产生新 epoch，前提是
无 unresolved 写入且同一 grant 有效；过期不能把资源转给另一个 owner。

## 7. L0–L3 与兼容迁移

现有 `evaluate_scope_expansion(observation, session, findings)` 无可信 grant/claim 输入，且只计算
scope 决策；不能塞入 `exclusive_owner` 布尔值。建议保留旧 v1 输出；新增 Core 的严格受控执行评价
和独立版本化 receipt，分开返回 `scope_decision` 与 `exclusive_execution_decision`。
UI 可解释“普通 Scope 受独占限制；可经指定 gateway 提交”，不能把所有工具都显示成自由写入。

| 条件 | 新通路决定 | 原有门 |
| --- | --- | --- |
| 合法唯一 grant/claim，仅本次路径单方命中 exclusive | gateway 可继续其它检查，全部满足后执行 exact operation | 旧 L3 输出保留来源，不供普通 shell 绕过 |
| 任意真实 active Direct/L3 peer 或资源竞争 | hard-block | 不确认、不 waive、不移除 finding |
| Unknown/离线/旧未决 claim | 独占 hard-block | 原 Unknown/L2 与 review-ready 状态保留，不能靠 partial ack 排他 |
| 非独占 L0/L1 | 原行为 | 不要求额外 grant |
| Authority/Semantic L2 | 仍需现有有效本地确认 | grant 不代替 finding-specific 确认 |
| 过期/撤销/错 owner/版本/映射 | 独占 hard-block | 无 fallback 到 owner 字符串或旧缓存 |

无关旧 committed provenance 按现行规则展示，不把本提案变为历史自动清理。当前 pairwise
exclusive finding 仍为 L3；最小版本只在现有过滤后没有 peer L3 时启用通路，不顺带重写历史模型。
schema bootstrap 资源仍 read-only，旧 Plan 的 exact 白名单不追溯扩张。

以下兼容步骤只在选择交付 B 后适用，交付 A 无需等待：先中央批准决定、存储选择和完整实现范围；
由现行唯一整合者 bootstrap 新 strict schema；开发全套
gateway/确认入口/存储及 focused fixtures；先 shadow inspect（仍拒绝写），再经明确 opt-in 验证本机
schema 一文件通路。未识别新执行契约的旧 Core 只能拒绝/显示 unsupported；旧配置无新字段时保持
原行为，不能部署旧 writer 与新 grant 并行。关闭新功能先停止/核清 active operations，保留历史并
使 grant 失效，回到 bootstrap；不删除 JSON 事务记录或数据库来“降级”。

## 8. Team 与跨机器边界

Personal 为 zero-network。显式 Team 可以展示 opaque 资源 ID、owner、epoch 摘要、freshness 和
请求状态，但不可传 token、完整 prompt/回答、源码/patch、未 push diff 或本机绝对路径。
中央只能发申请/撤销请求，成员本机确认后才执行；请求不是 grant 或已撤销事实。

初版 Team 远端独占写入返回 unsupported/Unknown。两个不共享存储的机器各自取到本地 claim 不能
证明全局唯一；LAN 可见、同 remote URL、最后 heartbeat、Host 自动切换均不能补足。未来若要跨机
支持，至少需要统一认证仲裁、稳定资源域、所有实际写端 epoch fencing、在线核对/分区拒绝策略、
明确远端撤销生效语义和成员本机确认；在离线旧端可自由写文件时，只能保证整合时仲裁，不能保证
物理写入排他。这是独立产品决定，不由本设计默认启用。

## 9. 效率、反馈与最小实施面

### 交付 A：近期预先安排 bootstrap，无新 gateway 或确认 adapter

采用现有 owner 分工即可减少过碎派发，不必先建设 grant/claim/apply：

1. 分发前在同一完整交付安排中列明可预见的 schema 资源、唯一整合者写入责任、Worker 只读消费
   边界、允许的非独占写集及验收面；先核对现有 schema/peer ownership，不等 Worker 碰到 L3 才调查。
2. 整合者按已批准范围集中准备严格 bootstrap，完成现有允许的结构检查并保存 exact commit。
   首次 Worker 分发就携带该 SHA、只读资源和完整非独占写集，避免可预见的一文件多次往返。
3. Worker 精确导入 bootstrap，按现行流程更新运行 scope，门允许后推进完整非独占交付。
   不改变 `evaluate_scope_expansion`；integrator 角色也不是通过该函数的特殊豁免。
4. 范围内 schema 返工由原 owner/执行协调收集为一次有界差异交给原整合者处理，再返回 exact
   资源版本；Worker 等待时继续已获准的独立部分。普通实现/机械交接不自动要求新产品批准。
   若既有 Plan 白名单不含修订资源，或公开契约、安全、验收、peer 归属改变，仍先走实质 amendment。
5. 整合者保留 schema 检查证据，Worker 保留 exact parity/消费与其功能验证回执。阶段节点按原 Plan，
   不为每次 commit 新建任务，也不把“bootstrap 已好”冒充完整功能通过。

A 的交付结果是明确责任和 exact bootstrap 输入的一次完整安排，不是授予 Worker schema 写权。
现行流程可承担时停在 A；schema 往返次数、等待时长、重复 scope 拒绝可作为后续成本基线，先观察
自然交付，不在本轮运行采集或设置硬阈值。A 不依赖 B、SQLite、额外服务或新 adapter。

### 交付 B：确需 Worker 独占写入时，再批准完整链

只有 A 不能满足已明确的 Worker 独占写入需求、且中央接受受控工具保证和维护成本时才选择 B。
触发依据可以是持续 schema 迭代的已记录交接成本或完整结果必须由 Worker 写资源的明确需求，不能
仅为减少任务说明修订便默认启动 B。B 的存储方案与可信确认入口须先确定；当前只是候选设计。

B 中正常开发只确认一次完整 grant；commit/短续期/安全重观察由执行侧处理。CAS 竞争可抖动后最多重试
一次，随后返回 owner/资源/原因/恢复入口的摘要；同一冲突只通知一次。真实 owner 冲突、旧成果处置、
扩大范围和可信入口缺失才交人；等待新证据，不对 unchanged refusal 循环 refresh。

参数全部待基线/待选择，当前没有性能门或超时默认。可比较的样例负载为 100 个本地参与者、
1,000 条当前 claim、1 MiB 文件；分别记录 fresh preflight、锁等待、记录事务、apply、恢复的
p50/p95/max 及 bytes/峰值内存。50ms（纯授权校验）、200ms（gateway 额外开销，不含 Git）、
2s（fresh preflight）仅为原稿提出的未实测讨论数值，不作为验收承诺或拒绝产品操作的依据。
64KiB 记录、4MiB 单次读取及负载规模也都是待选参数。先取得 JSON/SQLite 相同场景基线，再按风险/
用户等待成本批准预算。选定预算后才定义对应超限结果；无论数值为何，观察不完整不能截断后放行。
历史可通过核验索引渐进读取，本轮不压测。已有扫描成本独立
列出，不能藏到“授权很快”中；安全检查输入即便有缓存也须实时验证 generation，执行结论不缓存。

以下文件面仅适用于 B，不是 A 的依赖。B 后续实现的唯一语义 owner 建议为 Project Orrery Core，
同一独立实现任务持有整条最小链；不能将
grant、claim、gateway 分给竞争 writer。确认 UI/宿主入口需中央先选择具体适配者，没选定不能启用。

| 最小文件面（拟议，须后续批准） | 所有权/用途 |
| --- | --- |
| `packages/project-orrery-core/src/project_orrery_core/exclusive_resource_ownership.py`（新） | Core 唯一 owner：grant/claim/CAS/恢复/受控单文件 apply |
| 同目录 `schema/exclusive-resource-ownership-v1.json`（新）、`schema.py` | 唯一整合者先 bootstrap；Core 注册；现有 participation schema 不改 |
| 同目录 `collaboration.py` | Core 有界接入现有观察与独立执行评价，不删 exclusive 分支或 waive finding |
| `packages/project-orrery-cli/src/project_orrery_cli/exclusive_resources.py`（新）与 `__main__.py` | 薄本机 inspect/request/apply 入口，不能用 actor 参数自行批准 |
| 一个后续明确指定的 host confirmation adapter 文件 | 将可信本机确认/执行实例绑定交给 Core；不由当前方案猜测官方扩展能力 |
| `tests/test_exclusive_resource_ownership.py`、对应有界 fixture、新边界在 `tests/test_collaboration_contract.py` | 唯一 focused owner 验证；平台 lock/path/crash 负例 |
| 受影响 State/Validation/DEVLOG 与中央入口 | 实现任务按后续 Plan 同步；本次三文档之外无写权 |

B 若获批，实现须一次交付该最小链及负面矩阵，不能只交“owner=true 放行”作为第一阶段成果。
A 可独立交付并结束，无需承诺随后建设 B。真实 Team、
release/credential 域、多文件事务、强 OS 隔离、全面 RBAC、scheduler、Graph 改造均另行决定。
