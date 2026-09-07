# 持久任务记录与回收后接续

Status: Approved — 2026-09-06；具体执行权限由Plan启动修订及后续精确范围限定

Date: 2026-09-05

Governing proposal: [PO-DEC durable task retention](../decisions/0038-durable-task-identity-and-resumption.md)

Planning proposal: [同源规划与增量执行复核](../decisions/0039-unified-planning-and-incremental-execution-preflight.md) — owns section 10; separate decision, shared implementation line.

Dispatch: A/Q1有界准备已授权；产品写入等待exact-scope gate

## 给维护者的阅读入口

本设计落实五件事：任务历史不随目录丢失；交付节点留下简短状态；最终成果与必要验收记录保留而中间现场可释放；继续工作时找回同一任务并建立正确环境；这些日常操作留在宿主会话。下文的存储与接口细节用于限制实现者，不要求维护者逐字段审批。

对应关系：持久身份见第2–3节；状态更新见第4节；最终验收与短交接见第5节；图上不消失见第6节；回收后能继续见第7节；自动回收和多Harness的后续边界见第8–9节。任务拆分与并行理由在[实施准备](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md)，不能只凭本设计创建多个Worker。

## 1. 用户结果

任务目录回收后，用户仍可了解任务、查看结果，并在原 Harness 会话提出继续处理。系统按任务边界选择恢复原会话或新绑定，不要求用户管理 ID、去网页点确认或保留所有开发现场。任务历史保留不等于所有历史节点默认可见。

## 2. 已核对的存储落点与拟议扩展

| 对象 | 现有 owner / 存储 | 本设计的责任边界 |
|---|---|---|
| per-worktree session | `collaboration.py` / Git worktree-private `orrery/worktree.json` | 当前执行观察与 Scope；不再成为任务存在性的唯一依据 |
| 持久身份与历史 | `workstream_history.py` / Git-common `orrery/workstream-history-index-v1/strict-records/` | 通过兼容的版本化扩展保存从登记起的身份和事件；不把 active 身份伪装成 retired/closed v1 record |
| 关系与组织事实 | `workstream_relations.py`、`workstream_relation_capture.py`、program hierarchy | 保持原所有者；任务记录只引用 revision/ID，不另存一套可修改关系 |
| 宿主绑定与参与 | `platform_session_binding.py`、`worktree_participation.py` | 记录会话、Host、worktree 与 Workstream 的显式关联及有效期 |
| 关闭与验收 | `review.py`、`docs/validation/` / Git-common `orrery/closures/` | 保留验收/验证/整合的具体范围与引用 |
| 实际清理回执 | `maintenance.py` / Git-common `orrery/maintenance/receipts/` | 复用实际执行前后检查和 outcome；补充保全/恢复引用需版本化 |
| 外部动作声明 | `workspace_cleanup.py` / Git-common `orrery/closures/actions/<closure_id>/` | `caller-attested-external-action` 不能冒充工具独立验证 |
| Graph cache | `workstream_graph_cache.py` / Git-common cache | 可再生投影，不是身份注册表或恢复真相 |

具体 schema 版本/文件布局需先提交 schema inventory 与兼容方案，不能向 strict v1 偷塞新字段。可版本化扩展同一历史模块，不要求沿用不适合的旧 record shape，也不增加第二套独立任务数据库。主仓库 `.git` 本地持久不等于远端备份；跨机器/备份属于显式后续能力。

## 3. 最小持久记录

### 2026-09-06 首段B契约限定

继续以既有 `workstream_id` 为稳定产品任务ID，不另造与它竞争的durable-task-id。首段只新增共享历史模块内的v2事件链，存储于现有history root的独立 `identity-events/` 子目录；v1 `records/strict-records/` 字节、reader输出与公开默认保持不变。

v2事件必须是strict schema对象：schema_version=2、contract_type=workstream-identity-event、event_id、workstream_id、revision、previous_event_sha256、idempotency_key、occurred_at、event_type、source_class、evidence_refs和typed payload。revision逐任务递增；event_id/hash由规范字节确定，CAS绑定expected revision/previous hash。source_class限定tool-derived、agent-reported、maintainer-confirmed；这是调用方来源声明，不能单凭枚举升级可信度。所有字段有长度/数量上限，未知字段/类型拒绝。

