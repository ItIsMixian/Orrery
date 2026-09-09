# W7.4 C/E只读Graph与规划预览

中央合流说明：普通exact提交36a5088973734e45807aa5cab57e997157cb2efe接回本地integration；本文件双方新增记录均保留，产品文件自动合并。未补跑任何自动检查/测试，不生成正式freeze或发布PASS。下方各轮未提交/Pending保留其历史语境。
## 2026-09-08 当前Graph体验接受（最新）

维护者在原Graph任务明确“好了，graph这块我觉得可以这次算验收通过了”；执行者已在恢复树同一Validation记录，中央读取该记录后同步。接受当前Graph体验及新线绘制/首入重入修复，不外推自动归档、后端完整链、所有分支测试、安全验证、中央代码合流或公开发布。原6dirty仍保留，旧Pending为此前阶段，不重复请维护者验收该范围。此次是作者转录，不冒充自动操作反馈收据。

## 2026-09-08 历史视图局部体验接受

维护者明确回复历史视图“这个我是验收了已经”，接受当前统一任务演化入口、已有任务/工作包历史展示及执行↔历史返回体验。该接受不含尚未接通的自动归档、全图消费者收拢或重开恢复，也不外推UI自动测试/安全验证通过。中央根据本会话记录，不冒充自动反馈收据。
## 2026-09-08 已验收成果提交整理

仅整理本次已有六文件：本 Validation、Core planning_context、Observatory unified_observatory/workstream_experience、根与模板 serve_orrery。保留 Plan/ADR 只读阅读（dcfd945）、旧 AI 设置路由兼容（f25b8cf）及入场绘制（58eb9fa）；没有在人工接受后追加产品改动。原阶段记录中的“未提交”描述保留其当时语境。

协调维护 peer currentness 后，本机支持入口 fresh 返回 findings=[]、review_ready_blocked=false；随后合法 L2 本机确认 allowed=true，仍无 finding。只做普通 Git 提交整理，不运行 tests、lint、语法/几何/浏览器自动检查或服务操作。人工体验通过不替代自动验证；未生成声明全部结构检查通过的 Candidate Freeze receipt，不声称正式冻结、中央整合、发布或真实任务收尾。exact 提交版本由交付回执给出。

## 2026-09-08 维护者确认：本次 Graph 验收通过

维护者在原 Graph 任务看过最新入口修复后明确表示：“好了，graph这块我觉得可以这次算验收通过了”。本次真实页面 Graph 体验记为人工验收通过，包含本轮新线绘制与首入/重入修复；下方“待人工体验”保留为各轮当时的历史状态，不再代表本次总体体验结论。

最后交付入口为 `http://127.0.0.1:43872/#workstream-relation-graph`；最后服务回执 PID545084 / health ready，Graph响应 generation29 已包含 entryPending、重播入场和导航触发脚本，响应当时 refreshing。HTTP只证明代码交付，人工通过依据为上述维护者反馈，不声称每种低动效/拓扑分支均单独经过验证。

本次仅记录验收，未新增测试、产品改动、Git提交/发布、真实任务收尾/归档/清理或生命周期写入。自动归档、后端未完成项与发布门不因本次Graph体验接受而获得通过；现有工作树与未提交改动保留。

## 2026-09-08 修复“有代码但入场不触发”（待人工体验）

用户持续反馈无动效。只读实际43872 Graph响应已包含 beginStructure（generation27），不含旧 opacity 入口；因此不能归咎为服务仍发旧版。源码发现 from&&!added 在切回及离屏 restore 重建时直接跳到静态，上一轮仅诊断未写修复，本轮才实际修正。

- 单独维护 entryPending/entered/shown：只有真正可见的 RAF 开始，才记为已播放。离屏 staging 与 restore 不消费入场；发布同事实的新页面继承已经可见的记录，不因后台刷新重复播放。
- 执行视图重入与真实数据新增分开；页面 class/hidden/hash 导航恢复可以启动展示绘制，搜索和缩放不冒充新增。重复点击执行视图可重播，新增明确“重播入场”按钮；遵循 reduced-motion，保留暂停和清理机制。
- 本轮首次fresh被active6178 Unknown阻塞，原子边界维护后取得窗口，再fresh l0/allowed=true/findings=[]/review_ready_blocked=false才写。原两文件，未改真实数据或其他模块。
- 未跑tests/lint/语法/几何/自动浏览器；实际按钮、首入、重入与低动效仍待用户体验，不以源码/HTTP冒充视觉验收。

## 2026-09-08 按指定原件改为新线绘制（取代单纯淡入，待人工体验）

作者 exact `58eb9fab31c8a501d048d3f54703664899ccf604`；已只读指定微信文件局部 `OrreryShowcaseMotion` 的 sample/Timeline/edgeMarkup/createRenderer，没有读取内嵌 ELK 库全文或导入演示数据。Scope 25 登记新版本，fresh 无 finding / review_ready_blocked=false 后本机 L2 allowed=true；原 dirty 保留。

- 取代 300ms 整图 opacity：执行图首次入场与同视图真实模型新增时使用有限 900ms smoothstep 过渡。新节点轻移入/淡入，连线通过沿实际路径的 SVG mask 揭示，保留原线颜色及虚线语法，箭头/输入门延后显现；不改变门的状态。结构绘制期间不播放运行亮段。
- 同身份卡片、输入门、线组与可见路径复用；兼容的既有节点/端口/路线位置从旧画面连续插值。旧图在 ELK 异步完成前保留，滚动/锚点恢复前移到过渡启动之前，不自动 fit，不增删真实关系。跨已发布页面只通过旧 runtime 的内存 captureStructure 交接当前画面，不修改持久缓存/数据或 remember 的稳定比较契约。
- 普通搜索/语言/缩放、历史视图及切回不冒充真实新增。暂停/不可见停止 RAF，低动效直接最终态，移除页面释放监听；只在有限过渡活动时调度 RAF。首帧在可见性回调前即写入初始绘制态，避免先显示完整图再开始。
- 明确保守分支：多 section、非交替 H/V 或对应拓扑不一致、节点尺寸变化等不能可靠插值时，不移动几何，按最终正交路线绘制，并显示说明。不通过临时斜线/多余折点伪装连续。删除身份的退出过渡不在本段承诺内。
- 源码定向阅读确认原切换/恢复逻辑在 render 后恢复滚动，外层 hydration 已离屏准备并原子替换；没有证据表明自动 fit 是实际根因。本段没有浏览器重现，不能称已验证顺滑。
- 未运行 tests/lint/语法/几何/自动浏览器或模型请求。实际900ms节奏、暂停、点击、快速切换、真实新增/保守分支均待人工体验；旧300ms记录仅为被替代阶段。

## 2026-09-08 图视图入场淡入（用户直接要求，待体验）

在原两文件纯表现范围内增加整体 SVG 300ms opacity 淡入：首次可见、返回图页面、执行/历史子视图切换且布局完成后触发；同视图搜索、语言与缩放不重复入场。无位移、无节点/边状态改写，不要求运行依据，也不改变真实历史或模块结构。沿用已有可见性监听，无新增定时器；系统 reduced-motion 时立即静态，离开/隐藏/移除页面取消动画，结束或取消后不遗留透明度。

首次 fresh 被原6178 participation Unknown 阻塞，未写产品；协调台支持维护后重新 fresh 返回 l0/allowed=true、findings=[]、review_ready_blocked=false，才进行本段改动。未跑测试、lint、语法、几何或自动浏览器；实际入场效果待维护者验收。

## 2026-09-08 执行视图沿线动效（待人工体验，未测试）

依据 exact `167c38ced5c6290b742a9167c515e908e698aa9c` 的 execution-flow-motion Plan。支持入口登记 Scope 23 后 fresh findings 为空、review_ready_blocked=false；本机 L2 确认返回 allowed=true。保留既有 dirty 和登记写集，本次产品改动仅 experience 与本 Validation。

- 动效仅消费现有模型：真实任务必须 current、active、evidence/scope 均 current；工作包只能继承唯一且仅承载该包的宿主观察，共享宿主不外推。
- 短线段复用实际 SVG 路径及原线颜色；仅完整 ready 条件线允许推进，聚合成员或同 AND 输入不全 ready 时不推进。多段不连续路径保守保持静态。活动源卡片可有不遮字的顶部活动短线，不暗示输入已交付。
- 执行图提供暂停/继续与“状态示意，非实时数据传输”；无依据保持静态，系统 reduced-motion 禁用动画。切历史、页面隐藏/离开或画布不可见时停止；移除页面时断开观察器与监听器，无后台轮询/计时器。
- 没有修改历史身份、历史关系、模块结构、缓存、Core、schema、网络设置或离线演示。历史里的“正在执行”仍是保留身份的当前观察，不等于自动归档。
- 按维护者要求未跑 tests、lint、语法、几何或自动浏览器检查；源码实现不作为视觉通过证据，暂停、低动效与原交互保持均待维护者体验。

## 2026-09-08 合回任务演化（用户要求，未测试）

用户明确不接受额外“工作包记录”入口，要求所有工作在历史脉络的任务演化中追溯。该入口是Worker将内部包/执行身份区别暴露到导航的理解偏差，属于原UI范围纠正，不新增作者范围。移除该子视图；现有包和真实执行任务按各自稳定身份进入同一任务演化，已有输入关系保留为来源关系，不补造包/宿主接续线。模块结构采用相同节点/关系集合，原无关系历史折叠/搜索/聚焦保留。详情入口改“在任务演化中查看”；旧阅读状态packages映射到lineage，原用途/Plan/ADR及键盘焦点能力保留。

本轮仅修改experience.py与本Validation，保留旧dirty；无后端close记录仍不标关闭，不从执行图自动删除，最终持久包归档/消费者收拢尚未完成。frontend-design-codex用于保留既有视觉和信息结构，不进行重设计。按用户禁测未跑tests/lint/语法/浏览器自动检查；正常预览启动与发布结果另行回执中央，不把界面纠偏说成完整归档通过。

## 2026-09-08 包级历史阅读先行（未测试，非自动收尾交付）

- 读取中央exact `0499355438f0fef11cae2098fd2693b823582b4d` 中task-operation-recording Plan及Design；中央转达用户接受用途/Plan/ADR及两项交互修复，仅该范围。按新Plan允许的“接口未冻结时沿现有UI/reader推进”条款，只修改已有experience.py与本Validation，未动新task_operation_projection、cache、serve增量或后端写面；未新建任务/Scope，不写真实收尾或批准。
- 历史增加“工作包记录”，原任务演化/模块结构保留。工作包复用原 `planned:plan_id:package_id` 身份、已有用途与Plan绑定版本、交付/验收观察和包间输入关系，不以底层Workstream历史代替包。展示明确“收尾未登记、不是已关闭快照”，不凭delivered/accepted关闭包，不从registry删除包伪装归档。
- 执行包详情可定位到历史中同一包，再回执行定位；历史包可追溯显式绑定的真实执行任务。按视图保留选中/聚焦/缩放/滚动并纳入既有阅读恢复；找不到的身份不造新映射。历史中的包关系用来源版本语义，不套用当前输入问号、等待门或AND放行；原始成员/来源仍在详情，不改原关系事实。所有这些是源码实现说明，未运行浏览器交互验证。
- 一次上报给中央的真正接口缺口：经过Core验证的包bind/close/reopen及版本/冲突语义；registry移除后仍可读的用途/Plan版本、交付反馈验收与当时关系记录；当前全图消费者/关系失效状态，供执行留锚点/收拢；冻结只读query/cursor/来源失效契约、exact接口SHA和新写面准入。当前未接这些接口，因此完整持久包历史、自动收尾淡出及重开恢复未完成，不能把这个先行阅读入口称为整链通过。
- 保留全部既有dirty，不提交/冻结；沿用户禁测，不跑tests/lint/语法/浏览器自动检查，中央43871不动。实际启动结果在本段追加；等待明确体验回馈，不重复提醒未变化内容。
- 本轮运行停止点：核对自有marker/43872监听/命令PID219688一致后正常重启，新隐藏Python PID508500，fixed作者源仍fe70e5785e1f8628e9550d28abe91d4b76faab64与原cache key/四inputs。health ready，但截至日志17:13:09，graph连续读取仍 `generation=15/status=refreshing/cache_state=cached-stale/reason=source-fingerprint-changed`，尚无新图发布完成。只读查看发现本服务拥有的正常graph provider子进程仍存在，日志未给provider失败原因；不能据此推断根因或称本轮可体验已发布。未反复重启、强制invalidate或修改cache/provider/EXCL。已把发布停滞与后端冻结接口缺口一并回中央，实际新入口用户体验仍未完成。
- 后续发布与登记维护回执：本服务日志17:13:55.710已记录 `Graph cache refresh completed`；中央独立读取报告 `ready/ready/generation16/atomic-refresh-complete`，因此本轮先行UI已有一次实际发布。随后本任务17:15:04读取为generation16/cached-stale/refreshing，来源变动后正常再刷新，不抹去已发布事实，也不冒称来源永久current。协调在稳定窗口只维护session/participation33，报告HEAD仍b857bb0/Scope21/六dirty hash不变，窗口已释放。没有重启或修改provider。可以继续人工查看先行包记录入口；最终包close持久历史与执行收拢仍未完成，尚无本轮UI体验通过或安全测试结论。

## 2026-09-08 用户体验后两处交互修复（未测试）

