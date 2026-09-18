# 原包接续：验收责任与多包只读来源

Status: Approved implementation preparation; exact resources frozen before product writes
Date: 2026-09-16
Decisions: [ADR-0060](../../decisions/0060-explicit-multi-package-read-sources.md)、[ADR-0061](../../decisions/0061-explicit-acceptance-responsibility-and-closeout.md)
Validation: [Pending](../../validation/2026-09-16-acceptance-and-read-source-contracts.md)

已核双方蓝图并冻结[实现契约](../../design/acceptance-and-read-source-contracts.md)。下一前置为中央六资源bootstrap及以下exact路径原生准入，完成前不写产品。

### 精确产品写入归属（资源提交后生效）

2026-09-17最终接线补充：独立migration_applicability与consumer跨registry验证由原6178在既有operation_consumer_sources.py完成（不是可省略项）；不得只让close成功而Graph始终历史。原Graph在原task_operation_projection.py/workstream_experience.py及既定三测试文件中消费该Core证明、展示中央/Solo/代录来源，原cache路径仅必要兼容；使用原独立Graph Validation。接口严格按Design冻结，先Core能力可用再整体联调，不自行造适用证明。两Worker先核齐各自完整Scope，避免再次逐文件追加；中央实际迁移必须最后复核当前registry/输入blob，未配置新授权前不生产写入。

2026-09-17 ADR0062接续：原K3/Q4/C包不另建任务。先固定中央/Solo权限来源、旧binding目标、技术输入与显式任务审阅要求迁移的完整字段及正负例；不得只补Scope比较。原6178准备及后续实施在原Core五路径local_operation_adapter.py、operation_context.py、operation_source_evidence.py、task_operations.py、acceptance_responsibility.py与CLI operations.py；允许必要同包read_subscription.py/operation_consumer_sources.py兼容修正，原Graph呈现仍归原owner。验证覆盖tests/test_local_operation_adapter.py、test_operation_source_evidence.py、test_task_operations.py、test_acceptance_responsibility.py、test_acceptance_read_source_local.py及本Validation；一次核完整写集，不再逐测试文件拆授权。原生review.py、collaboration.py、旧事件/feedback schema及writer不改，不放宽源码/合并/发布门。

中央独占现有task-operation-authorization-v2.json/task-operation-source-v2.json及必要task-operation-v2.json资源、test_acceptance_read_resource_schemas.py与CI映射；精确shape另经蓝图冻结提交后Worker才消费。本段先授权准备，不允许资源未冻结时开始产品写入。必须验证当前Scope80对旧64目标的真实历史路径、中央与Solo正例、普通Worker自验拒绝、明确人工范围不跳过、新增技术输入不改旧requirements、旧拒绝/撤销/CAS/重放拒绝；复核按今天记，不倒写。真实写入仍需独立作者批次，原Q4订阅和历史先保全。

原6178独占Core前缀packages/project-orrery-core/src/project_orrery_core/下read_subscription.py、local_operation_adapter.py、operation_context.py、operation_source_evidence.py、task_operations.py、operation_consumer_sources.py，以及新增acceptance_responsibility.py、read_source_collection.py、read_authority_continuation.py；CLI仅packages/project-orrery-cli/src/project_orrery_cli/operations.py。验证独占tests/test_acceptance_responsibility.py、tests/test_read_source_collection.py、tests/test_read_authority_continuation.py、tests/test_acceptance_read_source_local.py及本同名Validation。不得改collaboration.py/schema.py/旧feedback或原生review writer。

原Graph独占Observatory前缀packages/project-orrery-observatory/src/project_orrery_observatory/下task_operation_projection.py、workstream_graph_cache.py、workstream_experience.py；如实际启动需要显式collection_id参数，则root/template scripts/docsite/serve_orrery.py二路径包含在本完整交付内，不增新端点。测试为tests/test_task_operation_projection.py、tests/test_graph_operation_http.py、tests/test_unified_observatory.py、tests/test_workstream_relation_graph_observatory.py；证据独占docs/validation/2026-09-16-graph-multi-source-closeout.md。

