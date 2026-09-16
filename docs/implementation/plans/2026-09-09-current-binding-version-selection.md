# 正式部分交付前：当前绑定与历史版本分离

Status: Approved bounded follow-through of existing version-bound Graph scope

## 2026-09-16：修复收口记录引起的图状态回退

维护者要求先修图，再实施已确认E/Q3最小接线。实际generation86显示Q4当前证明unknown，原因是共享debt-closeout Plan新增纯调度段导致整文件blob改变；Q4包段未变，cursor7交付未丢。同时C→D/E/Q4/K6等输入观察仍为unknown，已有可消费组件也留着recorded-unavailable。

中央先将纯调度段移至2026-09-16-existing-package-closeout.md，保留全部安排和历史；核共享debt-closeout工作内容与原fe5f480绑定版本diff为空。今后非范围的收口说明不追加到该绑定范围文件，不为此重绑/重复delivery。不能直接忽略共享规范正文或凭标题猜包外文字无关；本次不做通用章节语义推断。

中央按已核组件证据对齐输入可用性观察，并补SKILL原有Q4依赖的明确观察；输入身份、消费者/生产者、分组要求和已有证据引用不改。实际Q3宿主投递、Q5整体验收仍不可用。只更新author-recorded，不伪造正式输入就绪或验收/close。

原Graph owner产品精确三路径：operation_consumer_sources.py（现有Core目录）、tests/test_task_operation_projection.py、docs/validation/2026-09-08-graph-operation-pipeline.md。只修delivery equivalence把观测值更新误当范围变更：输入分组比较区分`observation`与输入定义，仅可用性观测变化不撤销旧交付显示；当前输入闸门仍按当前观测独立显示，等价证明不证明输入ready。包映射、依赖、输入ID/成员/生产者/分组规则、证据引用与内容均继续严格比较；不忽略整组差异、负反馈、Plan变更或缺证据。普通query Git0/无新权限不变。

先纯回归证明仅观测变化仍可沿用、真实输入定义/证据/Plan变化仍拒绝、当前负反馈/验收/收尾不提升。复用现有原生证据，不默认重跑矩阵；确需代表案例按原500单项上限。源码先正常准入，中央受托处理原范围正常L2，不确认Unknown/Direct/L3。候选经审阅整合后中央唯一受控服务更新与实际读回，不改正式事件或source grant。此修复完成再续E/Q3，不扩大任务数。

## 2026-09-15 后继：未变包跨登记版本的交付显示

当前实际服务generation71已消费registry9；Q4真实delivery仍绑定registry7，remaining_scope=[]。中央已只读核对Q4登记项完全相同，scope_ref指向的Plan blob也相同；但_binding_role把所有较旧登记版本归historical，导致当前摘要Unknown。新增其它工作包不应导致未变包重新开发，也不能以此放宽写权限／验收／消费者判断。

先由原Graph执行会话作有界只读准备：以当前整合源核实Plan内容证明与登记条目／关联／输入证明缺口，给出可验证的最小实现边界和具体受影响测试。原工作树保留，不先更新所有peer、不调用真实grant、bind、delivery或反馈，不改产品、服务或Scope。此准备不是最终修复交付；只在原会话给一份结果，由中央读取，不向其它会话转发进度。

修复目标：现行唯一有效当前绑定仍优先；无当前绑定时，只有真实同项目回执、未变包范围／映射／相关输入及当前有效内容证明共同成立，才能显示原版本交付，并明确来源版本。历史完整保留；多候选、缺证据、未来版本或相关实际变化保持Unknown。不得仅比较版本号／时间戳，不能改原事件，不能把此交付显示等价性当验收沿用、新执行授权、消费者完备或收拢资格。

须先确认现有可信证明是否足够。若需增加服务后台或Core只读证明接口，中央在本段收录精确文件／owner后才允许产品写入；不要为凑原三路径把未核实caller字段当证明。日常HTTP读取仍不得引入Git／模型调用，不增数据库／授权类型。

Pending验证至少覆盖：只新增无关工作包时原交付保持可解释；修改本包Plan、task映射、依赖／相关输入时拒绝沿用；缺证明／来源失效／多候选／未来版本拒绝；原验收与close不晋升；事件数组顺序无关；旧历史不丢。暂不浏览器自动测试、不重启真实服务、不运行长Git矩阵。

以下为此前已交付选择规则，新增目标不能倒写为旧版本已支持。

