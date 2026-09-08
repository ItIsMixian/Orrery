# 自动记录链与包历史：Pending

Status: Pending implementation

本机适配续段：中央813ca4d仅bootstrap authorization-v1/context-v2/source-v1及禁用示例，未运行资源测试/未生成真实签发密钥或grant；按local-operation-adapter Plan实际派发原6178。旧17方法/P1修正是隔离Host阶段证据，不覆盖新Local adapter、跨CLI恢复或Graph实际消费。

新增待验收：明确用户请求、精确close ID/revision/hash及覆盖子集的reopen，保留close历史；无反馈也可合法重开，但无授权/缺证据不能仅凭payload.reason重开。重复幂等、错误/被替代close、越界覆盖/版本漂移/部分重开冲突拒绝；不重置无关范围或工作树权限。

Date: 2026-09-08

Plan: [完整范围](../implementation/plans/2026-09-08-task-operation-recording.md)

- 单/多会话同入口；同Worker三包仅目标包变化，会话Stop不作交付。
- 部分交付/完整交付/必要技术审阅/明确代录接受分开；来源policy/receipt/hash缺失不升级，模糊反馈先澄清。
- 未定位拒绝不全链回退，定位后只影响明确包/输入，新版本不继承，沿用有证据。
- 每个持久断点、丢回执、CAS/幂等冲突、坏链/残锁、失效context、撤销、路径重定向；失败留成果且不偷锁。
- 普通登记/查询/图刷新Git0模型0；prepare核查单列，目标限定不全树status。
- 新操作→同源可见→明确包收尾→历史用途/交付/验收/连线可读；执行按下游消费者保留锚点，移除必要性后收拢；用户选中暂留。
- 不从registry删除冒充归档、不把底层任务历史测试当包历史闭环；旧事实Unknown不伪造。
- Graph继承用户当前禁测/先视觉阶段，先提供真实入口可看的版本；未授权前不运行UI测试。后端只隔离矩阵，不真实写入项目。

所有项当前Pending，协调准备和作者资源不等于实现，未开启真实代录或发布。
