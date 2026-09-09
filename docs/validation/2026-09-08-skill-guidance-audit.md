# Orrery Skill：小范围指令审计

Date: 2026-09-08

Status: Narrow instruction fixes applied; behavioral forward-testing pending

## 范围与来源

维护者同意小范围瘦身/冲突审计，不改模型默认、不重构产品。对照官方[GPT-6 Astra指南](https://developers.openai.com/api/docs/guides/latest-model)与[Skill构建指南](https://learn.chatgpt.com/docs/build-skills)，检查仓库及当前会话目录所列的本机project-orrery/orrery-dispatch四份SKILL.md。并未证明其它宿主/插件缓存不存在不同副本。

## 不能把文件不同等同于版本较旧

- 本机project-orrery仍包含start-docsite.bat/serve.py；仓库版包含双Windows launcher、operating-rules与release checker等条款。文件时间分别为2026-08-17与2026-09-01，但时间戳不能单独证明版本谱系。
- 仓库/本机orrery-dispatch均已包含本轮完整交付授权、Plan用途引用等改动；仓库还含reference-notice与inspection段，本机保留较短宿主fallback。这不是简单“仓库总比安装更新”或相反。
- 未以一份整体覆盖另一份，所有原有分支指引保留。修改前四文件副本保存在本机skill-backups/orrery-guidance-20260908T173838Z（非公开资产）。

## 已直接修正

| 位置 | 修正 | 保留的边界 |
| --- | --- | --- |
| 两份project-orrery | 安装/构建验证清单限定到相关安装、迁移、viewer任务；普通文档修改不自动安装依赖、构建站点或重复suite | 项目明确验证门和用户当前验证指示仍有效 |
| 仓库project-orrery | 首读/版本变化读完整inventory；仍在上下文且未变可复用，重置后补缺失 | ADR-0019 route preflight、完整治理证据和Unknown不删除 |
| 两份orrery-dispatch | 指明分发Skill不是每个实现步骤后的停工门；进度说明不等于交付完成 | 现有范围/权限/安全门仍保持，真正阻塞说明具体条款与受影响动作 |

本轮减少的是无关动作和歧义，并未声称SKILL.md字数已经缩短。大规模拆references需逐条检查调用与权威，否则只是把强制读取从主文件搬到别处。

## 审计发现，暂不机械删除

1. 仓库事实查询的route preflight来自Accepted ADR-0019，不是可随模型升级删除的多余提示。若要改变触发类别/失效与复用契约，应单独提出有边界修订，不绕过Core gate。
2. 根AGENTS首读与长期Plan多轮旧停止条款仍可能增加负担；已新增索引有帮助，但不代表宿主强制按段读取。当前有效范围快照/历史段治理需后续文档方案，不能只加一句“别全读”。
3. 本机和仓库Skill来源对应关系需记录具体版本/本地patch，不能用mtime或hash大小判新旧。未升级安装包、改launcher、改任何默认模型或运行新模型实验。
4. 当前Skill没有把所有非机械安全检查下放为确定性工具；提示词不能替代Orrery普通登记零Git、真实绑定与幂等入口实现。

## 检查与后续场景

### 延续讨论入口（2026-09-08 增量）

后续描述顺序纠正：维护者要求保留文档系统的主定位，并明确授权本轮Ultra斟酌。独立Ultra子代理只读审阅本机project-orrery、dispatch和skill-creator后返回措辞/适用场景建议；中央将description调整为文档系统使用维护→显式安装迁移等→已采用项目的讨论续接，路由表中的讨论项移到文档维护之后。未新增第三Skill、未改Dispatch、UI元数据或正文读取/安全规则。两份quick_validate、description一致性和git diff --check通过；这是措辞复核与结构验证，不是自动选择的行为测试。修改前两份文件备份于本机临时目录orrery-description-2b2740b3ec424b7889b31354df210589，非发布资产。

维护者明确以本机开发副本为修改基准；内容不同不推断漏同步或新旧。本次只在本机与发布源project-orrery/SKILL.md定向修改description、增加讨论路线及短指导，其余差异保留。采用Orrery须由项目指示/已有上下文确认，安装Skill或存在ADR不足以证明；未采用项目不强制读取Orrery文件，也不自动安装迁移。

已有上下文先复用，只有缺失/新范围/明确来源变化才补相关条款；继续讨论不是重复读文件/Git的触发器。既定route preflight和实际写入安全门未删除。不把未正式化讨论提升为权限。两份quick_validate与git diff --check通过；只完成结构检查及条款审阅，自动选择和真实模型行为仍Pending。未运行模型、UI或全项目测试。安装副本备份于本机skill-backups/orrery-discussion-20260908T182418，不进入发布资产。

行为待验证包含：已采用且决定已在上下文时不重复读取；缺上下文仅补相关来源；明确变更只讨论差异；未采用Orrery的普通续聊不触发专用文档读取；显式安装请求仍正常路由。不能把这些预期当已通过的测试。

四份SKILL.md的quick_validate均PASS，只证明结构/元数据，不证明模型行为或成本改善。未运行Orrery UI测试、全项目suite、真实派发/部署/删除或付费模型对照。

后续前向验证需在隔离条件下分别观察：普通续接不重开授权轮次；文档小改不触发站点build；用户中途视觉反馈遵守禁测和既定范围；单会话交付不强制增协调会话。比较完成质量、无必要提问/停顿、读取量、Git/测试调用及耗时；当前这些行为结果均Pending。
