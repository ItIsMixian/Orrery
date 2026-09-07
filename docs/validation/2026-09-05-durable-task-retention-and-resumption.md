# 待执行验收清单：持久任务历史与回收后接续

Status: Preview-stage technical evidence recorded — full retention/resumption validation and maintainer acceptance Pending

2026-09-06 launch status: 维护者授权A/Q1有界准备，exact authority与新主协调台由Plan启动修订1确定；尚无本轮产品验证结果。原“未派发”段落属于草案阶段，后续投递/接收事实单列，不修改历史结果。准备验收：自身角色真实且无冲突写入、唯一owner查重、来源有界、保留W7.5、输出exact首个scope和验证建议，零产品/真实历史事件写入。

Date: 2026-09-05

Plan: [Implementation Plan](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md)

Design: [Approved Design](../design/durable-task-retention-and-resumption.md)

Decision coverage: [持久任务身份](../decisions/0038-durable-task-identity-and-resumption.md)对应身份/历史/接续验收；[同源规划与增量复核](../decisions/0039-unified-planning-and-incremental-execution-preflight.md)对应工作包E。分篇不意味着已有结果或新增验证任务。

## 为什么此时存在这份文件

### 修订10预览验收（2026-09-07，Pending）

单一Graph区域关联计划与实际，默认本轮/历史按需；减少并列主视角，保留映射选中和刷新上下文。没有计划输入时兼容实际关系；中文可读、移动端同事实。关系来源不丢，待确认依赖不冒充阻塞，空冲突不声称全面无冲突。无工作包完成依据时不制造百分比，同一任务服务多个工作包不重复统计身份。核对同源generation/暖态响应/root-template一致性，返回真实候选预览；本段尚无实现证据，用户体验、自动suite与全计划验证继续Pending。


这是实现前预先约定的验收清单（Pending Validation），不是测试报告，不是已经完成的最终验收，也不创建独立验证任务。仓库AGENTS.md要求正式派发前有Plan和Pending Validation，目的是先确定怎样证明目标达成，避免实现后自行降低标准。

Plan回答“做什么、由谁按什么顺序做”；本文件预先约定证据，并在独立结果区追加exact版本结果，保留失败与未执行项。预览阶段证据不替代完整持久接续验收；未覆盖部分继续Pending。

## 已有诊断线索，不是修复证据

本会话 2026-09-05 只读观察：Graph cache generation 6 为 36 nodes/23 edges，generation 7 为 34/19；退出节点包含 U2.4、U2.5、W7.4（因此总数差不是所有退出数）。U2.5 branch 当时解析为 `f28cf6d1dc9ebb6fbf58a73071c705a4339337d1`，原 7919 工作树不存在，检查的 retired-session/history 存储没有匹配 U2.5；部分 shared relation/series 事件仍存在。

这是 dated Local-only diagnosis，不能证明谁删除目录、证明全部证据永久丢失、或授权复制旧缓存为事实。实现前须重新捕获有界输入、哈希和来源，输出逐项恢复/拒绝理由。

## 必须取得的证据

### 规划输入核对（2026-09-05）

- 主树 `b7d1867370dabe6d01f157a529a6c1c12aef3895`；产品权威与W7.5为 `378284a29acb40ed43ae8372255f73f686aeac04`。主树旧入口不能覆盖新分类授权；尚无新的执行baseline选择。
- W7.5 `7ebb` private Scope revision 4；实际dirty路径包含Personal、CLI入口、classification模块及State/DEVLOG/Validation。session的implementing/active是存储观察，不证明目前仍在写入或已释放。
- W7.4 `fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd`、U2.5 `f28cf6d1dc9ebb6fbf58a73071c705a4339337d1` Git对象可解析；原工作树不在registry。提交存在不证明运行记录齐全。
- 共享Graph cache generation 7、`refreshed_at=2026-09-05T12:40:07.838016Z`：缺U2.5/W7.4，含W7.5及stale W3.1；blocking_dependencies为空，execution_capability=false。读取了真实共享投影，但不能把不完整输入当作无依赖/可并行证明。
- `control_snapshot.py` 是from-supplied-facts纯投影；没有运行或声称存在自动全项目规划器。规划文字需区分机器输入和Agent判断。

