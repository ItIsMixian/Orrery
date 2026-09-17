# 实施安排草案：任务模型、Graph与低打扰协调

<a id="package-C"></a>
## Package C：全局工作图与共享读取（2026-09-16补录导航）

Package ID: C
Purpose: 将既定计划、真实共享来源、交付与历史投影到统一可读工作图，保留来源、版本和未知边界。

本节只归一化原C完整结果供正式绑定，不新增交付、不缩减原范围、不把本文K0–K6全算进C。机器required scopes完整取下列三项，具体条件仍回指原文及原包后续Plan；此处不是接受、技术通过或close记录。

| 稳定范围 | 原范围与条件 | 验收责任 |
|---|---|---|
| scope-c-shared-planning-read | 本文统一观测台/完整全局登记、真实来源adapter与K1/K2读取部分：同源身份/版本、计划覆盖、严格拒绝与兼容，不写真实批准 | technical；中央按对应版本验证读取与来源边界 |
| scope-c-graph-experience | 本文视觉返工、执行/历史/模块视图、条件/AND/部分阻塞、详情/用途/文档阅读、聚焦返回与首入/重入：技术交互保全和原第7节可读性体验 | both；中央技术审阅，维护者体验；36a5088的明确旧反馈仅覆盖其当时交付，不能覆盖后继改动 |
| scope-c-operation-history-projection | 本文历史已核实保留及原C后续正式读源、状态/验收/收尾投影与服务响应修复：记录与作者观察分开、失效不伪当前、消费者门保持、实际来源到Graph读回 | technical；中央核真实链，不能从fixture或颜色推断启用 |

K3反馈writer、E/Q4写入能力、Q3投递、K5团队协商、K6整体端到端及实际工作树删除仍属各自原包，不并入C。原测试/浏览器限制按所执行具体修订保持。本次补录依据版本与历史产品交付SHA分别绑定，原历史条款全部保留。

Status: Full preview-aligned workgraph authorized; previous UI not accepted

<a id="current-reading-route"></a>
## 当前阅读导航（不新增授权）

本文累积了多轮历史修订，不适合日常整篇重复读取。先按任务说明的exact版本定位；下列链接帮助导航，不能替代所引用的完整范围/边界。