首段event_type限定registration、status-observed、delivery-referenced、binding-observed。registration保存可读label、authority引用及primary subsystem；program/series仅存来源引用或explicit absence reason，不复制有效分类。status-observed复用现有lifecycle/runtime枚举且允许明确unknown，只表达观察；delivery-referenced保存验证/预览/整合引用及其明确维度，不能自动closed；binding-observed只存opaque host/adapter/session/worktree引用及active/released状态，不保存绝对路径，不执行实际rebind。首段不提供关闭批准、自动迁移、分类写入或真实环境动作。

统一inspect/catalog明确区分正式v2登记和旧v1历史来源；同workstream_id合并身份但不覆盖来源冲突，缺少v2不能伪称已迁移。corrupt/truncated链可返回有效前缀用于诊断，但整体degraded/Unknown并拒绝追加；不自动截断、删尾或修复历史。临时文件不成为已提交事件，中断后重试同idempotency_key应返回原结果或明确冲突。reader不能创建存储目录。

此段是隔离fixture中的首个基础实现，不修复真实U2.5等记录；实际证据迁移在后续精确范围中执行。具体字段命名细化若不改变这些约束由同一Worker完成，无法满足则返回具体接口问题，不增helper。

任务登记时保存稳定 Workstream ID、可读名称、目标引用、任务说明版本、模块归属及分类引用或显式缺省原因。保存 lifecycle/currentness、最终交付引用、绑定历史和修订链；保留值的来源类别、时间与证据状态。未知值明确 Unknown，不根据名称、编号、分支、目录或聊天次数推断。

内容只保留有界摘要和引用，不复制 Prompt/transcript、源码/diff 正文、凭据或全量日志。绝对执行路径只存在本机私有绑定/回收层，不输出到共享历史或公共页面。

登记、状态变更与回执追加须幂等、CAS、原子写入，并可在中断后对账。最终 schema 应能表达 active、历史最后观察、closed/cancelled 和恢复绑定，而不能把缺少 session 等同于 closed。

## 4. 更新节点与失败策略

| 节点 | 写入内容 | 失败处理 |
|---|---|---|
| 首次正式登记 | 身份、目标/范围依据、分类引用 | 登记未成功不得声称正式执行已就绪 |
| 阻塞/预览交付 | 原因或结果引用、下一步、等待对象 | 结果保留；旧状态标待更新，合并重复重试，不刷屏 |
| 验证完成 | exact SHA、测试层级和 PASS/FAIL 引用 | 不升级完成/关闭，保留失败记录 |
| 整合/关闭/取消 | 实际交付结论及证据 | 不能因待更新而丢成果；回收继续不合格 |
| 换会话/回收/恢复 | 原绑定结束、新绑定及环境状态 | 不重用失效写入权；失败保留可查询结果 |

编辑文件不触发全量作者文档重写。运行状态由确定性事件更新；作者 State 只在产品事实变化时更新，Validation 在相应验证/验收节点更新，根入口由唯一整合者维护。更新成本按额外读取、模型调用与执行耗时单列测量，不用模型定时轮询。

## 5. 最终交付与接续摘要

继续使用现有任务 Validation 保存有范围的结论：交付版本、维护者接受内容、必要检查、整合结果、剩余事项。持久任务记录链接该版本；不能仅凭文件名或 `PASS` 字样推断最终完成。发布仍单独授权。

可在同一任务记录中保存短接续摘要：已完成/未完成、关键约束、值得保留的失败尝试及下一步。只存有用摘要和引用，不增设第二份 root HANDOFF 或独立平行文档体系。

旧 UI 当时验收成立，后续发现持久化 bug 不抹掉其原验收范围；新的折叠/隐藏需求是新范围。已关闭任务的独立修复拥有独立身份；同范围未完成返工沿用身份。新修复来源关联不自动赋予调度门，首轮不得新增未批准 relation enum。

