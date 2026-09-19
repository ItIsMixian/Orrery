# 四入口Skill本地实现与安装

## 2026-09-18 完整结果授权与中央接续补齐

维护者要求继续落实已确认优化。沿ADR-0044及authority-first-workstream-dispatch Design，不新增ADR、入口或任务身份；归原SKILL-WORKFLOWS。当前中央自行复用原Skill执行树，正常Scope准入后实施，不委派。

本次完整结果：三个执行工作流区分产品授权、运行核验、宿主审批；普通提交/恢复/同范围返工不重新请求产品批准，凭据失效使用受支持恢复但不绕过拒绝；接到结果后中央核已批准剩余步骤并继续，等待回报失败时用已授权的紧凑状态查询而非让用户传话；验收后跟进已授权关闭、真实视图读回，资源清理仍有独立权限。只核相关对象，精确说明拒绝原因，不擅自维护无关peer。明确Skill不实现后台调度或放松Core门。

精确源写面：skills/orrery-orchestrate/SKILL.md、skills/orrery-execute/SKILL.md、skills/orrery-review/references/integration.md、docs/validation/2026-09-15-four-workflow-skills.md。不改Core、schema、安装器、角色或用户草稿。中央负责本Plan、进度观察、State/DEVLOG/全局入口；安装仅对三份文件核旧hash、备份后窄更新。无需新测试注册或全量重审；格式/现有安装兼容检查及中央场景走查分别留证，不把走查当自动行为实测。

验收包含：同范围提交/恢复、凭据需重新prepare、宿主拒绝、实际范围扩大、Worker完成未发消息、验收后关闭仍缺记录、无删除权七例。源码首次准入解耦及持久L2批准协议不包含在本次Skill实现；该后续须先明确替换的Core检查及正反例，不以本次安装冒充完成。

## 2026-09-17 中央/Solo技术验收责任接续

按ADR0062在原SKILL-WORKFLOWS包补orrery-orchestrate/SKILL.md、orrery-review/SKILL.md及本原Validation；必要test_workflow_skills.py仅相关兼容，不改安装器/新建入口。明确实际中央权限而非名称、Solo同会话可验但非独立、普通Worker自测不自动通过、代录须冻结中央证据、人工体验及整合/发布/删除不连带授权。先等责任契约字段冻结，源审阅及行为检查后备份窄安装；四场景覆盖中央、Solo、无中央权Worker和人工范围。不存在真实程序支持时Skill不得假称已登记/已关闭。

## 2026-09-16 决策分流与可感知性窄修订

维护者已同意实施此修订，不新增ADR/Skill/任务：本次两入口源修改仅skills/project-orrery/SKILL.md、skills/orrery-orchestrate/SKILL.md与本原Validation docs/validation/2026-09-15-four-workflow-skills.md，复用原Skill隔离树。其它三入口/权限/安装器不改。

在提出实施新问题前对照已有具体条款，区分已决定的bug/接线缺口、范围内设计调整、真正改变目标/行为/权限等边界的决定。前两者沿既有授权处理并只改必要Design/Plan，不把阶段性最小实现另立ADR；真正改变时在用户确认前交代旧依据、实质差异及拟新增/修订的文档。用户同意实施不自动批准新架构决定；已明确确认的新决定正式化时说明对应编号/变化，不重复索要同一确认。

中央接住普通实施问题，保持其它已授权工作与产品讨论并行；必要新决定单独合并呈现，不混入进度。新增ADR须给相关旧条款、未覆盖的独立变化及为何Design/Plan不足，经语义比较而非仅格式PASS；不要求每个普通编辑增加审阅Agent或每轮全文读全部ADR。不能证明新决策差异就不新建ADR。

源候选格式检查及独立三场景只读评估：现有0040已覆盖的查询降级、边界不变的实现调整、真正改变只读/执行权限的新要求。评估输入不给预期答案，结果记录具体选择，不把文本评估称真实自动强制检查。中央审阅整合后沿精确旧hash/备份/窄patch更新安装副本，保留用户自定义正文。旧有0059文档去重由中央作者修订，不和Worker并写。

