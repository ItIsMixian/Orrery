# 版本化交付条件：只读规范与接线边界

Status: Approved — 2026-09-07；实现/来源恢复/生产接线按Plan逐段授权

Decision: [ADR-0043](../decisions/0043-versioned-delivery-conditions-and-stage-readiness.md)

## 现有依据与选择

已定向读取capture的relation_gate_eligibility：当前消费端按required_for筛选，生产session必须current且integrated/closed才满足。原identity v2 delivery-referenced已有kind/result/reference/head_oid和事件链版本。第一段新增独立只读条件契约而非capture-v3事件格式，避免把既有capture writer、schema常量与真实执行门卷入本次改造。它不是新事实存储；未来由原来源组成输入，旧v1/v2字节不改。

## 最小规范

输入为带schema_version=1、明确contract_type的有界对象，含需求、显式AND组和已解析证据观察。具体JSON键由唯一实现者在这些约束下固定并附fixture；接口返回结构需冻结给后续reader。每个对象拒绝未知字段、重复键/ID、非法引用/版本及无界集合；不访问网络、不读取任意路径、不执行Git，不自动保存输入。

- 需求：稳定requirement_id及revision；producer/consumer workstream_id；consumer scope的版本引用；required_for沿用implementation/validation/integration/release，另有范围内明确checkpoint标识（例如Phase A/Phase B，不能据名称排序）；required delivery的版本、范围引用、kind与所需result；不可变source authority commit/path/clause；确认依据引用或明确尚未确认。
- 证据：指向具体requirement revision与producer交付版本/范围、kind/result；事件ID/revision/hash或不可变文档commit/path/条款引用；来源类别、证据有效性及相关被核对版本。original occurred_at允许Unknown，recorded_at为本次真实记录时间；两者不可互相代替。只有结构完整不证明来源真实，必须保留输入的来源解析状态。
- AND组：显式列出非空、不重复的成员requirement_id；成员必须共享consumer、消费scope版本、required_for和checkpoint。只有operator=all；未知成员、跨阶段和不完整覆盖拒绝或明确无效，不自动拼组。
- 结果：逐项satisfied/unsatisfied/unknown/stale/conflicting及原因、引用，分组列出各类成员与complete_coverage。unknown/stale/conflicting不视为满足；互相矛盾的同版证据不按时间选赢家，重复同一证据幂等。成员都满足且覆盖完整才可表示all-satisfied；这只是输入条件，不是execute权限。
- 独立轴：relation proposal/approval及其有效版本与条件状态同时返回；提议关系不能被评估结果升级为当前已确认阻塞。运行active/paused与验收/closed不由此计算。

每个输入最多128需求、64组、256条观察；文本/引用有明确长度上限。消费者scope版本、生产交付版本、需求revision不一致不匹配为满足；被撤销或过期的确认/引用不能继续作为现行依据。无可解析证据返回Unknown；没有独立负面证据不能因missing返回unsatisfied。原v2只有required_for且无交付需求时保留legacy-unspecified，不能改成新条件或清空原关系。

## 实施分层

### 2026-09-08 真实来源适配与完整页面切片

纯函数候选已交付，下一段从committed Plan里的独立`<!-- orrery:delivery-conditions:v1 -->`标记读取已有v1条件结构，旧Plan package标记及strict字段原样保留。来源集合继续显式配置，默认复用ORRERY_PLANNING_INPUTS的同一次blob读取；无标记是未覆盖，不清空可读身份。重复专用标记/损坏输入明确拒绝；不兼容字段返回覆盖诊断，不能静默把未识别记录当无依赖。

首个实际映射为[历史需求输入](../implementation/plans/2026-09-08-recovered-delivery-conditions.md)，两条真实链、四条件；这是owner解释既有作者条款，非native confirmation。input.source_authority和observation git引用必须解析到限定repo相对docs路径及exact commit blob，校验SHA256、条款定位和delivery commit存在；限定8个Plan、16个额外唯一引用、每blob1MiB，总8MiB，同次读取去重，不执行历史全扫描、网络或任意路径。预算不足保留Unknown/覆盖不足。

源解析只证明引用字节/版本定位成功，不证明作者声称的历史测试重新通过。保留raw authored observation及独立resolution元数据，缺少独立现行工具证据时不得把source_class/确认/当前freshness升级。Graph可以显示“原文记录已交付（固定版本）”，但当前条件结果仍Unknown；不要为了做出绿色AND强填resolved/current。pure evaluator的caller-supplied声明保持，adapter另列真实source resolution范围，不修改纯函数证明强度。

对已存在catalog v2 delivery/validation引用，只在同一生产身份、交付版本、范围和消费者requirement版本确有精确匹配且来源有效性可证时构造resolved观察；现有结构缺scope绑定/证据资格则明确缺口，不猜匹配。native confirmation继续从原capture来源解释，不由Plan或新marker自动accept。旧观察与新证据矛盾保留，不按到达顺序覆盖。

页面继续单一身份、统一执行/历史上下文：执行中源任务可引用旧固定版本交付，卡片/端口不得把当前HEAD冒充旧accepted fe75fc2；同一对任务的不同消费阶段应有分别可读的端口/标签。显式同stage组可画AND，但提议/覆盖不完整必须标“已知输入汇合，未证明完整就绪”；不生成实际执行许可。原source/series关系留历史，不混成阻塞。可将历史输入作为一跳上下文显示，不复制任务ID；无映射真实端点保持诊断，不造节点。

W8.1/G2→W8.3与W7.4→W7.5是首段必须实际可读的例子，renderer不得硬编码这些ID。来源详情能到准确条款/版本、缺口可解释，未知也必须比孤立卡片提供更多信息。全局覆盖保留其它已配置Plan/未映射工作包，不以两条链宣称全项目已补全。真实native关系补录、默认关系批准、全局Plan注册与旧执行门替换仍需自己的安全闭环，不能借本marker写入真实记录。

第一段仅strict schema与纯只读validator/evaluator、legacy兼容表示、隔离fixture。输出必须标明caller-supplied/未独立解析来源、read_only以及无执行权；不允许把这层测试输入当实项目当前状态。

第二段由原planning_context/关系reader适配器解析committed作者引用和现有交付事件，绑定来源版本与freshness；将计划要求、历史依赖、当前有效条件、未映射工作分别输出。要求与观察仍存在原来源，不重复建可编辑状态文件。真实补录通过受支持原入口，先目标增量保全与预演，批准规则不变。此段exact来源/文件和可恢复链条需单独Plan修订，不能靠第一段API完成声明跳过。

第三段Graph消费同源条件，显示有依据的阶段门/AND/局部等待和相关历史锚点；在首条真实跨任务链完成后才交用户体验。W7.4→W7.5必须保留fe75fc2历史交付及Phase A/B的不同限制，不能从组织predecessor生成执行依赖。W3阶段来源冲突不由新评估器自动修正。

## 验证边界

隔离fixture检查同交付不同消费者阶段、版本漂移、部分满足+未知、组覆盖、跨阶段拒绝、重复与矛盾证据、撤销、legacy缺条件、补录时间和严格输入边界。之后另测真实来源解析、共享版本、UI及执行门未变化。纯函数PASS不代表历史已恢复或真实页面已接线。