- 正在做**用途单一来源与图内文档阅读**：先读[独立Plan](2026-09-08-plan-purpose-and-source-reading.md)及其Pending，再按需读本文仍适用的UI边界。
- **视觉返工、包级输入和状态说明**：本文下一节“整合后返工”及[当前Design](../../design/preview-aligned-workgraph.md)。本轮用户禁测先视觉，不能从下方旧修订恢复测试权限。
- **自动记录链**：[协同Plan当前补充](2026-09-06-quiet-coordination-and-current-context.md)；单会话共识已收口，但尚不代表产品接线完成。
- **范围验收与短过程记录**：[独立Plan](2026-09-08-k3-feedback-coverage.md#package-K3)，不要继续沿用本文旧“等待Graph后复用W7.4”的安排。
- 下方2026-09-07启动修订1–7等保留历史；仅在当前范围明确引用或排查相关问题时读对应完整章节，不能拿旧目录/停点当当前事实。

不清楚阅读方式时看[Agent 使用索引](../../AGENT-GUIDE.md)。本轮只加导航，未迁移/删除原文、未调整强制阅读规则或宣称访问已被机械限制。

2026-09-08已确认自动记录链补充见[现有E/Q4/Q5与K3协同Plan](2026-09-06-quiet-coordination-and-current-context.md)：图自动刷新必须由正常派发/交付/反馈/整合的持久记录驱动，不以人工package-progress观察作为最终闭环。此补充仅规划后续接线，不扩当前用户直连UI返工或解除禁测。

## 2026-09-08 整合后返工：视觉与可读详情，状态接线核查

### 用户在原Worker直接反馈：先视觉预览，暂不测试

详情用途补齐属于当前可读性返工：中央可维护package-progress资源增加可选purpose及各包对应Plan摘要，Worker在现22路径的reader/experience只读消费；缺字段兼容、不放宽其它strict项、不运行测试。详情先用途再进度依赖，技术信息折叠，不能为新摘要把画布卡片再次撑胖。

当前图先更新作者输入：中央获准维护workstream-package-inputs-v1.json新增recorded-unavailable/recorded-rejected，并按已核对证据更新package-input-groups；不扩原生writer或真实批准。原Graph22范围接入黄门/红虚线及输入文案，保留11项已可用记录和真实Unknown；历史接续线移除当前输入问号并保留当时依据。不得直接把所有unknown改黄色。依旧禁测，先正常构建43872供人工查看。

本轮准备/包级分组输入补充：中央先提交本授权，再维护registry revision3（K0/C0准备条目+原12包）、匹配的package-progress以及新`docs/implementation/plans/2026-09-08-package-input-groups.md`/`packages/project-orrery-core/src/project_orrery_core/schema/workstream-package-inputs-v1.json`。Worker仍22路径内只读解析/显示新输入，不写schema/native事实。以package独立可见并绑定原任务；原同pair显示聚合应按可见包端点和stage，不把多个包压回同Worker卡片。新增输入仅作者计划含义，Unknown不当实际阻塞。当前禁测保持：中央和Worker不跑资源测试、schema自检或测试脚本，结果标未测，先交可看页面。

维护者再次拒绝ddb8131/中央接回版视觉，明确原Worker立即在现有Graph UI范围返工，不运行任何测试，先提交可看的页面让维护者验收。本轮以本机`Orrery-动态演示版.html`为明确视觉参考（visualizations/2026/09/04/01a06c88-8547-72d3-929a-1d729aa2176c），此用户明确选择更新此前静态预览优先的视觉基准；演示中的模拟事实不进入产品。

首屏画布为主，12包索引和侧栏默认折叠但可召回；详情删除重复标题/重复免责，突出当前结果、剩余工作和具体等待。同一对任务仅画一条聚合显示线，不同原始条件、阶段、版本与证据均保留在线详情/展开中；混合状态明确为多项输入，不将一项就绪外推全部就绪，不改原关系或AND语义。聚合只是呈现，不写回native事件。

原模型/任务/恢复树/写集保持，Worker只更新自有43872候选，不能停止或覆盖中央43871。不测试包括自动suite/局部回归/几何脚本等，不用改名“检查”绕过本轮指示；必要读文件、编辑、正常构建以提供预览仍可进行。准确报告本轮未测试，先请用户看视觉，不声称安全/功能验证通过；后续验证须按用户新的指示安排。普通范围内改法不再次逐步问中央。

中央确认strict旧Plan与identity delivery缺包版本绑定，按Design独立package-progress输入补齐。中央唯一可写新资源`packages/project-orrery-core/src/project_orrery_core/schema/workstream-package-progress-v1.json`及专用作者输入`docs/implementation/plans/2026-09-08-package-progress-observations.md`；先提交本段作者权限，再bootstrap资源/输入并给exact版本。无schema.py/旧schema变更。原W7.4继续22路径中的planning_context、active_task_projection/experience及相关测试/原Graph Validation接线；新资源只读，不扩大原生writer/批准。默认显式输入加入此文档但旧registry/conditions保留，仅配置接线不改cache机制。中央资源到达前可继续已有delivery呈现与UI修复。

用户已查看中央整合版，明确视觉与预览不符、实际进度大面积待安排/待核对、详情不可读。依据Approved Design新增整合后体验条款，复用原W7.4，但以中央最新整合代码（已含Q2和保全）为起点，不回退旧UI或丢产品修复。保全写集此阶段只读，不与Graph并写；原Graph22路径中仅本段需要的reader/呈现/测试/原Graph Validation可写，禁止schema/真实记录/批准/清理或私改根进度文件。

先一次定向核查状态来源到包/任务显示的精确缺口；UI层与详情/样式修复可在既定规则内完整推进。若已有strict输入不足表达包级交付/整合事实，先给中央最小字段/现有来源/具体读写路径建议，未经新契约批准不放宽strict或解析任意叙述当执行事实。不能借此再只交核查报告结束整轮；可做UI部分继续，确切契约阻塞交中央解决后一起收口。

最终结果为原预览逐项对照、易读详情、来源准确的实际进度映射；参见新Design的fixture/真实双层验收。仅相关有界测试/Browser/正常受管更新，不全库采集/重跑旧保全组。作者说明提交后按正常supported登记，保全dirty/候选/锁，原模型/恢复目录不变，完成到整合候选再交中央。

## 2026-09-08 实质修订：未核实历史父引用（追加，不替代完整Graph交付）

### 2026-09-08 追加验收：正常回收不抹去历史核实

维护者要求立即修复正常回收与旧证据缺失混淆。依据Design新增“正常归档与证据缺失必须分开”，仍由原W7.4在同一22路径完成，不另建并行同文件任务、不恢复K3写入。原有持久记录保留规则不变，无新ADR或真实批准授权。

读取严格持久历史的已核实版本，与当前执行effective/current判定分开向Graph投影；保留核实来源、版本及后续取消/失效/纠错。页面不能把所有来源笼统写为同一“历史依据”。不得把proposed升级、把机械谱系核实说成人类接受、把历史已核实接入当前执行门。工作树消失本身不抹去已有核实记录。

在原允许tests/test_workstream_relations.py、test_workstream_experience.py及必要Graph/planning局部测试中新增：临时linked树中保留已核实证据→正常移除临时树→从共享存储读取→历史仍显示当时核实、当前执行不放行；同时覆盖单侧未知、原proposed、证据损坏及后续取消/纠错。只使用隔离fixture，不删除真实工作树，不把现有仅proposed存活测试当作确认保真验证。

持久证据不足的实际旧样本不伪造结论。若完整正常闭合需要超出22路径的writer/schema/清理修改，先返回精确缺口，中央负责补齐授权；其余可做部分继续，不交只读分析作为完成。交付必须区分reader/UI修复已验证与归档自动保存是否验证，完整Graph/11项覆盖要求仍保留。

依据[ADR-0049](../../decisions/0049-unresolved-archived-parent-references.md)及[Approved Design](../../design/preview-aligned-workgraph.md)，由原W7.4继续完成底层缺失父归档引用、同源接线和历史呈现。原20条精确路径不变，新增且仅新增：

- `packages/project-orrery-core/src/project_orrery_core/workstream_relations.py`：仅load_archived_lineage_projection及必要只读组合辅助逻辑；不得改真实关系writer、确认、执行门或持久schema。
- `tests/test_workstream_relations.py`：本段恢复及拒绝回归。

保持原任务、模型、branch和外部locked恢复目录，保全已有dirty，所有命令显式正确workdir。新增范围先读取本提交exact SHA并按支持流程登记22路径，必要定向门禁允许后再写；不覆盖、强制提交或清理已有成果，不用本修订豁免Unknown/Direct/L3。协调台只登记/交接，产品由原Worker唯一写入。

以三条报告线索W5E→CI1、W7.2.3→W7.2.2、CI6→W6.1做有界核对，箭头表示源声明所指父引用而非执行顺序。它们不是预先确认的验收事实，真实ID与方向须取原字段；不扫描所有Git历史、猜线、改写档案或写缓存。正常局部测试与既定服务验证权限继续有效。

一次完整实施至原统一壳＋11项全局工作结果，并附本修订正负例与真实来源分类证据；不会仅交“发现三条线索”的说明就结束。真实依赖/确认/运行状态不受Unknown引用影响；遇到具体安全或公共契约阻塞返回最小证据，其余范围内排错/测试自主完成。K3仍为后续资源队列。

## 2026-09-08 统一观测台＋完整全局执行登记纠偏（当前优先范围）

维护者未接受独立外层页面和只显示历史链的候选，明确要求立即安排本段。以[ADR-0048](../../decisions/0048-integrated-observatory-and-complete-planned-work.md)及[更新Design](../../design/preview-aligned-workgraph.md)为准：新Graph内层按预览，外层在统一观测台保留项目/文档/工具导航；只归档被替代的旧Graph控制，不能替换整个观测台。

原W7.4复用外部locked恢复树/原分支/模型，K3刚发出后已要求安全暂停并保全，实际回执为b7e4b1e clean、零K3产品写入；仍须执行前核对，不把此观察当永久fresh。先完成本Graph返工，K3保留已备契约/登记，不制造产品依赖或删除其准备。

既有Graph17路径继续允许，并新增`packages/project-orrery-observatory/src/project_orrery_observatory/active_task_projection.py`仅共享计划条目到同源上下文接线，以及root/template `scripts/docsite/serve_orrery.py`仅统一外层/冷启动壳与来源配置接线。EXCL已交候选、当前无服务文件Worker写入；相关EXCL路由/安全/默认off必须逐字保留，不能因UI归档移除。cache算法/过期门/provider预算/批准及history writer、CLI总入口仍只读。内部布局/解析/字段展示和相关局部测试在此完整范围自主处理，超出语义/写集才回中央。

默认显式输入改为`docs/implementation/plans/2026-09-08-global-execution-registry.md`与`docs/implementation/plans/2026-09-08-recovered-delivery-conditions.md`。前者唯一枚举11项具体未完/交付待后续工作及真实task_ids，原Plan继续作为scope_ref；不要同时加载旧聚合包生成重复项。复用原v1严格解析，不放宽重复/未知字段检查。支持无task_ids的planned-work显示身份（plan_id/package_id来源键，不是新Workstream），有映射复用实际身份，不把运行状态套到所有包。

验收逐项列出11项B/C/D/E/Q2/Q3/Q4/Q5/K3/K6/EXCL的画布/任务展开定位、实际映射或待安排、状态来源，缺一个不能宣称全局接齐。A/Q1/C0已准备、K5未放行及其余汇总清单保留明确覆盖说明，不造Worker。计划内同一任务不同阶段不得自环，所需条件和是否放行分开；新增/调整登记索引要经原正常源刷新自动反映，不依赖Agent手改HTML。

正常构建、允许路径的局部测试/语法/模板parity、统一入口→新Graph→文档/工具→返回的桌面与窄屏Browser检查、同源刷新/聚焦保持、必要唯一43871服务更新均授权。不运行全项目/重复未变Core测试或压力provider，不写缓存/真实任务和确认记录伪造进度。Graph卡片/聚焦/历史子视图保留新设计，冷/热启动都不能呈现独立孤岛或混回旧Graph控制。

交回clean完整候选和11项覆盖对照、统一壳导航与新图截图/证据后中央审阅；不再用仅两条历史链或页面标题变化宣布通过。Q2候选由中央另审，EXCL不扩真实启用，K3之后继续原独立后端范围。无需再重命名/分系列或新建managed任务树。

Date: 2026-09-07

Design: [概念、执行体验与团队规则](../../design/task-model-and-execution-experience.md)

Figures: [拟议ER图索引](../../design/task-model-er.md)

Validation: [分段待验证清单](../../validation/2026-09-07-task-model-graph-and-coordination.md)

## 2026-09-08 完整切片：真实来源、条件解释与Graph联调

### 后续整页替换授权（本节优先于下方旧“只改Graph面板”限制）

中央加载壳收口：真实冷启动观察发现旧`_bootstrap_shell_page`短暂露出多导航。此默认界面同样受ADR-0046约束。中央唯一整合者可修改root/template `scripts/docsite/serve_orrery.py`中的该纯HTML加载壳，使页头/双tab/加载状态与新工作图一致；保留健康检查/重试、服务安全和EXCL路由，不改cache/provider或任何批准动作。Graph Worker仍只读server，候选到达后只导入该exact中央补丁，不重写EXCL修改。允许纯函数提取/HTML结构与JS语法、字节parity轻量检查，真实冷启动体验留共同候选验证，不重复全套测试。

维护者明确要求执行动作，并归档旧视图/关系/模块入口，完全按预览重建默认工作图；随后明确保留聚焦效果。当前3af3ae0的真实接线/阅读恢复成果可复用，但旧整页体验未接受。依据[ADR-0046](../../decisions/0046-preview-aligned-workgraph-and-legacy-ui-archive.md)及[新Approved Design](../../design/preview-aligned-workgraph.md)，原W7.4承担一次完整整页替换交付，不再仅补旧卡片。

视觉只读基准目录：`C:/Users/1/.codex/visualizations/2026/09/04/01a06c88-8547-72d3-929a-1d729aa2176c`中的orrery-evolving-map.html与其实际引用的orrery-*样式/模型/交互脚本。首读只取相关页面和实际生效覆盖层，不扫描全部资产。保留预览的页面结构、主tab/子视图、卡片、AND、模块展开、聚焦和详情；不复制SIM数据、模拟时间/反馈按钮进真实产品。若浏览器拒绝文件访问，读取文件/用户已有截图，不绕过限制。

工作身份/位置/配置不变：原W7.4，外部locked恢复树，branch codex/w7-4-recovery-20260908；实际起点先核对3af3ae0是否仍为clean。新exact作者版本导入、定向登记允许后开工。现有14路径继续允许；新增`packages/project-orrery-observatory/src/project_orrery_observatory/workstream_experience.py`用于新页面组件，新增`tests/test_workstream_experience.py`用于此层局部验证，以及只允许在`packages/project-orrery-observatory/src/project_orrery_observatory/unified_observatory.py`调整新默认导航/consumer呈现注册、不改后端动作权限。root/template build_unified_observatory现明确允许替换默认页面壳与导航组合，不仅限旧Graph插槽。内部函数/样式/布局和必要兼容调整在范围内自主完成。

不允许写serve_orrery.py/root-template服务源码（EXCL独占）、exclusive_resource相关模块、Personal/classification、Core schema/writer/capture、发布文件或旧任务记录；不删除旧源码对象或工作树。旧页面归档以3af3ae0快照和中央归档索引为准，Worker移除默认运行时旧入口，不新增可执行旧控制台副本。核心数据/API以及显式新EXCL独立入口保留。若必须触及未列文件，先给最小原因和归属，不踩EXCL/W7.5的写入面。

范围内的正常构建、代码语法、template parity、此层新增局部测试/布局几何、桌面与窄屏真实Browser检查、既有自有43871更新已授权；保持原缓存隔离、四Plan、零外网与有界provider，不无变化压力重跑。未变Core tests复用，完整UI suite/发布验证仍不冒充已通过。本次不改变Task Series存储或强制新任务改名；只退出默认展示层。

交付clean候选与对照表：整页按预览的每一项落到真实实现/截图/来源，突出聚焦保留，列明待核对区域与当前真实可读链、历史/模块切换及刷新恢复。旧UI残留/页面未对齐视为未交付，不让用户再从协议文字猜状态。正常短标签/样式修正不要回中央逐项申请。只有确需新语义/安全变化才升级。候选交owner技术审阅后再一次邀请体验；EXCL继续其独立实现，不因新UI归档取消或自动放宽权限。

维护者要求继续两任务直至交付。EXCL设计三文档已由中央审阅收录，未来安全机制保持Proposed，不作为本段前置。原W7.4恢复候选d0363b2 /受测3c6239fa已clean；Worker报告新owner20tests通过，Owner定向确认版本/clean，未重跑其suite。本段一次授权真实来源adapter到页面可读性的完整切片，不再分成每个字段/测试/启动步骤。

### 结果与执行者

在[Approved Design](../../design/versioned-delivery-conditions.md)规定的证据强度内，将committed历史需求映射和既有交付引用接入同源planning_context与Graph，实际展示两条可解释的跨任务链、按消费阶段区别的输入与明确Unknown/确认边界。保持其他已配置计划的覆盖清单。不要求把不完备历史涂成当前已就绪，也不把本段宣传为全局全部功能完成。

继续原W7.4任务01a05d61-c0fb-7de1-b9ab-867a38ec3b58，工作位置固定`D:/coding warehouse/project-orrery-recovery/w7-4-20260908`、分支codex/w7-4-recovery-20260908、Git lock保留，所有命令显式workdir和绝对编辑路径。原宿主cwd仍旧1192，不迁回managed、不创建新任务。沿用原模型/推理配置。导入本exact作者版本时保留恢复成果、只消费独占schema；必要定向更新session/Scope/participation后独立确认允许，无Unknown/Direct/L3方写。

### 完整写入范围

Core语义/来源：`packages/project-orrery-core/src/project_orrery_core/planning_context.py`、新`workstream_delivery_condition_sources.py`（同src目录）、`workstream_delivery_conditions.py`（仅本段必要兼容/负例修正，不改无IO纯函数边界）。

观览台：`packages/project-orrery-observatory/src/project_orrery_observatory/workstream_relation_graph.py`、`workstream_graph_presentation.py`。

接线与模板：`scripts/docsite/build_workstream_relation_graph.py`、`scripts/docsite/build_unified_observatory.py`及各自`skills/project-orrery/assets/project-template/scripts/docsite/`同名副本，只改本Graph/共享来源接线，不能重构整壳或Personal分类。

验证：`tests/test_planning_context.py`、`tests/test_workstream_delivery_conditions.py`、新`tests/test_workstream_delivery_condition_sources.py`、`tests/test_workstream_relation_graph_observatory.py`及原`docs/validation/2026-09-07-w7-4-graph-planning-preview.md`。

上述路径允许为完整结果自主实施、排错、调布局和相关测试，不每次内部方法/文件间调整另立修订。未列出的schema、capture/history/approval/Scope writer、CLI、server/cache产品源码、W7.5文件与根作者文档只读。若确需改公共契约/扩大写入面，给最小证据，由owner处理，不复制到另一路径绕界。

### 数据、运行与验证已一并授权

真实输入[历史交付需求映射](2026-09-08-recovered-delivery-conditions.md)由owner提交，以第四个显式ORRERY_PLANNING_INPUTS路径加入原三Plan；不要覆盖旧路径、扫描全项目或手写缓存。fixture和实际作者观察分开，source resolver验证引用但不认证人类；字段/颜色不得夸大独立证据。全局来源未覆盖保持清单，旧package v1严格边界不变。

允许新sources owner的隔离focused测试和受影响reader/condition新增用例、Python/JS语法、两组模板parity、正常构建、有界HTTP/DOM和视觉检查。已有未变测试不重跑；完整UI suite仍等待可读性体验通过，但本段所需局部负面用例/布局几何可以检查。来源坏hash/缺blob/版本漂移/无确认/同pair多阶段/组覆盖/旧输入缺标记应失败明确且不丢原任务。

可在核对监听与PID/cwd后启动/更新唯一自有43871服务，工作目录必须为恢复树，隐藏窗口、原隔离cache/no-network与四Plan配置一致。为本段源码变化和验证所需的正常受管更新允许进行，provider沿用现有120秒界限，不压测、不无变化重复失败、不修改cache安全门。服务不可用先诊断保存一次结果，不每次合理运行更新回来要许可。

一次交回clean exact候选、测试/构建结果、当前真实页面URL、同源版本/覆盖、两条链实际显示证据及未实现列表；原任务停在可讨论的体验边界，不自动关闭。Owner先技术审阅，符合本段结果才交用户体验；不把20tests纯函数结果或稀疏图重当完成。不push/main/release、迁移清理、真实关系批准/补录、宿主设置变化或新网络能力。

## 2026-09-07 启动修订7：移除Worker schema写入，续接正常实现

唯一整合者已按修订6提交schema-only bootstrap `26e3b821ded7c923ebedafef38854a832d202d81`，JSON解码、Draft2020-12 schema自检与diff检查通过；没有实现validator/执行门或声称功能测试通过。该资源由原Worker只读导入，不改字节，旧schema保持不变。

原W7.4/1192导入本exact任务说明及上述bootstrap，保留其余成果；schema从expected_writes删除，精确可写面只有：`packages/project-orrery-core/src/project_orrery_core/schema.py`的独立注册；新`packages/project-orrery-core/src/project_orrery_core/workstream_delivery_conditions.py`；新`tests/test_workstream_delivery_conditions.py`；原`docs/validation/2026-09-07-w7-4-graph-planning-preview.md`。原配置、绑定和安全规则不变，不新建任务。需刷新目标session/Scope/participation并独立确认L3已消失、allowed=true后才产品写入；不得把修改expected_writes当成豁免旧L3。

固定schema中的assertion/source_resolution只是调用者附带观察，不能认证来源；evaluator恒定说明caller-supplied与无执行权。semantic validator核对重复ID、成员引用、scope/阶段/版本绑定、相互矛盾证据和完整覆盖；JSON Schema自检并没有检查这些。unknown结果不可满足需求，只有具备相应匹配依据的正/负观察才可形成条件结果；没有证据保持Unknown，不能默认未满足。组complete_coverage同样是输入声明，不代表已自动发现全部需求。若schema资源本身有阻塞实现的缺陷，给owner最小字段/反例，禁止私改资源或绕过strict验证。

修订5的一次必要运行更新及其有界provider、focused测试和回执要求在此恢复；服务源码仍只读。资源自检无需Worker再重复，测试只运行新增owner，无UI suite/全项目压力扫描。原capture writer、relation_gate_eligibility、真实历史/补录、W7.5和发布均不在写入面。

完成四路径clean回执后，owner立即续备真实输入适配与关系恢复，不将契约fixture或局部页面作为人工体验终点。现行 schema/worker拆分沿用既有流程，不改变独占资源安全契约。

## 2026-09-07 启动修订6：按现有独占规则由整合者bootstrap

修订5尚未产品写入。协调台回执Scope35为L3/direct-or-exclusive-resource-hard-gate：新schema路径映射schema-migration独占资源，findings为空但不能豁免。沿用内部协调Plan的既有schema bootstrap模式，不改变collaboration gate、配置或权限。

当前唯一作者/产品整合者在根integration工作树仅可新增一个产品文件：`packages/project-orrery-core/src/project_orrery_core/schema/workstream-delivery-conditions-v1.json`。内容遵守ADR-0043与Approved Design的strict只读输入契约；JSON键在此bootstrap固定。仅允许JSON解码、Draft2020-12 schema自检与diff检查，不实现函数/loader/tests，不启动服务、Workstream/helper或扫描现场。未授权旧schema/capture/CLI/执行门修改。

本dated修订提交后才写资源。资源单独提交后由owner再提交下一任务说明，引用exact bootstrap并从Worker expected_writes移除schema。原Worker导入资源只读使用，schema.py仅有界注册；重新按支持流程登记且L3消失才恢复。资源需更改时回唯一整合者，不让Worker通过宽泛路径或别名绕开检查。本步骤不创建新的Codex任务身份。

修订5的一次必要运行更新和新条件测试权限等待上述后续修订续接，当前不重复gate或重启。作者收口记录本L3原因，不视为真实peer冲突、产品失败或用户待决定。

## 2026-09-07 启动修订5：必要运行更新与交付条件核心契约

修订4A候选0f5aebd4/product6624c337已回传，Owner独立核对HEAD及clean；Worker报告局部准入/字段fixture通过，尚无新DOM。B的八文件核对已完成，Owner定向复核旧执行门与identity delivery字段，正式化[ADR-0043](../../decisions/0043-versioned-delivery-conditions-and-stage-readiness.md)和[Approved Design](../../design/versioned-delivery-conditions.md)。此处独立Core条件契约替代B所建议的capture-v3事件schema；不修改原capture版本、writer或执行门。

继续原W7.4 / 1192，配置不变；原任务绑定/实际候选/dirty按正常定向流程核对后取得本修订exact scope。上一阶段已clean，之后顺序写入，唯一schema和Core实现owner明确指定原W7.4；中央及协调台不并写这组产品路径。

### 先恢复一次必要的真实页面交付

允许核对PID/cwd/监听后仅重启候选自有43871一次，以加载新展示模块。沿用三Plan、隔离cache和no-external-network配置；如果正常activate因manifest变化启动一次有界provider，可让原120秒门内完成，不为追求零采集新增cache-only旁路。禁止重复无变化重试、压测、额外服务、手写cache或改serve_orrery/cache实现。正常启动失败保留结果并报owner，不waive超时。取一次必要的新HTML/DOM证据，标明使用缓存还是刷新；不要求刷新后每次文档提交再重启一次。

### 然后实现只读交付条件契约

仅以下五条可写，原A产品文件本阶段只读：

1. 新`packages/project-orrery-core/src/project_orrery_core/schema/workstream-delivery-conditions-v1.json`。
2. `packages/project-orrery-core/src/project_orrery_core/schema.py`，仅新增独立资源注册，不改旧常量指向。
3. 新`packages/project-orrery-core/src/project_orrery_core/workstream_delivery_conditions.py`，strict validator与纯只读evaluator，不新建持久存储或执行入口。
4. 新`tests/test_workstream_delivery_conditions.py`，有界纯fixture。
5. 原`docs/validation/2026-09-07-w7-4-graph-planning-preview.md`，追加本段证据及未接线说明。

上述新Core模块不是新Agent/helper或事实库。只处理调用者给定且严格校验的数据；不能声明已独立验证来源。输出使用稳定结构和明确证据/有效性字段，以便下一段真实source adapter消费；旧capture/history/Plan v1/schema字节和原relation_gate_eligibility保持不变。支持旧条件的Unknown表示，不解析任意Markdown或推测任务关系。JSON field细节与schema一致的限额/负面用例由唯一owner落实，超出设计语义需回owner。

允许运行仅此新focused test文件、相关导入/语法与diff检查，不执行全项目或UI suite。先测试有界失败用例再修正，不重复未变旧测试；没有真实事件/关系批准/迁移/回收或默认公开API接线。记录exact源码与测试输入范围，保存clean候选，给出供下一source adapter复用的接口及一份规范fixture，不把fixture当真实项目证据。

此段不直接交用户接受，也不是关系补全终点。回执到owner后立即准备下一真实来源映射/适配与Graph接线修订，优先修订3已取证的任务链，需真实补录时先目标备份与支持入口授权；不要因测试契约已完成永久停在无数据的图。只有完整真实链可解释后才到下一体验节点。

## 2026-09-07 启动修订4：先修已有证据投影，续备交付契约

修订3回执已取得，未证明关系永久丢失。现有快照缺少若干作者明确安排的结构化映射；已读取的required_for未显示，relation-only端点因没有历史标记被放入当前执行基底。只修文字不是补全结果，以下属于可立即实施的首段修正，不是再次请求用户接受稀疏图。

### A：原W7.4的精确执行范围

协调台续接原W7.4 / 1192 / codex/w7-4-durable-identity，沿用配置；候选线索为664eb430，实际写入前按修订2规则定向核对HEAD/dirty/任务绑定并登记本次任务说明。原十路径中的六条允许写入：Core `planning_context.py`；Observatory `workstream_relation_graph.py`与`workstream_graph_presentation.py`；`tests/test_planning_context.py`、`tests/test_workstream_relation_graph_observatory.py`及原`docs/validation/2026-09-07-w7-4-graph-planning-preview.md`。其余产品面、schema、writer、CLI、server和Personal仍只读。

1. 明确区分有任务观察的身份与仅有关系端点依据的身份。relation-only不能因lifecycle缺值成为当前执行任务；仅在与可见真实任务有关时保留为明确上下文，历史/目录可查询性不得被删除。缺少状态不等于完成或不存在。
2. 把已读取的required_for与proposal/certainty/currentness分别呈现在关系详情及简短边标签，区分“实现前置（提议/待核对）”与当前阻塞。W8.1→W8.3可用implementation说明原条件，但不得改为confirmed；W3→W3.1中不同来源的implementation/integration冲突不得自动选最新来覆盖。
3. 对同一任务已有的交付/历史观察字段，按来源类别和版本可达地展示，与runtime并列，不用旧active/paused覆盖交付，也不能用交付推导accepted/closed。没有字段时保留具体缺口，禁止硬编码任务例外或解析任意文档措辞推完成。
4. 执行视图统计/图例准确区分依赖、来源和上下文，不再把只有depends_on的画布称为“来源关系”；无证据连线的任务明确“关系尚未补全”，不得暗示安全并行。

允许在原reader focused owner添加/运行纯fixture准入和字段保留测试；有界语法/构建/真实HTTP与DOM仍可做，UI suite仍不得先于体验接受。只检查本次增量，不重跑全库/Git基准，不改真实事件/cache制造结果。若需要其他字段/文件才可实现，回传最小差异，不越界。

交付一次clean exact回执及补全前后依据。此增量由owner技术审阅，不单独再次叫用户接受尚未形成真实链路的画面；与下面B接续，未实现的阶段AND/局部阻塞不关闭。

### B：协调台同时准备下一契约的有界只读映射

原Worker实施A时，协调台只读核对现有relation/Plan/identity schema与相应reader，返回具体文件/符号、兼容约束和最小扩展草案，不写共享产品文件、不创建辅助任务。至多8个直接相关源码/schema文件；内容已有时复用，不重复Scope/provider/所有历史扫描。

需精确表达生产任务及交付版本、消费任务和阶段、条件是否全部满足/部分未满足、就绪证据及其版本有效性、来源条款与补录时间、同阶段AND组；保留计划要求与实际就绪的分离。优先扩展原契约，不新建竞争真相库；包含旧输入只读兼容及未知/过期/矛盾降级。明确拟写文件和唯一owner，供主owner完成必要ADR/Approved Design及下一提交，不由此回执放行schema写入。

作者核对点：W7.5 Plan的组织predecessor明确不是依赖，不能据此补depends_on；其dated amendment另有exact fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd消费限制，须分别映射Phase A允许和Phase B尚未放行，而不是用新候选替换旧接受版本。内部协调Plan的后续本地整合不能抹去历史运行观察或将研究not-adopted解释为待恢复生产任务。

维护者已授权方向，不为普通接口映射再问一轮概念问题。A/B回执由主owner接住，完成后续权威修订推进真实接线与可追溯补录；不把契约草案或一次字段展示当最终补全。安全与资源边界继承修订3。

## 2026-09-07 启动修订3：补全真实知识数据接线与关系表达

维护者实际查看43871后认为执行图主要是孤立卡片，不能理解真实推进，明确要求补全已有知识数据和关系。修订2阶段体验未通过；标签修正和已有候选成果保留，不以技术检查通过替代体验接受。真实运行达到持续演化预览标准仍是最终目标，而非依赖模拟图或无依据连线。

### 先把缺口落到具体证据

由现有协调台`01a06ef1-b5dd-7280-b922-4790dd453b3e`执行一次有界只读核对，原W7.4/1192作为候选来源，不新建任务/helper，不恢复旧Goal。此步不刷新Scope、不启动Worker产品写入、不触发provider全量采集，不以用户说“丢了”推断永久丢失。

输入依次为：本Plan、2026-09-05持久任务Plan、2026-09-06安静协调Plan的有效提交版本及直接引用；当前已发布Graph/Personal共同快照；其中真实workstream_id对应的现有任务/关系记录。先从当前14执行节点及它们的一跳历史端点核对，再覆盖三Plan中已确定未映射工作。最多读取20份直接相关作者文档与一次现有缓存响应；超出时交回已覆盖清单，不扫描全历史、所有工作树、聊天全文或私有备份。

回执逐条列出：稳定任务ID或未映射包、前后端点、关系类型、来源路径/符号/版本、原记录是否存在、当前哪一层遗漏（未记录/reader未读/投影过滤/渲染不显示/证据矛盾）、所需交付和消费阶段、就绪依据及有效性。计划要求、历史来源/接续与当前执行依赖分列；完成、验收、合流、可消费不可互相推断。没有关系不等于独立，历史曾满足不等于当前仍满足。

按“已有证据可直接接线”“需补可追溯映射”“需新数据契约”“确需维护者决定”分组，并给出每组最小写入文件和原owner、首个可恢复的真实链路。建议只用已有标准入口补记录，不手写Git-private事实、cache或新关系枚举；重建记录必须保留原依据与本次补录来源，不能伪造原始发生时间/批准者。关系推测可作为待核对候选，不能自动提升confirmed。旧冲突和历史版本保留。

### 核对之后立即续接，不把回执当最终交付

只读核对回执交当前主owner，由其把确认的映射/契约修订、exact产品文件和相应Pending提交为下一执行修订，续接原W7.4或已有正确owner。普通证据核对和机械接线不再要求用户逐条批准；确实新增语义、权限或无法消解的矛盾才集中询问。当前修订不把修订2十路径偷偷扩大为schema/history writer授权，也不直接恢复原Worker写入。

后续验收必须展示补全前后任务/关系覆盖差异，至少一条真实任务链可解释生产者、消费者、所需交付、阶段和未知项，并覆盖跨模块上下文。不能单纯增加线条数量、在执行图混入来源线或把全部Unknown改名就称完成。阶段AND/部分阻塞若需契约，应补契约后接真实输入，不以“旧数据不足”永久延期。历史无法恢复的部分与今后自动记录能力分别交付。

保持zero-network、原缓存隔离、W7.5 dirty及原候选。无真实迁移/回收/覆盖/推送/发布；既有备份之后的补录如需真实写入，先做目标记录增量保全并预演。内存异常时不做压力复现或重复Git诊断。普通交接在执行侧接住，自动跟进仅消费回执，不周期性采集仓库。

## 2026-09-07 启动修订2：原W7.4实施K1a/K2首段，交真实页面验收

维护者明确把后续安排交给当前owner，到需人工验收的节点再提醒。此授权允许按已经确定的范围实施、技术审阅与有限返工，不取消需正式化的决定、实际写入前检查或用户体验门，不恢复已结束夜间Goal。

K0有界回执已收到：原1192候选实际为clean `c41074ca0f7a7d9688f08092ef040bd183ef32e1`；旧session保存HEAD仍为`2d2c6479bc8a1d71ed4a1332d1a408e5016e8136`。这是回执观察，正式接续前定向核对；不直接宣称fresh。相关reader、Graph呈现和既有测试文件存在，`tests/test_planning_context.py`为本次允许的新文件。

### 原协调台、原Worker与版本

当前主协调台`01a06ef1-b5dd-7280-b922-4790dd453b3e`续接原W7.4 Worker `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`，原1192 / `codex/w7-4-durable-identity`。沿用Astra medium standard，不新建helper/validator/替代任务。两个层次由同一Worker顺序实现，减少上下文与合流开销，不以可能并行为由现在多开。

本修订exact authority提交后，通过受支持流程导入作者版本，保留候选成果和dirty。核对原任务绑定、当前HEAD与本次写入集，按现行规则刷新本任务session/Scope/participation；无Unknown/Direct/L3硬阻塞才恢复产品写入。现有已知L2仅在授权范围与证据匹配时确认，不自行waive。禁止反复重跑同样失败；机械登记可安全处理就在执行侧处理，额外权限/不明竞争才回owner。

### 精确写入面（十条）

1. `packages/project-orrery-core/src/project_orrery_core/planning_context.py`：只读reader/join/覆盖诊断。
2. `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_relation_graph.py`：真实来源投影与绘图输入。
3. `packages/project-orrery-observatory/src/project_orrery_observatory/workstream_graph_presentation.py`：ELK、状态/关系呈现及同一画布交互。
4. `scripts/docsite/build_workstream_relation_graph.py`
5. `skills/project-orrery/assets/project-template/scripts/docsite/build_workstream_relation_graph.py`
6. `scripts/docsite/build_unified_observatory.py`：仅本Graph面板、语言标签与共同快照接线，不重构全壳。
7. `skills/project-orrery/assets/project-template/scripts/docsite/build_unified_observatory.py`
8. 新 `tests/test_planning_context.py`
9. `tests/test_workstream_relation_graph_observatory.py`
10. `docs/validation/2026-09-07-w7-4-graph-planning-preview.md`：追加本段证据和缺口，保留旧结果。

schema、history/Program/approval/Scope writer、CLI公共入口、server/cache生产、原Personal/classification和W7.5写入面均只读。不改根PROGRESS/HANDOFF/State/DEVLOG，由主owner在技术审阅阶段同步。发现必须增加文件先返回最小证据和具体路径，不能顺手扩写。

### 交付与验证

实现以[Approved Design新增首段](../../design/durable-task-retention-and-resumption.md)为准。新Draft设计与ER可提供解释，但其中未正式化的字段、团队批准规则、全局注册机制和模拟事件不能成为生产事实。复用原reader和共享快照，不复制独立预览的模拟时间点或堆叠脚本到产品。

K1a允许新增和运行`tests/test_planning_context.py`中本段纯读取/组合的有界focused用例：身份去重、缺源不清空可读身份、覆盖不足、类型/版本拒绝、多个显式Plan输入的原有兼容边界。使用临时fixture，不写真实历史/任务/分类/关系，不运行全套Git基准或原冻结实验。一次检查失败先诊断再修正，不重复碰运气。

K2预览前允许语法、模板parity、正常构建及有界真实HTTP/DOM检查；可编写对应回归用例，但不在维护者新页面可读性确认前运行UI自动suite/全项目验证。维持先预览后该层自动验收的门。未知/未覆盖必须列出，不靠模拟截图补齐PASS。

真实预览只在本候选现有43871服务入口接线，先核对PID、工作目录和监听归属；需要重启时仅处理自有实例并隐藏窗口，不重复启动，不动其他服务。保持原cache隔离、同源版本、新鲜度和无网络默认；不直接写缓存造状态，不增加周期性重采集或模型轮询。若宿主不支持某项操作，报告限制，不绕过浏览器安全规则。

### 回执、静默和人工体验点

Worker完成后保存clean Candidate，在原会话停到可直接讨论页面的边界；给协调台一次结构化回执：任务说明版本/候选、实际覆盖与缺口、URL、有限验证结果、所有未覆盖情况。协调台把候选交主owner技术审阅，普通进度不转给用户。

主owner可在同一已授权范围内让原Worker修复明确技术问题；新范围/新决定不私自扩大。技术上可供体验时，只通知用户一次，带真实页面和原Worker入口，邀请在原会话反馈视觉。用户反馈范围不明才补问，不能把打开页面或消息送达当接受。

本段结束后不自动进入K3–K6、放开团队权限、真实迁移/回收/push/main/release。主owner在后续已确定决定和精确范围就绪时再提交新修订推进。备份后的新变化需要后续增量保全，不因已有备份解除安全检查。

## 2026-09-07 启动修订1：备份后开始K0有界准备

维护者在本地保全完成后明确要求开始。此修订仅把K0从写作阶段转为已授权只读实施准备；后文关于产品范围仍待精确化的约束保持，不直接放行K1–K6写入，也不恢复旧夜间Goal。

### 执行者与输入

继续当前主协调台`01a06ef1-b5dd-7280-b922-4790dd453b3e`完成一次有界准备。原W7.4 Worker `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`及1192工作树作为优先复用对象；本段不唤醒Worker、不新建任务/helper/validator。主owner仍承担产品决定与作者整合。

任务说明以本修订提交的exact SHA为准。读取本Plan启动修订、现状/工作包/并行表、Design中已确认概念和团队边界，以及Pending清单；既有未变规则不重复全读。相关代码仅按第1、3节列出的模块查入口，不扫描完整聊天、全部工作树或Git历史。

### 具体输出：一次紧凑回执

1. 现有任务/工作线/模块/交付/成员字段到拟议概念的复用表：已有、要改、缺失三类，附精确文件/符号。
2. 原W7.4候选实际版本、是否存在dirty和原任务绑定是否可读取；一次必要的目标限定元数据读取即可。`c41074c...`只是此前回执线索，不假定仍是现场。
3. 首个真实切片建议：最小共享输入契约、具体产品/测试写入文件、schema独占owner、与W7.5或其他既有任务的已知重叠。证据不足的并行结论保留条件，不为了放行重新跑整套Scope。
4. 哪些决定可以沿用，哪些必须正式修订；区分图形接线与团队权限变化，不能先改后补。
5. 一份推荐顺序：哪两部分具备分离写入面后可并行，哪些应串行；说明额外会话与合流成本，默认复用而非多开Agent。

### 资源、安全与停止点

本段零产品/作者文件/运行记录写入，不合并权威到候选，不刷新Scope/participation，不恢复服务。必要Git限一次目标版本/dirty元数据核对，不运行全量diff/log、对象恢复、图采集或重复Git循环；静态文件读取优先。若宿主要求额外角色/登记变更才可继续，报告缺口，不擅自修改旧记录。

备份`pre-migration-20260907T204247Z`仅作为已保全的本地记录引用；本段不读取或传输整份私有manifest，不把备份当实时状态。后续迁移须接住备份后的增量。

没有新范围、schema、成员批准或删除权限；禁止Team网络操作、账号/凭据变更、真实迁移/清理/push/main/release。遇到无法访问、旧候选不一致或潜在写入竞争，只在回执列出；不重试重扫描，不waive Unknown/Direct/L3。

输出后停止并回传当前产品owner。主owner根据结果完成所需独立决定、Approved Design和exact写入面，再提交下一修订续接原Worker；无需再次把已确认的产品方向逐条问用户，真正新增取舍才补问。

## 维护者先看这里

目标不是推倒已有Core，而是把已讨论的概念和交互接入真实任务记录，让用户在图中理解当前推进、跨线交付和历史接续；日常派发不反复全量扫描，也不为可安全处理的机械问题层层退回。

建议先完成一段能用真实数据验收的Graph，再推进一般化验收回写和团队协商。ER是关系设计输入，不等于必须建立图中的所有数据库表。当前不决定JSON→SQLite迁移，也不运行真实回收/删除或公开发布。

## 1. 当前工程状态：仅与本轮相关

| 已有内容 | 可复用范围 | 未证明的部分 |
|---|---|---|
| `workstream_history.py`、v1/v2 history schema | 稳定任务身份、历史/事件的现有契约基础 | 真实历史迁移、所有生命周期自动回写、通用恢复闭环 |
| `workstream_program_hierarchy.py` | Program/Phase稳定ID、成员关系与事件 | 工作线多目标关联、目标结束与后续维护语义，不能直接放开单主要路径 |
| `workstream_relation_capture.py` | 系列、关系建议、确认与版本依据 | 不能从系列编号推断模块，不能把旧确认规则悄悄换成新团队规则 |
| `platform_session_binding.py`、`worktree_participation.py` | 会话/工作树绑定与参与记录 | 多成员多Agent真实冲突协商全链路 |
| `collaboration.py`、`review.py` | Scope/finding、范围检查及审阅基础 | 快速增量复核、跨检查复用、语义冲突完整发现 |
| 原W7.4候选中的`planning_context.py`与Graph/Personal接线 | 有界只读规划输入、共同投影、ELK及受管缓存 | 不能把root与候选混作同一代码基线；旧候选未因此自动整合 |
| 独立前端预览与ER资产 | 维护者讨论认可的交互方向、局部模拟证据 | 不是产品源码、真实成员通信、实际批准或持久状态变更 |

来源为本轮已读取的相关文件及既有候选回执；没有为写本计划重新扫描全部工作树或完整聊天。W7.4修订10回执曾报告候选`c41074ca0f7a7d9688f08092ef040bd183ef32e1`，这是查找线索，不是本次重新核验后的可写基线。

现有[持久任务Plan](2026-09-05-durable-task-retention-and-resumption.md)与[安静协调Plan](2026-09-06-quiet-coordination-and-current-context.md)继续保留其阶段证据。新计划需要映射其未完成内容，不把已有功能重新拆成重复任务。

## 2. 开工前需要固化的最小决定

| 独立主题 | 处理方式 | 需要守住的边界 |
|---|---|---|
| 工作线目标、任务多线关联及结束后维护 | 在ADR-0020/0029基础上形成独立修订决定 | 不只改Program中文名；编号/模块/成员关系与依赖分离；兼容旧事件 |
| 团队成员默认产品决定权与冲突协商 | 独立修订ADR-0017/0020/0029相关批准规则 | 不顺带开放Agent批准、他机执行、凭据、删除或发布权限 |
| 版本绑定的增量检查和机械补齐 | 先核对ADR-0039/0041已有覆盖；如改变安全失效契约再单独修订 | 不用缓存权限、不能跳过相关漂移/真正重叠/未知身份 |
| Graph呈现、验收覆盖、短过程记录 | 在已有0038/0039和ELK设计内展开；若出现新的批准含义另立决定 | 图只投影，不从几何产生状态或权限，不增加网页真实批准入口 |

以上是待完成的文档工作，不预分配ADR编号、不声称全部建议字段已接受。每篇ADR只负责一个独立决定；在维护者已接受、唯一整合权和无相关并发竞争条件成立时，按ADR-0042正常正式化，不能长期停在PO。

## 3. 工作包与可交付结果

下面K0–K6只是本计划内部编号，不是新Workstream、会话或工作线身份。

| 包 | 交付 | 首要依赖 |
|---|---|---|
| K0 现有契约与候选对照 | 一页映射、已实现/缺口清单、候选版本、exact首段文件范围 | 本文档写完后的有界准备；不产品写入 |
| K1 最小真实数据契约 | 工作线/任务/模块关联；交付就绪与运行状态分离；现行决定来源的契约 | K0及相应决定正式化 |
| K2 真实Graph接线 | 执行/历史同身份、跨线输入、部分阻塞、历史锚点、模块短标签 | K1接口契约冻结即可准备，端到端需K1 reader实际可用 |
| K3 验收回写与过程记录 | 会话反馈绑定交付范围/版本，一次覆盖、多轮返工、记录不丢 | K1状态/交付契约；消费现有review/transport而非新系统 |
| K4 快速派发与机械补齐 | 同次检查共享采集、版本化结果复用、相关失效、一次异常汇总 | K0热点定位、K1所需版本字段；安全契约若变更先决策 |
| K5 团队身份与协商接线 | 单人默认成员、多人显式来源/批准、冲突提醒与协商后修订 | 团队决定正式化、K1版本/成员契约；实际继续执行需K4相关边界 |
| K6 真实端到端与迁移准备 | 单人多Agent/多人多Agent案例，历史恢复干跑、验收与故障报告 | 对应K1–K5切片实际可用；真实迁移/回收仍需后续精确授权 |

### 第一段具体做什么

2026-09-07全局覆盖补充：K2执行视图必须消费全部当前有效且已确定的计划范围，而非只投影本K计划。旧B/C/D/E、Q2/Q3/Q4/Q5和ADR-0042后续入口核验逐项记录承接/未完成/暂停状态；不把实现D“回收后接续”吞成K6测试，也不把Q2/Q3只写成K3验收回写。新旧相同任务保留唯一身份及多来源，不按名称去重。当前人工图须附覆盖表；实际正式范围仍需后续修订，不由图新增派发。

2026-09-07模块视图补充边界：K2必须包括历史模块展开的关系投影，不能只把任务排列成卡片。复用同一身份/关系输入，按本模块加一跳外部上下文展示；历史依赖、来源/接续和修复关系按需筛选。没有历史阶段/就绪证据时不生成当前阻塞；无关系记录明确缺口。该补充仍需进入后续exact scope amendment，当前没有新的产品派发。

先准备K0并冻结K1最小接口，再允许原W7.4承担K2的一个窄切片：真实任务身份、已有关系和输入条件进入新Graph；把无依据字段标为Unknown，保留旧页面或受控可回退入口。不能为了还原模拟效果写入虚假工作线、批准或历史关系。

K0建议读取入口：上述Core文件的相关定义、W7.4候选的`planning_context.py`、`workstream_relation_graph.py`、`workstream_graph_presentation.py`以及root/template Graph构建入口。模块源路径先确认存在；不凭ER字段名称新建生产文件。读完返回精确读写owner与最小契约，不启动全量Git归档恢复。

真实首段需要哪些文件，要由K0事实确认后写入dated scope amendment并提交，不能拿这个宽表直接登记成全模块写入权。特别是共享schema仍受当前独占规则约束，需预先安排正确owner。

## 4. 顺序与并行：不重复中央规划

1. K0由当前产品owner/唯一协调台有界准备，不新建调查/helper任务。一次核对相关候选状态，已有不变规则不全量重读。
2. K1契约和必要schema先有唯一owner。K2可以在契约冻结后与K1实现并行，只能各写分离路径；不得用mock宣称真实接口验收。
3. K3和K4可能同时触碰review/collaboration/CLI等共享面，默认串行，或先按确切文件和入口拆出互不重叠切片；不能只凭包名不同就并行。
4. K5的文档、身份契约分析可先行；真实权限/通知代码必须等团队决定及相关输入稳定。与K3共用transport时由同一owner按先后接线。
5. K6按已完成切片逐段验证，不必等整计划全做完才有真实页面；但没有通过的集成/多人能力不外推完成。

执行协调台消费中央计划和输入版本的变化，不重新从头拆任务。范围内资源争用可调整队列；新增正式任务、范围、接口、验收变化或付费选择返回决策方。

### 任务与执行环境复用

原W7.4是Graph候选及历史呈现的优先续接对象，不重新建同名任务；主协调台继续使用已指定的备用协调台身份。原W7.5有未验收改动，不覆盖、不重置、不借走其写入面。既有W8相关工作只作为复用/证据来源，不能一键全部恢复。

新工作包不自动新建会话或工作树；先判断是不是原范围返工、已有任务可续接，或确有独立范围需要登记新任务。真正同时写入的任务必须隔离执行目录。Model沿用已授权配置，本计划不新增模型对照实验、加速或重置券消耗。

## 5. 避免把准备工作做成几分钟的门

- 准备期间先用已知文件、接口和紧凑回执，不全量读聊天、每次扫描所有工作树、恢复全部历史或生成整个站点。
- Git若确实需要，限定相关路径/单次版本核对并输出紧凑结果；不把性能诊断本身做成无界反复命令。不能把Git开销推断直接当内存泄漏结论。
- 已批准范围内的机械登记修正交执行侧处理，不要求用户重复批准；证据不明确或有真正安全冲突时停止受影响动作。
- 性能优化先取得一次必要流程的有界分段证据，核对是否重复采集相同输入；消除重复而不削弱漂移检查。
- 实施目标是无异常派发秒级，需以相同输入、明确缓存状态、Git调用数、总耗时和Agent交互轮次验证；不承诺未实测的具体秒数。

## 6. 团队最小可用边界

单人默认成员身份，不增加逐文档填写成本。多人明确成员、起草Agent/会话和具体版本批准依据，成员默认产品决定权，不先建设领域RBAC。

同文件重叠复用现有Scope/finding；语义冲突由Agent辅助发现并给出双方条款/版本。只暂停受影响改动；发送通知、离线成员未回复或Agent自述都不能被视为双方同意。讨论后通过Amends/Supersedes形成现行决定，保留旧记录，不静默覆盖。

任务状态通信必须处理重复、乱序、旧版本、不同来源冲突和离线恢复。Graph消费经核对的共同版本，不自行按最后到达消息覆盖事实。真实双机/多成员未验收之前，只能声称已测过的本机场景。

## 7. 人工验收与机器验证

维护者主要验收：图是否容易读懂、短标签/阻塞/交付是否清晰、原会话讨论入口是否自然、一次反馈是否覆盖正确范围、多人冲突提示是否能支持讨论。

机器重点验证：稳定身份不重复、读写兼容、同源版本/乱序拒绝、会话反馈依据、相关范围失效、并发保护、状态更新失败不丢历史、任务与工作树释放不互相删除。完整清单见Pending Validation。

每段以真实结果报告已验证/未验证/待用户体验，不以预览按钮、静态ER或局部PASS外推生产能力。代码提交、用户体验接受、任务闭合、实际回收和公开发布分别记录。自动回收保持关闭，未取得后续授权不扩大。

## 8. 交接前门槛与当前停点

当前只授权写作，没有执行派发。交给Worker前需要：

- 对应决定/设计的有效版本已正式化，具体scope amendment与Pending Validation已提交。
- 原候选和已有任务复用结论明确，唯一owner、只读依赖、exact写入集与验证边界完整。
- 若更改现有批准/安全规则，修订与兼容路径明确，不靠口头任务消息代替。
- 交接只发任务身份、exact任务说明版本、文档路径、配置和安全边界；首次产品写入仍需受支持的登记与相关检查。

K0完成后由中央更新本计划的具体切片。无需要维护者新取舍的技术映射可由owner完成；确实改变目标/权限或无法满足安全隔离时才补问。不要为此再发一轮抽象概念确认。
