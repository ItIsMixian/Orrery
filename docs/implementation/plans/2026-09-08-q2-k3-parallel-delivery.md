# Q2 / K3：按接口就绪并行的实施安排

Status: Parallel arrangement approved; bounded interface verification authorized; product dispatch pending prerequisites

## 接口核对后的中央安排

2026-09-08后续已落实Q2完整实施队列：[Q2持久投递Plan](2026-09-08-q2-durable-delivery.md)，复用原W8.4事件协调任务，在当前Graph/EXCL释放一个实施槽后开始，不创建managed树。K3通用验收writer契约仍由中央正式化，不重复接口调查、不冒充当前可写；其与Q2只共享事件/交付引用，writer边界分离后可并行。

协调台已按8文件上限返回事实：events已有入箱/CAS/精确重放，reference transport仍是纯构造器；投递ack缺事件存在校验，未证明实际attempt/失败/重试/查看持久状态。候选history v2只含单交付引用，review仍为单package决定，均不是K3多范围版本化反馈writer。以上来自静态核对，未运行产品验证。

中央据此维持“可并行，但不是B完成即两包全部放行”：Q2先消费现有真实事件/稳定任务引用完善投递状态；K3先正式化反馈覆盖契约，不能拿只读condition当验收写入。两者只共享不可变的任务/交付/版本引用接口，不共享一份可自由修改的通知/验收状态。Q2记录送达不能产生K3接受；K3输出结果事件可供Q2消费，不需要等待Q2真实宿主能力证明才能实现隔离记录。

后续完整范围优先分离为Q2通知状态/适配模块及其测试、K3版本化反馈记录/覆盖模块及其测试；旧coordination_events.py、history writer、review.py、schema.py/CLI总入口若需要变更，先指定唯一整合owner，不把两方都列为写入者。现有Graph/EXCL写入面不借用。共享引用与新验收决定尚需中央正式化，本段不生成新task名/系列或未获准的状态事件。

当前安排落实为：保留已批准并行方向和两个独立交付；先完成必要契约和真实owner/文件映射，再提交完整产品派发。不是启动八文件之外的新调查、不是要求协调台重新规划，也不是等待B整包或独占通路平台完成。

Date: 2026-09-08

Authority: [ADR-0033](../../decisions/0033-dual-plane-event-driven-orrery-coordination.md)、[ADR-0039](../../decisions/0039-unified-planning-and-incremental-execution-preflight.md)、[ADR-0040](../../decisions/0040-quiet-notification-and-delivery-routing.md)、[ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)

Inputs: [Q计划](2026-09-06-quiet-coordination-and-current-context.md)、[K计划](2026-09-07-task-model-graph-and-coordination.md)

## 中央判断与目标

维护者已同意安排Q2与K3在前置接口满足后并行。它们没有必然的整包先后依赖，不必等B全部完成，也不应把当前只读条件20测试当作K3验收写入契约已实现。中央负责目标、接口/写入分工、前置是否满足及正式派发；执行协调台核对客观接口/现场、排队和接续，不重新推理产品拆分。

| 工作包 | 独立结果 | 启动所需具体输入 | 不承担 |
| --- | --- | --- | --- |
| Q2 | 同事项版本入箱、去重、投递状态及失败可查，固定目标路由 | 稳定任务ID/交付引用、Q1事件/路由契约、既有events/transport接口 | 用户验收判定、任务关闭、Q3真实宿主能力承诺 |
| K3 | 反馈绑定交付范围/版本，一次覆盖、多轮返工及短过程记录 | 稳定任务ID/交付引用、明确反馈来源和版本化验收读写契约 | 把收到/查看当接受、独立实现消息投递或放开团队批准权限 |

Q2不等待K3完成才能记录通知；K3不等待Q2全部完成才能实现验收记录。K3形成的事件可通过冻结的接口交Q2，双方分别用受控fixture验证，再做共同联调。schema、共享writer/CLI入口由唯一owner统一准备/整合；独立工作可并行，同一共享文件不能并写。

## 当前前置事实与队列

已有条件核心是只读评估，Graph正在收口真实source/阅读状态；没有可用证据证明通用验收写入契约已经完成。Q2既有events/transport可复用，实际幂等/路由/回执字段需定向核对。EXCL独占通路不是Q2/K3产品功能前置，仍可使用既有整合者bootstrap。

优先让现有两条实施线保留现场完成当前交付，不因安排Q2/K3再创建Codex-managed工作树或临时helper。后续优先复用适合的已有owner；若确需新任务，在明确接口/独立目录/写入集后由中央创建，不按全局图重新命名既有任务。任务数量和实际并行度兼顾用户内存限制，Scope等重检查串行安排。

## 一次有界接口核对（本段立即授权）

由现有协调台01a06ef1-b5dd-7280-b922-4790dd453b3e在现有回执交接的空档只读核对，最多8个直接相关源码/schema/已链接Design，不运行测试/Scope/provider或写任何记录，不唤醒已有暂停旧Worker。

起点：Core coordination_events.py、coordination_transport.py、workstream_history.py、review.py及其直接schema；复用已经掌握的实际字段，缺口只读相关定义，不复述全部历史。返回一份事实表：入口/签名、任务与交付引用形状、幂等/版本条件、投递与验收是否分离、当前可用与缺失、各候选owner的已知写入面。未核实保持Unknown。

特别指出需要唯一owner的具体文件，而非只写“都涉及Core”。不要自行引入新对象、选择新数据库、决定验收权限或重新拆任务。中央消费该表，完成缺失K3契约的必要正式化、冻结共享接口与完整写入面后一次分发对应完整交付。普通机械实现不再逐步骤修订。

## 并行放行与最终验证

放行前确认：相应authority已提交；共享schema/读写接口可用；各自路径互不竞争；真实执行身份/环境和Scope检查允许。消息接口同一版本、无需对方未提交改动才能运行。任一前置不满足只保留相应等待，不暂停其他独立工作。

验证必须包括重复/乱序/新版本覆盖旧待办但保留历史、发送失败重试不重复记录、送达/查看不触发验收、一次反馈准确覆盖多个版本、局部失败不抹去无关接受记录、断电/重启记录保留及无未经许可的真实消息注入。完整UI/宿主体验另按对应阶段验收，不以图上分叉或单元测试推导已可生产并行。

当前只有只读核对与并行安排获准，不自动授权Q2/K3产品写入、真实反馈回写、测试通知注入、Team权限、清理或发布。此限制源于具体输入尚未核实，而非要求B整包结束。
