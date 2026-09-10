# 会话与工作线入口验证

## 2026-09-10 当前Graph展示体验确认

维护者查看当前8765执行视图后明确“暂且先这样吧，之后可能还会再修改。但是这次就先通过了”。本次记录限当前Graph展示体验，后续可继续修改；不扩大为个人工作台/离线演示、所有后台能力或其它工作包验收。此为作者转录的用户确认，尚未写正式feedback/acceptance/close事件。维护者另询问“工作线／全局实施安排”的含义，属于命名解释，不视为要求改名。

运行优先/人类摘要后继Pending：可靠运行+部分交付应蓝色且明确仍在实现，暂停/受阻/未知分开；技术长字段默认折叠、范围摘要有来源；不自动完成前置包。仅纯数据/静态审阅，不替代用户UI体验，旧会话映射交付保持。

## 运行优先与人类摘要后继候选 — 2026-09-09

该后继已实现，等待中央整合与维护者一次整体视觉验收。基线/权限来源 `8297d4fbcaee55cfb4e824e43e1456d91b1b1387`，原恢复树正常 FF 保全 `44570e2`。实际准入经历 11 Unknown、单独 6178 Unknown，均未确认；协调者完成对应维护后，本任务公开 fresh/正常本机 L2 确认得到 Scope 44、findings=[]、local_work_allowed=true（chunk ce603d）。复用原 expected 12，六路径已覆盖，无追加/释放。

实现范围为六路径中的五文件：`workstream_experience.py`、`task_operation_projection.py`、`workstream_graph_cache.py`、`tests/test_graph_operation_http.py`、本记录；原 `active_task_projection.py` 无需变动。

- 运行/交付分维合成：可靠 current session + current evidence/scope + 无冲突，并有 implementing/active 时显示蓝色“正在实现 · 部分交付”。paused、blocked、idle、stale 分别处理；已完整交付也不能重写底层 runtime。新显示字段与原 source/runtime_status/正式事件/历史分离。
- 包级活动不由会话绑定推断。一个执行者承接多个包时，原来源没有说明当前正在做哪个包，保留“关联执行者承接多个工作包，当前包运行状态待核对”。因此不承诺 D/E/Q4 因共享 active 执行者而全部变蓝；没有新增包级活动事件或权限。
- 详情主层是目标、当前推进/交付、已交范围、仍未交范围及真实关联会话。原 ID、SHA、游标、旧版本、原始事件/来源进入默认折叠技术详情，不删除证据。已有会话定位与工作线入口保留。
- 分范围名称仅从 exact-version Plan 的字面 token/说明映射取得；使用现有 `PlanDocumentReader` 的 8-document、256 KiB/document 边界。只允许包锚点内明确列 scope 的行中直接链接到本地 implementation Plan，一跳读取，同 SHA；没有 token 翻译、路径猜中文或新依赖。后台刷新读取，原 source sha256 必须匹配；映射附原 path/SHA/hash，缺失/冲突/预算不足只显示范围数量与待核对。
- 完整交付同时要求没有 remaining_scope；仍有两项未交时不伪完整。下游交付不修改上游 coverage/remaining，接口与整包条件仍用原来源。

纯命令：`C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest tests.test_graph_operation_http.RuntimeDeliverySummaryTests -v`。

最终 **8 cases PASS，0.014s，chunk 8a12d8，exit 0**。包括 active+partial、paused/blocked+partial、stale/idle/shared 不冒 active、complete 不覆盖各 runtime、两个 remaining 不伪完整、下游完成不完成上游、明确名称/无名/冲突、同版本有界 Plan reader。测试屏蔽 Popen/run/socket connect；不执行旧测试类、HTTP/服务。初次明确名称用 Unicode `\b` 遗漏紧跟中文“及”的 token；改为仅排除 Latin ID 前缀后通过，不新增事实。

静态界面审阅：继续已验收暗色图及字体系，保留原布局、节点/边、入场和 reduced-motion；技术长块是真正 details 默认折叠，非改标题；状态文本不只靠颜色；按钮/键盘/复制回退沿用既有组件。没有执行 frontend-design-codex 的浏览器步骤，因为本轮明确禁止。没有 UI/浏览器/几何/lint/编译/旧 HTTP/旧 Local 矩阵，没有服务/模型/真实操作/权限/schema/writer变更，没有 push/main/release。此候选不等于已部署或用户体验已通过。

