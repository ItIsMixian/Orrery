# W7.4 C/E只读Graph与规划预览

Date: 2026-09-07

Status: Pending — no implementation or user acceptance

Plan: [启动修订5](../implementation/plans/2026-09-05-durable-task-retention-and-resumption.md#2026-09-07-启动修订5原w74的ce只读graph候选预览)

Design: [统一规划接入及机器可读契约](../design/durable-task-retention-and-resumption.md#10-统一规划接入让安排真正消费项目状态)

## 本段验收条件

- 原W7.4复用，Candidate包含已审阅B源码与exact任务说明；首写前fresh身份/Scope/participation合法。不把导入作者权威的候选merge冒充root集成或人工Approve。
- Graph读取既有真实v1/live/native和v2 catalog，保留来源、冲突、Unknown；无目录/cache不代表身份不存在，无v2不声称已迁移。不得使用手填fixture替代self-host事实。
- 计划由显式Plan注解和exact source SHA驱动，非法/缺失输入可解释降级；中文计划名、计划依赖和实际任务分开，B/C同一任务映射不复制实际身份。未派发计划不假冒正在执行。
- 复用原ELK和managed自动刷新；新增Plan/v2输入的fingerprint与输出匹配。预览派生cache隔离，不覆盖现有服务缓存；来源失败不静默发表空成功。
- 真实可打开URL、候选HEAD、Plan SHA、输入coverage/未登记数量、浏览器截图/DOM与服务PID/命令留存。窗口隐藏，不停止8765/8766，不调用模型/外网/真实事件writer。
- 仅静态/语法/一致性/构建与浏览器预览；自动suite Pending、人工可读性验收Pending。后续测试应覆盖合法后缀持久任务、Plan漂移自动更新、无native root及损坏源降级、分页/路径隐私/只读无副作用。未映射CI不冒称Hosted覆盖。
- 不改W7.5 Personal/CLI脏文件；Personal同源接线及E/Q4登记收尾明确未完成，不把本Graph切片当整个Goal完成。

## 结果

Pending。尚未生成本段页面或执行本段产品检查。实施后追加版本化结果与下一段所需State/DEVLOG事实摘要，保留原失败与未覆盖项。
