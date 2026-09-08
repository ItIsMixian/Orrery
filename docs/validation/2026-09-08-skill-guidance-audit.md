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

四份SKILL.md的quick_validate均PASS，只证明结构/元数据，不证明模型行为或成本改善。未运行Orrery UI测试、全项目suite、真实派发/部署/删除或付费模型对照。

后续前向验证需在隔离条件下分别观察：普通续接不重开授权轮次；文档小改不触发站点build；用户中途视觉反馈遵守禁测和既定范围；单会话交付不强制增协调会话。比较完成质量、无必要提问/停顿、读取量、Git/测试调用及耗时；当前这些行为结果均Pending。