## 中央整合与实际服务交付

### 包内范围名称隔离返工 — 2026-09-09

中央实际调用反例确认：虽然已定位当前 anchor，主文档仍整篇提取标签，可能将 Package A 的 scope-shared 名称赋给无名称的 Package B。此次在原六路径内仅修 `task_operation_projection.py`、对应纯测试及本记录。

主文档和一跳链接文档都必须匹配当前 package_id 的唯一明确锚点、Package 标题及 `Package ID`，名称仅从该块提取，在下一个 Package 锚点或同级/更高章节前截止，不读其他包或全局散文中的同 token。链接显式指向其他包锚点、无明确包归属、重复锚点时不提供名称。无法命名仍保留原 scope 引用与数量，不猜测、不要求作者补造新字段；原跨文档 None 歧义标记及合并顺序不敏感保持。

准入：在 `266db0e` 上修正版公开门先前仅6178 Unknown时未首写/确认；定向观察恢复后正常本机门 Scope47 / findings=[] / local_work_allowed=true（chunk2503bc）才开始本次修正，仍保留必要守卫4bcc825、931b4fe、266db0e与旧错误ack历史。

新增实际 prepare 反例：A/B 同 token 两包顺序互换；B无名称不借A名称，B有自己的名称与A隔离；Package之外全局同 token 不污染；链接文档无归属、错包、错锚点、重复锚点拒绝；明确当前包归属的链接仍可提供名称。此前两文档冲突顺序反例调整为显式包归属后仍通过，未删除跨文档歧义保护。

沿原纯命令 `C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest tests.test_graph_operation_http.RuntimeDeliverySummaryTests -v`，**11 cases PASS，0.008s，chunk c59bcc，exit0**。Popen/run/socket仍禁用，无UI/HTTP/原生矩阵/服务，无Core/schema/权限/真实操作变更。没有明确Package块的范围补充文档会退回未命名展示；这是来源归属不足，不意味着交付范围或历史丢失。实际服务与视觉仍由中央整合后交维护者核对。

### 跨文档范围名称冲突返工 — 2026-09-09

独立审阅指出：单文档重复 scope 的不同名称被过滤成缺失后，另一文档的第三个名称可重新进入最终映射。此次修正保留内部歧义标记并跨文档累计；任意文档出现明确矛盾，都不能由后续名称恢复为无歧义映射。原单文档调用仍不输出歧义名称，无新增公开 schema 或权限。

保全 `931b4fe`，按授权吸收守卫 `4bcc82541d0da91631f6bb01d4d6f04a287f49fa`，本树合并父基线为 `ec78213f49921693f78635da43bd72c60e81d479`。旧 Scope45 错误 Unknown ack 与完整备份不删除、不追认；修正版无确认刷新自然 reconcile 保留其历史。其他参与记录正常维护后，修正版公开门最终 Scope46 / findings=[] / local_work_allowed=true（chunk09036d）才开始此次产品修正，无越门首写。

仅三文件返工：`task_operation_projection.py`、`tests/test_graph_operation_http.py` 与本记录，仍在既有六路径内。新增测试直接调用 `prepare_delivery_scope_labels`，以主 Plan 内 scope-a 名称一/名称二及一跳 Plan 名称三重现真实合并；交换两份文档内容顺序后仍无 scope-a 名称，同时无歧义 scope-safe 保留，并断言确实读取两份同 SHA 文档。

沿原纯命令 `C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest tests.test_graph_operation_http.RuntimeDeliverySummaryTests -v`：**9 cases PASS，0.014s，chunk6a3c34，exit0**。无旧 HTTP/UI/几何/lint/原生矩阵或服务启动，无 Core 手改、真实操作、权限或历史清理。运行/交付分离与此前会话映射候选保持，仍需中央整合后由维护者看整体效果。