### 2026-09-15 只读准备后的精确实施安排

原Graph只读准备已完成，未写产品。已核Q4旧／新登记项、主Plan blob、输入组及四份输入证据blob均一致；现有Core证明仅覆盖Plan，不能只放宽前端版本比较。原Graph作为本次唯一实现owner承接以下五路径：

1. `packages/project-orrery-core/src/project_orrery_core/operation_consumer_sources.py`
2. `packages/project-orrery-observatory/src/project_orrery_observatory/task_operation_projection.py`
3. `tests/test_task_operation_projection.py`
4. `tests/test_graph_operation_http.py`
5. `docs/validation/2026-09-08-graph-operation-pipeline.md`

前置转交：原6178当前声明了第2–4项，先仅对这三个已交付且无dirty成果的精确路径，通过正常本机Scope缩减入口释放；保留其其它expected、代码、分支、claims角色和历史。正常currentness检查可报告阻塞，不重建session、不私写、不自动确认Unknown／Direct／L3，不循环维护全体peer。转交结果由中央读取，不跨会话发进度。原Graph在释放真实成功、完成最新代码基线接续及正常Scope准入前不得写新增路径；发生其它阻塞给出具体条件，不能绕过。

Core以真实同项目已完成bind回执、受控来源配置和精确提交对象建立有界证明，核旧／新单包登记、task映射、scope_ref、依赖、相关输入组及证据文件内容；重复／缺失／未知来源拒绝。复用现有后台准备、版本失效、游标与乱序保护；查询／HTTP路径Git0、模型0，不接受caller自报相同，不增加权限类型或线程。若现有接口无法在五路径内保守实现，先给具体缺口，不私扩写面。

Graph只在无唯一有效当前绑定时，允许唯一且完整证明的历史交付供当前显示，并明确原登记版本和只读沿用依据。记录原版本、事件、验收、close不改；跨版本的原验收／消费者完备／收拢资格不被提升。真实当前绑定仍优先，多候选／未来／过期／有变化保持Unknown。没有可信等价证明的旧测试行为保持不变。

先纯规则/失效测试；若必须原生测试，只在临时项目做最小代表单项，子进程最多500且串行，不跑全矩阵或复现已知内存问题。遵守既有UI自动测试禁令；本阶段不重启真实服务、不签发新真实grant、不写交付/反馈/close。交完整候选与证据后由中央审阅，再处理实际部署授权与读回，不能把本阶段测试称用户页面已修好。

维护者要求继续做到真实交付引起图变化。当前Q4仅绑定试接入时required_scopes只有一个，输入集为空；不能冒充全Q4完成。后续须由中央明确已交/未交范围、实际验证输入并发布新登记版本与精确grant，再登记部分交付；旧bind不可改写。此为既有Q4范围细化和版本记录，不新增任务身份或新权限类型，不代人验收。

已核Graph attach_operation_records按plan_id/package_id汇总所有历史绑定数，任何多份都会使当前卡片Unknown，即使只有一个符合当前registry revision且另一个是可验证旧版本。原Graph复用原恢复树/分支/模型，在原task_operation_projection.py、tests/test_graph_operation_http.py、docs/validation/2026-09-08-graph-operation-pipeline.md三路径修复：先保留所有operation_records/历史，再按当前已提交registry revision、明确task映射、plan path/anchor/内容证明及来源ready选择唯一当前候选。已核较旧registry版本仅作历史，不覆盖当前summary；同当前版本多绑定、未来版本、缺必要证据/来源过期、真实验收冲突仍Unknown。不得按最新时间戳/数组顺序/最大Scope擅选，不能把历史read当当前写授权。

只改变当前进度选择与历史层次，不改Core writer/schema、consumer完整性或收拢门、不删除旧关系，不开启真实grant/服务/模型/长期订阅。旧版本与当前顺序置换应同结果；纯测试覆盖旧+唯一当前、两份当前、未来/缺证据、全部旧、真实作者冲突/过期，旧历史保持。沿现有禁止浏览器/UI/几何测试，只纯输入断言，不重跑HTTP500子进程矩阵。

代码基线581fb466ada9763adeff4920d631ba974aa700e6，任务说明取独立author本提交；原expected已含三路径则不重登记范围，按必要正常currentness准入，不叫全体旧任务开工。中央在该修复与新范围登记成套就绪前不发布交付事件，不以绿卡当验证。候选先审阅/测试后整合，当前服务数据不被测试操作修改。