中央唯一bootstrap Design列明六个新schema文件，随后核兼容/引用并提交exact资源SHA供两方消费，不更改旧strict枚举。Graph的product接线须以已冻结Core API为输入，可先纯适配/夹具但不编造权限正例；真实串联在后端候选审阅后进行。测试路由、State/global入口和独立作者真实启用批次由中央维护。

中央资源结构验证写面另含tests/test_acceptance_read_resource_schemas.py及其CI映射，仅静态结构/新旧兼容拒绝，不冒充签名/CAS权限语义测试；后端负责实际语义拒绝与真实来源验证。

## 完整结果

### 2026-09-18 已确认预览的单一顶部状态纠偏

维护者明确拒绝卡片顶部拼接运行/交付/验收多个状态，并要求本会话自行完成，不再委派。中央直接修正集成后的展示偏差：仅workstream_experience.py的顶部展示及test_workstream_relation_graph_observatory.py相关检查；保留既有颜色和内部事实，卡片顶部从现有显示状态取一个短标签，完整多轴信息留详情，不改变验收/运行推断、不新建ADR/工作包。不运行浏览器自动化（沿用户限制），以纯JS行为检查及真实HTTP页面代码核对，不能声称已做浏览器视觉验收。

### 2026-09-18 真实Q4已关闭后的默认单源发布饥饿修复

Q4已真实policy8/technical9/close10，原订阅读回有效；8765底图ready而连续HTTP因operation-source-busy退回空记录。原Graph只读核实后台refresh长持_read_gate、HTTP排队1秒/总3秒；后台/proof入口重复经过完整query和currentness。PID高CPU仅证明忙运算，尚无具体Core阶段耗时结论，不称死锁。此为当前记录到页面结果的缺口，不是新增协作流程/验收机制。

原Graph仅在task_operation_projection.py及必要workstream_graph_cache.py、tests/test_task_operation_projection.py、tests/test_graph_operation_http.py与原Graph Validation修默认单源发布接线。先用受控并发/时钟复现后台长读压住HTTP；长验证与发布结果获取解耦、隔离候选原子发布，同一目标的未变化proof避免重复完整准备。保留每请求Core当前性否决、source/epoch/cursor/target一致性、撤销/停用/短租约/未完成操作拒绝；不得以旧ready或TTL代替核实，不跳过检查，不靠延长超时凑通过，不新增无界线程/任务或主动通知。

既有模块和输出契约不变。若只靠Observatory无法实现有界新鲜读，先返回具体Core调用耗时/重复点与必要精确路径，再由中央补原范围接线，不自行改变Core信任规则。验证按纯并发反例→少量真实只读已完成Q4→实际HTTP/页面模型顺序；不得重放真实验收、close或改变旧订阅。独立审阅/整合由中央负责，真实8765只用可见命令行窗口。

### 2026-09-17 实际补登前参与历史容量兼容修正

真实Q4 prepare在任何context/source/操作事件写入前拒绝：24个参与链目录加256个子条目共280，超过adapter旧256枚举预算；cursor7、旧订阅rev3保持。本段属于原准确补登结果的适配兼容修复，不新增包/权限/ADR，不清理历史或绕过Unknown。原6178仅改local_operation_adapter.py、tests/test_local_operation_adapter.py及本Plan原Validation，沿既定路径准入。

将参与目录总枚举上限从256明确调整为512（目录和文件共同计数），相应derived coordination ref上限仍按2+总条目+5*(32+1)推导。32 linked上限、最终合并inventory的512硬上限、单文件/签名输入字节上限、受控路径/重解析点/当前性与冲突门均保持；不能承诺32成员与512参与条目的所有组合都可签发，超最终union仍须拒绝。完整读取不截断、不只读最新事件，不扩大原grant。现有旧输入快照继续按其冻结清单校验。

纯定向覆盖真实280布局成功、512/513枚举边界、实际派生ref、最终inventory超512仍拒绝以及旧固定/冲突输入保留。先纯复现旧280失败，再最终通过；不重跑六分钟历史验收链或扩大矩阵。修复独立审阅/集成后重新核执行者实际Scope，中央仅按新Scope更新本批作者授权；已有grant/幂等请求与失败记录保留，旧bind/delivery不得重放。

