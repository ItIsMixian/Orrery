# 跨会话交接

Updated: 2026-09-08

## 当前控制状态

用户已明确恢复工作。Graph与Q2在实施，EXCL隔离候选已本地收录；K3等待执行槽，不是产品依赖。自动跟进按用户后续暂停/恢复指令优先。当前中央：`01a06c88-8547-72d3-929a-1d729aa2176c`。

## 续接位置与有效版本

| 对象 | 身份 / 位置 | 权威与注意事项 |
| --- | --- | --- |
| 协调台 | `01a06ef1-b5dd-7280-b922-4790dd453b3e` | 普通恢复自行处理；先只读查活动再发有实际工作的消息 |
| Graph | `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`；`D:/coding warehouse/project-orrery-recovery/w7-4-20260908` | authority `55a0e66fd0a529b6d8a37937ceb1cb339768cf60`；外部locked树；宿主仍可能显示旧1192，所有命令显式正确workdir |
| Q2 | `01a0671b-3759-7d40-a9f1-0ef6231c2c4e`；原6178 | authority `2de3efcf1dd8c16f076d6328395a028f5a7031da`，资源/code `d09c88331b6105614cab01dc8a7b358b5fdddc66`；保留原stash |
| K3 | 排队，未开始产品实施 | authority `2609bbbbbe34934c453aab25a8d6b3c896dce182`，资源 `17210ffe53c3246562db6c43867a93518d6634ef`；实施槽与owner明确后续接 |
| EXCL | 原6a37；任务 `01a07e62-62d0-75e3-919c-b68ead2138f1` | 候选 `f0c8f84`已本地收录与中央入口接线；不为纯确认唤醒，不等于真实启用 |

## 当前需要中央处理

- Graph冷启动skeleton仍有旧导航的缺口：中央获准修改root/template `serve_orrery.py::_bootstrap_shell_page`，保留EXCL路由、安全门和健康轮询。纯加载壳/模板一致性检查已做，待exact补丁交付及联合冷启动验证；不要求Graph越界写server。
- 入口文档已精简：当前状态见[PROGRESS](PROGRESS.md)，不要沿用历史快照中的暂停、旧SHA或已失效范围。以后替换本页控制状态。
- K3是资源队列，不得在图上补Graph→K3功能依赖。

## 保全与禁止事项

原1192曾被Codex自动清理。恢复快照/证据见[事故与恢复](validation/2026-09-08-codex-worktree-cleanup-incident.md)。保留恢复树lock、原分支和W7.5未验收dirty；不新建managed树、不复制旧私有登记、不按idle判定闭合。旧PID和旧Scope不是当前运行证据。

只做必要定向Git/安全检查，不循环扫描或重跑未变测试。真实关系/反馈确认、EXCL真实grant、任务关闭/清理、main/发布各有独立边界，不因页面或隔离测试通过自动放行。

## 历史

重启/恢复/旧候选和历次停止点已完整保留在[历史交接快照](snapshots/2026-09-08-handoff-entry-history.md)；实现与验证从[DEVLOG](DEVLOG.md)、[Validation](validation/README.md)按需进入。