- 中央转达用户实际体验43872并认可任务用途详情及对应Plan/ADR打开，仅该体验范围，不是全部Graph或安全验收。本轮仍在dcfd945/Scope21原范围；不改已认可用途及文档阅读实现，不登记新任务/范围，不写批准或状态事实。
- 源码定位：planned卡片底框 `fill:none` 且文字 `pointer-events:none`，默认SVG命中仅剩边框/个别子图形，卡片内部点击会穿透。因此原详情可停在Q2，不是“未开始”应禁止查看。仅对本图卡片底框设 `pointer-events:all`，保持透明虚线外观；所有状态均走原稳定包节点只读详情，不依赖执行身份。点击同步workSelection；包索引选择立即更新详情，旧异步布局回调不再覆盖后来的选择；失效节点不保留前一个详情。
- 连线路径/标签具有tabindex却缺专用焦点规则，浏览器可绘制默认包围框。只对本图命中路径及标签抑制默认框，选中/聚焦沿线使用主题accent，键盘焦点加粗沿线且标签保留主题色细轮廓。卡片选中/键盘焦点也保持可见；没有全局移除outline，没有改变状态配色或关系数据。
- 仅新增修改 `workstream_experience.py` 及本记录，其余旧dirty保留。原43872的runtime marker、监听者与进程命令一致为PID43680后才正常停止；新隐藏Python PID219688（`-X utf8 scripts/docsite/serve_orrery.py --port 43872 --no-browser`），fixed来源仍fe70e5785e1f8628e9550d28abe91d4b76faab64、cache key仍w7-4-rules-preview。中央43871未操作。启动后health ready，首次graph读数generation13/cached-stale/refreshing，正在正常更新投影；这不是新交互验收证据。
- 未运行tests/lint/语法/浏览器自动检查；源码原因与实现有据，但实际鼠标/键盘效果需用户继续体验。原Plan/ADR认可不扩展为此次修复通过，安全项仍待授权验证。
- 随后正常发布完成：运行日志16:34:45记录 `Graph cache refresh completed`，实际graph读取为 `status=ready/cache_state=ready/generation=13/reason=atomic-refresh-complete`。本轮新进程与图投影已完成更新，可以继续人工查看，不把发布完成等同点击效果通过。

## 2026-09-08 Plan单一用途与图内阅读候选（未测试）

### 实际交付停止点（复用本轮已知结果）

- 最后已知 HEAD：`b857bb01146f69c2a8ef16e577810f70b23f794e`，分支 `codex/w7-4-recovery-20260908`，工作目录 `D:/coding warehouse/project-orrery-recovery/w7-4-20260908`。未为本回执重新扫描全库 Git；未提交、未冻结本轮候选。
- 最后已知未提交文件共6个（包含保留的旧修改）：`packages/project-orrery-core/src/project_orrery_core/planning_context.py`、`packages/project-orrery-observatory/src/project_orrery_observatory/workstream_experience.py`、`packages/project-orrery-observatory/src/project_orrery_observatory/unified_observatory.py`、`scripts/docsite/serve_orrery.py`、`skills/project-orrery/assets/project-template/scripts/docsite/serve_orrery.py`、本 Validation。该清单来自本轮编辑记录，不是新的全树 dirty 检查结果。
- 自有43872最后正常启动已完成：隐藏 Python 进程 PID71380，命令 `scripts/docsite/serve_orrery.py --port 43872 --no-browser`；随后读取原 runtime marker 为 ready，进程仍存在。PID只是本次记录，不是未来可直接停止的授权。入口 `http://127.0.0.1:43872/#workstream-relation-graph`；中央43871未操作。
- 最后已知实际发布：`/api/v1/workstreams/graph` 返回 `cached-current`，generation 10，reason `validated-cache-hit`；planning status ready，fixed authority `fe70e5785e1f8628e9550d28abe91d4b76faab64`。Q2与K3的 plan_purposes 均为 available，锚点分别 `package-Q2`、`package-K3`。Q2用途为“把任务产生的待处理事项可靠地记下来，避免重复投递，并保留每次投递的结果。”；K3用途为“把用户反馈关联到具体交付版本与范围，保留验收、驳回和返工过程，避免误改其他工作。”。这是本轮服务已发布实际来源数据的证据，不是仅启动成功。
- 本轮最终代码在上述服务启动前已写入，包括用途来源选择、图内阅读控件及只读源路由；未实际点击调用阅读交互，不能将代码已装载/数据已发布表述为模态阅读、ADR返回、最新版本或安全路径已通过。cache key仍为 `w7-4-rules-preview`；既有四份明确 planning inputs 固定到上述来源，未修改缓存算法。
- 具体未完成项：用户人工验收用途/编号分层、图内 Plan→ADR→返回、显式最新版本和图状态保留；获准后的安全拒绝路径及功能验证；候选提交/冻结和中央接回。未发现新的正常启动阻塞，但交互及安全行为仍未知，未添加自动链范围。按用户要求未运行 tests/lint/语法/浏览器自动检查，旧段测试记录不覆盖本轮 dirty。

- 已读并merge任务说明dcfd94538148f4c803ac5b65724b1d25e39b8a23，双方历史保留、旧四dirty保留。新Scope20登记10产品路径及本Validation；第一次两个peer participation Unknown阻塞，未写新增产品；协调恢复后fresh findings为空，按exact授权确认L2，Scope21 allowed=true/hard_block=false/findings=[]后实施。
- planning_context仅识别模板的显式锚点、Package ID及单行Purpose，不概括正文；Plan用途优先，progress.purpose仅兼容且标来源。Q2/K3真实模板段来自fe70e5785e1f8628e9550d28abe91d4b76faab64的对应Plan；该精确Git对象可读。可选导入该来源时命令不支持no-auto-gc参数，未执行合并；未重试或覆盖dirty，预览可直接消费已知committed对象。
- 新只读/api/v1/docs/source入口位于root/template服务器，保留既有安全及EXCL路径；需本观测台cookie，绑定已发布planning中的plan/package/sha，只允许scope_ref及同版本Plan明确链接的docs/decisions。exact blob按普通文件mode、当前路径symlink/reparse、256KiB/8不同源预算读取，按版本/path/hash缓存；失败保留原因，不截断冒充全文，不外网读取。
- 图内模态阅读支持绑定版本、显式最新版本、关联ADR及返回Plan；不改变图的选中/焦点/缩放/滚动，不执行原文HTML/script，正文使用textContent和受限标题/代码块。文档用途、来源与进度分层，画布卡片不增加正文。
- 未运行tests/lint/语法/几何/浏览器自动检查；仅编辑和正常预览构建。上述为实现说明，不是安全全面验证或人工接受。绑定源失效、八源上限、超大文档、缺段落、无Cookie均有拒绝路径，需后续获准验证。中央43871未操作。

## 2026-09-08 详情编号与用途摘要（未测试）

消费be0e17e/1aa2966中央作者输入及只读schema。progress reader改为required必须存在、仅允许资源properties，缺少可选purpose的旧记录兼容；有purpose按长度与非空校验。详情标题后分别列工作包编号和显式映射的执行任务，再展示作者用途摘要，然后进度/前置/下游。无用途不从标题猜测；主图顶行仍主模块、卡片高度不变。fixed来源更新1aa2966，自有43872正常重启，未跑测试/语法检查或浏览器验收。

## 2026-09-08 明确等待/拒绝的作者输入接线（未测试）

消费中央26bcc1d/325a45c/86d4aab作者版本及只读schema更新；导入325a45c时两份安静协调文档出现旧树缺少中央追加段的冲突，保留原内容和中央新增段，未触碰UI dirty。fixed authority更新至86d4aab。recorded-unavailable映射黄Ⅱ等待交付，recorded-rejected映射柔红虚线及×；其余11可用与3Unknown按源分别呈现，不推native runtime，非输入历史来源线不再套当前输入问号。所有确定观察需非空证据引用。仅正常重启自有43872，未测试，尚无本轮真实渲染完成或人工验收结论。

## 2026-09-08 首次进入停留临时壳修复（未测试）

用户报告首次打开简化观测台后需手动刷新。源码中 loading shell 在 health ready 后执行 location.replace('/'+location.hash)，同路径/锚点导航未强制重新取正式文档。改为 location.reload() 保留当前路由并重新获取正式页；移除加载壳中的无效导航、禁用tab和模拟工作图，启动期间仅简短状态。健康请求有超时与连接重试，failed显示明确失败及重试，不循环刷新伪装可用。仅修改统一观测台纯HTML加载壳与本记录，不改服务路由、权限、缓存或正式页。依用户要求未跑测试、浏览器自动操作或语法检查；正常重启自有43872，实际首次进入体验待用户确认。

## 2026-09-08 主模块身份、全局工作与输入规则返工（未测试）

- 用户截图追加暴露画布右侧大片留白：新版Graph收起侧栏后未显式覆盖正文 `.page.wide` 宽度限制与 `.toc` 占位。本轮仅Graph作用域增加全宽article/workspace及隐藏目录规则，其他页面不改；保留用户缩放，不将截图60%视为自动缩放证据。未运行测试或视觉验证，自有43872正常重启，未称截图结果已验收。

- 用户明确要求立即修复，左上主模块而非任务/包编号；中央精确作者版本 `6682208dc8260bda32f0a0efbd5508581c8c774f`，准备/输入来源 `b56db75bf5dedcf368c8c8e554c11f35ba89ec2a`。导入对应作者变更，保留原有未提交UI修改；未修改原生身份、分类、状态或批准记录。
- 默认增加独立 package-inputs 来源，资源只读，解析器按资源字段/限额与 registry 版本、端点、重复输入绑定；失败保留包并报告来源缺口。K0/C0与原12项由revision3输入提供，不读取或硬编码用户HTML快照为实时事实。
- 工作条目使用独立稳定包键并保留原task_ids关联，B/C/K3不再压成一张Worker卡；不把一个共享Worker的运行状态复制给多个包。历史记录不再无条件进入当前工作画布，仍在历史视角保留。
- 卡片顶行改主模块及状态，原编号保留折叠身份来源；采用中央确认的7模块字典，附加模块另行显示。部分交付不再自动涂成交付就绪；已验收单独浅绿，已交付待验收不自动当作预览。
- 输入线使用具体交付名与状态，不再替换为“计划输入/点击展开”；显式同阶段输入组生成AND，来源为listed-only，不表示全量放行。准备记录用圈勾与“准备依据已取得”；未知用问号而非黄色阻塞。灰点线仅用于相应问题来源，不再表示全部计划输入。聚合保留每项标签、状态和来源。
- 用户禁止测试仍有效：本段未跑测试、lint、语法/几何脚本、浏览器自动检查，未宣称视觉或功能通过。正常启动自有43872预览，隔离cache key为w7-4-rules-preview，固定作者源6682208；中央43871未操作。新代码与来源未经测试，待用户查看。
- 剩余事实缺口：中央此次输入只明确K0/C0准备记录，其余当前阶段满足性Unknown；尚无依据的实时进行中/阻塞不能从包完成度或旧静态快照补造。后续需真实对应状态来源，不能以配色“补齐事实”。

## 2026-09-08 用户视觉优先返工（未测试，待用户查看）

本轮用户明确要求“不跑测试，先验收看效果”；按中央作者引用 `69ca1a4ff43e06801136044c0806ecbecc12b6ec`，使用用户指定的 `Orrery-动态演示版.html` 为视觉参考。下面上一轮83项测试不能作为本次修改的验证证据。

- 仅修改 experience 呈现与本记录：画布优先，Graph页侧栏默认收起且有召回按钮，12包入口改成折叠菜单；卡片按动态演示紧凑尺寸、编号/状态同列、较大标题、实心/虚线主副模块和单句进度重排，缩短图例与连线标签。
- 同一有向任务对聚合成一条显示线，全部原始成员保存在 members，线详情保留不同条件与原始版本依据；混合输入不显示全部就绪，不改写原生关系或条件。可以共同表达的原条件group/stage保留，不把多阶段合成一个阶段。
- 详情删除“这项工作做什么”与重复任务名、逐条免责/就绪接口长句，直接列进度与上下游输入。来源明细仍可展开。
- 未运行测试、回归、几何脚本、lint或视觉自动断言；只读取参考/源码、编辑和正常启动自有43872预览。没有声明本轮功能、几何或视觉验收通过。中央43871未操作；待用户看效果后再决定后续修改与验证。

## 2026-09-08 整合后返工：包进度、预览卡片与可读详情

本节是本轮候选证据，不是人工接受、中央集成或发布结论。以中央整合基线 `ab108f7`、返工授权 `e0de51c` 为起点；正常导入 `b5e5199ead12bfdde1ea0f48f7664f2e1bc9a95a` 与独立包进度资源/输入 `4bd73f92e06e2a4638ecc89458a9a6ea8dfeaf20`，祖先保留后的实现起点 `df523fb391d03bc82676f07fe0ea532ad039f6f5`。旧段的两输入、Plan-only 一律待安排与独立外壳结论不再代表本轮。

### 实现与边界

- 只改 Graph22 范围内 `planning_context.py`、`workstream_experience.py`、两份对应测试与本 Validation。新 schema/作者输入只读；旧 Plan v1 strict 不放宽、无 schema.py 注册、无真实历史/关系/批准/分类/生命周期写入。保全、Q2、EXCL writers、HTTP 安全路由、缓存机制、provider 预算与 root/template 服务源码未改。
- 独立 package-progress reader 仅读显式 committed 文档，默认保留 registry/conditions 并追加 progress 输入。验证字段、枚举、限额、时间、OID、文档引用路径与精确 registry/package 绑定；生产拒绝 fixture。相同绑定内不同观察 revision 可排序；重复/冲突或 registry 漂移不选 winner，原观察继续可读。来源 SHA/blob/内容摘要保留；作者记录不升格工具认证、验收或阶段执行许可。
- 12 包各自保留交付、整合、验收三轴。实际来源：Q2/EXCL 已交付且本地整合、待验收；DOC-DEMO 已交付、无需代码整合、待验收，明确 REL/DOC/VAL 作者映射；B/D 等部分交付不冒充整包完成，C 保留体验未通过/返工，K3 明确尚未开始。B/C/K3 共用一个 W7.4 任务身份，不复制 Worker 状态。单包任务卡可用正式包标题和明确模块作显示映射，原生 source 与编号未改。
- actual_tasks.deliveries 独立呈现为任务级交付，并保留 result/source/version；无包绑定时不扩散为全部包已完成。实时运行需真实 current 观察，过期会话不假装运行，也不抹去已有交付事实。
- 按已认可预览的既定视觉系统实现：编号/状态在顶行，标题次之，紧凑模块标签第三层，分隔线下为一句进度。正在执行/部分受阻蓝，阶段等待琥珀，待验收紫，交付就绪绿，未开始灰虚框；Unknown 不是红色。具体失败交付或返工范围用柔红虚线，不把整项任务涂成失败。真实四条件仍未知，不伪造黄色/绿色输入门；AND 保留。
- 详情按“这项工作做什么／目前做到哪里／还在等什么／会影响哪些工作”组织；按对方原生身份去重标题，但保留 B/C 等不同交付条件。无空过程区，未知模块明确标注，技术字段折叠到“依据与版本”；进度句不重复。

