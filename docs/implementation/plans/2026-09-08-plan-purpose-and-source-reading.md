# 任务用途单一来源与图内文档阅读

Status: Approved; template maintenance now, reader/UI implementation authorized after scope admission

Date: 2026-09-08

依据：ADR-0039同源输入、ADR-0042作者规范、ADR-0048计划身份与只读Graph，维护者已明确要求Plan写一次用途、卡片复用及图内关联文档阅读。不是新任务身份系统或真实自动记录链全部实现。

## 中央现在完成

只维护docs/implementation/README.md、Core templates/authority/docs/implementation/README.md和Skill project-template同路径README中的可复制Plan工作包段落；保留已有作者内容，不批量重写旧Plan。每包明确稳定package_id、名称、用途purpose、适用模块、关联决定、范围/交付/验收与稳定段落锚点。用途是预期目标，不包含当前完成状态。文档提交SHA由派发读取实际提交登记，不要求Plan写自身SHA形成循环。

source及本机orrery-dispatch/SKILL.md只加引用式派发规则：同一个Plan工作包是用途权威，传path/package/anchor/exact revision，不另写卡片文案；旧Plan缺摘要渐进补齐，不强制全库迁移或新增独立Agent。模板先提供人类规范，不宣称parser/自动登记已上线。

## 原Graph Worker完整交付

复用原W7.4/外部恢复树/模型/既有dirty，不另建任务或树。精确产品写面限：Core planning_context.py；Observatory workstream_experience.py、workstream_relation_graph.py、unified_observatory.py；root与Skill project-template scripts/docsite/build_unified_observatory.py、build_workstream_relation_graph.py、serve_orrery.py（共10路径）及原Graph Validation。两份server仅允许同源、只读、版本绑定作者文档阅读入口；不改旧安全/EXCL路由/缓存机制/服务所有权，不访问其它任务写入面。

1. 为显式Plan工作包建立确定性purpose/anchor读取契约，优先Plan同一处摘要；当前package-progress.purpose仅兼容兜底且标来源，不能继续要求重复填写。新模板段落如何机器读取必须明确，不能对任意正文做LLM概括或标题猜用途。若旧strict Plan注解需扩字段/新schema，由中央先提供资源，Worker给最小字段建议；不私改旧strict。
2. 卡片详情显示名称、工作包号、关联真实任务（如有）、用途与进度分层，提供“查看实施计划”“关联决定”。默认打开本次任务/工作包记录绑定的committed版本与段落；最新版本另按钮明确标记，不能静默替换执行依据。Plan链接ADR也在对应版本解析，版本中不存在明确不可读，不自动跳最新。
3. 文档在图内抽屉/弹窗阅读，标题明确文档类型/版本；关闭返回原selection/focus/zoom/scroll。支持嵌套Plan→ADR→返回Plan，避免反复新tab或重载全图。无需另添主视图。
4. 复用既有安全Markdown/作者页面renderer或受限只读片段，不执行HTML/script/外链资源；只允许显式来源中的仓库内docs路径及其经核定关联，禁止绝对路径、遍历、symlink/reparse、任意文件浏览和外网获取。读取限单文档256KiB、一次会话最多8个不同已授权源，保持来源hash/commit；超限明确提示不截断后冒称完整。版本缓存按exact SHA/path/hash，同次复用，普通开关抽屉不启动Git；首次缺blob可一次有界读取并记录，不全库扫描。
5. 对已映射Plan具备真实示例：投递状态、范围验收等能读用途并直接看到来源段落。缺用途/失效版本显示具体缺口，不重复标题/孤问号，不伪造正文。UI仍遵守用户先视觉禁测，本轮不运行tests/lint/检查脚本；只正常构建与预览，写明未测。后续验证矩阵列入Pending待用户授权，不能把可打开当安全全面验收。

中央43871不动；原Worker仅自有43872正常更新。scope/authority admission后实施，旧产品事实、任务生命周期和批准不变。若发现必要新文件先给精确缺口。完成完整可体验候选与引用/版本/已知限制后回中央整合，勿只交模板字段。

Validation: [待验收](../../validation/2026-09-08-plan-purpose-and-source-reading.md)
