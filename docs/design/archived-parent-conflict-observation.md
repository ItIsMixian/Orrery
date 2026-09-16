# 封存父执行环境的只读冲突观察

Status: Approved — maintainer accepted the evidence boundary and requested implementation
Date: 2026-09-15
Decision: [ADR-0057](../decisions/0057-archived-parent-conflict-observation.md)

## 用户体验

以前：父执行环境已回收，仍要求它的当前session，导致无关任务一起停住。

建议：程序核对“这是哪个父任务、当时哪个版本、证据是否完整一致”，再检查现存工作树真正会触碰的文件。证据够则继续原有冲突判断；不够就明确指出缺项。不是无条件放行，更不是复活父任务。

## 适用边界

沿E现有同项目、Personal、本机、唯一primary、真实identity一致、仅integration前进的限定。当前执行者自己的准入不使用这个例外。父项当前环境确实缺失时才进入封存分支；存在但dirty/stale/不支持时不能冒充缺失。

该分支只证明冲突观察需要的历史父身份/版本，不证明当前父任务可用、已验收、已收尾或无消费者。源session和participation仍保留原stale/Unknown事实，另给专用observation证据，不能传给通用权限消费者。

## 必须同时满足的证据

1. **现存工作可测。** peer session通过原严格校验；显式lineage为current，父ID、task_base_oid、validated_head非空；validated_head匹配真实HEAD。全部expected、committed、staged、unstaged、untracked与独占声明仍交原collector。
2. **不是猜出的父身份。** 当前同项目登记中找不到该父执行环境，且查询完整成功。以支持的保全记录交叉核父身份/版本；若没有该新式保全，旧格式仅接受严格reader验证的完整、唯一参与事件链，末记录为retired或consumed且claims released，明确同一父workstream ID、工作树身份及HEAD，HEAD须与源task_base精确一致。只保留末条摘录、断链、多个匹配、不同基点、身份复用不明均拒绝。若保全与参与链同时存在，不能择一绕过矛盾。
3. **代码关系确实成立。** 同仓库可解析基点和源HEAD，基点为源HEAD祖先；旧整合OID到当前整合OID为快进，ref再次读取一致。祖先检查只佐证版本关系，不能单独证明身份。
4. **没有遗漏当前工作。** 所有当前枚举工作树仍走原检查。发现父ID的活跃/重新绑定记录、更新记录撤销原结论、与封存版本冲突或无法核实绑定范围时拒绝此例外，回原检查或明确Unknown。不得因为“retired”标签忽略其它实际写入者。

首次只覆盖一个显式父项，不递归猜多层谱系；环、自指、未知谱系、查询超界、损坏和读取失败均Unknown。采集前后检查证据版本和真实身份，变化则丢弃本次观察；不宣称具有跨所有工作树的原子快照。

## 接口和数据约束

只复用受支持的本机保全/参与reader和Git对象核验。若既有reader不能证明所需字段，明确缺口，不拼接调用者自报“已封存”。不写父session、事件、授权、关系、反馈或close；不启动服务、迁移全库或新建执行环境。

保留诊断：缺当前父session、采用的封存记录引用、核实基点、用途为peer-conflict-observation-only、execution_authority=false。这些引用不是新的active/confirmed关系。

## 验证与实施前置

- 正例：父环境确实消失、完整封存证据与基点一致；peer路径仍全部进入冲突比较。
- 拒绝：只有单侧父引用/Git祖先、链损坏/多链/冲突、父HEAD不符、未释放、当前父重新出现、其它活跃绑定未核、对象缺失、环、多层或读取竞争。
- 安全：真实重叠仍Direct/L3；源自身stale仍不可执行；原父记录不改；不生成confirmed关系、close或消费者完整性。
- 先纯测试，再一个有界临时原生案例；最后只读核真实07a8。不能为让该案例通过改写真实历史。

维护者已确认具体边界并要求实施；执行范围见原E Plan本次修订。准入仍必须独立通过，不以本Design接受或候选实现自放行。