### 验证

- Python `unittest discover -s tests -p test_planning_context.py`：15 PASS（最终 0.044s）；`test_workstream_experience.py`：29 PASS（最终 4.962s）；`test_workstream_delivery_condition_sources.py`：19 PASS（0.022s）；`test_workstream_delivery_conditions.py`：20 PASS（0.039s）。共 83 个定向用例，不是全 suite，不重跑保全9组或完整 provider 压力。
- 新增覆盖生产 fixture 拒绝、未知字段/坏轴/坏时间/OID/越界引用、重复/冲突/未来 registry、已知观察保留、12包事实和同任务不同包、stale runtime 保留 delivery、人话依赖按身份去重但保留条件。8种隔离视觉变体使用真实 ELK 验证排版无节点重叠，ready/waiting/unknown 路由与门保持区分；正向门属于隔离 fixture，不是生产事实。已有刷新/晚到清除/选择恢复测试继续 PASS。
- 完整 JS `node --check` 与 `git diff --check` 通过。两份源码之外 root/template 构建与服务文件未修改，既有 parity 定向测试 PASS。
- Browser 实际访问独立 `http://127.0.0.1:43872/#workstream-relation-graph`：最终桌面执行视图 14 条目/21组关系，ELK ready/geometry=true；Q2 显示 W8.4 正式标题及已交付/本地整合/待验收，DOC-DEMO 与 B/C/K3 详情分轴正确。原生模块/任务编号仍稳定，来源备注为作者记录。
- 历史默认 30 条目、24组关系、1条单列未核实父引用；折叠的24条无已知关系身份展开后54条目，关系数不丢。模块总览8模块/10组跨模块关系。执行14和展开历史54卡片的可见 text bounding rectangles 均未超出卡片边界。
- 390×844：页面 scrollWidth=380、viewport=390，无页面横向溢出；详情四组可滚动、Escape 键关闭成功。返回桌面后恢复默认 viewport。检查了卡片层级、状态颜色/符号、模块标签、文字边界、页头/导航连续性、详情滚动、历史连线和键盘操作；reduced-motion CSS 保留并经源检查，未声称操作系统媒体偏好切换已实测。
- 保存真实页面截图：`C:/Users/1/.codex/visualizations/2026/09/01/01a05d61-c0fb-7de1-b9ab-867a38ec3b58/w7-4-progress-desktop.png` 与 `w7-4-progress-mobile.png`。原认可预览的本地 file URL 被 Browser 安全策略拒绝；未改用服务转发或其他绕过方式，视觉依据来自已读取的认可参考源码、既定 Design 和真实候选截图，不声称本轮做了两个浏览器页面逐像素比对。

### 运行、范围与剩余验收

- 独立恢复树 `D:/coding warehouse/project-orrery-recovery/w7-4-20260908`，branch `codex/w7-4-recovery-20260908`。导入后目标机械维护 Scope19/session current/gate clear；本轮未改既有 ack、peer、真实关系或生命周期。中央43871未操作。
- 最终自有隐藏预览 PID557932，43872；只停止并重启经本树 runtime marker、PID 和命令匹配确认的自有中间 PID504964/526488。`ORRERY_GRAPH_CACHE_KEY=w7-4-progress-preview` 隔离缓存，`ORRERY_PLANNING_AUTHORITY_SHA=4bd73f9...` 固定本次证据源，`ORRERY_TEST_NO_EXTERNAL_NETWORK=1`。默认产品仍跟随 committed integration ref，不强制固定该版本。
- 冷来源采集期间页面曾等待后台，后续成功激活；本次未修缓存或采集性能，也没有把健康/缓存就绪当作视觉通过。需要中央正常接回候选、更新作者进度后再次人工体验；未进行真实宿主上线、批准、删除/回收、公共发布或关闭 W7.4/整体目标。

## 2026-09-08 ADR-0048/0049：统一外壳、历史保真与父引用恢复候选

本节取代下方 ADR-0046 的独立整页外壳及旧输入覆盖结论；旧段仅保留审计历史，不是当前验收结论。产品主体提交 `d5ae404`，随后正常导入 registry revision 2（`d6ab02a239ae35002c61138a96e5cf79103d1ce2`）。本候选未被人工接受、集成或发布。

- 已消费中央提交的 ADR-0049 `4118ce4ead8b49b55e2096adce64abe07fc42612`、历史保真补充 `7fe733b901f5f3e4e45a5a94cb3008a5b90a6cf4`、预览输入关卡修订 `f12a09bdf6147f1213ce300b70ff9af4fc12622b`。仅扩展后的 22 路径范围；K3 保持暂停，未写真实关系、历史事件、批准或任务生命周期。
- 原统一页头、项目/文档导航和冷启动外壳保留。默认来源为 global-execution-registry 与 recovered-delivery-conditions 两份 committed Plan。12 包完整展示：B/C/K3 映射同一 W7.4 身份，Q2 映射 W8.4，EXCL 映射既有 EXCL；D/E/Q3/Q4/Q5/K6/DOC-DEMO 是各自稳定包 ID 的待安排展示，不新建 worker，不继承映射任务运行状态。
- 原生投影 52 身份/20 边保留，其中 11 条为严格归档谱系恢复；另保留 4 个原生历史版本事件。历史视图显示 24 组关系和单列的 1 条未核实父引用，不能把引用计作已验证关系。W5E→CI1 的原记录父引用具有一致源版本；CI6、W7.2.3 的两条缺父线索因 validated HEAD 与退休版本不一致而拒绝恢复（missing-target-source-version-drift）。不猜 W5C 等孤立任务关系。
- 缺失父归档引用与真实 relation records 分离，只有有效当前源归档、精确 OID/Git 证据、无歧义/损坏库存且无自环/环时可显示。父归档后来出现时回到原严格关系路径。引用只在历史和模块一跳上下文显示，不进入执行门、AND、批准或关系计数。
- 已持久 confirmed 版本在工作树删除或当前关系 stale/cancelled 后仍可读，详情保留 revision/time/actor/source/target OID，且明示当前不适用。浏览器真实核对 auto-derived-138a9d4d70d180d24a45f84e 的 rev1 active/tool 与 rev2 stale/human；没有把 proposed 升级为 confirmed。
- 11 项本轮定向检查通过：缺父归档 5 例、只读引用投影 1 例、隔离 linked worktree 正常删除后的 confirmed 历史保真 1 例、规划增改删/重映射 1 例、显式输入关卡/ELK/AND 1 例、实际 registry 全覆盖 1 例、退休谱系身份不伪装当前 1 例。未重跑全 suite；此前 ADR-0048 定向证据另计，不重复计数。JS 语法及 diff 检查通过，root/template 一致；HTTP handler（含 EXCL 安全路由）与基线源字节一致，首次校验编码问题改为显式 UTF-8 后通过。
- 真实 Browser：原 11 包逐一点击核对；正常来源刷新后 generation 89 自动显示第 12 包 DOC-DEMO，EXCL 选择保留，未改 HTML/cache 或伪造事件。历史默认折叠 24 个无已知连线身份，展开 54 节点；W5C 可搜索定位。默认历史 ELK ready/geometry 均通过，模块一跳 21 节点/18 关系/1 引用，保留 8 个外部上下文身份。
- 390×844 窄屏 clientWidth/scrollWidth 均 380，详情宽 356，无页面横向溢出；Escape 关闭详情，移动导航可到文档并返回图，历史 tab 与 CI1 查询保留。实际内联截图包括“补回父引用与未核实说明截图”“窄屏统一导航与历史关系截图”“历史核实保真与当前适用性分离截图”；无独立截图文件，不虚构文件路径。
- Frontend skill 将新黄圆角Ⅱ/绿圈勾限制为认可的输入关卡语义，保留竖 AND；只有显式 confirmed 的当前 stage satisfied/unsatisfied 才显示就绪/未就绪。现有四条件均 Unknown，因此真实页面不造绿色就绪或黄色等待。正向关卡仅在隔离真实 ELK fixture 验证几何，尚无真实 ready/repair 任务视觉验收，不造 REC-005 或 REC 模块事实。

### 尚未闭环的边界

`workstream_history.py` 的 `build_verified_closure_snapshot` 当前只有定义/导出，定向源码搜索未找到正常收尾调用者。本次保证已落盘历史不会因工作树消失而丢失，不能声称所有机械核实关系已经自动持久化。该 writer/收尾闭环缺口已报协调台，不扩大到无授权写路径。全预览体验、修复任务和当前就绪正例仍待中央技术审阅及后续真实来源验证。

## 2026-09-08 ADR-0046：新默认整页工作图（技术审阅候选，非人工接受）

### 授权与实施边界

- exact authority `55a0e66fd0a529b6d8a37937ceb1cb339768cf60`，Approved Design `docs/design/preview-aligned-workgraph.md`；实施起点 `16a4dc24af3c9dc92939d8369a7202c95c073c76`。原 worker/task 绑定不变，仅 `D:/coding warehouse/project-orrery-recovery/w7-4-20260908` / `codex/w7-4-recovery-20260908`；旧1192不再承载实施。
- Scope7声明17路径；本段实际改动新 `workstream_experience.py`、原Graph呈现接线、root/template unified builder、新owner测试和本Validation，共6路径。不改Core契约、server/cache、EXCL入口、Personal动作、作者Plan、全局State/DEVLOG、真实关系或历史writer。
- Q2 fresh期间遵守协调台稳定窗口，收到释放后续做。定向机械维护仅自身实际HEAD/dirty/integration，核对17路径的path/subsystem/authority/exclusive面完全相等，保留既有 `finding-6b4a6003403c75f54b94` / ack1/1。该次独立 session current、participation9 current、L0 allowed=true/hard_block=false；无peer登记写入或新豁免。

### 预览基准 → 真实界面映射

已完整阅读认可目录中的 `orrery-evolving-map.html` 及11份实际加载覆盖脚本，包括最终 labels-review / module-boundary；未移植模拟事件、REC/VIS编号、时间或审批控件。Browser直接打开参考file URL被安全策略拒绝，未改协议、起替代服务或绕过；视觉基准使用已读源码和原认可图。Frontend skill据此约束颜色、字号、留白、节点比例与交互，不重新发明营销式页面。

| 认可结构 | 新真实实现与本次画面证据 |
| --- | --- |
| 简洁Orrery页头、双主tab | 新默认shell只有执行视图/历史脉络；旧侧栏/文档树/lens不进入默认HTML。原源码保留，低频帮助注明3af3ae0归档；只隐藏server附加旧问答入口，不改其API。桌面截图：本任务“执行页真实交付关系截图”。 |
| 当前工作与后续交付 | 真实当前观察与已知交付上下文同图；旧active/paused无当前依据归“待核对”，不假装运行。保留4份显式Plan及未映射工作包清单。 |
| 历史任务演化、模块结构 | 53个身份/24条关系可读；模块概览8组/10条聚合关系，含明确未映射模块，不猜分类。桌面截图：“模块概览真实连线截图”。 |
| 模块→真实任务及一跳外部上下文 | DOC当次16身份/4关系/3外部身份，外部节点虚框；不递归扩大为整个连通分量。 |
| 具体阶段线、竖AND | W7.4→W7.5第一阶段预览、第二阶段验证分线；W8.1与G2→W8.3使用8px竖汇合条。固定版本仅详情可见；未确认/完整就绪缺口保留。 |
| 聚焦、默认关闭详情 | 节点/边/链路稳定ID定位；W7.4/W7.5聚焦使其他51节点淡化，返回全局可清除。画布内说明默认关闭，原文/版本另折叠。 |
| 窄屏、键盘 | 390×844测试（滚动条内clientWidth375、scrollWidth375）；清单包含5身份/5关系，Enter打开阶段边，Escape关闭。截图：“窄屏详情截图、Escape关闭与恢复正常视口”；已恢复默认视口。 |

截图均为本任务 Browser 工具实际内联捕获（2026-09-08约03:31–03:39 UTC），不是导出的独立图片文件；不虚构本地截图路径。最终小修后的正常重建与跨generation证据在后续补记。

### 有界检查与来源

- 新owner `tests/test_workstream_experience.py` 13项PASS（约1.13秒）：输入无修改/历史与当前分层/冲突、阶段与辅助身份、模块一跳/聚合、执行上下文、真实ELK竖AND及正交、异stage负例、新shell与template parity、新阅读状态fresh ID/删除/关闭、异步晚到切换与三次有界延后、ELK失败清除旧几何并保留同事实清单。
- 首轮10例中1例因ELK坐标浮点尾差约5e-14被严格相等误判；检查改为1e-7几何容差后通过，未把斜线改成直线来掩盖产品缺陷。原Core及旧UI21例未重跑，其旧导航/面板断言不冒充新整页验证。
- 读取现有隔离cache generation67，使用本地vendor ELK对4个真实视图定向布局：执行5身份/5关系/1汇合，历史53/24/1，模块8/10/0，DOC16/4/0；全部缺线0、非正交0、线路穿节点正文0。全历史53卡片实际浏览器字体边界检查溢出0。
- 实际关系来源仍为20条原生/历史关系与4条committed交付条件；辅助G2保留原身份，不新增主任务。3条历史正例不自动满足当前条件；Phase B尚缺满足依据，不等于failed。没有声称全部历史关系恢复。
- 正常隐藏serve沿用43871、自有cache key `w7-4-night-preview`、4显式Plan、无fixed authority和no-external-network环境；首启PID124716，核对本机进程与端口身份后仅停止自身进程加载后续修改，第二次PID185424。正常构建完成；未动43741/8765/8766、默认cache或其他任务服务。
- 当前backend未提供完整滚动阶段/验收/修复时间线；节点仅显示真实短观察和来源，不编造过程。无映射工作包不补Task ID。来源覆盖非全量、旧末态当前性未知、历史正例非当前ready等限制保留。

### 交付状态

新结构已实施并取得上述局部证据；必须先交Owner技术审阅，再由协调台安排体验验收；本记录不批准集成、发布或关闭W7.4。