| 范围 | 验收条件 |
|---|---|
| 身份持久 | 无 session、无 worktree、无 cache 时，已正式持久登记的任务仍可查询；缺失历史不可伪装空成功 |
| 兼容 | 原 strict v1 字节不变，未知版本/字段失败关闭；迁移幂等、CAS、防重复、崩溃恢复 |
| 关系恢复 | U2.4/U2.5/W7.4 逐项引用依据；缓存线索/命名不能批准关系、分类或 closed 状态 |
| 展示一致 | Graph与Personal消费同一解析结果；折叠/筛选不删除身份，不新增 bulk history UI |
| 状态更新 | 阻塞、预览、验证、整合/取消及绑定变化产生最小记录；重复事件不重复输出；失败有可解释结果 |
| 交付结论 | 验收、验证、整合、发布各自有范围和版本；原验收不因后续bug或新需求被重写 |
| 回收资格 | 保留成果/必要依据；无需保留全部临时文件；独有未提交成果、未知关键ignored文件、活动写入仍受保护 |
| 实际动作证据 | 意图/结果和前后检查可查询；caller-attested不能冒充执行证明；失败/部分完成不虚报成功 |
| 接续 | 同任务换session/worktree不新建任务身份；fresh authority/Scope；讨论不自动reopen、旧权限不复活 |
| 宿主体验 | 从宿主查询结果/提出接续，不要求浏览器操作；不支持的恢复能力明确降级 |
| 策略边界 | 首轮真实自动删除关闭；后续策略需验证撤销、hold、漂移和对象界限，不连带删branch/session |
| 跨Harness | Codex受控案例先通过；Claude和其他适配逐项验证，禁止外推 |
| 成本 | 单列新增模型调用、读入量、执行时间；不按每次编辑改文档，不新增循环全量扫描 |

## 必测情景

- 合格 fixture：完成/验收/整合、必要引用持久后，回收目录，重启并用空隔离 cache 重建，再建立新绑定继续。
- 负例：missing/corrupt history、必要引用仅在待删目录、dirty/active、缺少宿主恢复能力、CAS冲突、写记录失败、删除中断。
- 历史关系、展示分组、修复来源都不自动变为阻塞条件；Unknown 不授予执行权。
- 分支/commit/session历史及不在目标内的用户文件保持；凭据、transcript和原始benchmark不进入存储导出或发布。

## 当前结果

### 夜间预览技术审阅（2026-09-07）

#### 最终fresh等待态已发布：夜间预览停点

2026-09-07重启恢复观察：用户强制重启后要求恢复后台，1192实际HEAD仍clean 3a0a56f。标准隐藏启动使用原Python/serve_orrery/43871及ORRERY_PLANNING_INPUTS、w7-4-night-preview隔离cache、零外网配置，不固定旧Plan SHA。新runtime PID20844，12:45 UTC health ready/validated-cache-hit generation26，Personal ready/50行，本地协调hook-ready/model_calls0。仅运行恢复/HTTP核对，不是重新执行产品测试、用户接受或死机原因结论；旧服务/Worker/Goal没有恢复。

