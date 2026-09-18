# 验收责任与漏登记核查

## 2026-09-18 用户本次明确个人验收：截图红框八项

用户在本会话明确要求：红框所列前序项过去已验收；若旧记录无法定位，本次直接记为其个人验收。不再追查旧对话、不倒填旧验收时间。本次接受绑定当前已展示/已交成果及源版本3030732d0f8b24d3ae0107850c1c33df0d800df3、global-execution-registry revision12；它是新的明确反馈，不声称已找回每一条旧反馈。截图为codex-clipboard-e3ca6c1f-2e3a-4ed5-a0e9-cff4b0b4f1d4.png。

| 包 | 截图中名称 | 本次用户结论 |
|---|---|---|
| EXCL | 本机独占授权通路 | 当前已交成果个人验收通过 |
| DOC-DEMO | 工作图动态演示 | 当前已交成果个人验收通过 |
| K0 | 有界准备与现有契约核对 | 当前已交成果个人验收通过 |
| C0 | 首段契约与精确范围 | 当前已交成果个人验收通过 |
| B | 持久记录与更新 | 当前已交成果个人验收通过 |
| C | 全局工作图与共享读取 | 当前已交成果个人验收通过 |
| E | 统一规划与增量复核 | 当前已交成果个人验收通过；原交付partial与未交范围不由反馈改成完成 |
| K3 | 范围验收与短过程记录 | 当前已交成果个人验收通过 |

本会话将此反馈追加为有版本/来源的author-recorded接受观察，保留原记录。它不伪造task-operation事件、不等于源码技术门自动通过、消费者none、机器关闭或删除工作树许可；原正式账本Q4 cursor10保持。未框选的Q3/Q5/K6等不在本次个人验收范围。

Status: Read-only audit completed for the bounded entries below; no acceptance writes
Date: 2026-09-16

## 规则依据与歧义

- [安静协调Design](../design/quiet-coordination-and-current-context.md)第“0.1 执行协调”附近（第43行）明确：需要中央技术审阅就实际给结论；需要人工体验/验收才通知维护者；技术审阅后继续安排，不停在收到回执。
- [Skill职责Design](../design/orrery-skill-workflow-boundaries.md)2026-09-10低打扰条款明确“中央内部需要技术审阅，不等于需要用户介入”；2026-09-13完整计划内自主执行仍保留明确人工检查点。
- [ADR-0044](../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)保留按完整结果授权和原人工节点，不因普通技术步骤重问用户。
- [ADR-0047](../decisions/0047-version-bound-feedback-coverage-records.md)与[ADR-0051](../decisions/0051-agent-transcribed-user-acceptance.md)要求真实反馈按版本/覆盖留证；0051允许已授权Agent代录明确聊天接受，不把技术审阅变成人类接受，不自动close。
- 实际歧义：安静协调Design第19/23/27行有“默认交维护者验收/维护者决定验收/紫色待人工验收”的宽泛表述；同文第43行又按是否需要人工区分。不能静默据前者把所有技术任务推给用户，也不能据后者把中央审阅伪写human acceptance。应按具体Plan明确的技术/真实启用/人工体验范围分别处理；未找到涵盖所有任务的结构化验收责任字段。

## 当前范围对账

| 交付范围 | 已有证据/责任 | 差异与下一步 |
|---|---|---|
| E授权接续4e0f85d | 独立审阅及中央58纯PASS，已整合，见[E Validation](2026-09-16-e-authorized-operation-sync.md) | 中央技术结果已成立；真实项目启用仍未验证，不应笼统变成等用户验代码。正式记录未补不等于用户未验收。 |
| Q3待处理箱f90786f | 独立审阅/中央13纯PASS及临时原生证据，整合32ca286，见DEVLOG | 技术交付与真实项目入箱启用分开；没有依据要求用户重新验所有技术实现，也不能冒称主动通知可用。 |
| Graph可靠性462942d | 独立审阅/中央55纯PASS；用户重启后health168ms、Graph341ms成功，正式reader checking | 已有技术和一次现场读回；不证明长期无超时或正式进度核验完成。无需把修复代码再次交用户确认才承认技术结果。 |
| Graph旧展示/历史体验36a5088→568aa74 | 9/8明确接受原话在[Graph Validation](2026-09-07-w7-4-graph-planning-preview.md)，五个产品路径diff为空 | 已接受的局部范围待准确补登，不重验；不涵盖新颜色/自动归档/后台全链。 |
| 9/10 Graph展示体验 | [会话入口Validation](2026-09-09-visible-session-and-automation-goal.md)有明确原话，cc96759仅文档提交 | 用户接受成立，需钉住实际部署产品版本/coverage，不把文档SHA当产品SHA。 |
| DOC-DEMO预览/中英文门面 | [演示Validation](2026-09-08-workgraph-showcase-demo.md)明确接受，静态5944d64/入口f366597 | 当前registry12 note写已确认但acceptance_state仍pending、candidate空，明确不一致；补局部绑定，不顺带接受全部历史探索交互。 |
| 新颜色db1f5dc | 技术审阅/定向23PASS，已整合；用户随后指出整图紫色与已交节点灰框误导 | 不能用技术PASS当体验接受。记录为已发现显示/历史数据问题待纠正，不把旧用户接受套到新显示。 |
| 个人关系分流267ac2c | 独立审阅、中央16PASS，整合后合计39PASS | 技术结果成立；取消独立工作台/顶部待办入口仍属未定后续，不把用户认可方向当已实现体验验收。 |

## 可确定的故障层

1. 中央没有在讨论前充分回查已有责任条款；这不是Skill完全没写：project-orrery明确要求先核既有决定，orrery-review明确技术与人类接受分离。
2. 部分明确用户接受只进Validation/note，未进入版本范围准确的正式反馈/结构化观察；DOC-DEMO字段和文字直接不一致。
3. 包级acceptance_state缺乏责任人/验收类型/请求依据表达；Graph直接将pending涂紫，不能证明需要用户行动。
4. 部分全局与候选Validation仍保留旧Pending描述，需要读最新作用域，不能把旧文字当最新事实或一概删除历史。

## 本次操作边界

只核文档、已有精确Git对象/差异和Skill条款；没有写feedback/accept/close、变更grant/关系、部署服务或跑测试。已检查的独立作者分支授权仅Q4，不覆盖C/DOC-DEMO feedback；不外推其它私有授权不存在。后续先按本表补版本/coverage及登记条件，技术结论写技术证据，明确用户反馈才代录人类接受；具体缺口修订需原包Plan，不靠口头改status。
