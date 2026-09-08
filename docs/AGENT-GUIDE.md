# Agent 使用索引：先定位，再读取

这是一份导航，不是新的权威层，也不替代根AGENTS.md的强制入口、已分发的精确范围或安全门。长文档存在不意味着每次都应从头重读；同样，读了摘要不等于已取得写入授权。

## 每次先判断自己要做什么

| 情况 | 阅读入口 | 下一步 |
| --- | --- | --- |
| 新会话/上下文重置 | 根AGENTS.md规定的HANDOFF、PROGRESS、principles、相关State与活动Plan | 确认执行者、目录、任务说明版本和本段范围；不要沿历史段的旧停点行动 |
| 继续原任务 | 已取得的exact任务说明＋当前停止点 | 读取缺失或确实变化的条款；未变且仍在上下文的内容不机械重读 |
| 准备派发/调整范围 | 对应Plan当前完整结果、写入边界与Pending | 正常登记、传Plan/package/anchor/exact版本；普通排错不另造小任务 |
| 看任务用途或安排 | [实施作者入口](implementation/README.md)与对应Plan工作包段 | 用途写一次，卡片复用；模块简称、工作包号、执行任务ID分别处理 |
| 查为什么这样决定 | 该State/Plan明确链接的有效ADR | 只沿相关amends/supersedes核对，不把全部ADR目录装入上下文 |
| 收交付或处理反馈 | 对应Validation与[自动记录链设计](design/quiet-coordination-and-current-context.md) | 区分成果、登记、技术审阅、人工接受；现有不支持入口不能按设想执行 |
| 排查旧行为/历史冲突 | 先找明确版本、事件或旧修订标题，再读该段与必要上文 | 不扫描所有聊天/工作树来代替一次具体定位 |

## 当前工作从哪里读

- **用途单一来源、图内Plan/ADR阅读**：[独立实施范围](implementation/plans/2026-09-08-plan-purpose-and-source-reading.md)。先读完整本段范围和边界，不从旧长Graph Plan猜新增文档入口权限。
- **Graph视觉与输入状态**：[Graph Plan当前导航](implementation/plans/2026-09-07-task-model-graph-and-coordination.md#current-reading-route) → [当前视觉Design](design/preview-aligned-workgraph.md)。当前用户要求先视觉、不测试；旧测试授权不是本轮放行。
- **范围验收与短过程记录**：[反馈Plan](implementation/plans/2026-09-08-k3-feedback-coverage.md#package-K3)及其Validation。隔离实现与真实反馈接线分开，不将fixture当真人确认。
- **自动记录链/单会话与多Agent**：[已有E/Q4/Q5协同Plan](implementation/plans/2026-09-06-quiet-coordination-and-current-context.md)。这是目标与归属；产品仍需后续exact写面，不是全目录授权。
- **查已知全局工作**：[登记索引](implementation/plans/2026-09-08-global-execution-registry.md)。包进度和输入是独立版本化观察，缺证据不得猜完成/阻塞。
- **历史保全**：[保全Plan](implementation/plans/2026-09-08-workstream-preservation.md)与Validation。已整合状态看当前入口，勿重做旧schema bootstrap。

## 长Plan怎样使用

用户直接反馈时，先对照本包当前承诺，不要只凭记忆把已写入范围的要求说成“建议以后加”。只需掌握本包结果/排除项/完成条件、直接上游的具体交付与已知缺口、直接下游消费范围；缺上下文再读其明确段落，不全量读相邻Plan。向用户说明是本包漏做、上游缺陷还是后续范围；用户决定是否临时接手上游，执行前仍走原范围授权。其他包未完成不自动使本包一直“部分交付”。

1. 找任务消息给出的exact提交、路径、package ID与锚点；明确当前有效修订，以及该修订仍引用哪些原边界。
2. 先看标题目录，按标题/符号定位；定位后读完整相关小节及必要引用，不只截几行就推断授权。可用`rg -n '^## |^### ' <plan>`查看结构，避免直接输出整份累积文件。
3. 已满足步骤的详细回执从Validation按需进入；旧停点、旧目录、旧“尚未派发”属于历史，不覆盖最新明确修订。
4. 有相互冲突条款或缺版本就标具体缺口，不自动选最新段、也不无限扩大读取。该导航不能保证宿主机械限制模型读取量。

## 日常操作注意

普通登记/图刷新目标是零Git；必要版本/安全核对定向且同批复用，不全树轮询。当前接口能力看真实代码/有效范围，设计中的未来CLI名称不能凭空调用。

没有实际工作不要唤醒闲置任务；重启后先查活动和保全位置。用户要求暂停时停止新增工作，保留dirty/候选/锁，不以idle判定闭合或可删除。

派发方应提供可定位入口而非复制长正文。本文不要求每次额外全文读取；需要教学或迷路时使用，具体写入仍由项目规则和任务说明决定。
