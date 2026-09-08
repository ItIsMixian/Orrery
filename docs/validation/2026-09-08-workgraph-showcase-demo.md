# DOC-DEMO · 动态演示验收

Status: Rework pending; first candidate not accepted

Date: 2026-09-08

Plan: [DOC-DEMO](../implementation/plans/2026-09-08-workgraph-showcase-demo.md)

Stable identity: `global-execution-registry/DOC-DEMO`

2026-09-08维护者反馈：动态节点过少，图标端口位置错误，探索默认场景与图外层级需调整。第一版12项DOM PASS不代表本轮视觉通过。新增验收：约9–12个职责清晰节点的新旧线重叠故事；黄色Ⅱ/绿圈勾准确对应消费端口/AND输入；有明确流向；探索默认旧线运行中新线加入；说明收敛、低频内容折叠；三关键状态截图和桌面/窄屏检查。细则见Plan dated rework，均Pending。

Worker已交`Orrery-动态演示版.html`（约1.91MB）及orrery-showcase-*可编辑/检查资产，位于Plan约定的visualizations目录。约40秒自动故事、手动章节/速度/暂停/重播、依赖详情、低动效及原图/ER内嵌探索已制作。尚无人工接受或发布结论。

Worker回执：打包语法、原两页往返一致、外部依赖检查及12项最小DOM契约检查PASS；测试不是浏览器布局验证。中央读取验证JSON并查看修复状态静态PNG，卡片、AND、闸门、副标签与线路清晰；未重跑12项。浏览器file导航被安全策略拒绝，未换传输绕过；实际桌面/窄屏与iframe互动仍待本机体验。

- 单HTML离线打开；无外链依赖或敏感数据，无真实项目状态混淆。
- 自动故事完整、暂停/重播/章节切换/输入原因探索有效；原工作图/ER入口可用。
- 预览符号和卡片语法保留；桌面与窄屏、键盘和低动效检查。
- 记录可复现检查、截图、浏览器限制和最终交付文件；不能以生成文件代替功能通过。
- 原分享版、产品代码、README不变；未push、部署或启用真实状态写入。