### 最终源码与正常阅读恢复补记

- 产品源码 `5c41a95bcb0daad14cd2dc990a1397f6a03e5101`。最终隐藏服务PID273616，启动前核对PID185424确为自身43871命令与监听者，只停止该进程后正常构建；没有改server文件。完整页面正常读取新owner，presentation `node --check` 和 `git diff --check` PASS。
- 最终增加“全部session非current仍保留已知交付、但不伪装当前运行”与“搜索后外部身份数量只计可见项”两例；新owner合计15例PASS（1.698秒）。没有扩大到全suite或重跑旧Core。
- 真实Browser generation70→71：历史脉络/模块结构/DOC模块、查询W7.4、`condition:hist-w74-w75-preview`聚焦与详情、原始来源展开均保留；新代布局ready=true。触发背景为正常产品提交后的自身actual session/participation机械维护，未写假事件、cache或停止正常轮询。该次session current、participation10 current、Scope7/L0 allowed=true、17路径面不变。
- 最终候选链路选择W8.1/G2/W8.3后按真实ELK节点位置定位（scrollTop约151.33），保留1个竖AND、其余2节点淡化、详情仍关闭。补充实际内联截图：“最终候选的真实 AND 交付链截图”与“最终候选全页交付关系与阅读入口截图”。无AI图或模拟数据。
- 冷启动边界：最终冷启动曾显示 `serve_orrery.py:272` 的旧初始skeleton；完整构建后刷新可进入新默认整页。协调台已明确由中央接管server/root-template最小加载壳修复并保留EXCL路由，本worker服务只读边界不变。不能声称此候选消除了启动瞬间的旧UI残留，也不再要求用户额外决定。
- 前述历史来源恢复数量、真实状态未知、完整后端阶段历史尚缺、旧UI断言未重跑等边界不变。最终Candidate exact SHA以随后clean回执为准（后续仅测试/Validation补记，不改产品源码）。

## 2026-09-08 Owner 返工：刷新保留阅读状态（局部验证）

- 在 clean `5bcc864f4a7afe72f95d5e7ca13ea646c842ecdc` 上继续原 e5ce3c4/14路径契约；首写前按既有机械授权定向核对 scope 的 path/subsystem/authority/exclusive 面完全不变，更新自身实际 HEAD/dirty/integration，保留已有 finding/ack。独立 session current/stale[]、Scope5、participation4 current/findings[]、L0/allowed=true/hard_block=false，integration12c782fb。未扫描/修改活跃 EXCL 登记。
- root/template hydration 同步保存 conditionFocus 的稳定 ID、同事实列表展开和带稳定键的条件/任务来源、规划技术来源展开；不保存旧 selection.item。新快照重新查找真实条件/辅助身份；消失的端点或条件退出对应状态并显示提示，不恢复旧详情。用户主动清除聚焦、关闭详情/来源展开保持为空。
- 后台布局期间对仍可交互旧页面重读最新阅读状态；若异步布局期间用户又改变状态，最多重新恢复3次，持续变化则保留原页面、延后替换。新旧 article 分别持有自身 runtime，避免用户在旧图操作时串用新图状态。正常轮询/刷新仍启用，不改 server/cache 或原生事件。
- 新增阅读层3个 focused 测试通过：真实 remember/restore JS 的新对象查找、辅助身份、展开/清除/删除；root/template字节一致与晚到操作保护；真实 activate JS 的布局中清除及持续变化时有界延后。首轮第3例失败来自测试替身成功替换后仍返回旧 article ID，修正替身后仅重跑该例 PASS（0.134秒）；前两例 PASS（0.163秒）。未变 Core/之前21例未重跑。Python编译、两段JS node --check、diff --check通过。
- 仅核对并停止自身旧 PID48256，按原环境正常启动恢复目录隐藏服务 PID274696 / 43871；四Plan、w7-4-night-preview、no-external-network、源码PYTHONPATH不变，无fixed authority。正常缓存 generation62 / validated-cache-hit / provider_runs_since_start=0；初始 browser receipt atomic_swaps1/activation_failures0，ELK ready。实际打开 G2 双输入聚焦、事实列表、关系详情和作者原始来源展开；当前尚待下一次正常替换验证，不能以静止状态冒充刷新通过。
- 此返工先交协调台/Owner技术审阅，暂不发起用户体验。真实删除端点/交付版本变化和刷新中连续点击仅在局部模拟验证，不改真实来源制造条件；全UI suite与整体交付仍 Pending。
- 首次真实替换62→63，receipt atomic_swaps2/activation_failures0，聚焦3节点与列表展开保留，但详情丢失，故首次真实恢复验证失败。定位为旧恢复逻辑向仅展示用 SVG path 派发 click，而操作绑定在同组 `.wg-edge-hit`。已改为按当前稳定边 ID 找到当前组的命中区域再激活；测试替身也改为点击展示路径即抛错，仅重跑受影响用例 PASS（0.210秒）。未以首次部分保留宣布完成。
- 第二次真实观察通过：修正代码 `9e96faf5b7bbd87a6254989f9a479395826082b6` 已正常加载到自身隐藏服务 PID4748；核对后仅替换旧 PID274696，环境不变。按提交后的真实 HEAD 定向维护自身 session current、participation6 current、Scope5/L0/allowed=true/hard_block=false，未伪造事件。正常 API 发布 generation64 / ready / atomic-refresh-complete，refreshed_at `2026-09-08T02:39:04.288816Z`，provider_runs_since_start=2。
- 浏览器实际63→64原子替换：projection_hash 从 `d2ec43571c8de588ad04dabdca6fae619a3b78d868057b1c6599825860c8bd28` 变为 `02cfbd59a70d83e1a06ee99ddd9e60ad6c71b5053fb4be834ebbcb1dc614cb03`；focus=restored，仍为 W8.1/G2/W8.3 三节点、三边；ledger.open=true、`condition-source:hist-g2-w83-baseline`.open=true、inspector.hidden=false，详情仍显示真实 G2→W8.3/8cce2e2/cd009192/unknown/unconfirmed。receipt delivery_attempts2/offscreen_layouts2/atomic_swaps2、activation_failures0、page_blank_samples0/content_blank_samples0。未操作页面重建旧详情或注入任何 DOM。
- 边界：本轮真实代际替换只实测 G2 链；真实辅助节点详情、W7.4分阶段聚焦的跨代保留、删除条件/变版本及并发关闭由通用局部测试覆盖或待补，不宣称逐场景真实测试。receipt geometry_passed=false 沿用原执行图未完整几何验证的信号，ELK layout_ready=true；本轮不声称全局几何验收。正常固定版本证据不升级为当前就绪。最后只追加验证记录，不为文档提交重复重启/全采集。

## 2026-09-08 恢复后收尾：真实双输入与分阶段关系已验证

- 本节替代下节暂停前的 G2 阻塞判断；下节保留为诊断历史。G2 并非身份丢失：实际已验证 `auxiliary_sessions` 保留 `W8.2-G2-scope-confirmation-cas`，parent 为 `W8.2-graph-currentness-primary-visibility`，participation retired / claim released，交付 HEAD `8cce2e2723d44aef2cc21c62d7297e4c7f39c92b`。此前只连接主任务集合，漏接折叠辅助来源。
- 共享 planning_context 现在仅将被显式条件引用、具有真实父任务且无身份冲突的辅助记录列为 auxiliary_endpoints；不新增主任务、不改原生 relation/history/approval。Graph 按真实 ID 展示“辅助交付来源 / 已退役 · 非主任务”，保留 parent、参与记录来源和固定交付版本。未引用的辅助记录继续折叠；冲突或无真实父任务仍拒绝接线。
- 原 authority `e5ce3c4b9ea19ecd9582152827eb81cc5f033e45`、14 路径、原任务绑定不变。恢复握手 session current/stale[]、Scope5、participation3 current；唯一 W8.2 共享测试语义 finding 经 owner 定向授权确认，allowed=true/hard_block=false，无 Unknown 豁免。后续按协调请求仅维护自身实际 session/Scope observation、保留既有 findings/ack；participation 独立检查仍 current/revision3，无重复 CAS。EXCL 一次 fresh 期间六文件保持稳定，收到协调者释放后才写本节。
- 恢复后只新增并执行 3 个辅助端点 focused 用例：真实端点不新增主任务、真实父任务/冲突校验、未引用仍折叠，3/3 PASS（0.004 秒）。复用暂停前 18 个未变增量用例，本切片共 21 个 focused 用例通过；不重跑旧 20 个纯 evaluator、完整 UI 或全项目 suite。Python 编译、呈现 JS node --check、git diff --check 通过。
- 重启后仅启动自身恢复目录的隐藏服务 PID `48256`，端口 `43871`；原四 Plan、源码 PYTHONPATH、`w7-4-night-preview`、no-external-network 保持，未设置 fixed authority 环境。未触碰旧 43741 或其他服务、未手写 cache/生成站点、未跳过正常刷新门。
- 实际 HTTP 首次正常发布 generation `54`，ready/atomic-refresh-complete、provider_runs_since_start=1，refreshed_at `2026-09-08T02:08:21.716682Z`。Graph 与 Personal 的 planning_context 同 source_version `72b8d86151a8ef57b2d3607ca9739cfd06b996e7deb87eee7a711a53d1b1d061`；当次 Plan authority 从实际 integration 解析为 `71b2076f1c52be5237fefa88cecad5cf89c9204e`。52 主任务、20 原生边不变，增加 1 个辅助上下文；4 条条件 missing_endpoint_ids 全空，当前状态仍全 unknown/unconfirmed。09-05 加载10计划项、09-06/09-07 annotation-missing、09-08 加载4条件/1 AND；不宣称全计划覆盖。
- 桌面真实 ELK DOM：聚焦 W8.1/G2/W8.3 恰为 3 个唯一节点、原依赖 1 条和版本条件 2 条。W8.1 条件路径 `M373,186.5 L873,186.5`；G2 条件路径 `M373,402.5 L783,402.5 L783,186.5 L873,186.5`，共同落在显式 AND 端口；原依赖独立位于 y154.5。三个节点互不重叠，所有节点文字 bounding rect 均在节点边界内。100% 桌面截图分别核对两个来源和水平滚动后的 W8.3 汇合目标；“已知输入汇合，未证明完整就绪”保持。W7.4/W7.5 两阶段端口 y142/y174、固定 fe75fc2 与缺验证证据的语义仍在本次实际 DOM 中保持。
- 390×844 移动检查：聚焦按钮换行，页面 clientWidth/scrollWidth 均380；通过原生 accessibility Expand 和键盘 Enter 打开 G2 事实边详情，面板 x8..372，截图核对完整 `8cce2e2…`、cd009192/原文路径/第730行、unknown/unconfirmed、AND 覆盖不完整。临时 viewport 已 reset。浏览器与前端技能用于真实 DOM、几何、键盘和响应式核验，不作为来源真实性替代。
- 明确保留体验限制：共享来源持续变化时页面会显示上次快照/正常刷新，片段更新会重置聚焦与事实列表展开状态，期间发生 locator 超时/节点 detached；以新 accessibility 状态和原生 Expand 完成检查，未注入 DOM 或修改服务刷新机制。generation54 是已核验发布快照，不冒称最终提交后永远新鲜；后续详情观察已解析到 integration `12c782fbd172f78ce1e955a423916f5f95bbe46d`。
- 候选交回范围：真实来源→共享上下文→两组真实关系链的只读切片完成；全图关系补全、当前就绪/原生确认、自动刷新保留交互状态、人工体验接受、完整 UI suite、根集成/Promotion/发布和 W7.4 关闭仍 Pending。预览 <http://127.0.0.1:43871/#workstream-relation-graph>；不自动推进后续契约。

## 2026-09-08 暂停前历史：部分验证，曾判断 G2 身份端点阻塞（已由上节纠正）

- 消费authority `e5ce3c4b9ea19ecd9582152827eb81cc5f033e45`，导入HEAD `ebf47ff64beddfcfd779280e872145f190a44e48`；恢复目录 `D:/coding warehouse/project-orrery-recovery/w7-4-20260908`，原任务绑定不变。首写前独立检查clean、session current/stale空、Scope4及14路径一致、participation2 current、allowed=true/L0/scope-unchanged/hard_block=false。未新增任务、修改旧1192或扩展写入面。
- 设计简报：沿用现有中文控制台与ELK；单一真实任务身份，固定版本输出连到消费阶段端口；显式AND只解释已知输入汇合，来源缺口和当前Unknown就地显示。保留100%可读字号、键盘详情和移动端事实清单，不以新卡片网格替代关系。
- 已实现bounded source adapter及共享planning_context、真实Graph条件端口/来源详情；不从作者观察推导当前就绪或批准。严格旧package parser不变；原始观察独立保留，确认/freshness不由定位字节自动认证。最多8个显式Plan/16个额外唯一引用、单blob1MiB/总8MiB；成功及失败Git读取均在单次集合内去重，不做扫描或网络。catalog交付缺consumer requirement revision绑定时只列gap。
- 本段仅改6个授权路径：Core planning_context、新source owner、Graph presentation、两个focused测试文件、本Validation。纯evaluator/schema、CLI/server/cache、真实relation/history/approval、W7.5及四个root/template接线文件均未修改；原接线已经传递完整context。root/template两组diff --no-index均exit0。

### 本段验证证据（非整体完成）