- 候选保持clean `3a0a56f3e0d0920eae006f1eed280b69f6f3e8ea`，源码 `5c8bd6e472ada2e68d308a0b96f0c2dec7de9c8c`，没有root产品合流。主协调台支持接口将Scope23→24绑定当时作者基线27a1bb6，primary participation12/current，2026-09-07T07:47:12.306486Z合法transition至waiting-for-user/lifecycle implementing（revision5）；原绑定、角色、claims和六expected_writes保留。主owner独立读取本机session确认HEAD/Scope24/runtime waiting-for-user，未将其当成review-ready、Closed或人工接受。
- 正常服务随后发布generation24：captured_at `2026-09-07T07:49:08.197416Z`，refreshed_at `2026-09-07T07:50:43.293570Z`，约95.096154秒，保留原120秒deadline。不是active/stale场景替代；实际Core观察为waiting-for-user且scope_status=current。
- 主owner独立GET Graph/Personal：两者generation24/ready，source_version均 `53211bd6d3add44a1416cf6b09b3a67db82a81f101fae34d787b62c6a25a4dca`，actual_tasks逐值相同，50身份/50行。Personal原页面未重载自动从旧代进入24并显示“等待确认”；Graph真实页点击已声明的B关联后显示“等待人工确认”，actual/plan layout-ready均true。无直接改缓存、虚假任务事件或模型生成图。
- 完成的是用户所要求的本夜可打开、集中验收预览：两入口、真实同源记录、计划/实际分离、显式Unknown/过期、自动跟随与该任务交付状态。用户尚未验收体验；0真实v2迁移、原U2.5历史修复、一般化E/Q4、完整自动/故障/冷态覆盖与正式整合发布仍未完成。本文件不把夜间停点缩写成整个A–E/Q计划完成。
- 收尾采样主周已用19%，相对夜间5%起点约新增14个百分点；全账户共享/取整/其他活动不可精确归因，不作严格Astra/Sol成本对照。无reset/加速/helper。后续作者收口会正常推进源版本，不把generation24永远称为最新；实际数据可通过原只读API复核。

**已复现的原阻塞（修订9前，2026-09-07）**：a7db77a曾按修订8置waiting-for-user（Scope21、primary participation10，代码clean未变），但发布停在generation17。主owner读取自有unified.log有界尾部，见连续120秒timeout；只读完整provider/projector调用166.19秒返回ready/valid，前后manifest一致。分段诊断167.733秒：load_relation_graph124.944秒（含legacy85.533、archived29.784）；rev-parse352次/111.627秒，merge-base62次/20.244秒，rev-list40次/13.476秒，status36次/12.271秒。均为嵌套inclusive时间，不可相加；原服务同时运行，不是隔离性能或模型对照。没有真实数据写入，旧候选当时未达到夜间目标。

**修订9候选审阅结果**：当前Candidate `3a0a56f3e0d0920eae006f1eed280b69f6f3e8ea`，源码 `5c8bd6e472ada2e68d308a0b96f0c2dec7de9c8c`。主owner已审阅新增作用域模块和两处只读wrapper差异：默认Core/CLI无作用域就直接执行原subprocess；ContextVar/thread-owner隔离，nested/finally复原；失败/status/diff不缓存，mutable结果deepcopy，容量满旁路；mutation/guard逻辑未改，provider返回后manifest真实复核未缓存。上述边界为源码审阅，不冒充完整分支测试。

Worker一次post-change实读provider75.864654秒，wrappers queries456/executed287/hits169（只计接线部分），前后manifest一致、Core valid、50身份/35节点/19边不变。正常服务在原120秒deadline内发布generation19，采集至发布80.980339秒；主owner独立只读HTTP随后观察generation20/ready，两页同source_version且actual_tasks逐值相同、50行；该次自然采集07:28:46.061006Z至07:30:18.376211Z，约92.315秒。无直接改cache、丢Unknown或增加deadline。最终fresh waiting-for-user须按修订9/8单目标流程完成并以运行记录/页面观察核对，不能拿active修复期间的成功代替。

前序a7db77a/b1a55c3的页面与详情证据保留，当前源码见上方3a0a56f。代码在原W7.4/1192而非root integration。逐轮命令/失败/源码引用在当前候选的 `docs/validation/2026-09-06-w7-4-durable-identity-core.md` 和 `docs/validation/2026-09-07-w7-4-graph-planning-preview.md`，应按exact候选读取；根目录同名旧文件不是新证据替代品。

以下是修订8当次审阅证据，后续修订9发布结果见上文，最新服务身份以HANDOFF及实际运行记录为准。

