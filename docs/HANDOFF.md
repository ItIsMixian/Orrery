# 跨会话交接

Updated: 2026-09-08

## 当前控制状态

用户要求立即纠偏：新Graph必须在统一观测台内，11项全局计划完整进入执行安排。原Graph Worker已安全暂停K3（回执零产品写入、clean b7e4b1e），保留准备后先做本段新范围。Q2/EXCL候选保留，不阻塞此返工；K3是资源队列，不是Graph产品依赖。当前中央：`01a06c88-8547-72d3-929a-1d729aa2176c`。

## 续接位置与有效版本

| 对象 | 身份 / 位置 | 权威与注意事项 |
| --- | --- | --- |
| 协调台 | `01a06ef1-b5dd-7280-b922-4790dd453b3e` | 普通恢复自行处理；先只读查活动再发有实际工作的消息 |
| Graph | `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`；`D:/coding warehouse/project-orrery-recovery/w7-4-20260908` | authority `55a0e66fd0a529b6d8a37937ceb1cb339768cf60`；外部locked树；宿主仍可能显示旧1192，所有命令显式正确workdir |
| Q2 | `01a0671b-3759-7d40-a9f1-0ef6231c2c4e`；原6178 | authority `2de3efcf1dd8c16f076d6328395a028f5a7031da`，资源/code `d09c88331b6105614cab01dc8a7b358b5fdddc66`；保留原stash |
| K3 | 排队，未开始产品实施 | authority `2609bbbbbe34934c453aab25a8d6b3c896dce182`，资源 `17210ffe53c3246562db6c43867a93518d6634ef`；实施槽与owner明确后续接 |
| EXCL | 原6a37；任务 `01a07e62-62d0-75e3-919c-b68ead2138f1` | 候选 `f0c8f84`已本地收录与中央入口接线；不为纯确认唤醒，不等于真实启用 |

## 当前需要中央处理

- Graph冷启动补丁6b8dc946已导入为b7e4b1e；协调台一次实际启动验证首个HTML无旧导航，owner另读health=ready，用户已收到页面体验入口。保留EXCL路由/安全门/健康轮询，未把health当完整视觉验收。服务最后回执PID442068；后续只在实际需要时核对，不盲复用PID。
- 入口文档已精简：当前状态见[PROGRESS](PROGRESS.md)，不要沿用历史快照中的暂停、旧SHA或已失效范围。以后替换本页控制状态。
- K3是资源队列，不得在图上补Graph→K3功能依赖。

## 保全与禁止事项

原1192曾被Codex自动清理。恢复快照/证据见[事故与恢复](validation/2026-09-08-codex-worktree-cleanup-incident.md)。保留恢复树lock、原分支和W7.5未验收dirty；不新建managed树、不复制旧私有登记、不按idle判定闭合。旧PID和旧Scope不是当前运行证据。

只做必要定向Git/安全检查，不循环扫描或重跑未变测试。真实关系/反馈确认、EXCL真实grant、任务关闭/清理、main/发布各有独立边界，不因页面或隔离测试通过自动放行。

## 历史

重启/恢复/旧候选和历次停止点已完整保留在[历史交接快照](snapshots/2026-09-08-handoff-entry-history.md)；实现与验证从[DEVLOG](DEVLOG.md)、[Validation](validation/README.md)按需进入。
