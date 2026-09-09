# Graph正式操作记录只读接线

Status: Approved implementation of existing Graph consumer scope

Date: 2026-09-08

Parent: [自动记录链Plan](2026-09-08-task-operation-recording.md)的Graph消费范围。

## 执行配置

原W7.4、原恢复树D:/coding warehouse/project-orrery-recovery/w7-4-20260908、原模型/分支；已验收36a5088与中央568aa74保留。后端接口以已整合的0d17ca01b78976a42464bee6d8186571e5e121c6（合流44ebdef）为输入，普通记录currentness沿已确认ADR0053。不新建Worker/worktree，不再做一轮总调查。

## 完整结果与已有边界

实现已有受支持Local read context→query_operations→Graph交付/反馈/close/reopen历史展示与既有缓存合并刷新。仅服务所有者显式提供已有签发read locator，固定使用服务自身ROOT与受支持common身份；可新增服务启动参数--operation-context-ref（默认未配置，不持久化凭据），不得从HTTP参数选择任意project、context或权限。恢复必须核descriptor真实mode=read；无配置显示未配置，失效保留上次可读快照并标过期，不静默签发/降权/prepare/创建key或grant。启动参数只是已有授权只读locator的传递，不产生新信任来源。

新增纯只读projection adapter复用resume_local_context/query_operations：以稳定绑定和版本关联现有包，packages/history反映完整receipt前缀，events中的pending不可驱动已完成状态，cursor校验和错误恢复保持同源。与作者过渡观察冲突时明确冲突/来源版本，不按标题覆盖或把历史read当当前执行/当前批准。返回currentness_scope、source_write_authority与relation_scope不丢失；局部来源不覆盖图上其它任务。

沿现有缓存/页面刷新生命周期有界消费，不增scheduler、全Git/provider重采集或逐帧查询。请求中不prepare、不调用writer，未配置时不尝试发现/创建上下文。结构/动效与用户已验收版本保持；真正状态变化才更新相应节点和历史。

消费者保持bounded-grant-only/Unknown，不把空consumers当none、不自动收起未知消费者锚点；完整消费者契约不在本次写入范围。此为现有已批准只读消费机制的实施，不标整条自动链已上线。

## 精确写入面

packages/project-orrery-observatory/src/project_orrery_observatory/下新增task_operation_projection.py，修改workstream_experience.py、workstream_graph_cache.py、unified_observatory.py；root和skills/project-orrery/assets/project-template下scripts/docsite/serve_orrery.py；docs/validation/2026-09-08-graph-operation-reader.md。共7路径。Core writer、schema、planning_context和凭据/授权配置不写。若现有缓存必须额外build入口才可接，先报具体符号/路径，不私加全目录权限。

## 交付与验证

用户禁UI/tests/lint/自动检查先视觉继续；允许正常必要生成与自有43872更新，不动43871，不运行模型或更改网络设置。可交未配置/明确过期的真实界面及源码接线，不捏造生产操作来演示；正式跨操作自动更新的受控验证仍待对应用户授权，不因这次任务自动写当前项目事件/反馈/close。Pending逐项标注，正常提交保存代码不伪造正式freeze receipt。

首写前读取本exact Plan、登记7路径并fresh准入；普通排错/同范围实现继续到完整可交付代码及明确限制。原协调台只处理真实准入阻塞，不代替Worker实现或再写总准备。
