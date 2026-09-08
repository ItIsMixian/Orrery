# K3：版本化反馈覆盖与短过程记录

Status: Isolated implementation authorized on reused delivery worker; admission pending

Date: 2026-09-08

Decision: [ADR-0047](../../decisions/0047-version-bound-feedback-coverage-records.md)

## 一次完整交付与owner

### 2026-09-08 实际安排：与Graph视觉返工分离

维护者明确要求安排。人类沟通使用图中名称“范围验收与短过程记录”，K3仅保留内部稳定包引用，不要求维护者记编号。复用已交Q2且已中央整合的原执行任务`01a0671b-3759-7d40-a9f1-0ef6231c2c4e` / Workstream `W8.4-event-driven-execution-coordination`与原6178 linked树、原模型，不新建树。旧Q2候选25046bd和历史stash保留；原Graph Worker继续UI，本次不再借其树执行K3。此安排优先于下文旧“等Graph冻结复用W7.4”排队描述。

协调台先一次目标核对idle/HEAD/dirty/绑定及任务范围，导入本exact作者及已有schema资源17210ffe53c3246562db6c43867a93518d6634ef；若旧树与中央资源/代码不同，正常保留双边导入所需最新基线，不覆盖stash/dirty。登记原本节5条精确写面并经现有门允许后，一次完整实现隔离反馈writer/归约/查询/失败恢复，不改Q2、Graph、review/history真实writer或CLI总入口。模块实现所需只读公共接口以导入基线为准。

本用户“先视觉不测试”仍约束当前Graph UI返工；本独立后端沿已批准的K3有界隔离测试矩阵，不能对真实目录注入反馈或批准。保持低Git负载，相关检查复用，不全树扫描/新Agent/真实消息。真实单会话/多Agent自动记录全链仍按后续Plan接线，不把此隔离基础宣称整链上线。完成clean候选与验证回中央整合，普通排错不反复修订。

2026-09-08后续闭环要求已确认：聊天反馈由Agent经正式入口关联具体版本/范围登记，不读取聊天猜批准；技术审阅和人工验收分开，新版本不自动继承、未改部分只有明确证据与可追溯沿用记录才复用。详见[自动记录链Plan](2026-09-06-quiet-coordination-and-current-context.md)。本文件原隔离writer范围只覆盖基础记录，不能单独宣称完整链已完成；真实入口/Graph归约接线与沿用机制需后续exact scope，不因此放宽当前5路径、可信来源或原批准门。

补齐反馈记录writer、幂等/CAS、覆盖版本归约、冲突/局部返工与来源强度查询及隔离负面测试。不是重建review、修改旧schema或实现Q2投递。中央已完成必要语义决定，当前Graph Worker在整页候选稳定并交回审阅后，可复用原任务与外部locked恢复树进入K3后端隔离阶段；必须由协调台在那时按本exact范围取得允许后正式续接。Graph人工页面审阅与K3独立后端实现可分开，不能因正在等待UI反馈改动已交候选页面。

Q2继续原W8.4独立入箱/投递范围，两边不共享writer文件。EXCL源码保留、schema.py/CLI总入口由中央统一整合。尽量保持两个产品实施槽，安全检查串行，不创建managed树或新系列/命名任务。本Plan不改变当前正在运行的Graph范围，不能中途偷偷加K3写集。

## 固定契约

<a id="package-K3"></a>
### Package K3: 范围验收与短过程记录

Package ID: K3
Purpose: 把用户反馈关联到具体交付版本与范围，保留验收、驳回和返工过程，避免误改其他工作。
Primary module: multi-worktree-collaboration
Related decisions: [ADR-0047](../../decisions/0047-version-bound-feedback-coverage-records.md), [ADR-0040](../../decisions/0040-quiet-notification-and-delivery-routing.md)

对象schema_version=1、contract_type=feedback-coverage-event。字段：feedback_id、revision、previous_event_sha256(null仅首版)、idempotency_key、event_sha256、recorded_at、source{kind:unverified-external|fixture-confirmed,evidence_ref,member_id}、coverage最多64项{workstream_id,delivery_ref,head_oid,scope_ref,decision:accepted|changes-requested|rejected}、supersedes最多16项{feedback_id,revision}、note（可空、最多512字符，无prompt/transcript正文）。所有嵌套对象strict；ID/引用/时间有界，未知字段/重复项/不合法版本拒绝。

Core必须核对实际被引用交付的身份/版本和可用性；输入引用无法解析则保留未验证，不作有效接受。可信fixture必须有独立注入的受控上下文，不接受单一kind字符串直接成为可信；真实项目上下文无支持时只能reported/unverified，不把fixture构造器用在真实目录。人类权限规则保持原样。

同一feedback ID修订追加、expected revision/previous hash CAS；幂等键绑定语义载荷，不因重试产生新recorded_at而重复，冲突键不同内容拒绝。多项coverage一条不可变记录整体发布，临时/残缺/分叉不计已生效；current索引若有仅可重建派生物。版本归约必须保留历史、局部覆盖及显式supersedes，并列来源矛盾，不更新原任务/交付事实。

## schema与实现范围

中央唯一整合者先提供`packages/project-orrery-core/src/project_orrery_core/schema/feedback-coverage-v1.json`正式资源并自检，再把exact bootstrap交Worker只读消费。不得通过改名、文档草案路径或代码复制绕独占门。资源未到时仍在队列，不启动重复schema调查。

Worker写：新`packages/project-orrery-core/src/project_orrery_core/feedback_coverage.py`、新`packages/project-orrery-cli/src/project_orrery_cli/feedback.py`独立只读查询/隔离入口、新`tests/test_feedback_coverage.py`及`tests/fixtures/feedback-coverage/`小型fixture、`docs/validation/2026-09-08-k3-feedback-coverage.md`。只读资源可通过既有加载帮助函数取得，不写schema.py。history/review/events/Graph/serve/EXCL代码和CLI __main__均只读。

实际持久store使用现有Git-private安全路径及JSON追加原则，默认首段只运行隔离fixture；不得真实反馈注入、伪造接受或调用旧批准/生命周期writer。实现必须同时给出读写/归约/失败行为，不只返回调用者自填对象。Core API返回来源/覆盖完整性、未解决引用和execution_capability=false。

## 验证和回执

仅新owner测试：一反馈多交付、幂等重放/冲突、旧revision/旧hash拒绝、局部changes-requested、交付新版本不继承、来源伪造、冲突不last-write-wins、明确supersedes局限、残缺/损坏拒绝、无任务生命周期/通知副作用。临时目录读写有界，不全项目/Git压测，不重跑未变Q2/Graph测试。

到执行槽时先只读检查任务活动状态，再一次目标现状/范围登记，正确允许后完整实现。实际候选/测试/未支持来源回中央；真实宿主确认、通知桥接和UI接入未测则明确Pending。中央负责末端入口整合，不需要Worker为普通内部调整反复新修订。