## 6. 历史恢复与 Graph

### 2026-09-06 用户补充：日常自动呈现，而非临时手绘

本次跨路线图仅是待审阅计划预览，不写实际Workstream/关系事件。维护者明确要求基础实施完成后尽快接入产品Graph：计划安排与实际进展是同源但不同事实视角。计划节点对应已记录的工作包，未派发不创建Worker或伪装执行中；派发后的任务映射显式登记，允许有依据的一对多对应。计划修改和执行事件通过现有受管刷新路径反映，保留版本、新鲜度与计划偏差原因；日常查看不需要用户另行请求Agent画图。

Graph受管刷新已有实现；本轮必须让新增持久记录与计划/实际映射接入这条路径，并通过日常自动呈现验收。这是已确认的交付要求，不是等待维护者再次选择的未来功能。最小接入在持久身份、共享reader和规划接口稳定后由C/E共同收口，精确schema/文件范围由开工准备落实；未提交/未派发限制仍然有效。静态预览不能代替产品接入完成。完整执行/并行判断引擎仍不混入当前实现。

对 U2.4/U2.5/W7.4 分别建立证据表：持久登记、有效关系、归档 session、Plan/Validation、Git 提交、旧缓存的来源和可信范围。缓存只作为定位线索；从缓存发现但没有独立依据的身份可作为明确标注的历史观察候选，不自动升级正式分类/关系/关闭。

Graph 与 Personal 消费同一 Core 身份/状态解析结果。身份保留先于过滤，历史默认展示仍遵守 ADR-0027 与 full/compact 规则。关系不因执行目录退出而被遗忘；绘制仍要求原有关系证据。任务存在、关系成立和可执行性分别判断。

刷新比较节点/关系变化并记录具体原因：有证据的折叠、显式修订、来源暂不可用等。读取失败不能发表“已无任务”的成功快照；可暂留最后已知展示并明显降级，但清空缓存重建仍必须依靠持久记录，不能以 last-known cache 掩盖缺口。无证据身份不强制进入画布，缺失来源产生有界诊断。

## 7. 回收与恢复

保全单位是最终成果和必要依据，不是完整开发现场。已提交并有保留 ref 的结果、持久验收结论、任务/关系/绑定记录必须可读；关键唯一报告须收进持久位置或有明确非必要判定。已经不承担验收依据的临时截图、过程输出、依赖与缓存可按范围删除，不因其存在就阻塞清理。未知 ignored 文件不能一概当缓存；凭据不进入普通备份。

回收前 fresh preflight 核对身份、无活动执行/写入、无未保全交付、关闭条件、必要记录与恢复方式。写入执行意图，执行后检查目录/registry/branch/记录并写 outcome；失败或超时保持 executing/failed/unknown 的真实结果并对账，不能直接标成功或盲目重试删除。

恢复时保留任务身份和旧绑定历史，选择原会话或新接手会话，恢复/重建隔离环境，读取当前相关权威并刷新 Scope 后执行。继续讨论不自动 reopen；恢复旧目录也不恢复旧写入授权。Agent 判断换会话有收益不等于获得新建会话权限。

## 8. 自动回收与多 Harness 分阶段

未来支持一次项目级授权、规则内自动回收或按数量/空间批量提醒；策略有 revision、可撤销、对象范围和 hold 标记。保留期属于可配置部署参数，沿用已有建议值不等于本轮批准实际删除。策略变更、撤销、环境漂移须在动作前重新检查。自动权限不包含分支、聊天历史、主工作树、发布或跨成员远程执行。

Core 决定资格和记录语义；宿主 adapter 声明实际支持的 status、snapshot、remove、restore/rebind 与动作证据能力。优先宿主支持的回收/恢复方式；裸 Git 删除不能声称产生宿主快照。缺少可靠能力时降级为提醒，不绕过宿主确认。先验证 Codex，Claude/其他 Harness 各自通过相同结果契约后再宣称支持。

