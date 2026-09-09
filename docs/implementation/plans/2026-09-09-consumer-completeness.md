# 消费者完整性只读核验实施

Status: Approved implementation under ADR-0054

Date: 2026-09-09

Design: [消费者范围核验](../../design/consumer-completeness.md)

完整结果：实际已提交域/现有registry/input/各Plan声明→opaque prepare→同项目真实Local read context/query→current present/none/unknown，来源/操作版本可追溯、失效恢复与Git0。不是仅纯JSON构造器或默认complete；未知旧项目行为保留。

## 原Graph owner顺序接续

原Graph/UI后续已交付，继续由原W7.4 owner在D:/coding warehouse/project-orrery-recovery/w7-4-20260908的原分支实施该Graph消费者来源依赖；不新建会话、任务身份或执行树。离线Worker已完成退出，并行不超过维护者允许的3名；本段与原6178的D/E十一写入路径无交集，重Git测试由协调台串行，不启动模型/服务或真实记录。

中央先提交Design、Plan/Pending并bootstrap两个严格注解资源consumer-domain-v1.json、consumer-input-coverage-v1.json，资源只读。产品写集仅Core新增operation_consumer_sources.py、tests新增test_operation_consumer_sources.py、tests/fixtures/task-operations/consumer-domain.json、docs/validation/2026-09-08-consumer-completeness.md四路径。既有planning_context、task_operations、local_operation_adapter、Graph、schema.py及根入口不写，避免与D/E及UI并写。

先读取exact资源/规则、声明正确参与身份、登记四路径并真实fresh准入，不能省略安全门。实际接口在既有数据形状下无法表达时，给最小具体差异，不自行改accepted含义、新增ADR或另写真相库。

## 验证及交付

2026-09-09定向修订：按Design“绑定Plan版本证据补齐”给prepare增加可选已有read_context，定向预核实际绑定Plan blob，query仍Git0；原四路径不变。保留已通过旧五项及新失败反例，仅补无关提交内容相同复用、Plan内容变化旧close保持unknown、新绑定未预核unknown/重新prepare、缺参数/错误能力/128历史版本限额定向证据，不重跑未变旧矩阵。真实域/签发/服务边界不变，不能把普通历史read当新版范围完成。中央已核实该反例，任务说明版本为本修订提交，原Graph正常无损恢复准入后继续，不新建任务/工作树。

只在临时模块项目构造正式作者文档及真实Local read/record来验证：完整无消费者none、活跃/未完成消费者present、缺声明/漏包/重复/越界/过期/未知binding保持unknown、input或registry变化、close/reopen反映到判断、foreign/write context拒绝、来源签发竞态、普通Git0、超限早停。无需要完整native审阅的例子不强跑耗时矩阵；不mock complete/ready代替真实读取。可复用现有LocalProject测试helper只读，不修改其它Worker的测试或生成真实用户授权。

普通候选与证据回协调台一次，中央技术审阅后整合，再给Graph冻结消费接口。不得宣称当前用户项目完整或已启用自动收拢，不操作真实任务/目录删除/发布，不新常驻服务。
