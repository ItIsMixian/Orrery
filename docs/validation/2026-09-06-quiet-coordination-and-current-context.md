# 待执行验收清单：安静协调与按需上下文

Date: 2026-09-06

Status: Pending — no implementation or test result

2026-09-06 launch status: Q1仅按主线Plan启动修订1做有界准备；Q2–Q5未启动。备用协调台被维护者指定为主执行入口不等于宿主通知/role binding已验证，须以准备回执确认。

Plan: [实施准备](../implementation/plans/2026-09-06-quiet-coordination-and-current-context.md)

Design: [Draft Design](../design/quiet-coordination-and-current-context.md)

Decision coverage: 通知项对应[安静通知](../decisions/proposals/PO-DEC-quiet-coordination-and-current-context.md)，对账/读取项对应[按需上下文更新](../decisions/proposals/PO-DEC-on-demand-current-context.md)，执行权限项引用[同源规划与增量复核](../decisions/proposals/PO-DEC-unified-planning-and-execution-preflight.md)。

这是实现前约定的验收条件，不是已执行报告，不创建validator任务。未来结果绑定exact版本并与下列条件分开记录。

| 验收面 | 必须证明 |
|---|---|
| 四类信息 | 普通进度静默、原权限内失败不升级、预览有结果引用、产品选择有具体问题 |
| 固定入口 | 用户切到Worker不会更换接收者；显式迁移有revision；失效目标不按标题猜 |
| 去重与版本 | 重复事件/重试不重复提醒；不同事项不误合并；新版本更新原项，旧验收不自动覆盖新版 |
| 状态分离 | 入箱/已送达/已看/已验收可独立；无回执不假定送达；Stop不表示完成 |
| 焦点与竞态 | 活跃讨论期间不注入普通消息；新输入使待提醒延后；无法可靠择时明确降级 |
| 宿主限制 | quiet提示不启动模型；send-message不标成quiet；不支持click/resume时不宣称支持 |
| 持久交付 | 重启后未处理项仍在；崩溃/超时保留unknown，幂等重试不盲重发 |
| 协调行为 | 接收后返回，不循环wait；失败交原Worker，不生成helper/validator绕过阻塞 |
| 权限与预算 | 局部排队不扩大Plan；权限/付费/验收变化升级；普通任务不新增额度门，长批次遵守明确预算 |
| 机械对账 | 身份/revision/回执/新鲜度由程序核对；不同事实轴不互相升级，自述不胜过工具依据 |
| 文档变化 | 概念问答不触发扫描；相关行动核对关键规则；撤销/替代不漏、孤立diff不误读、覆盖不足显式标记 |
| 上下文成本 | 不默认读取完整聊天/全量ADR；只传必要差异及来源；书签不冒充精确读取证明 |
| 主线兼容 | 复用主线B/E事实接口，Graph/Personal/中央输入语义一致，不新建重复事实库 |
| 隐私 | 不保存Prompt/transcript/完整回答/源码/凭据；Team不获得远程执行权 |

真实验收应包含：用户在中央持续讨论时Worker交付预览；原Worker处理一次普通失败；一个真正需要产品决定的事项；接收入口不可用；通知后用户暂不验收。分别核对结果存在、通知次数、模型调用、用户介入和状态正确性，不仅看组件PASS。

当前未运行任何上述测试，也没有真实投递、宿主配置变更或dispatch。文档静态检查不能替代本清单验收。

上下文复用待验收：同一上下文连续写两篇ADR或多次局部编辑时，未变规范不重复加载；规范变化只读取必要差异/上下文；压缩后必要规则缺失时定向补读。机器版本检查只返回有界差异结果。既不把不重读冒称精确记忆证明，也不为防遗忘默认全量重读。