日常操作和确认留在原宿主会话；查询通过有界 CLI/API 返回回执摘要与依据，无需打开网页。观测台作为可选只读理解入口。CLI/API 的查询接线也是验收项，现有 receipt 文件不证明它已可用。

## 9. 交付边界

第一阶段包含证据恢复、持久身份/刷新接续、受控 Codex 恢复案例及其后的统一规划接入；不自动回收真实历史工作树。第二阶段在第一阶段通过后，才形成明确策略启用/跨 Harness 执行方案。具体 expected paths、schema bootstrap owner 和执行任务由后续已提交 amendment 定义；本 Draft 不授权产品写入。

## 10. 统一规划接入：让安排真正消费项目状态

通知投递、普通阻塞处置及中央按需读取变化另见[协作体验Draft](quiet-coordination-and-current-context.md)。它消费本节统一事实输入，不扩大本线为完整通知实现或建立另一份状态库。

用户可见结果：Agent能简短解释“复用哪个任务、拆成什么工作、哪些要等待、为什么值得并行”，而不是先写一份看似合理的计划，再让用户发现漏掉已有任务。该入口支持单Agent和协调台，不强制三会话模式或浏览器入口。

### 输入与责任

中央、协调台、Worker共用Graph也在使用的Core结构化事实，不要求打开图或理解SVG。输入按角色任务和动作筛选，不向中央持续推送全部运行状态。

| 角色 | 消费时机和范围 | 产出与边界 |
|---|---|---|
| 产品中央 | 制定/实质修订Plan时，读取相关已有任务、关键依赖、冲突及当前状态摘要 | 决定复用、正式工作包、交付依赖、并行方案、成本限制与允许的局部调整；不常驻监视运行日志 |
| 执行协调台 | 派发/接续时，读取目标任务最新绑定、Scope、依赖结果、资源与相对Plan输入的变化 | 执行前增量复核；情况未变直接落实Plan，不从头重做拆分论证 |
| Worker | 首次/恢复写入及相关依赖变化时，读取本任务要求和必要证据 | 实现方法、调试与验证；可提出发现，不自行扩张正式任务树 |

角色是责任分工而非模型品牌/强度硬约束；单Agent会话可依次承担。输入缺失时仅补查必要范围，不通过重新全读项目或复制旧聊天替代。

### 自主安排与局部调整

自主安排表示在已批准Plan和调整权限内自动推进，不代表协调台独立重做产品规划。例：Plan规定A/B可并行、C等待两者；B临时被冲突占用时，协调台可先运行已就绪A并暂缓B，保留原因，不改变工作包或验收。正式拆分变化、新增依赖决定、范围扩大、超过成本/并发授权均返回中央。

协同开发时以用户当前参与为准，未委托的执行不自动启动；可以局部委托已定义工作包。模式权限必须显式、有范围、可撤销；本轮不实现新模式UI或自动模式切换。

### 任务身份判定

按交付目标与验收边界依次检查：已有任务检索→同目标未完成任务复用→是否只是执行绑定变化→是否存在独立新交付。默认复用未完成任务；反复否定预览不自动拆任务。发现跨模块前置缺陷时，提出独立交付理由和必要依赖，由中央在授权范围内规划；不能连锁新建Worker。

误关闭与新缺陷不同：有依据证明原交付未完成时追加纠正/reopen记录，保持历史；原验收成立而后续出现独立缺陷时创建关联修复建议。歧义保持待澄清，不因缺少绑定直接重复登记。新任务登记与新Worker创建是两种动作，同一Agent可顺序执行多个正式任务；创建仍服从已有用户授权和已提交任务说明。

### 会话选择与上下文成本

先判断任务身份，再选择会话与工作树。程序首先检查授权范围、宿主恢复/绑定能力、隔离及无冲突写入；安全检查不因可能有缓存收益而放宽。通过后，Agent基于有界任务摘要、既有绑定和可用运行元数据比较候选会话的上下文相关性、重新调查/恢复成本及新增会话的并行与合流收益，不为评估复用而读取完整transcript。

