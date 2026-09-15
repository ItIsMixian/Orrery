# 正式部分交付前：当前绑定与历史版本分离

Status: Approved bounded follow-through of existing version-bound Graph scope

## 2026-09-15 后继：未变包跨登记版本的交付显示

当前实际服务generation71已消费registry9；Q4真实delivery仍绑定registry7，remaining_scope=[]。中央已只读核对Q4登记项完全相同，scope_ref指向的Plan blob也相同；但_binding_role把所有较旧登记版本归historical，导致当前摘要Unknown。新增其它工作包不应导致未变包重新开发，也不能以此放宽写权限／验收／消费者判断。

先由原Graph执行会话作有界只读准备：以当前整合源核实Plan内容证明与登记条目／关联／输入证明缺口，给出可验证的最小实现边界和具体受影响测试。原工作树保留，不先更新所有peer、不调用真实grant、bind、delivery或反馈，不改产品、服务或Scope。此准备不是最终修复交付；只在原会话给一份结果，由中央读取，不向其它会话转发进度。

修复目标：现行唯一有效当前绑定仍优先；无当前绑定时，只有真实同项目回执、未变包范围／映射／相关输入及当前有效内容证明共同成立，才能显示原版本交付，并明确来源版本。历史完整保留；多候选、缺证据、未来版本或相关实际变化保持Unknown。不得仅比较版本号／时间戳，不能改原事件，不能把此交付显示等价性当验收沿用、新执行授权、消费者完备或收拢资格。

须先确认现有可信证明是否足够。若需增加服务后台或Core只读证明接口，中央在本段收录精确文件／owner后才允许产品写入；不要为凑原三路径把未核实caller字段当证明。日常HTTP读取仍不得引入Git／模型调用，不增数据库／授权类型。

Pending验证至少覆盖：只新增无关工作包时原交付保持可解释；修改本包Plan、task映射、依赖／相关输入时拒绝沿用；缺证明／来源失效／多候选／未来版本拒绝；原验收与close不晋升；事件数组顺序无关；旧历史不丢。暂不浏览器自动测试、不重启真实服务、不运行长Git矩阵。

以下为此前已交付选择规则，新增目标不能倒写为旧版本已支持。

维护者要求继续做到真实交付引起图变化。当前Q4仅绑定试接入时required_scopes只有一个，输入集为空；不能冒充全Q4完成。后续须由中央明确已交/未交范围、实际验证输入并发布新登记版本与精确grant，再登记部分交付；旧bind不可改写。此为既有Q4范围细化和版本记录，不新增任务身份或新权限类型，不代人验收。

已核Graph attach_operation_records按plan_id/package_id汇总所有历史绑定数，任何多份都会使当前卡片Unknown，即使只有一个符合当前registry revision且另一个是可验证旧版本。原Graph复用原恢复树/分支/模型，在原task_operation_projection.py、tests/test_graph_operation_http.py、docs/validation/2026-09-08-graph-operation-pipeline.md三路径修复：先保留所有operation_records/历史，再按当前已提交registry revision、明确task映射、plan path/anchor/内容证明及来源ready选择唯一当前候选。已核较旧registry版本仅作历史，不覆盖当前summary；同当前版本多绑定、未来版本、缺必要证据/来源过期、真实验收冲突仍Unknown。不得按最新时间戳/数组顺序/最大Scope擅选，不能把历史read当当前写授权。

只改变当前进度选择与历史层次，不改Core writer/schema、consumer完整性或收拢门、不删除旧关系，不开启真实grant/服务/模型/长期订阅。旧版本与当前顺序置换应同结果；纯测试覆盖旧+唯一当前、两份当前、未来/缺证据、全部旧、真实作者冲突/过期，旧历史保持。沿现有禁止浏览器/UI/几何测试，只纯输入断言，不重跑HTTP500子进程矩阵。

代码基线581fb466ada9763adeff4920d631ba974aa700e6，任务说明取独立author本提交；原expected已含三路径则不重登记范围，按必要正常currentness准入，不叫全体旧任务开工。中央在该修复与新范围登记成套就绪前不发布交付事件，不以绿卡当验证。候选先审阅/测试后整合，当前服务数据不被测试操作修改。