- 新source owner先运行14个focused用例全部PASS（0.013秒），随后仅新增失败引用去重、跨文档重复group端口两个用例各PASS；Graph新增两个局部投影/通用端口检查PASS（0.059秒）。本段共18个新增focused用例通过；未重跑未变20个纯condition测试、完整UI suite或全项目suite。
- Python编译、呈现JS node --check、git diff --check通过。serve正常构建44 ADR / 6 State / 5 snapshot / 271 classified docs；AI Provider未启用，未调用AI。生成站点未手写/提交。
- 实际固定作者输入 `e5ce3c4b9ea19ecd9582152827eb81cc5f033e45` 四Plan全部保持配置：09-05 Plan加载10个package；09-06及09-07 Plan缺版本化marker，逐项保留annotation-missing；09-08映射加载4个requirement/1个显式AND组/3条作者观察。不宣称发现全部有效计划。
- 两个实际source blob原始字节SHA256与作者记录匹配：internal coordination `6bee60510925dc4e9b4c99693706c1a1df0cd1cf281e3c35f09774b234d996dd`，scope revision15 heading位于730行；W7.5 Plan `5681aa7091c2af2c7c5ff21f0e0cadc1d3b0021e2dcea122a70d23eb46bd52e2`，amendment1 heading位于106行；均固定cd009192。5dc7e54/8cce2e2/fe75fc2三个delivery commit定位成功。前三个条件仅标原文记录已交付；四项当前state均unknown/confirmation unconfirmed，W7.4 validation没有观察而非failed。
- 真实HTTP首次发布generation52、ready，Graph/Personal共享source_version `76453fd890427705085ad74ce2221e833ce46d511808447fefc200defed5a04d`，52实际身份、20条原关系、4条附加只读条件。Personal `/api/v1/personal/tasks`中projection.planning_context同版本、同四Plan覆盖；没有新增实际任务身份/原关系写入。
- 最终HTML桌面DOM：ELK layout-ready=true；W7.4/W7.5各一节点、Phase A preview与Phase B validation两条独立边，均标fe75fc2固定版本；输出/输入端口y分别142/174、实际两条路径y154.5/186.5，不重合。两节点文本bounding rect均在自身矩形内；图宽1246保持100%，较窄桌面使用画布水平滚动而非缩小字体。
- 真实键盘Enter打开Phase A详情：标题“版本化消费条件 · 确认待核对”；显示完整delivery SHA、cd009192/path/精确条款第106行及unknown/unconfirmed/无执行权。Phase B详情保留无匹配满足证据。没有把当前任务HEAD改成旧交付SHA。
- 390×844移动视口检查：页面clientWidth/scrollWidth均380（滚动条占10px），无整页横向溢出；聚焦按钮换行；同事实清单可打开Phase B及来源详情，面板在x8..372范围；视口override已reset。桌面截图核对独立端口/三行边标签，移动截图核对覆盖与缺口文案。前端技能影响仅此可读性与响应式检查。

### 阻塞、运行状态与交回边界

- **不能宣称两条链全部恢复**：`hist-g2-w83-baseline`引用的producer `W8.2-G2-scope-confirmation-cas`不在本次真实Graph/catalog identity集合。当前只有 `W8.2-graph-currentness-primary-visibility`、W8.3等不同ID，不能猜测二者相同或复制任务。W8.3组保留AND两项已知输入/complete_coverage=false与“已知输入汇合，未证明完整就绪”，真实画布只显示W8.1/W8.3与缺失G2诊断；原W8.1→W8.3依赖观察也保留，不覆盖成新条件。
- 需要owner核实committed映射的G2身份绑定，或通过单独授权的真实身份保全入口恢复已存在端点；本14路径范围不允许真实身份/关系补录，本段未实施。G2缺口不同于ELK失败，重试布局不能修复来源身份。
- 预览URL仍为 <http://127.0.0.1:43871/#workstream-relation-graph>，仅本恢复目录隐藏服务；最终PID603836。中间PID26636/618156均核对命令/cwd及监听后仅停止自身，为本段呈现修改重新正常构建。未操作旧43741、8765/8766、默认cache或其他服务。
- 四Plan环境、`ORRERY_GRAPH_CACHE_KEY=w7-4-night-preview`、no-external-network及恢复源码PYTHONPATH保持，fixed authority环境未设置。首次generation52为本段实际来源发布；随后源码修订触发正常manifest漂移。最后检查服务报告refreshing/cached-stale、provider_runs_since_start=3、source-fingerprint-changed，仍返回已验证generation52；该缓存不冒充最终源码新鲜采集。未手写cache、waive120秒门、失败重复压测或为文档提交再重启。
- 交回clean候选供owner审阅与G2来源修正；全图所有关系、G2完整双输入可视链、当前就绪证据、人工体验接受、完整UI suite、根集成/Promotion/发布、W7.4关闭均未完成。后续State/DEVLOG事实建议由唯一整合者同步，本分支未改根入口。

Date: 2026-09-07

Status: Real-source chains and bounded G2 refresh reading-state retention validated; Owner review, human acceptance and overall delivery Pending

当前阶段：K1a/K2首段改为真实身份执行/演化/模块关系，共用单画布；未映射计划留在图外覆盖清单。实际就绪、阶段和修复对象不足明确保留，不复刻模拟闸门。本段不恢复夜间Goal，不自动进入K3–K6；人工接受、UI suite、真实迁移及整体交付仍未完成。