同任务连续迭代、紧密相关且顺序执行的工作包优先使用仍有价值的原会话；新任务身份不自动触发新会话。上下文严重过期/混杂、会话异常或宿主无法安全重绑定时允许换会话；同一会话承接新任务必须显式切换绑定与有效范围，不能沿用旧任务写入权。不能为了复用会话把无关交付合并成同一任务。

模型输入缓存、会话上下文和本机Graph/构建缓存是不同对象。新会话不必然全量缓存失效，旧会话也不保证命中；缓存匹配由provider/模型/请求前缀、相关设置及有效期等实际条件决定。Orrery不得根据会话ID推算命中或承诺百分比节省，也不修改宿主隐藏请求前缀或擅自改变模型以追求缓存。

在宿主明确暴露用量时，记录来源、模型/设置、测量范围和可用的缓存读取/写入、普通输入及输出用量；缺字段为Unknown而非零。费用仅在计费口径已知时估算，不能把API价格直接套用订阅额度。比较一次完整交付的读取、推理、恢复、返工和合流成本，不仅最大化缓存命中率；低缓存但短而相关的上下文也可能更经济。

缺乏遥测不阻塞正常工作，采用“安全条件满足后优先相关原会话”的保守策略并说明理由。不发送无意义消息保温，不维持空转模型turn，不为缓存而永久保留无用工作树；缓存效率不是新建任务或自动恢复的授权来源。

### 有界事实采集

- 调用方显式给出当前目标/权威引用、相关任务或模块范围、拟写入范围（未知则明确未定）、现有调度授权和资源限制。无写入范围时可做初步规划，但不得输出已通过的冲突检查。
- Core复用持久身份reader、binding/participation、关系和Scope检查，返回版本化、有界、可分页的相关事实与检查结果。可复用 `control_snapshot.py` 的紧凑投影，但必须补上实际采集接线，不能让Agent自行拼一组未经核对的事实后声称统一检查成功。
- 记录捕获时间、源revision/fingerprint、覆盖范围、相关依赖的必要扩展及缺失/过期来源；分页未读完、来源断线、缺少登记不等同于不存在。目标依赖端点不能因为超出初始筛选范围而被静默省略。
- Graph/Personal和规划入口共用Core事实解析，不从SVG几何或Graph缓存反推任务身份与执行关系。展示分组、历史来源和建议性排序不变成阻塞门。

### 输出与消费

#### 2026-09-07 C/E预览的最小机器可读规划契约

规划仍由作者Plan持有，不建立第二份任务数据库。显式指定的Plan中使用唯一 `<!-- orrery:plan-packages:v1 -->` 标记，其后的一个json围栏承载只读规划注解。Core只解析此标记，不从自由文本、图像、标题或目录猜依赖。无标记为planning-unavailable，错误/重复/超限为degraded；不能因此清空可核对的任务记录或把空依赖当执行就绪。

根对象严格为 `schema_version:1`、`plan_id`、正整数 `revision`、`packages`。每个package严格为 `package_id`、中文 `label`、`line`、`scope_ref`、`depends_on`、`task_ids`；depends_on项严格为 `package_id`、`condition`（`delivery`或`interface-ready`）。ID为有界安全标识；label不含控制字符，scope_ref只允许仓库内docs相对引用。单输入至多8份显式Plan、单文档256KiB、合计64个package/128条依赖、每包8个task_ids；重复ID、未知端点、循环、无效路径/字段失败关闭。接口就绪边仅表达已批准的规划条件，不从任务关闭与否推断接口可用。

规划来源必须读取配置integration_ref所解析的同一exact commit（或调用方显式给定的exact authority commit），同时返回source SHA/path/blob与覆盖范围；不消费未提交Plan。默认没有指定Plan时保持 unavailable，不自动扫整库。预览宿主可用有界环境配置 `ORRERY_PLANNING_INPUTS` 传入分号分隔的相对Plan路径；解析/指纹共用同一Core路径规范，不接收绝对路径或任意Git对象表达式。该选项是预览接线配置，不宣称所有安装项目已默认启用。

