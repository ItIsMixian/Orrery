# 四入口Skill本地实现与安装

Status: Approved — 2026-09-15维护者明确同意实施
Governing ADR: [ADR-0056](../../decisions/0056-four-outcome-workflow-skills.md)
Design: [四入口边界](../../design/orrery-skill-workflow-boundaries.md)
Validation: [验收](../../validation/2026-09-15-four-workflow-skills.md)

<a id="package-SKILL-WORKFLOWS"></a>
### Package SKILL-WORKFLOWS: 四入口工作流

Package ID: SKILL-WORKFLOWS
Purpose: 将讨论、安排跟进、实施交付和审阅整合收拢为四个按需入口，保留执行者复用、来源与权限边界，并在验证后安全更新本机安装。
Related decisions: [ADR-0056](../../decisions/0056-four-outcome-workflow-skills.md), [ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)

## 完整结果与范围

一个完整交付包，不按Skill数量创建四个任务。复用Q4已有正式交付CLI能力作为参考输入，不修改Q4授权、事件或实现；不依赖Q3安静传输已经可用。来源缺失时拒绝声称登记成功。全局索引新增本包并升版本，旧包字段和旧正式事件保留，作者观察标明沿用来源而非重新验证。

实施写入面：

- `skills/orrery-orchestrate/`、`skills/orrery-execute/`、`skills/orrery-review/`：SKILL.md、必要references与agents/openai.yaml。
- `skills/project-orrery/SKILL.md`及`skills/project-orrery/references/task-scope.md`：仅工作流导航和通用范围辨别，原正文与专项工具保留。
- `skills/orrery-dispatch/SKILL.md`：简短兼容指引，原历史留Git与本机备份，不增加默认第五入口。
- `scripts/install_workflow_skills.py`、`tests/test_workflow_skills.py`：本地一次性组合安装／验证；默认预演，未知冲突拒绝，备份原字节并保留其它Skill，不修改既有公开release builder／manifest／版本。
- `scripts/ci/change-mapping.json`：只增加上述新Skill／脚本／测试的现有release-packaging范围映射，不降低任何测试门。
- 相应State、Validation、DEVLOG及唯一整合者维护的全局入口。

产品实现由当前Agent在独立linked worktree顺序完成，根仅用于作者权威与整合；先正常登记／核对Scope，冲突不绕过。临时行为检查不写真实任务状态，可按skill-creator指引使用一个有界只读子Agent评估具体场景；不能把自述当真实宿主端到端证据。

## 实施与验收顺序

1. 提交本Plan、ADR、Approved Design、Pending Validation及Graph登记。
2. 在隔离执行目录实现Skill，工作流说明调用受支持CLI并按目标项目能力降级，不发明命令、不复制权限判定器。
3. 四入口结构／引用检查；临时目录安装预演、应用、重复应用、未知冲突、旧Dispatch与project正文保全测试；行为场景见Design第8节。区分人工语义走查、子Agent场景评估、真实CLI和宿主证据。
4. 候选审阅后本地整合；本机 `D:/tool/Codex/.j-b3194a416d82ed8b/skills` 预演，再应用。备份进入本仓库已忽略的 `.project-orrery-backup/` 子目录，不进入发布。
5. 核对实际文件和用户服务Graph消费；服务不可用不称图已更新，不为证明而启用AI或改真实凭证。本机文件安装与当前已启动会话的技能发现分开报告。

## 不包含

不公开push/main/Release；不改Core／CLI安全门、通知runtime、用户凭据或生产反馈／close记录；不删除旧工作树。不把本轮安装当四种宿主端到端通过，也不自动缩短现行AGENTS入口。
