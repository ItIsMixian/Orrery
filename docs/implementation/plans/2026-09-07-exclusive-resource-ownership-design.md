# 独占资源可验证写入授权：并行设计任务

Status: Design deliverable complete and centrally reviewed; runtime registration closeout pending; implementation not authorized

## 2026-09-08 设计交付后的身份登记与中央收口

原设计任务三文档候选5044a4f已返回，中央按用户“处理好两个任务”的授权审阅并收录设计成果，未来授权机制仍Proposed/Draft、不进入产品实施。近期bootstrap分工按已Accepted ADR-0044执行，无需再建授权平台。

恢复W7.4的fresh检查发现本设计树6a37未登记session，peer hash为local-47278da1cbfd0362。原三文档写入已经实际发生，不能冒充无写入的operational会话以排除检查。本补充仅允许原协调台在6a37对当前原设计任务、原分支、exact候选定向核对，并通过标准session write/attach及participation declare登记同一设计Workstream；原任务ID01a07e62-62d0-75e3-919c-b68ead2138f1，Workstream EXCL-DESIGN-exclusive-resource-ownership，写集明确仍为下述三文档，primary documentation-system，关联project-structure/test-coverage。状态按事实为review-ready/paused（文档候选已交付，未授权继续产品）；新登记链保留真实当前时间，不伪造早期执行记录或closed。

不传未确认base/series，不写语义关系或独占claim，不改源码/配置/角色，不复制其它任务登记。若登记本身遭遇真正安全阻塞回最小证据，不waive。合法登记可供恢复任务重新评估此peer的真实路径，不意味着该peer没有写集或自动清除finding。此授权完成后原设计任务保持停止，原W7.4只在自身新的fresh检查允许后恢复。

Date: 2026-09-07

Task reference: EXCL-DESIGN（本设计任务引用，不推断模块编号或已有Workstream）

Authority: [ADR-0007](../../decisions/0007-multi-worktree-collaboration-and-branch-fact-scopes.md)、[ADR-0018](../../decisions/0018-authority-first-workstream-dispatch.md)、[ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)

## 完整交付与边界

维护者明确要求将Core独占资源授权设计开新任务，与现有Graph实现并行。本任务一次交付可供审阅的完整安全设计、独立决定提案和验证矩阵，不实现安全门、不分阶段返回机械许可。使用项目独立linked worktree，默认配置，不共享原1192目录；当前Graph任务继续原authority，无须等待本设计。

研究问题：在已明确授权唯一写入者的情况下，怎样允许其修改指定独占资源，同时仍可靠阻止真实竞争、伪造授权、漂移和撤销后的写入？不是简单删除evaluate_scope_expansion的exclusive分支，也不是让Worker自报“我是owner”即可通过。

## 输入与自主工作范围

从上述ADR、现有collaboration.py::evaluate_scope_expansion及exclusive资源映射/Scope fingerprint、participation身份与有效期、现有确认/权威引用结构入手；读取直接相关函数、schema和测试。按问题定向扩读，不读全聊天/所有工作树/私有备份或重跑Git扫描。可复用已提交内部协调Plan的W8.1整合者bootstrap条款，作为现行可行替代方案而非必须废除的机制。

独立文档写入面：

- `docs/decisions/proposals/PO-DEC-EXCL-DESIGN-exclusive-resource-ownership.md`，Status Proposed，不分配正式ADR编号。
- `docs/design/exclusive-resource-ownership.md`，Status Draft，覆盖数据/状态流程及兼容迁移建议。
- `docs/validation/2026-09-07-exclusive-resource-ownership-design-review.md`，证据来源、静态核对与Pending测试矩阵。

可在这三份文档内自主调查、比较方案、修正和完善，不因内部编排或引用调整反复修订任务。没有产品、schema、配置、安装Skill、根PROGRESS/HANDOFF/State/DEVLOG或其他任务目录写入权。作者新文档不授予实际资源锁，不需要为了设计而注册真实schema claims或运行Scope重采集；首次产品写入完全不在此任务中。

## 设计必须回答

1. 授权由谁产生和验证：成员/角色、任务与执行环境绑定、authority版本、资源ID及路径范围。哪些是受信工具证据，哪些只是Agent自述；本机同OS用户边界不得假装密码学隔离。
2. 独占如何成立：真正peer竞争、已有未完成写入、未知/离线参与者、原始资源名别名/路径重叠以及TOCTOU。对本机多Agent和显式Team分别说明能力边界；不能用本地文件声称跨不共享存储的机器全局锁。
3. 生命周期与失效：获取/续期/转移/撤销/释放、任务或authority/HEAD变化、崩溃恢复、遗留claim、同时申请与重放。说明原子性/CAS或其他具体机制、读写核对点和失败后如何保留结果。
4. 与当前L0–L3和schema-bootstrap兼容：什么情况依旧硬阻断、什么有依据允许；现有配置/事件如何读取，未知版本如何拒绝。不能为了提速缓存执行权限或默许资源接管。
5. 效率与使用体验：完整交付授权下如何避免每次提交都重新审批，哪些变化确需复核；给出可测的开销指标，不做本轮性能压测。机械失败应可在执行侧有界处理，真正授权冲突再交人。
6. 至少比较保留bootstrap、显式独占授权/claim与其他实际可行方案。给出推荐及取舍、最小实现文件/唯一owner、兼容步骤和负面测试；不要把本设计顺带扩大为全面团队RBAC。

## 验证与交付

仅文档链接/结构/差异检查、静态源码定位及纸面场景推演；不启动服务/模型实验/全项目测试，不访问网络或写真实运行记录。覆盖合法唯一owner、伪造owner、两个owner、未完成旧claim、过期/撤销/换版本、同名不同资源与同资源别名、崩溃/重放、Team离线等场景。静态设计自检不得称作并发测试PASS。

最终保存文档候选，给出proposal/design/review路径、源码依据、推荐方案、未决真实产品取舍及后续最小实现范围。任务进入待中央审阅，不自动接受ADR、合并到root、放松Core门或开始实现。无需新增子Agent/helper。现有Worker与预览服务不操作；用户关于内存的顾虑下不做压力复现。
