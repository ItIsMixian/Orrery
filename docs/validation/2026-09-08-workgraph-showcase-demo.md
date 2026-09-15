# DOC-DEMO · 动态演示验收

## 当前结论（2026-09-15对齐）

维护者已确认9/12中英文门面/动态故事预览并要求发布，下面5944d64及f366597记录对应静态公开结果。不重复索要相同预览验收；9/8–9/9返工/待体验文字保留为当时历史，不覆盖此结论。该确认不自动生成正式close或consumer-domain完整性，也不外推旧离线历史探索全部交互与真实自动管线验收。

## 2026-09-12 GitHub Pages演示托管：已部署

GitHub Pages source=gh-pages根目录，exact静态提交e0b721015961c393115bf3dee572a40400bc4844，仅index.html、demo.html、demo.en.html、.nojekyll四文件。Pages build返回built；https://itismixian.github.io/Orrery/ 及两语言HTML都实际HTTP200，内容类型text/html。没有创建外部Sites项目、购买域名、模型调用或真实后台部署。

已在所选浏览器访问公开英文URL并获取实际AX/截图，点击“02 New work joins”成功切换章节。该检查针对用户明确授权部署后的公开站点，不是绕过之前本地file URL限制；未重试本地blocked导航。没有宣称全交互/窄屏自动验收。

README在线入口与docs/demo说明仅三个Markdown路径，从main5944d64创建单提交f36659730af7e84171a7f5b415966fb92412a0d0，经原生promotion run34699936237的Windows/Ubuntu smoke-test双PASS后正常推main。离线ZIP保留，代码/测试/CI/保护未改。

维护者已在费用与静态范围说明后明确同意托管。当前Pages查询404、gh-pages不存在；待专用静态分支发布、Pages部署及中英HTTP核验。README在线链接更新仍须独立文档候选双平台检查，不带产品代码。

## 2026-09-12 README门面发布：Pending

最新结果：已发布到GitHub main，exact SHA 5944d64e282302ad3e4807578edb38d677b25885，原main dc21ef74a8f2b4b479ba40f810ad880eeade1b04。14个路径仅中英README、8个SVG/GIF素材、双语离线HTML/ZIP及演示说明；packages/scripts/tests/.github逐路径diff为空，无产品Release/tag/Pages部署，未推广开发分支。

原预览漏兼容性文字导致首轮文档契约测试失败，补回README折叠说明，单项测试PASS0.065s。后续Windows端口关闭测试首次失败、重跑通过，但旧run存在两份同名分片artifact，汇总混入失败记录；失败证据保留。多提交手动触发候选双PASS后普通push仍获GH006，未绕门。内容完全相同的干净单提交候选经仓库原生promotion push触发：[run34699085250](https://github.com/ItIsMixian/Orrery/actions/runs/34699085250)双平台smoke-test均success后正常fast-forward成功，保护保持开启。

发布后API核main exact SHA、README路径与演示ZIP存在；公开下载URL HEAD返回200/application-zip。两语言README素材/SVG审计PASS，HTML素材检查未见绝对本机路径、秘密token模式、私有context locator或外部script加载。原动态演示文件保留，English历史/设计原始资料仍明确为中文来源。没有把本轮检查冒称真实产品全功能发布或浏览器自动验收。

维护者已确认预览并明确只发布README门面。静态中英README素材审计、英文故事ID/时序保全和GIF检查已有本机证据；未完成浏览器自动验收。发布从远端main独立取基线，待精确文件白名单、素材隐私检查和exact候选双平台smoke-test，未更新远端main。

## 离线来源收尾完成（最新）

第三Worker完成离线文件更新，中央已读取实际成品校验记录并核SHA-256一致：592f9e2b174950d5ef757107341a2591b461c3b73068cb0bcfb0e50631b8b47b。使用已有Graph缓存generation18/refreshed_at 2026-09-09T03:14:31.776166Z的纯展示投影，68身份含14工作包、8模块、47底层关系/43聚合连接；source_version是快照来源摘要，不冒称Git提交SHA。

历史与模块同源，明确“已记录任务与关系快照”、非实时/非完整历史。ER解释为Orrery自身工作图设计，不是通用绘图能力。Worker检查字段白名单、端点覆盖、内嵌语法、离线依赖及story/runtime字节保真通过；中央仅核实际文件/报告/hash，没有独立浏览器体验。原故事/帧未改，当前最终人工体验待确认；原产品/真实缓存/分享原件未写，没有服务/provider/Git采集或模型调用。生成前保全版本及验证JSON在既定visualizations目录，非发布资产。

Status: Rework pending; first candidate not accepted

Date: 2026-09-08

Plan: [DOC-DEMO](../implementation/plans/2026-09-08-workgraph-showcase-demo.md)

Stable identity: `global-execution-registry/DOC-DEMO`

v3新增体验反馈待修：短连接台阶应对齐直线；沿交付方向的推进指示；明确已有预览遭拒后原任务状态回退与再次交付。已有逐帧连续动画不能替代这三项验收。新增检查绑定Plan第三次反馈，并复核单HTML离线依赖闭合。

v2再次未通过：用户实看指出画面直接蹦出，无连续动画；探索时间控制离图太远。新增Pending为Plan“第二次返工”三个状态的0/50%/100%中间帧、真实连续位置/路径/透明度证据与暂停/快切/重播/低动效控制。此前54端口/标签几何、10类DOM契约仅证明静态和控制基础，不是动画PASS。

2026-09-08维护者反馈：动态节点过少，图标端口位置错误，探索默认场景与图外层级需调整。第一版12项DOM PASS不代表本轮视觉通过。新增验收：约9–12个职责清晰节点的新旧线重叠故事；黄色Ⅱ/绿圈勾准确对应消费端口/AND输入；有明确流向；探索默认旧线运行中新线加入；说明收敛、低频内容折叠；三关键状态截图和桌面/窄屏检查。细则见Plan dated rework，均Pending。

Worker已交`Orrery-动态演示版.html`（约1.91MB）及orrery-showcase-*可编辑/检查资产，位于Plan约定的visualizations目录。约40秒自动故事、手动章节/速度/暂停/重播、依赖详情、低动效及原图/ER内嵌探索已制作。尚无人工接受或发布结论。

Worker回执：打包语法、原两页往返一致、外部依赖检查及12项最小DOM契约检查PASS；测试不是浏览器布局验证。中央读取验证JSON并查看修复状态静态PNG，卡片、AND、闸门、副标签与线路清晰；未重跑12项。浏览器file导航被安全策略拒绝，未换传输绕过；实际桌面/窄屏与iframe互动仍待本机体验。

- 单HTML离线打开；无外链依赖或敏感数据，无真实项目状态混淆。
- 自动故事完整、暂停/重播/章节切换/输入原因探索有效；原工作图/ER入口可用。
- 预览符号和卡片语法保留；桌面与窄屏、键盘和低动效检查。
- 记录可复现检查、截图、浏览器限制和最终交付文件；不能以生成文件代替功能通过。
- 原分享版、产品代码、README不变；未push、部署或启用真实状态写入。