## 2026-09-16 防漏反馈及会话名称的窄修订

维护者已要求落实，不新增Skill/工作包/权限。精确源写面为skills/project-orrery/SKILL.md、skills/orrery-orchestrate/SKILL.md、skills/orrery-review/SKILL.md、tests/test_workflow_skills.py（仅必要语义/兼容测试，不靠文案匹配冒行为）、docs/validation/2026-09-15-four-workflow-skills.md。复用原SKILL-WORKFLOWS隔离树/身份并正常准入，中央不与其他执行者并写源；不修改安装器或全局配置。

project入口讨论责任/验收前核已有决定，缺结构化记录不等于未确认，按需读缺失来源不每轮全读。orchestrate按已批准版本/范围核技术与用户责任，内部缺证据/补登不直接转用户待办；收到明确反馈时在正式操作授权成立下登记并读回，缺绑定/授权则内部跟进，仅具体歧义提问。review保持默认只读，不因该规则自动授写反馈权；正式操作授权成立时才能代录，技术通过不自动要求或冒充人工接受。复用会话时名称表达当前结果，职责变化才更新，尊重用户明确名称，不用状态标题冒充验收，不改稳定身份。

验证三Skill格式/既有安装兼容以及有界独立场景审阅：已有明确旧反馈、技术任务无人工门、范围歧义、新版不沿用、无授权无法补写、复用会话改名。先源候选审阅整合，安装另用原备份/预演入口，未安装不得称所有Agent已加载。不启动真实验收写入或模型/服务，不重做整个四入口设计。

Status: Approved — 2026-09-15维护者明确同意实施
Delivery: 本地实现、整合与备份安装已完成；证据和限制见Validation，不代表公开发布或底层宿主全链验收。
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

## 2026-09-15维护者批准的登记保全维护

维护者明确允许处理阻止本包准入的13个旧工作树登记，仅元数据，不改代码／分支／锁／任务授权。目标为README发布树、W7.4恢复树及07a8、2b71、45ad、6178、6180、6a37、6d4d、70f5、7ebb、993e、w88a。

- 先读取真实身份与完整旧session、participation；无法解析、身份变化异常或存在不受支持结构时保留并停止，不重建旧对象。
- 对既有session，只同步经Git核实的head、integration_oid、merge_base、dirty_fingerprint和captured_at；身份、角色、expected_writes、Scope历史、验收／关闭及其它字段逐值保留。使用现有Core条件替换和原字节备份机制，以完整旧版本、原字节hash和目标身份作CAS；此为一次性受控维护，不宣称已有自动修复CLI。
- participation通过现有条件transition追加新版本，角色和claims保持原值。已完成的README门面发布树允许声明operational/integration/released，依据本会话的真实发布记录，不为它伪造产品Workstream或验收。
- 维护脚本／备份仅放入已忽略的`.project-orrery-backup/20260915-registration-repair/`；不进入发布。遇并发变化、版本冲突或部分失败停止相关写入，保留已完成步骤供核对。
- 完成后正常刷新新Skill工作树，只有有效准入才能开始产品写入；不能确认Unknown、关闭本地扫描或另建执行者绕过失败。
# 2026-09-16 会话名称维护

维护者已同意将会话名称随当前职责维护固化到orrery-orchestrate。作为原SKILL-WORKFLOWS包的小范围补充：派发或复用时检查可见名称；职责发生变化且宿主允许改名时，名称表达当前交付结果（可含包号），尊重用户明确自定义名称。普通进展不频繁改名，不以完成/阻塞标题代替真实状态，不改变稳定任务/会话身份或历史，不为改名另建会话。没有改名工具时明确限制，不阻塞执行。只在skills/orrery-orchestrate/SKILL.md加入简短规则，不增加新Skill或重复手册；源修改、格式验证与安装同步分别记录，未安装不得称已对所有执行者生效。本段为已批准待实施规则，不是已完成修改。