新 `planning_context.py` 是有界只读采集入口，复用已有catalog、Graph/participation等必要结构，不新建writer；返回planning注解与实际任务观察分层、source/coverage/diagnostics、read_only=true、execution_capability=false。任务映射仅由task_ids显式表达：同一任务可服务多个工作包，但实际图仍只有一个任务身份；映射不是新任务登记、当前可写Scope或完成证明。实际记录缺失保留unknown和解释，不伪造active节点；本段不批准新的native关系。

Graph页面应直接回答“计划做什么、实际做到哪、哪些记录还缺失”；中文工作包label作为计划默认名称，技术ID/来源默认折叠。计划依赖与实际关系图以切换或清楚分区展示，不能混成一张执行DAG；现有ELK/主题/交互复用，无执行按钮。不以多个新的管理表单代替可读图。Graph与后续Personal消费同一Core结果，不各自推断身份/状态。

2026-09-07预览收口：共享入口以Core `collect_project_planning_context`实际采集并组合为准，Graph provider与Personal active-task边界共同消费；列表、计数、来源版本和持久身份覆盖一致，展示过滤差异明示。v1历史已保存不等于v2登记已完成，不能把后者为0显示成所有任务都未持久保存。迁移/协议统计默认位于技术详情，本轮计划与关联实际任务优先显示。无环境的持久任务仍可查询，但不提供伪造的本机detail/执行入口；多执行位置不能变成多个同一任务身份。正常预览可跟随已提交integration_ref变化，fixed SHA模式只适用于明确的复验场景并标明固定来源，不冒充自动跟随。

采集与展示分离：Core仍拥有事实采集/语义，受管GraphDelivery可缓存其已验证投影供两个页面共享，缓存不变成新权威。HTTP读请求不应重新执行完整图采集；缺快照快速明确返回加载状态，有last-known则携带时间/版本及过期原因。新快照通过校验发布后两处一起换代，不从未验证provider回调取结果，不为了快而静默固定旧数据。这落实既有Shell-first/派生视图边界，不授权新增调度器或绕过安全门。

已有managed Graph刷新路径必须覆盖所选Plan源码SHA及v2 identity-events；不新建模型轮询器。候选预览必须使用独立Graph派生cache命名空间，不能覆盖当前正式观测台的current/last-known cache。该隔离cache可由经过校验的显式预览key选择，仅存派生内容，不迁移任务记录；主服务默认缓存行为不变。来源读取失败显示Unknown/过期，不发表空任务成功结果。无真实v2记录时诚实展示现有v1/live与未登记缺口；fixture验证不能伪装真实历史修复。

规划输入返回相关任务、候选复用绑定、有效前置条件、冲突/Unknown、来源和证据新鲜度。程序不替Agent选择最优拆分，也不授予未存在的用户授权。

Agent据此形成短Plan：任务复用结论、工作包、输入/交付依赖、串行或并行理由、模型/会话/合流成本权衡以及尚待确认项。详细运行清单通过输入引用定位，不复制为Plan长期正文。输入回执证明工具产出了哪些范围的数据，不证明模型精确读取/理解了每个字段。

已核实不存在阻塞条件，与没有取得足够信息，必须分别表达。后者允许继续只读调查和提出条件式安排，但不能将相关工作标成已可执行；无关且独立的已授权工作不必一律等待。

### 派发前复核

在实际派发或恢复产品写入之前，再核对任务绑定/已有任务、authority revision、目标HEAD、Scope/写入冲突、依赖结果及授权/资源限制。变化时重算受影响部分，不持续全项目轮询。沿用现有 `reference-notice` / scope检查边界，明确集成代码需要覆盖的宿主入口；未接入的工具调用仍是能力缺口，不能声称宿主级强制执行。

### 范围

本轮仅完成相关事实采集→有界规划输入→Agent安排依据→执行前复核的最小闭环。持久记录与reader稳定之后实施；不增加自动调度器、后台唤醒、模型优化器、全局依赖推断、角色化AGENTS重写或新Graph绘图层。