44570e2已合流6fde64b，中央VisibleSessionMappingTests 5/5 PASS0.058s，未重跑HTTP/浏览器/UI矩阵。中央经原same-origin控制入口停止旧实例，再以原ROOT/8765/仍有效ROOT read引用启动新进程40860；进程AI仍临时关闭、保存配置未改。实际HTTP返回ready/generation42/reader ready，W8.4关联为available且session_id与原6178实际会话一致，navigation unsupported；panel包含data-wx-lines。证明数据/脚本已由实际服务交付，不冒称浏览器视觉或跳转通过。只读到期仍UTC19:30:11，不自动续期。

Status: Candidate implemented; pure mapping checks passed; visual acceptance pending

按同名Plan验证实际会话映射与line聚合；只有纯数据/源码审阅授权，没有自动UI验收。旧编号不充当会话，新任务编码不编造；未支持跳转明确说明。未修改真实记录或启动服务，界面体验待实际交付。

## 2026-09-09 候选实现

权威/父基线：`56c2257f6a776805c032c1f479225fe1a99fce2f`。原 W7.4 恢复树、原身份，公开追加两条缺失写路径后 fresh Scope 43；共保留 12 条 expected paths，findings 为空，local_work_allowed=true。此次产品/验证修改仅同名 Plan 的五文件，不回收旧写集、不修改其他成员。

- 主详情保留工作包编号和用途；移除“无独立运行身份”和“执行任务：旧编号”的误导文案。旧编号/历史关联留在默认折叠来源中。
- “关联会话”仅消费后台实际 Git 登记绑定的 Git-private session：common 下限定路径、父目录 reparse 排除、512 KiB 文件读取上限，核对实际 admin 派生 worktree_id、HEAD、branch 和结束状态。失败区分缺失、过期、错误身份、歧义；同一会话跨身份关联不当作唯一映射。
- 现有 platform_session 契约只提供 adapter/session_id，没有可信标题或已验证宿主跳转能力，因此显示平台+短 ID、完整可复制定位信息和“未支持跳转”。不读取聊天、标题搜索、prompt、凭据或 diff；不推导运行/完成状态。
- Graph manifest 复用原有有界 `git worktree list --porcelain -z` 结果和已解析 common；新增映射不增加 Git 子进程。关联纳入输入指纹与前后 currentness 检查。provider JSON 不提供绑定权限；缓存命中也重新采用 manifest 读取结果，非 current 快照不显示为可用绑定。浏览器请求/逐帧不做这些读取。
- 执行页增加 Plan line 驱动的工作线按钮；同 Plan/line 聚合已有工作包及直接输入上下文，不硬编码 C/E/Q4，不新增节点/边/百分比。缺失用途/总体验收边界不推断。

## 纯数据证据

命令：`C:/Users/1/anaconda3/python.exe -B -X utf8 -m unittest tests.test_graph_operation_http.VisibleSessionMappingTests -v`。

5 cases PASS（0.065s，chunk 37ca0a，exit 0）：一对一及多会话、缺失/过期/错误身份/异常绑定、同会话跨身份歧义、后台复用登记且无额外 Git、真实 line 聚合及任意名称且节点/边不增加。测试禁止 subprocess.Popen/subprocess.run 和 socket connect；只有临时本地 JSON 与作者 Plan 读取，没有启动 HTTP 类测试。

初次 4-case 检查中，工作线 fixture 缺少投影应有 source 字段而报 KeyError；补齐测试输入后 PASS。后续增加第五项后台登记复用检查，5 cases PASS（0.077s，chunk 39b3b8）。未修改产品语义以迁就 fixture。

## 静态审阅与限制

复用 frontend-design-codex 的现有界面约束：保留已验收暗色图、节点/连线视觉及动效；新增入口沿用原 toolbar/button/focus 样式，历史隐藏规则、键盘按钮和只读复制回退继续有效。按本轮明确禁令不执行该 Skill 的浏览器验收步骤。

未跑浏览器、UI、几何、lint、编译、旧 HTTP 或旧 Local 矩阵；未启动/重启服务，未修改真实平台绑定、操作、授权或 locator，未 push/main/release。因此本记录不是“真实页面已更新”或“用户体验通过”；待整合/交付后由维护者查看。
