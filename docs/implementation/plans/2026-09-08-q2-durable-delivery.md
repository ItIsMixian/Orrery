# Q2 持久入箱与投递状态：完整隔离交付

Status: Implementation authorized after integrator schema bootstrap; queued for next free implementation slot

Date: 2026-09-08

Decisions: ADR-0040、ADR-0039、ADR-0044

Design: [安静协调](../../design/quiet-coordination-and-current-context.md)及本Plan约定的Q2接口边界

## 目标与排队

维护者要求恢复当前两任务并把未安排并行工作落实。Q2复用原事件协调任务`01a0671b-3759-7d40-a9f1-0ef6231c2c4e` / Workstream `W8.4-event-driven-execution-coordination`，不重命名/分系列或新建managed树。最后已知候选bf88b34ca7eea7333c7135798ca994c5879a9d00、原6178目录仅为恢复线索，实际执行前一次定向核对。保留旧候选/历史stash，分支/工作树隔离及保护需正常确认。

先恢复Graph与EXCL；任一进入等待人工/中央整合、不再实施时，Q2进入空闲槽，与另一条继续并行。由协调台执行排队，不启动第三组并发Scope扫描。Q2不需要等待B整包或新独占平台；K3缺少的反馈契约由中央同时收口，具备独立实现范围后另行实际派发，不把Q2送达当作K3接受。

## 完整结果

<a id="package-Q2"></a>
### Package Q2: 入箱、去重与投递状态

Package ID: Q2
Purpose: 把任务产生的待处理事项可靠地记下来，避免重复投递，并保留每次投递的结果。
Primary module: multi-worktree-collaboration
Related decisions: [ADR-0040](../../decisions/0040-quiet-notification-and-delivery-routing.md), [ADR-0039](../../decisions/0039-unified-planning-and-incremental-execution-preflight.md), [ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)

复用既有coordination-event-v1入箱与CAS，增加事件引用的持久投递状态、固定路由、尝试/失败/重试/结果未知/已送达/已查看记录与查询。相同事项新事件版本更新当前待办但保留旧版本。无实际host能力时可查询/待处理，不伪造送达。只在隔离fixture调用发送适配器，不给真实中央/用户注入测试消息。

同一事件ID的ack必须确实存在于入箱，不能只验证形状；送达或查看均不写验收/关闭状态。Q2不实现K3、真实宿主安静通知Q3、全局scope优化或新的权限系统。

## 固定接口与语义

新的投递记录沿用原workstream_id、event_key、event_id/revision/hash及原绑定引用，不从图中编号猜任务。route.target是显式本地不透明入口标识，不按标题/当前打开会话漂移。

同一item_key的versioned JSON追加事件包含：record_id、revision/previous_record_sha256、source_event_id/source_event_revision/source_event_sha256、workstream_id、event_key、route_target、action、attempt_id、receipt_ref、failure_code、recorded_at及record_sha256。action为queued/attempt-started/delivered/failed/delivery-unknown/viewed/superseded/cancelled；条件字段明确null，不偷加旧coordination-event-v1枚举。superseded/cancelled不删除历史，也不等于验收。

严格验证原事件存在和hash/revision/身份一致；按item链CAS/锁内复查/原子发布，精确重放幂等，相同ID不同内容拒绝。成功发送前不能写delivered；发送结果不明保持delivery-unknown，无宿主幂等/回执查询能力时不盲重发。一次尝试具有稳定attempt_id，收据只留允许的不透明引用；失败持久可查，重试显式有界，不模型轮询。

只读项目状态与写入记录分离。输入/事件/路径/条目读取有界，私有存储路径由现有Core定位，禁止外部传任意路径/源码/凭据正文。Q2状态源属于原协调事件体系的投递子记录，不复制任务真相库。既有ack兼容不得将旧记录自动升级为delivered/viewed。

## 资源与完整写入分工

中央唯一整合者先建立`packages/project-orrery-core/src/project_orrery_core/schema/coordination-delivery-v1.json`并做JSON/Draft2020-12自检，作为只读依赖交原任务。Worker不写资源或schema.py（EXCL当前有注册写入）；可以通过既有资源加载帮助函数只读取得正式资源，不复制/嵌入另一份schema替代。

Worker产品范围：新`packages/project-orrery-core/src/project_orrery_core/coordination_delivery.py`；现有`coordination_events.py`仅ack事件存在/身份一致的相关修正，保持原v1输入；新`packages/project-orrery-cli/src/project_orrery_cli/delivery.py`提供独立薄模块入口；新`tests/test_coordination_delivery.py`及新`tests/fixtures/coordination-delivery/`小型fixture；`docs/validation/2026-09-08-q2-durable-delivery.md`。CLI总入口注册留中央整合，不能触碰W7.5 dirty的__main__.py。

不写Graph/presentation/build/server、EXCL文件、history/review/反馈writer、原schema资源、项目配置或根入口。正常模块内实现/排错/有界相关测试一次授权，不逐步骤修订；若需要新公开契约或越界写入，返回具体差异，不改名绕门。

## 验证与执行边界

只运行新owner隔离测试、相关语法/导入/CLI模块调用和diff；测试覆盖不存在事件ack、身份/hash漂移、重复/乱序/版本更新、发送成功/失败/不明、重试幂等、崩溃后记录保留及无误验收。既有未变suite不重跑，不全项目/Git压力测。fixture发送器显式标记，不发真实消息、不启新常驻服务/网络。

任务消息携exact authority和bootstrap/codebase SHA。必要版本/dirty/当前观察仅目标定向核对，重用同批结果；安全门不waive，Git检查串行，禁止循环status/log/provider。允许后原任务完整实现，最终clean候选/证据/接口缺口回中央，不自称Q3真实投递或K3已完成，不关闭/清理/发布。