修复原K3/Q4/C收尾链：原Q4合法订阅保全，其它原包独立授权后可组合展示；每范围按原Plan指定技术/用户/双重验收，真实证据齐全后正式close，历史和消费者门保留。实际HTTP验证记录→状态→执行/历史视图变化，而不只fixture或颜色。正式旧接受不重问，未验收质量门不凭“基本验过”跳过。

不新增工作包/会话/通知平台，不重建已有单包流程，不实现L2持续批准草案，不公开发布或自动删工作树。

## 两路准备与唯一写入分工

先复用原6178给出两篇已接受决定所需的精确字段、签名来源、旧格式兼容及Core/CLI接口补丁蓝图；原Graph owner并行核组合投影、每源证明/游标及consumer判断的具体消费接口。只读准备阶段不刷新native、运行全矩阵或写产品。

后端拟用既有scope内的read_subscription、local_operation_adapter、operation_context、operation_source_evidence、task_operations、operation_consumer_sources及CLI operations；Graph拟用task_operation_projection/workstream_graph_cache及必要root/template启动接线。此为资源识别清单，不是整个目录写权。中央收到准确契约后将本Plan补为排他的exact写集/资源版本和focused测试，提交新资源并安排正常准入；同CLI和Core writer只有原6178，Graph不并写。schema资源仍由中央bootstrap，不能Worker顺手改strict schema。

准备须一次解决：命名订阅/签名集合与原Q4默认路径兼容；新增review policy白名单时锚点改变对旧订阅的影响及显式保全过程；集合配置不授新权；共同前缀与partial；验收责任由作者绑定到版本/范围，旧数据不自动技术通过；受支持技术证据和真人反馈分别留源；close必须完整当前范围达成、冲突/撤销拒绝，不用cancelled绕门。

先登记已有DOC-DEMO/Graph历史接受时仍需完整原包范围、实际记录执行身份、合格技术验证输入和独立作者授权。质量检查是交付的门，不另外拆成需要第二次用户接受的产品；具体原成果映射复用live-acceptance-closeout准备，不回到全库审计。

## 必须证明的切片

### 2026-09-16 既有收尾测试兼容补充

同日真实启用核查确认continuation缺公共材料检查/anchor CAS。按Design第4节补充，在原6178已声明的read_authority_continuation.py、CLI operations.py及test_read_authority_continuation.py/test_acceptance_read_source_local.py内补齐；不新增写面/ADR/工作包。保留Graph正在执行的6a90接口，不改集合API或并写Observatory。测试覆盖只读材料检查零写入、批准/receipt缺失拒绝、旧新目标/作者/来源漂移、撤销、重复与不确定结果；原隔离保全正例改走公共入口。Graph运行期间不重复准入扫描或改其登记，等自然稳定窗口后原owner正常准入。实际生产启用仍须中央独立作者批次。

作为已批准验收责任变更的必要测试维护，原6178写面追加`tests/test_task_operations.py`，仅迁移依赖隐式completed-close的旧测试夹具/断言到显式责任及证据，或明确验证旧历史只读回放。保持原单/多Agent、幂等、负反馈、重开、无Git等原断言；不删测试、不放宽产品授权，不改旧strict schema或真实记录。中央已在d20dc2b复现原single_and_multi_agent_chain用例被新显式责任门拒绝；新增81项通过不覆盖此旧正例迁移。此为原完整结果内验证补齐，不新增ADR/工作包；正常追加Scope后实施，结果仍写本Validation。

1. Q4旧记录/订阅选择和权限不被替换；C/DOC-DEMO独立合法源接入，精确来源可追踪。
2. 一源撤销/禁用/过期只降级对应源，集合不假complete；不同cursor不能制造全局一致性或无消费者结论。
3. 明确技术范围可由授权中央证据完成，不伪写用户反馈；明确人工范围缺接受仍拒绝close，混合逐项核。
4. 旧反馈与新版本/局部范围不串用；失败、CAS、恢复、重复操作幂等，原历史不丢。
5. 正式写入后原服务读取对应变化，已收尾进入历史/按消费者留锚点，不靠手填作者状态展示成功。

纯规则和少量隔离真实链分层验证，不重跑全suite；真实数据启用另以本Plan对应精确作者批次执行，失败不盲重试。只有达到上述实际结果才称本轮接线完成。