Plan: [K1a/K2启动修订2](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md#2026-09-07-启动修订2原w74实施k1ak2首段交真实页面验收)

Design: [统一规划接入及机器可读契约](../design/durable-task-retention-and-resumption.md#10-统一规划接入让安排真正消费项目状态)

## K1a/K2启动修订2：真实身份执行图（当前候选）

### 启动修订7：一次运行更新与独立只读交付条件（恢复后focused验证完成；真实来源适配Pending）

- 2026-09-08环境恢复：Owner定位startup-cleanup快照`0bfb7bb47f5063091492a13037f36b5c2af5a66a`（parent `581b4dcf59ec64c18154c7cfcdc6cd82f9611926`），将其保全到locked linked worktree `D:/coding warehouse/project-orrery-recovery/w7-4-20260908` / `codex/w7-4-recovery-20260908`。本Worker独立核对该clean HEAD、四路径快照差异、session current/stale[]、Scope2原四写集/原任务绑定、participation1 current/findings[]；integration_oid为环境恢复线`cd009192222f430dd995493638996bdd0d814ab9`，产品authority仍`29b03e3210d7654752b9e920522ff5d664328367`。对已核对scope observation执行纯gate评估allowed=true/hard_block=false，不重新扫描peer或刷新登记。恢复目录独占执行，未写旧1192。
- 恢复快照中存在独立schema注册、新Core模块、19个测试和原Validation开工段；Core最后的32768值/depth20边界、路径语义拒绝及同事件版本hash冲突修正均在。清理前尚未成功追加的输入边界测试本轮补齐；快照不是最终验证通过证据，不声称恢复了本次范围之外全部dirty。
- 本轮完整受测代码/测试版本为`3c6239fa61c7e522013cc27bd121fe0cf02f3b49`（Core源码来自上述恢复快照，本提交补齐边界fixture）；之后仅收口本Validation，不将环境恢复提交或快照名当成产品验证。
- 原运行更新证据（恢复前，不冒充新恢复环境验证）：旧记录PID451408已不存在；独立核对真实监听PID12688命令/cwd均为1192后，仅正常隐藏重启自有43871一次为433020，三Plan/隔离cache/no-network配置保持。先validated-cache-hit，随后正常activate启动一次provider，HTTP ready/generation50/provider_runs_since_start=1，captured_at=2026-09-08T00:12:32Z、refreshed_at=00:13:26Z，约54秒，未放宽120秒或重试。真实DOM显示13身份/2依赖/0来源线/1上下文、ELK ready且单SVG，两条边分别为实现/整合前置（提议/待核对）；W8.1详情candidate validated与runtime paused独立，交付引用/就绪缺口保留。Owner后来已停止433020；本轮不重新启动服务，不将43871写成当前可用预览。
- 接口：`validate_delivery_conditions(value: str | dict) -> dict`返回隔离的严格结构/成员校验输入，拒绝重复JSON键、未知字段/版本、非法引用、跨scope/阶段/checkpoint或虚报完整的AND成员，完全相同observation_id幂等；`evaluate_delivery_conditions(value) -> dict`返回逐需求五态与原因/完整观察、独立confirmation轴和显式组members_by_state；`describe_legacy_condition(required_for)`仅返回legacy-unspecified/unknown。三接口固定caller-supplied、sources_independently_verified=false、read_only、writes/network/execution=false；不解析引用、不执行Git、不认证调用者assertion/source_resolution。
- 版本依据：requirement revision、producer、consumer scope、delivery head/scope/kind精确匹配；旧版或stale观察不能满足新版本。缺失/unknown不默认unsatisfied，只有匹配的明确负面观察才形成unsatisfied；同版正负或同事件版本不同hash保留conflicting，不按时间挑赢家。相同阶段显式all组只有输入成员都满足且声明覆盖完整才all-satisfied；覆盖只是caller声明，all_requirements_discovered恒false。关系确认/撤销/确认revision/freshness另列，提议或撤销不因条件满足被升级为confirmed；all-satisfied也没有执行/验收/关闭权。
- 规范fixture为`tests/test_workstream_delivery_conditions.py::canonical_fixture()`：一条validation/passed版本化交付、消费者implementation/phase-a、完整all组及匹配观察，confirmation仍proposed；可供后续adapter复用字段结构，不能作为实项目依据。另覆盖同交付不同消费阶段、部分满足+unknown、版本漂移、撤销、重复/冲突、原发生时间Unknown和补录时间、无IO/无输入修改。限额128需求/64组/256观察，输入1MiB、32768值、深度20及schema文本限额，不增加新依赖或存储。
- 失败历史保留：恢复前首次新增owner为18 tests/0.027s，17通过、1结构负例失败。冻结schema正则允许source_authority.path=`docs/../secret.md`；资源未改，按设计的非法引用语义检查补充路径段拒绝，不绕过strict或开放路径读取。随后失败组与新增同事件hash冲突2 tests/0.004s PASS；再加入总值边界后，最后测试追加/提交遭工作树清理中断，彼时无最终Candidate。本次在恢复环境补齐边界fixture，最终仅新增owner `python -X utf8 tests/test_workstream_delivery_conditions.py`：20 tests/0.034s/OK；相关Core API imports、diff --check PASS。没有重复schema资源自检、旧测试、UI suite或全项目扫描。
- 本段真实source adapter/committed来源解析、历史关系补录、Graph消费新条件、真实阶段AND/局部等待、人工体验及旧执行门改造均未接线；不因纯函数PASS或旧DOM局部结果宣布关系补全。保持四路径、冻结schema及旧capture/writer/执行门/A产品/W7.5不变，无服务重启、真实事件/迁移删除/push/main/release/helper/Goal。恢复后提交导致HEAD/dirty变化，后续登记由协调者按实际下一动作处理；不自行waiting-for-user/关闭或推进下一契约。

- 已读取并登记authority `29b03e3210d7654752b9e920522ff5d664328367`的启动修订7/恢复修订5运行更新许可、ADR-0043、Approved Design及Pending。schema bootstrap `26e3b821ded7c923ebedafef38854a832d202d81`只读，未重复资源自检。首次写入前clean HEAD `581b4dcf59ec64c18154c7cfcdc6cd82f9611926`，独立inspect session current/stale[]、Scope37/integration匹配/四路径/原绑定、participation20 current/findings[]。不改资源或原A产品/旧执行门。

### 启动修订4 A：已有证据投影修正（代码候选；真实页面验证受限）

- 已读取并登记exact任务说明`757195b0ec34c43ff126c22a80e693a3458f45b9`的Plan启动修订4 A及对应Pending；B仅由协调台准备，不属于本Worker写入权。首写前HEAD为clean `961321e0a8d1b1accad0e08f2afb83a45edeeff2`，独立inspect session current/stale[]、Scope34/integration_oid匹配、原任务绑定及六路径一致；participation18 current/findings[]。保留原候选，不写其余产品面，不补录真实关系或触发provider全量重采集。
- 产品源码`6624c3378bd3c3df382dea5354536294ded78587`仅修改Core reader、Graph projector/presentation及reader测试。`task_observation_present`区分身份存在和任务观察；旧缓存按明确origin/已有历史或状态观察兼容。relation-only不进入当前执行基底，也不因选中被强塞进去；有直接可见关系时仍可作上下文，模块目录身份不删除。
- 依赖短标签显示required_for和提议/历史/待核对，不把阶段条件写作已阻塞。详情分列消费阶段、lifecycle、certainty、evidence_status及全部当前输入的阶段来源。相同端点不同阶段不按最新合并；Core边与effective capture阶段冲突时保留两份观察、标记分歧而不覆盖成新阶段。当前缓存W3→W3.1只含integration提议，未包含协调台提及的旧implementation来源；页面明确历史覆盖待核对，此来源缺口未解决，不能冒称已展示缺失版本。
- 候选观察、v2交付引用、v1历史和v2状态观察分别可展开；保留已有事件ID/revision/时间/引用/历史Git版本，运行paused/active不覆盖交付，交付不推导accepted/closed/可消费。projector额外保留已验证格式的candidate_sha；旧缓存没有独立candidate_sha时明确缺失，不拿head_oid代替。无交付字段显示具体缺口；无连线卡片及同事实列表写“关系尚未补全”，统计与图例分别计依赖、来源和上下文。
- 允许的纯fixture增量测试分两次各执行一次：准入/交付字段保留2 tests/0.006s PASS；随后新增历史和状态版本保留1 test/0.004s PASS。未重跑旧7例或UI suite/全项目检查。最终Python imports、嵌入JS node --check、diff --check PASS。Core/capture阶段冲突分支及完整UI几何仍未自动回归。
- 使用只读已有current.json的generation42调用真实browser-delivery构建（1,951,544 bytes）及实际JS纯视图函数，不写缓存、不启动provider。全筛选执行结果13身份/2依赖：W8.1→W8.3“实现前置（提议 / 待核对）”、W3→W3.1“整合前置（提议 / 待核对）”，两者certainty=proposed、evidence_status=unknown。相较旧14身份，仅`U1-U2-integration-baseline`这个relation-only端点退出当前执行；身份仍在原50节点来源中。此为真实缓存上的非浏览器增量计算，不是DOM/截图/新数据代验收。首次内存诊断命令因PowerShell引号转义SyntaxError，改为内存here-string后成功；未重复provider或改真实输入。
- 本轮没有请求Graph API、重启或改动43871服务，没有实际加载新源码的DOM证据。只读检查发现serve_orrery/browser-delivery在进程内持有展示模块；Graph cache在manifest不匹配时会启动_refresh，现有入口没有可保证禁止provider的cache-only重载模式。本轮明禁全量重采集且server/cache不可写，故不冒险重启、不通过浏览器隐藏状态注入新代码。需要协调台明确一个不重采集的受支持展示交付入口，或另行授权必要运行更新，才能完成真实页面增量验证；最小涉及入口为`serve_orrery.py`的browser_delivery路径和cache.activate行为，目前只读，未扩写。
- 保持原43871实例与URL，不动旧43741、W7.5、schema/writer/CLI/Personal/其他服务/真实记录/迁移删除/push/main/release，无helper/Goal。提交后的版本登记由协调者按后续实际动作处理。A只作为局部代码候选交owner技术审阅，运行时验证和缺失阶段来源仍未完成，不单独要求用户再次接受稀疏图，不宣布关系补全或推进B/后续契约。

### 同范围标签回退返工（真实页面已核对，人工接受仍Pending）

- 任务说明仍为 `9c034901efdadfaadeb88bbcb93f2c69d876e82c`，clean基线`8a372d41e7ae910a2b4ddcc4b875480e90aa821a`。首写独立inspect session current/stale[]、Scope31原十路径、participation16 current/findings[]；登记本revision，只修正缺简称/泛称身份回退，不更改登记。
- 标签源码已提交为 `06f517ee54eebbbd3b4a879cf45461196847aca5`。恢复收口前独立核对相同HEAD、session current/stale[]、Scope32及原十路径、integration_oid仍为上述authority；participation17 current/findings[]。首次诊断脚本误用顶层session_state键而报KeyError，按实际嵌套session.state/record参数修正后inspection成功；没有改登记或waive安全门。
- 真实43871页面：W8.7卡片显示“已登记模块 · 简称待补”和“W8.7 · 任务记录”，详情同时显示`context-routing-research`及缺简称解释，不再把显示字典缺项称作模块未登记。没有猜测或写入新简称/模块登记。
- 全模块真实卡片分别完整显示`PO-W4-PERSONAL-OBSERVATORY`与`WINDOWS-LAUNCHER-CONSOLE-FLASH-HOTFIX`，详情标题保留相同稳定ID、项目模块分别为`documentation-system`与`release-and-toolchain`。卡片宽320，高分别124/146，长ID按现有换行规则完整显示，不以泛称“任务”覆盖身份。
- 模块→演化保留所选Windows稳定ID及详情标题，ELK ready、单SVG、14个唯一节点，文字边界越界0、节点矩形重叠0；回到全模块为50节点/50唯一ID/12条来源关系，ELK ready、文字越界0、重叠0。采用Browser技能的真实DOM及截图检查，没有用隐藏状态或模拟图冒充证据。
- 已核对原PID200276命令/cwd/43871监听，只停止自有树并隐藏重启为PID451408；短命子进程已退出的taskkill提示保留，不涉及其他服务。沿用三份显式Plan输入、`w7-4-night-preview`隔离cache和无网络配置，无固定authority环境覆盖。一次HTTP观察为cached-current/generation36，captured_at=2026-09-07T22:26:12Z、refreshed_at=22:27:13Z；这是已有有效缓存供新标签源码渲染，不声称本次重启重新采集全部事实。
- 复用标签提交前Python导入/嵌入JS语法检查；本轮只追加有界真实页面检查及diff --check，没有重复reader测试、UI suite或全项目检查。旧43741截图不是本轮验收对象，未恢复其服务。人工可读性接受、完整UI回归、不同generation恢复、阶段AND/就绪/修复对象及全局Plan覆盖等原缺口继续保留；本轮没有新产品写入、身份/关系writer或后续阶段推进。

### 首段实现与既有验证（保留）

- 已读取任务说明 `9c034901efdadfaadeb88bbcb93f2c69d876e82c` 对应 Plan 启动修订2、Approved Design 首段及 Pending Validation。基线 clean `b627b6b6be727778933547700228d007f7390a45`，保留修订10成果。
- 首写独立 inspect：session current/stale[]，Scope30、integration_oid=`9c034901efdadfaadeb88bbcb93f2c69d876e82c`，十项 expected_writes 与本段一致；primary participation15 current/findings[]。登记本 revision，不扩写 schema/writer/服务/W7.5。
- 顺序实施 K1a reader 与 K2 真实预览；仅 reader 新文件的 focused 用例获准执行，UI suite/全项目验证须等人工可读性确认。
- 产品源码 `5fee80f808dc75600d64767efa8d211b82f9f4f5`，共五个产品文件、新reader测试与本记录，均在十路径中；两个 Graph builder及原UI测试文件未改。新只读覆盖字段说明explicit-config-only、不声称全局发现；去重不覆盖矛盾观察，缺Plan或缺对应记录不清空已有身份。保持原v1 strict字段、全局64包/128边、8输入等边界，不更改schema/writer。
- K1a执行 `python -X utf8 tests/test_planning_context.py`：7 tests / 0.015s / OK。覆盖多显式Plan同任务去重、缺注解保留catalog、无映射包不补任务、缺映射记录、重复身份矛盾、版本/类型/未知字段拒绝、跨Plan重复包仍拒绝。只用临时目录与受控reader输入，目录保持空，无真实事件或全套Git实验；reader此后未改，未重复运行。
- K2默认“当前执行”只画已有身份；另有“任务演化”“模块关系”及受控旧版追溯，共用一个SVG。历史目录身份在projector过滤之前完整保留；模块按明确模块字段加一跳直接外部端点，不递归扩展，不从名称猜模块。未映射计划项列在画布外，Plan条件不变成执行边。新视图卡片高度随标签行数计算，ELK使用同一尺寸、侧向端口和边标签；保留100%可读起点、缩放、滚动及默认隐藏详情。
- 真实失败保留：初版 `bfc5bd0` 后台发布失败，旧快照明确stale，不作新候选验收。定位为取消历史过滤后遗漏 `projected_node_ids` 定义；`5fee80f` 恢复同源完整身份集合引用后重新正常发布。未修改cache或绕过校验。旧SVG路径的Playwright click/press被宿主拒绝，随后AX关系按钮成功打开真实来源详情；未冒称两种接口均通过。
- 最终真实发布generation30、ready，captured_at=`2026-09-07T21:56:35.500258Z`、refreshed_at=`21:57:09.316356Z`，约33.82秒。Graph投影50身份/19边，Personal actual_tasks也50，同source_version=`0a964d6205b7a15a4ca67aa02f1dda847e6ef7758f104acb71448fa0bdee2a50`；一次暖态Personal请求260ms，不作为benchmark。最终Validation提交后的派生版本未再测。
- 显式来源配置三份：持久任务Plan、安静协调Plan、新任务模型Plan（均来自已提交integration_ref）。第一份10个注解包/1个映射身份，其余两份缺版本化注解；真实DOM逐份显示缺口。旧D/E及Q2–Q5未映射项仍在覆盖清单，不被新K计划吞掉。全局有效计划自动发现、ADR-0042后续入口逐项正式映射、未知项完成/暂停判定均未实现，不能声称全覆盖。
- 最终DOM：当前执行14任务/2待确认依赖/1历史端点；全模块50节点/50唯一ID/12条接续来源线，单画布数1、节点矩形重叠0。协作模块20任务/8关系/2外部一跳端点，模块节点文字包围矩形无越界（实际卡宽320）。W8.3选择从模块切到演化仍为同一ID，节点详情保留候选/运行/证据/范围独立轴；关系详情保留Core source/target、证据引用和阻塞阶段Unknown。
- 图不生成AND：现有输入没有足够阶段/版本/就绪依据；proposed/stale依赖不标成确定阻塞，active与依赖观察并存标“输入状态待核对”，不推断还能独立推进。历史关系不生成当前闸门；现有首段无明确修复对象记录，显示缺口而不新造relation enum。真正阶段AND、就绪/阻塞变化情景仍待上游契约和后续授权。
- 浏览器检查了节点字体/换行、动态卡高、选中身份、关系详情、图外覆盖、缩放起点、模块连线和窄屏布局。390×844时文档clientWidth/scrollWidth均380；窄屏详情及同事实清单可读，检查后恢复默认尺寸。Browser的read-only DOM不支持getBBox，改用可用的getBoundingClientRect核对；未绕过浏览器限制。frontend-design-codex技能用于沿用主题、任务优先和渐进展开，未引用模拟图作真实证据。
- 最终所有修改Python及嵌入JS语法、diff --check、两组root/template parity通过；无UI suite/全项目验证。完整鼠标缩放/拖动、主题切换、无源/坏源浏览器情景、不同generation自动恢复、长标签极值及完整ELK交叉/碰撞回归尚未覆盖。人工可读性接受仍Pending，不把局部DOM观察当用户接受。
- 服务边界：先确认43871无监听才启动PID170960；失败修复后核对该PID命令/cwd，仅停止自有树，隐藏重启为PID200276，cwd1192、原cache key `w7-4-night-preview`、无网络默认不变。一个预览标签保留，未动其他服务/W7.5/真实历史/迁移/删除/push/main/release，无新helper或周期性扫描。URL：[真实Graph](http://127.0.0.1:43871/#workstream-relation-graph)。候选交协调台/主owner审阅，不自行关闭、waiting-for-user或推进K3–K6；全局入口/State/DEVLOG由唯一整合者同步。

## 修订10：单画布与按需历史（历史切片）

- Authority `f1520d6bdc4cae131f09f8662f8c7148e7a69c75`；暂停前源码 `2d2c6479bc8a1d71ed4a1332d1a408e5016e8136`，恢复时仅 presentation.py 的三行引擎控制修改未提交，原样保留。
- 恢复写入前独立 inspect：session current、stale[]，Scope28、integration_oid 与 authority 一致，原七项 expected_writes 不变；primary participation14 current、active claims、findings[]。本段登记该 revision，未重复全量 Scope 刷新或豁免 Unknown。
- 最终产品源码 `37aa2ef3df7ec5677c5c551b2b0dcf897e48be4b`。仅四个产品路径与本 Validation；两个 build_workstream_relation_graph 入口未改，root/template 两组仍一致。Python/JavaScript 语法、diff --check、模板一致性通过，未启动 suite、fixture、helper、夜间 Goal 或其他工作包。
- 默认计划与唯一实际身份共用原 `[data-wg-svg]`；实际追溯切换复用此画布。历史默认 compact，关系类型与完整历史收在按需入口；不修改底层关系/分类/Core/cache。计划完成依据缺失时明确说明，不计算百分比、不用任务等待验收推算工作包完成。
- 刷新状态恢复改为批量设置筛选后一次布局，保留计划选中 ID、来源展开、实际筛选与视口比例；详情通过新快照节点查找，不移植旧 source item。实际/计划切换立即更新详情类型；实际筛选不包含所选身份时不把整个图误变暗。计划 ELK 失败保留来源入口，不冒充已启用旧版布局。
- 真实 DOM：单画布数1、计划节点11（10工作包、1唯一实际身份）、14条计划条件/映射线。点击“让任务记录长期保留”→“定位关联任务”选中 `task:W7.4-workstream-history-relation-decision-ux`；两个已映射工作包不复制任务。点击“追溯此任务的实际关系”详情切为新的 W7.4 独立生命周期/运行/证据/范围轴；返回计划仍保留对应任务选择。
- 历史展开实读：full=true、ELK ready、26张显示卡片、17条显示线；不是完整 Core 35节点/19边的同一统计口径。空冲突同一画布显示“当前来源未返回已确认冲突；不代表已全面审计、没有冲突或可以安全并行”，frame高190px；最终样式同时解除外层560px最小高度。没有把比较建议变成冲突或系列变成依赖。
- 桌面截图检查了单区域层级、中文节点、连线、选中详情、100%可读起点和较紧凑摘要；390×844窄屏下 document clientWidth/scrollWidth 同为380、无页面横向溢出，单画布仍ready。移动详情及同事实清单均可打开，清单11项与节点一致；检查后恢复默认尺寸。frontend-design-codex 技能用于沿用现有主题、压缩控制区与渐进展开，Browser技能用于真实截图/DOM交互；这些是技术观察，不是维护者接受。
- 最终源码服务真实发布：captured_at `2026-09-07T14:37:26.993385Z`、refreshed_at `14:37:56.078990Z`，约29.09秒，provider_runs_since_start=1。Graph ready/generation28，35投影节点/19关系/50实际身份；Graph与Personal的 source_version 同为 `d146188100d4ef64a77e4f350602d26586e4b7ef579507799c1333a9dd99a721`，两者 actual_tasks 都50。暖态 Graph HTTP84ms、Personal tasks236ms，仅一次有限观察，不作性能基准结论。
- 本次正常源提交/服务重启确实引发后台刷新，但前后可见 generation 都是28、source_version不变；因此不能声称已实测不同generation的选中/折叠恢复。该分支只有静态核对，仍Pending；未为造出新版本写事件/Plan/cache。无计划配置、布局失败、主题切换及完整回归也未新增运行情景。Validation最终提交之后的派生快照未重测。
- 资源边界：恢复时43871无监听，启动唯一隐藏PID58596；最终重启前核对其命令/cwd，仅停止该自有树，再以相同命令和cache key启动隐藏PID89284。命令 `C:\Users\1\anaconda3\python.exe -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser`，cwd1192，cache key `w7-4-night-preview`。未操作其他服务、默认cache、真实历史/迁移/删除、W7.5、main或release；保留一个预览标签供人工审阅，无额外后台诊断。
- [Graph候选预览](http://127.0.0.1:43871/#workstream-relation-graph)；[Personal原同源入口](http://127.0.0.1:43871/#personal-observatory)。交回唯一协调者/产品owner审阅，不自行登记waiting-for-user、关闭、接受或启动后续阶段；State/DEVLOG与全局入口由唯一整合者按上述候选事实同步。

## 修订9：单次投影Git查询复用（历史切片）

- Authority `9a378b520ff030fdbbea8cfa401ccc1f3cb2e4d9`，起点`8799c075b6ff24fb0cb6b4bf6fdf03b7881dc667`；首写独立核对session current/stale[]、Scope23 confirmed-local、六项expected_writes及primary participation current/findings[]。源码`5c8bd6e472ada2e68d308a0b96f0c2dec7de9c8c`，仅五个代码路径与本Validation。collaboration/workstream_relations只接只读wrapper，mutation runner/guards/Scope/lifecycle/关系语义未改。
- provider显式进入独立ContextVar作用域，线程owner检查、嵌套fresh状态、finally清空并恢复；默认Core/CLI不启用。不monkeypatch subprocess。key含真实路径、完整命令、返回选项及完整有效环境摘要（不输出环境值）；成功CompletedProcess独立deepcopy返回，失败/异常不缓存。白名单为有限rev-parse元数据/ref格式、显式40/64位OID的merge-base/rev-list；未知参数/status/diff不缓存。最多512项/2MiB结果，满后照常执行。退出后原manifest检查路径不受缓存影响，未改deadline/输入上限/校验。
- 唯一post-change实读：核对并停止原848004自有服务后执行（旧167.733秒诊断时服务同时运行，不能当严格隔离benchmark对照）。provider75.864654秒，provider+projector75.866882秒；接线wrappers queries456/executed287/hits169，保存246项/9622结果bytes、limit_bypasses0、failed0。计数仅覆盖接线wrappers，不冒称全进程所有Git调用。没有重新跑旧基线或suite。
- 实读scope_active_before/after均false；前后真实未缓存manifest逐值一致，source_fingerprint均`408e670c15a5b848c6d240e34f3aa3a7bd1657673d250fcf0bbeb74ff0a46cf0`，currentness=current。投影ready/Core graph validation valid、errors/warnings空；50 actual identities、37已保存v1/0新版v2、1本轮映射、缺失映射0，35投影节点/19关系边，与旧覆盖规模一致。Core source_version为`6d381b453df23142e4c5287194e4046fa405c483427e48e0cb58feb4be0d38ec`。诊断脚本取了不存在的graph.relations键得到0，不作为关系数量依据；有效边数取projector.edges=19。
- 自有服务恢复为隐藏PID1135308，命令`C:\Users\1\anaconda3\python.exe -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser`，cwd仍1192，原cache key w7-4-night-preview；未增加服务/TTL或触碰8765/8766/default cache。仅观察一次正常发布，不直接写cache制造结果。
- 唯一正常服务发布观察通过原120秒门：generation19/ready/atomic-refresh-complete，provider_runs_since_start=1；captured_at=07:25:16.799837Z、refreshed_at=07:26:37.780176Z（80.980339秒），完成日志07:26:39.840Z（含末次发布检查约83.04秒）。07:27:29Z实际HTTP Graph/Personal均19、50身份、完整actual_tasks逐值相同，source_version与上面直接实读相同。投影仍35节点/19边，证据confirmed11/stale3/unknown5，未丢弃Unknown获得提速。本轮旧浏览器连接变量不可用，未把HTTP检查冒充本轮DOM验收；最终waiting-for-user及两页可见状态仍待owner/协调者后续观察。
- 五Python文件py_compile、diff --check及root/template SHA256一致通过。异常/嵌套/线程隔离、容量命中上限、失败查询不缓存及返回模式兼容为静态检查，未以fixture/suite补测。无helper、模型、真实历史/关系/迁移/删除、W7.5、peer写入、main或release。当前active修复不代表最终等待态已发布，waiting-for-user操作留协调者在owner审阅后执行。
- 账户主周已用18%，沿用夜间5%起点/最多新增45点边界，未reset/加速。最终Validation提交后产生的正常HEAD失效没有作为第二轮发布重测；最后实测绑定源码5c8bd6e，不能把此后派生快照固定称为已核实。

## 修订8：可见页面版本跟随（历史切片）

### 修订8同范围正确性返工：Git详情证据失效

- 产品owner对`dcbb67b`指出旧details.loaded/body跨快照恢复问题；保留原失败Candidate `159265dbd3903575cd387068b76060d914d1427d`，不将其视为已通过详情新鲜度验证。authority仍`da0eb6aea51b8833b086463094daa160e5c3709e`；首写独立核对session current、Scope20 confirmed-local、primary participation current/findings[]与原四路径，实际仅active_task及本文件修改。
- 修正源码`b1a55c38d64b247e89eea701c8292c43b5858dae`：详情缓存绑定source_version/generation/source_fingerprint/cache_state/本机projection revision；仅相同证据key可恢复已读纯文本，禁止无条件移植旧HTML。版本变化保留展开，但清除loaded证据并提示旧详情失效，提供“重新核对该位置”按钮；恢复展开不自动发起Git查询，用户按钮或再次展开才读取目标。详情请求有超时/并发防重，迟到结果仅在节点仍连接且证据key未变时使用。
- 真实预览重新加载后generation16；用户式打开原W7.4详情时与快照更新交错，页面明确失效而非保留旧HEAD。06:06:33Z按需重读已显示HEAD `b1a55c38d64b`、工作区干净、session stale，loaded=true/open=true；不把session stale说成current。自然源码提交后的后台换代观察继续记录下方。
- 自然发布17：06:06:03.452981Z采集、06:08:04.912641Z发布，1次provider。06:09:00Z两页无重载已换代，原详情仍open=true但loaded=false，正文为“旧 Git 详情已失效或尚未核对”，不再出现旧HEAD/dirty文本；服务日志换代时只有health/Graph/Personal内容读取，没有自动target-detail GET。点击该位置重读后06:09:30Z变为loaded=true，实际HEAD仍`b1a55c38d64b`，dirty已更新为“有未提交改动”（本Validation编辑），不再复用旧“工作区干净”；Graph17/layout-ready=true。此为真实目标只读检查，不是fixture或人工篡改缓存。
- 仅重启已核对原自有PID788488，新PID848004；命令/cwd/43871/隔离cache key与本段原预览相同，未改server/cache或其他产品文件。py_compile、ACTIVE_TASK_JS node --check及diff --check通过；无suite/fixture/虚假事件，未做waiting-for-user或其他运行登记。网络失败/迟到响应保护仅静态核对，未伪造故障；用户体验验收与整体Goal仍Pending。

### 修订8首版及自然换代证据

- Authority `da0eb6aea51b8833b086463094daa160e5c3709e`，代码起点 `9e59cba469df560cfe6166608011d4aad43c964a`；首写只读独立核对session current/stale_reasons[]、Scope19 confirmed-local、原primary participation current/findings[]，expected_writes精确为本段四文件。源码提交 `dcbb67be8164e087fc9e97d494b4d2279571f18d`，无Core/server/cache产品写入。
- 同页单一health检查器：可见Graph/Personal面板正常每20秒读取`/api/v1/health`，订阅者仅在版本/状态key变化时取自身内容。现有health只提供generation/status/cache_state/reason_codes，无source_fingerprint；key保留可选fingerprint支持，不为此扩大server/cache范围。warming最多2/4/8秒三个快速检查，然后回20秒；网络或内容失败40/80/120秒退避；没有Core重采集/模型调用。
- document.hidden/pagehide暂停，重新可见/pageshow/hashchange/面板导航先检查；同页两个消费者共用结果，非当前面板不取完整内容。Personal保留展开组/行；Graph沿用原离屏布局、原子替换、选择/折叠恢复，替换时根据当前导航状态保留活动页，隐藏中取消替换恢复原runtime。
- 默认Personal显示“当前已发布快照”或“上次快照，尚未核实更新”及分钟级UTC时间；generation/hash/reason_codes/完整时间保留在来源技术详情。health或内容失败时可见提示改为未核对，不将旧画面称为最新。
- 真实候选服务PID788488，隐藏命令`C:\Users\1\anaconda3\python.exe -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser`，cwd仍1192，cache key仍w7-4-night-preview；只替换核对后的自有PID680924。两个原预览URL不变：[Graph](http://127.0.0.1:43871/#workstream-relation-graph)、[Personal](http://127.0.0.1:43871/#personal-observatory)。
- 浏览器初次加载generation14，两页默认提示已为中文；05:51:34Z展开Personal其他本机任务、选Graph“折叠历史”，随后自然源码提交触发失效。05:52:33Z无需重载，两页仍generation14但均显示上次快照未核实，Personal展开状态与Graph compact/当前导航保留。服务日志两页各约20秒health，元数据不变期间无反复完整内容下载。
- 自然换代成功：后台05:51:43.735485Z采集、05:53:35.427703Z发布generation15（约111.69秒、1次provider）；05:54:14Z两页不重载均已15，Personal source_version与Graph API同为`daede289a6e90ede5e7c93c6708fb811687e0225bc7794ae850cf48e15bb56b1`。50行保留，其他本机组仍展开；Graph compact仍true、layout-ready=true、活动页仍任务关系。未精确测量发布时间至paint的最小延迟，只证明观察时已自动换代。
- 面板暂停实测：05:54:42Z两页均切到overview，05:55:15Z前日志无新增health/完整内容请求；05:55:47/50Z返回原面板立即各一次health，未重载，原展开/导航/版本15保留。这证明相关面板不可见时暂停；浏览器标签document.hidden实际变化仍未覆盖。截图确认默认提示无generation/ready/atomic-refresh-complete/完整ISO，技术详情仍保存原证据。账户主周13%，无reset/加速。
- 三Python文件py_compile、三个JS片段node --check、diff --check及root/template一致通过；零suite/fixture、无伪造Plan/任务事件。未执行waiting-for-user登记（待产品owner审阅后由协调台单目标执行），未更改W7.5、真实历史/迁移/删除、Hooks/trust、main或release。E/Q4一般化自动收尾与整体Goal不关闭。
- 隐藏标签、离屏布局中途导航、网络失败/恢复、取消等分支目前为静态检查，不外推为真实浏览器全覆盖；自动suite与维护者可读性接受Pending。Browser技能仅用于真实UI观察，不赋予用户接受。

## 修订7：受管快照复用（历史切片）

- Exact authority `beaf7648e78de8cb34a61fb9ced538975632cefc`；起点 `9a4979e762f0e0d71133470082d3ed1b10980eca`。整合分支仅标题整理推进至 `e33698b8bf4e2e2366f0c731b49d6bc2f0fd712f` 后出现旧session基线Unknown，先停写回传；协调台按受支持流程确认L2，首写再独立核对session current、Scope revision17 confirmed-local、primary participation revision7 current/findings[]，未waive守卫。
- 源码 `4fe825b06d392b79f3d61bd34791e47225a2e002`：服务的两个Personal请求改由manager.snapshot提供planning_loader；只用完成projector/发布检查或严格cache校验后的projection，不用原始provider回调。无需规划配置时仍走原路径。前台仅本机registry/session/candidate detail索引及展示；不再调用完整Core采集、Maintenance或全worktree participation检查。Core context内的辅助归属、身份及冲突保留。
- 空快照返回loading、空counts（前端显示“—”而非0）及等待原因；此分支在registry读取前返回。last-known显示captured_at/generation/cache_state/reasons，所有行证据标为待刷新；最多8次短退避读取，随后提示手动刷新，pagehide取消计时器。没有新增后台调度器、长TTL或事实库。
- 第1轮真实HTTP：tasks 624ms（有界前台处理428.681ms），status 731ms；Graph/Personal同generation11、同source_fingerprint，Core source_version均为 `6ff6dcca9e97e80f2b90f5f017ade39a7c0243ff1f0f7129244a978546726946`。缓存validated-cache-hit，provider_runs_since_start=0；不是在每个请求启动采集。50行/50身份、38历史行、12有本机位置、1本轮映射、3独立未匹配工作区，与修订6覆盖一致。
- 第2轮提交导致正常HEAD指纹失效：tasks 670ms（前台459.238ms），仍显示50行；Graph/Personal完整record_present身份集合及source_version一致，旧generation11明确cached-stale/refreshing、source-fingerprint-changed，refresh_needed=50。后台provider_runs=1；浏览器DOM确认“上次已知快照，非当前核实”及原采集时间，非空白/假0。
- 同一第2轮后台于05:31:19Z原子发布generation12：captured_at=05:29:39.636512Z，后台99593.468ms（约100秒），仅1次provider运行；暖态tasks 595ms，其中本机前台处理407.328ms。Graph/Personal source_version同为 `77be98804c46da0c83fda11b3386002fd7540c974098dfb567f96cad155b7e42`，完整actual_tasks观察（含身份/bindings/conflicts）JSON及auxiliary_sessions逐值一致。Personal短退避自动显示generation12/ready，50行及38历史/12本机位置计数不变。Graph计划/实际两处layout-ready均true；重载Graph读取最新发布。未测量两个独立已打开页面无重载同步换代的延迟。
- 浏览器技能用于真实候选页面DOM和截图核对：默认1个关联任务、其他本机11/历史38折叠，版本/过期提示可见。截图为技术观察，不等于维护者接受；未精确测量端到端浏览器paint时间。
- 仅重启原候选PID479880（已核对cmd/cwd）；新PID680924，命令 `C:\Users\1\anaconda3\python.exe -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser`，cwd `D:\tool\Codex\.j-b3194a416d82ed8b\worktrees\1192\project-orrery`，隐藏窗口，cache key仍`w7-4-night-preview`。未操作8765/8766/default cache、真实任务事件/历史、迁移、删除、Hooks/trust、W7.5或发布。
- [Graph预览](http://127.0.0.1:43871/#workstream-relation-graph)；[Personal预览](http://127.0.0.1:43871/#personal-observatory)。四个Python文件py_compile、ACTIVE_TASK_JS的node --check、git diff --check及root/template服务SHA256一致通过。零suite/fixture；未另外消耗完整Core成本采集轮次，64秒基线沿用修订6工具证据。
- 未验证：真实无任何cache冷启动（本次已有合法缓存，未删除或造空缓存）、损坏/失败/cancel场景、自动suite、Plan内容变更端到端、用户可读性接受。原约64秒Core成本未消除，只移出HTTP；后台完成时长另记录，不拿前台速度冒充后台优化。E/Q4与整体Goal仍Pending。账户主周已用12%，未使用重置或加速。

### 早期验收条件（历史）

- 原W7.4复用，Candidate包含已审阅B源码与exact任务说明；首写前fresh身份/Scope/participation合法。不把导入作者权威的候选merge冒充root集成或人工Approve。
- Graph读取既有真实v1/live/native和v2 catalog，保留来源、冲突、Unknown；无目录/cache不代表身份不存在，无v2不声称已迁移。不得使用手填fixture替代self-host事实。
- 计划由显式Plan注解和exact source SHA驱动，非法/缺失输入可解释降级；中文计划名、计划依赖和实际任务分开，B/C同一任务映射不复制实际身份。未派发计划不假冒正在执行。
- 复用原ELK和managed自动刷新；新增Plan/v2输入的fingerprint与输出匹配。预览派生cache隔离，不覆盖现有服务缓存；来源失败不静默发表空成功。
- 真实可打开URL、候选HEAD、Plan SHA、输入coverage/未登记数量、浏览器截图/DOM与服务PID/命令留存。窗口隐藏，不停止8765/8766，不调用模型/外网/真实事件writer。
- 仅静态/语法/一致性/构建与浏览器预览；自动suite Pending、人工可读性验收Pending。后续测试应覆盖合法后缀持久任务、Plan漂移自动更新、无native root及损坏源降级、分页/路径隐私/只读无副作用。未映射CI不冒称Hosted覆盖。
- 不改W7.5 Personal/CLI脏文件；Personal同源接线及E/Q4登记收尾明确未完成，不把本Graph切片当整个Goal完成。

## 执行前结果（历史，不代表当前实现）

Pending。尚未生成本段页面或执行本段产品检查。实施后追加版本化结果与下一段所需State/DEVLOG事实摘要，保留原失败与未覆盖项。

## 2026-09-07 候选预览 v1（Worktree，非集成/人工接受）

### 身份与版本

- exact authority：`0b5670cbb2c822146f736a967f8c59c9f847edc4`；起点：`7e6f5a44b8e046cfdd4ca9af55892a26c7bfc1a7`。
- 产品源码：`b60eee6b3ff1f115ca1e703dee942d9d06ea1ca2`；本结果文档随后独立提交，最终Candidate由回执指定。
- 原1192 / `codex/w7-4-durable-identity` / `W7.4-workstream-history-relation-decision-ux`；平台绑定仍为 `project-orrery-codex` / `01a05d61-c0fb-7de1-b9ab-867a38ec3b58`。
- 首写前工具证据：Scope revision12，2026-09-07T04:08:28Z fresh refresh为 `local_work_allowed=true`、L0 `scope-unchanged`、findings空、exclusive资源空；primary participation revision5为current/active。历史B三路径只是committed观察，没有写入。
- 7个产品路径和本Validation在九路径内；delivery模块无需修改。未修改CLI、serve_orrery、v1/v2 schema、history实现、Personal、W7.5或全局State/DEVLOG入口。

### 实现范围

- 新Core reader只读取显式Plan标记及已提交blob：8输入/256KiB文档/64工作包/128依赖/每包8任务上限，严格字段/标识/中文label/docs路径/重复/端点/循环校验。失败返回planning-unavailable/degraded，不从自由文本猜依赖。
- catalog与真实Graph/live/native/v1观察分层；v2-only身份可出现为Unknown节点，不从身份登记或delivery观察产生关系、当前Scope、Closed或执行权。规划映射不会复制实际身份，保留观察来源、冲突、缺口及participation声明。
- 页面增加中文作者计划ELK图、独立实际关系画布、计划100%/适合窗口、同事实文字计划、关联实际任务与折叠来源详情。任务观察明确不等于工作包状态。未声明映射不等于此前没有准备工作。
- 原managed刷新继续使用有界fingerprint：Plan解析与manifest共用reader/路径规范，exact源码SHA/blob进入指纹；现有history输入树包含identity-events，新增projection接线版本。没有新增模型轮询或真实writer。
- root/template构建脚本现在相同（同时补齐模板中既有participation provider缺口）；使用真实self-host provider，没有fixture替代。

### 预览服务与隔离

- URL：<http://127.0.0.1:43871/#workstream-relation-graph>。
- 最终源码服务启动：`C:\Users\1\anaconda3\python.exe -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser`，工作目录为1192；隐藏窗口PID `254252`。启动前确认端口未占用、候选runtime marker不存在，未停止/复用8765或8766。
- 环境：`ORRERY_PLANNING_INPUTS=docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md`；`ORRERY_PLANNING_AUTHORITY_SHA=0b5670cbb2c822146f736a967f8c59c9f847edc4`；`ORRERY_GRAPH_CACHE_KEY=w7-4-night-preview`；`ORRERY_TEST_NO_EXTERNAL_NETWORK=1`；PYTHONPATH为本候选Core/CLI/Observatory源码目录。
- 派生cache：`git-common:orrery/cache/workstream-graph-preview-w7-4-night-preview/`，与默认`workstream-graph-v1/current.json`及`last-known.json`隔离；未覆盖默认缓存。候选生成物不提交。
- 首版/中间候选PID `200552`/`235148`仅用于本次预览，核对命令身份后停止自身进程树以加载修改；旧浏览器tab2控制超时，改用同浏览器新tab3恢复检查。没有访问旧43741服务。
- 内置runtime helper保持既有路径；health观察broker not-configured、Team stopped、协调模型调用0、事件数75。没有请求问答/刷新生成，也没有发送真实事件、迁移、关系/分类writer或Hook/trust操作。

### 已取得的有界证据

- Python `py_compile`（7文件）、呈现JS `node --check`、`git diff --check`和root/template `git diff --no-index`通过；没有运行自动测试suite。
- committed Plan解析：ready、1份输入、10工作包，source blob `c3d87b525ad834c490f923e179714c420ac94629`，34478 bytes，diagnostics空。Plan注解revision1与任务说明“启动修订5”是不同版本维度。
- 首版真实浏览器DOM/截图显示50个观察身份、v2登记0、待补登记50、关联1个实际任务；B/C均指向原W7.4，不产生两个任务。计划和实际两组ELK完成，旧的11条归档恢复关系继续在真实页面可见。这只证明页面技术呈现，不冒充维护者接受。
- 最终源码服务已提供HTTP Graph projection；版本切换期间明确报告`cached-stale`/`source-fingerprint-changed`，未将旧缓存声称为当前。最终稳定页面证据在后续补充段记录。

### 未完成与后续事实摘要

- 自动suite、Plan漂移注入、合法后缀v2目录端到端、无native root/损坏源/分页/隐私负例均Pending；本轮不写fixture、真实事件或作者Plan来制造这些场景。既有B证据不冒充本段Graph验证。
- 真实项目v2记录仍为0；50待补登记是缺口，不是完成迁移。接口就绪与交付依赖仅为规划条件，不从任务状态自动判定满足或并行可执行。
- 预览固定到exact作者SHA；未配置显式SHA时reader按配置integration_ref解析。没有声称本轮已实验验证Plan提交漂移自动刷新。
- Personal同源接线、E/Q4登记收尾、完整Graph/人工可读性验收、W7.4关闭、集成、Promotion与发布均未完成。
- 建议整合者后续State/DEVLOG事实摘要：新增候选只读planning_context及Graph分层预览；实际来源/持久登记缺口保留；独立cache与exact Plan来源接线已实现，仅静态/真实预览证据，不是consumer-ready或整体Goal完成。本分支未改全局入口。

### 最终源码页面证据补充

- PID254252在`2026-09-07T04:25:14.007181Z`完成新源码generation；只读HTTP `/api/v1/workstreams/graph`：status/cache_state均ready，reason=`atomic-refresh-complete`，provider_runs_since_start=1，projection为35节点/19关系。源目录覆盖50身份与实际关系画布筛选后的节点数不是同一统计口径。
- 最终DOM：`[data-wg-planning] h3`为“计划做什么，实际做到哪”；`.wg-plan-scroll[data-layout-ready=true]`包含10个工作包和12条规划边；`#workstream-relation-graph[data-wg-layout-ready=true]`证明实际图ELK也完成。该证据来自真实页面DOM，不读取浏览器隐藏运行时对象。
- 计划中文节点包括“核对已有任务和记录”“让任务记录长期保留”“在关系图和工作台看见进展”“释放工作区后还能接着做”“按项目现状安排和接续任务”及Q1–Q5中文label。8个未声明映射的包未伪装为正在执行；B/C关联的实际卡片只有1个。
- 交互检查：“适合计划窗口”后canvas width约861、viewport width865；“计划100%”恢复原比例；点击B打开关联任务区域，`.wg-plan-records > div`数量1，文本为“实现中 · 进行中 · 证据待确认”和“尚未持久登记；已有会话/历史不视作迁移完成”。这是任务观察，不是B/C工作包完成结论。
- Plan SHA仍为`0b5670c...`，catalog ready，missing_mapped_task_count=0；v2_registered_count=0、v2_unregistered_count=50、mapped_task_count=1。未写真实历史来填平缺口。
- 本段最后用量查询为周额度8%（夜间起点5%）；未使用reset或提速。没有启动后续阶段。

## 2026-09-07 修订6：Personal同源接线与可读预览

### 范围与版本

- 本段authority `4867bd11c951e58ac8253e8a0219abe21a95fa31`，Candidate导入后的代码起点`388cd7d7b56d7f02f78a2455543b15bef1ddec8b`；原1192/分支/task/Workstream不变，没有root产品合流。
- 首写前actual HEAD/平台绑定/六个expected_writes核对一致；fresh Scope revision14：CLI exit0、allowed=true、L0/scope-unchanged、hard_block=false、findings空、无exclusive。primary participation revision6为current，HEAD388cd7d，role primary，findings空。
- 本段接线源码`0a44a3afaa8c25c35820e61aa47797a21104f460`，最终产品源码`91f3ebbc441276dc8a6e91a46374ca10dd043cad`（静态检查补齐语义校验失败的degraded标记）；5个产品文件+本Validation恰在六路径内。未改上一段其他路径，未改W7.5的personal_observatory、CLI、classification或作者dirty。
- 共享入口为Core `collect_project_planning_context`，实际组合Graph/catalog/participation/succession/严格Plan reader，Graph provider复用返回的source对象，Personal复用同一context及participation；不依赖Observatory。底层既有Graph/history reader内部读取行为未在本六路径中重构，不声称已消除所有底层重复I/O。

### 呈现与来源

- Graph默认摘要为本轮工作包、已关联实际任务、关联记录待核对；协议/迁移计数折叠，明确“旧历史已保存”和“新版身份记录尚未接入”是两件事。没有把v2为0解释为所有任务未保存。
- Personal通过原active-task采集/fragment委托接线，按Core的Workstream ID去重；既有本机位置保留原detail ID，多位置观察留在同一任务详情，无环境历史不伪造本机detail。未匹配工作区单列，不当作正式任务计数。默认显示本轮关联任务，其他本机任务和历史记录折叠。
- 动态加载期间显示“正在读取任务来源；完成前不能判断任务为空”，统计用破折号而不是假0；刷新后统计与同次任务fragment一起更新。本轮未修改Relation Inbox的既有确认UI或其权限。
- 取消`ORRERY_PLANNING_AUTHORITY_SHA`；正常候选source_mode为`committed-integration-ref`，配置integration_ref解析到本段authority SHA4867bd11，未读取dirty Plan。固定来源复验能力保留，但界面明确标注fixed模式不自动跟随。

### 运行与检查

- Graph URL：<http://127.0.0.1:43871/#workstream-relation-graph>；Personal真实页内URL：<http://127.0.0.1:43871/#personal-observatory>（`#personal`不是完整页面的真实路由）。
- 最终源码服务PID`479880`，隐藏窗口；命令`C:\Users\1\anaconda3\python.exe -X utf8 scripts/docsite/serve_orrery.py --port 43871 --no-browser`，cwd为1192。沿用`ORRERY_PLANNING_INPUTS`、`ORRERY_GRAPH_CACHE_KEY=w7-4-night-preview`、`ORRERY_TEST_NO_EXTERNAL_NETWORK=1`和本候选PYTHONPATH，fixed SHA环境变量不存在。
- 原PID254252及本段中间PID411948/449988都先核对PID、命令、cwd再只停止自身树；最终479880保留。8765/8766、默认Graph缓存、真实事件/历史/关系/分类与Hook/trust未操作。
- Python语法、两份JS语法、diff和root/template一致性检查通过；真实serve构建/HTTP/浏览器只读检查允许，未运行unittest/pytest/suite。
- 中间预览HTTP同源对照：Graph与Personal的source_version均为`7bfc35adaa4dea04d55726eb8a3eb48c3ba3d8eb364fb46bcb24db11419bd2cc`，coverage逐字段相同：50观察身份、37已有v1历史、0个v2、50尚未接入新版、关联1、缺失映射记录0；Plan SHA4867bd11、source_mode committed-integration-ref、diagnostics空。
- Personal该次返回50行/50唯一task_id，current11/history38/primary1，12个有本机位置的任务、3个未匹配工作区；这些分组与Graph的有关系画布过滤不是相同口径，完整Core实际身份集合相同。DOM显示10工作包、关联1、关联记录待核对1；38历史/无环境记录中的本机detail入口数量0。截图默认聚焦1个本轮任务，其他11本机任务及38历史记录折叠。
- 性能缺口：该次Personal真实只读采集`elapsed_ms=63733.88`（约64秒）；基础Shell仍约4秒就绪，但任务刷新等待长。没有通过缓存改写或空任务成功结果掩盖该等待，也未宣称体验已接受；后续优化/正式性能验证需按范围处理。
- 完整动态header检查：标题“本轮任务与保留记录”；加载中四项统计均为“—”，并非假0。`2026-09-07T04:54:25Z`刷新后统计依次为50任务记录/1本轮关联/28待核对/12可用本机位置，source_version仍为上述7bfc35ad；显示统计与同次fragment一致。Core guard的失败分支仅静态修正，未运行坏图自动情景。

### 当前未完成

- E/Q4登记收尾、真实迁移/恢复、正式自动验证、Plan/事件漂移与无缓存重建情景、人工体验、root集成/Promotion/发布、W7.4及整体Goal关闭均未完成。
- 本段验证仅静态与真实预览；损坏源、去重多位置、无配置旧路径兼容等代码分支未运行自动suite。真实同源对照证明当次输入一致，不证明所有漂移/失败场景或模型读取内容。
- 后续State/DEVLOG建议事实：修订6候选提供Core实际组合入口，Graph/Personal共享来源版本与持久身份覆盖；Personal同源接线已从“未实现”变为“候选预览”，人工/自动门仍Pending，约64秒采集成本与E/Q4收尾保留。仅供唯一整合者同步，本分支不改全局入口。