- 入口：[Personal](http://127.0.0.1:43871/#personal-observatory)、[Graph](http://127.0.0.1:43871/#workstream-relation-graph)。修订8当时的服务为1192内隐藏PID848004、python -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser，已由修订9替换；不要凭历史PID操作进程。隔离cache key仍w7-4-night-preview，不触碰8765/8766。
- B基础：合法.lock身份catalog遗漏/锁碰撞经主owner独立fixture复现并确认修复；旧v1不变，严格v2、CAS/幂等等分阶段开发证据保留。不能把15个最终测试文件项表述为最终全部重跑PASS。
- 两页同源：主owner独立只读HTTP对照得到同generation17/cached-stale、同source_version `50f963f750f4fc899d259f851b49f2010bf719ac1712aab2bd58bb524cc4f3d2`、actual_tasks逐值相同；50身份/50唯一Personal行、37条已存v1历史、0 v2、10工作包。stale仍保留50行，不是空成功；后续发布版本可变，必须以运行记录核对，不把17固定成最新。
- 真实页面：主owner已独立重载/观察Graph/Personal、计划与实际分区、协议详情折叠、50行及加载/过期提示。Worker真实自然提交观察14→15、16→17无重载换代、保留展开/导航，切overview后暂停；不是模拟数据或人为缓存写入。
- 详情修复：源码绑定证据key，旧详情版本变化后清除而不移植旧HTML；Worker真实换代后open仍保留、loaded失效且无自动target-detail GET，按需重查能反映实际dirty。主owner增量审阅确认该路径；迟到响应等分支仅静态检查。
- 速度：Worker两轮授权HTTP暖态tasks约595–670ms，前台不再完整采集；后台仍约100–122秒，不能称实时同步或后台性能已优化。新数据发布前明确显示旧快照。
- 人工验收看：能否区分计划安排与实际任务；默认只看本轮任务是否清楚；历史折叠不消失；看到更新中/待核对是否知道不是额外审批任务。用户的接受尚未取得，不能写成Accepted。
- 停止边界：修订8允许技术审阅后仅本任务登记waiting-for-user，实际执行结果以Git-private/session/participation回执和页面为准；不借此实现或声称一般化E/Q4自动收尾，不Closed/Integrated。
- 未覆盖：真实v2迁移/原U2.5历史修复、无cache冷态/损坏/权限失败/取消的完整场景、自动suite/Hosted、用户体验、一般化登记/通知/跨Harness、root合流与发布。夜间目标是可验收真实预览，不是把整份A–E/Q计划宣称完成。
- 用量：夜间起点主周5%，最近阶段13%；均为全账户共享取整数据，不能作为严格Astra/Sol对照。未用reset/加速/helper，余量不构成继续扩修的目标。

### 2026-09-07 夜间推进基线与审阅结果

- 维护者授权主线夜间推进至待人工验收页面，边界见Plan夜间目标授权。新增最多35个百分点为全账户共享额度软上限，初始已用5%；不是模型token硬上限，也不是严格模型对照实验。
- 审阅目标 `c43b3787247ea1886ea688875d3c727aeb8202cb`（history blob `f235a90a69b5b8b9da27adb50b97e044b89840e3`）。产品owner通过git diff检查返工三文件，读取Candidate Validation；没有重跑Worker全部suite。
- 独立针对性复核：PowerShell here-string经 `python -X utf8 -` 在内存加载exact候选模块，在TemporaryDirectory中的Git fixture调用append/inspect/catalog；依次登记review-task、review-task.lock、review-task.lock.lock，断言catalog完整且ready/无诊断，再向review-task追加status并断言revision=2。exit0，输出 `PASS: all three suffix IDs retained; original identity append reaches revision 2`。真实存储零写入，未修改工作树源码。
- 已复现漏项/锁碰撞审阅点通过；整合、最终组合检查、CLI/Graph、真实历史恢复和用户体验仍Pending。先完成有界接线范围准备，禁止将此局部PASS表述为整体可用。

### 本轮必须完成的Graph计划/实际投影验收

2026-09-07修订8待验收：Personal/Graph均需在页面可见且已ready后继续以廉价元数据跟随真实版本；旧快照标注、失败退避和隐藏暂停保持，不能要求用户手动刷新才能看到新计划/状态。以自然提交或已授权本任务waiting-for-user更新观察浏览器不重载换代，核对两页面相同发布来源。该单目标运行登记收尾不等于一般化E/Q4自动化已实现，不写真实历史迁移、不关闭任务。

2026-09-07修订6结果与修订7待验收：候选7c1e3a7已报告Graph/Personal同source_version/50身份，Personal刷新约64秒。产品owner静态核对路由同步完整采集，并重新加载真实Personal看到诚实的加载中/破折号；没有据此接受刷新体验。后续验证暖态请求耗时、同一已发布generation、缺快照快速返回、过期/失败不虚报最新、身份/行数不因提速丢失。计时与浏览器对照以Plan修订7界限为准，不自动跑suite或把响应快等同于数据完整。

2026-09-07局部预览检查：产品owner打开 `http://127.0.0.1:43871/#workstream-relation-graph`，DOM显示真实10包规划区与独立实际关系区，截图及“适合计划窗口”交互可用。候选454aa77仍未接Personal，v2登记0不代表旧v1历史未保存；默认技术统计容易误导，已在Plan修订6要求收口。不算人工接受或整体Goal通过，后续同源/自动刷新还需验证。

计划未派发时仅显示计划身份；派发后映射真实任务但不复制节点身份；Plan修订和运行事件分别更新两种视角，偏差原因可查。重启/无缓存重建保持映射和历史，不需要临时请求Agent重新绘图；图的新鲜度及Unknown诚实可见。静态安排图只能证明表达可审阅，不关闭此产品验收。

已有自动刷新不是本轮新发明的能力；必须验证本轮新增数据确实接入它。交付验收需通过正常登记/更新路径产生计划变化与运行变化，观察图自动更新及未派发/实际执行的明确区分，不能用Agent手工改HTML或覆盖缓存作为通过证据。

### 工作包E的待执行验收：统一规划接入

- 同一事实输入下，规划入口与Graph/Personal对任务身份、关系来源一致；显示过滤不造成规划端漏掉必要依赖。
- 入口实际采集既有存储，不只接受Agent自填事实；返回有界范围、版本/时间、分页覆盖与引用，不暴露敏感正文。
- 已有任务/绑定存在时给出复用依据；缺失、过期、corrupt、分页不完整和Unknown必须区别于无依赖。
- 无拟写入范围时不声称冲突检查通过；分组、历史来源、建议性顺序不制造执行门。
- Agent的示例Plan简短呈现工作包、依赖、复用和并行/成本理由，引用对应输入；不重复粘贴全量任务清单。
- 派发前插入authority/HEAD/Scope/依赖或授权漂移，证明旧输入不能放行；只重算受影响输入，不周期性全量扫描。
- 所有执行采用stub/fixture；不真实创建Worker、给任务发消息或修改宿主设置。该层通过不外推为完整自动调度或其他Harness已支持。
- 输入回执只证明输入生成/传输；不能冒称精确审计模型读取或理解。
- 中央planning与协调台preflight使用同源事实和不同必要范围；A/B并行、C等待的Plan在无变化时直接通过机械复核，不要求协调台重新输出完整计划。B新增冲突时仅暂缓B，A在独立且已授权时可继续。
- 修改正式工作包、目标、验收或超出并发/成本授权时不允许协调台局部调整绕过中央；自主模式不新增无界建任务权。单会话承担多个角色不产生多个Graph节点。
- 同目标未完成返工和会话更换保持任务身份；误关闭追加纠正不删除旧结论；已完成后的独立bug输出关联新任务建议。缺少绑定/同名/重复预览不能自动创建身份。
- 会话复用案例：同任务连续迭代优先相关原会话；独立新任务可在授权下顺序复用会话但身份分开；异常/严重过期会话可更换；有缓存但Scope冲突的候选仍被拒绝。仅通过有界记录选取，不读取完整transcript。
- 缓存案例：新会话仍可能有共享输入缓存、旧会话也可能不命中；未知用量字段不得当零或宣称节省。输出用量与缓存读写分别核对，API费用和订阅额度不混算；缺遥测不阻塞正常复用选择。
- 不发送缓存保温消息、不维持空转turn、不为缓存留住无用工作树；选择理由包含恢复/返工/合流代价，不将最高缓存命中率作为唯一目标。以上通过stub/fixture验证，不增加付费模型实验。

Pending。仅编写文档；没有运行本表的产品测试，没有写入历史修复事件，没有删除/恢复工作树，没有更新绑定，没有派发协调台。文档链接/差异检查只证明文档完整性，不构成上述验收 PASS。
