# Codex-managed工作树清理现场

Status: Snapshot files recovered to locked external worktree; original task rebinding and final validation pending

Date: 2026-09-08 UTC（本机纽约2026-09-07晚）

## 用户授权后的恢复与清理核对

- 后续协调台回执：6a37实际三文档设计任务用标准write/attach/validating-paused/primary participation登记；其旧CLI无participation命令，一次usage拒绝无写入后改用恢复树已存在CLI定向target，未修改工具。W7.4原Unknown变为resolved，Scope2 allowed=true、findings空；owner独立取得宿主任务active状态，未重复底层Scope。已续接原Worker完成四路径剩余验证。运行登记成功不是产品完成或宿主cwd迁移。

- 用户随后授权继续两任务。协调台只读核对标准session write/attach/participation declare可在新环境登记同一Workstream，adapter声明attach=true/rebind=false；owner允许在恢复树新建不存在的codex/w7-4-recovery-20260908分支并走这些标准登记和fresh门，产品仍原29b03e321四路径。此为运行恢复而非新产品范围，不复制旧revision、不推断lineage、不冒称改变Codex宿主cwd；原任务所有执行显式新workdir/绝对文件路径。恢复门及实际续接结果仍待回执。

- 用户明确授权先恢复成果、再清理已确定闭合工作树。新目标`D:/coding warehouse/project-orrery-recovery/w7-4-20260908`不存在，使用Git标准worktree add --detach --lock从snapshot0bfb7bb4建立；位于Codex managed worktrees目录之外，Git锁理由为保留待验证恢复成果。没有覆盖1192、改原分支或复制旧私有登记。
- 新工作树status clean，四个改动文件与snapshot目标diff为零；快照包含Core条件模块262行、测试232行、schema注册1行及Validation4行。只能保证恢复了该快照，不保证清理时最后每一笔内存/未落盘修改。最终focused suite未跑，原task与新环境的受支持重绑定/登记仍待完成。
- 再次核对旧43871监听PID433020及serve_orrery命令后，仅停止这个指向消失目录的失效预览进程；未启动新服务、Worker或采集。自动跟进仍暂停。
- 清理前只读18个有效gitdir指向的最小session文件：0个integrated/closed，其他为active/paused/review-ready或未登记；shared `.git/orrery/closures`不存在，现有maintenance queue为空。旧2026-09-04缓存也无eligible项，但不将旧缓存当fresh删除证据。本次没有可直接确认符合现行清理门的目标，没有运行删除/force/prune/gc；文档中既往集成可能未完成运行闭合，不能据暂停或任务结束替代closure证据。

- Worker报告原1192目录在未提交条件模块期间消失；owner只读确认目录为空、Git-private登记缺gitdir/HEAD但保留orrery/refs子目录。本机Codex home junction未改变，未在新6a37目录发现这两个新增文件。用户确认未手动清理/移动。
- Codex桌面日志00:19:32Z记录worktree-cleanup，totalWorktrees19、keepCount15、deletesPlanned3；存在ownerless候选，尚未将各不透明worktreeId逐一对应，不能断言所有删除对象。新任务6a37创建与清理时间相近。
- 00:19:38Z保存的refs/codex/snapshots/deefd4fbbb5475c41543df939762ebc9bf2e1d70指向`0bfb7bb47f5063091492a13037f36b5c2af5a66a`，message为Codex worktree snapshot: startup-cleanup，parent=`581b4dcf59ec64c18154c7cfcdc6cd82f9611926`，与原Worker一致。已用目标ls-tree确认新增Core条件模块及测试在该快照；完整性和最终dirty差异待核对，不宣称恢复完成。
- 原分支codex/w7-4-durable-identity仍指向581b4dcf；原服务PID433020仍监听43871，但工作目录已缺失，不作为有效最新预览。未停止服务、改设置、恢复/重建、创建新工作树、运行gc/prune/测试或写Git-private记录。
- 自动跟进已暂停，协调台已要求Worker停写；在保护宿主工作树生命周期与确认恢复方法前不继续实施。官方文档说明managed worktree数量限制及清理快照恢复，但本地active任务为何未受保护仍待进一步核对：https://learn.chatgpt.com/docs/environments/git-worktrees 。
