# 个人工作台关系分流验证

Status: Candidate implementation validated locally; central review/integration pending
Authority: [Plan](../implementation/plans/2026-09-16-personal-relation-triage.md)

## 范围与准入

原 6178 / W8.4 执行环境复用原身份，承接原 C 包本次三路径范围，不新建任务身份。作者 Plan `dd936ef64a308380e3a10a56bfeb66b1d49dbea1` 在后继代码基线 `765ccc84c6a4faad17552f74040ac3dade73ffe3` 中内容未变；工作树干净快进，无 Graph 七路径或 `test_unified_observatory.py` 写入。

初次准入因 Graph 已提交 HEAD 而 session/participation 尚旧产生 Unknown；没有确认或维护 peer。中央协调原 Graph owner 同步后，6178 自身公开 refresh 与 participation 63 已匹配 `765ccc8`，Scope 72 / 39 expected，findings=[]。三路径公开 append 无确认检查也为 findings=[]、纯 L2、writes_performed=false。

中央按已有委托批准 exact HEAD/integration `765ccc8`、原 identity `local-dbdb616834643c234f848dd6`、local-owner/local-host、Scope 72、session version `ebb85e53854e56554633e1d0ef525ec689dfcb1a29a4e2173ebc1496428af0ff` 下的三路径 append 及必要 fresh 的纯 L2。执行前重核完整 CAS、实际身份、干净与无 finding，公开接口实际结果：

- append：Scope 73，42 expected，findings=[]；session version `a27ea069cdb07a9e3981d4fdd964b6f8df7538a81697ec106bfb0ecb07220123`，原字节 backup digest `ac0aa507d39750a698f71f6c6a127a423b135e07f2b80a325d67ea7190b1acf3`。
- fresh：Scope 74，42 expected，findings=[]、local_work_allowed=true；session version `192dd755ecb92ab84a15819bdad8ea4b01d0155e980e1b3d0a37515a8069c8d0`，backup digest `1f13cb0bf56937110762d95a861b1b23fb5a4511cef076867fa6942454296015`。
- 备份仅在本任务 Git-private session-backups。其余声明/历史保留；未覆盖 Unknown、Direct 或 L3，未使用 Q4 凭据、改服务、写关系或删除文件。

## 数据来源与实现

只读核对 `workstream_relation_capture.inspect_relation_capture`：`proposals` 是全量来源；每项提供 current 状态、端点 ID/40hex HEAD、fresh/freshness_reason_codes、local_confirmation 和 Core decision_presentation。`_capability_for_proposal` 只提供角色/状态能力，不证明端点新鲜度；因此无需扩 producer，但不能用 allowed 替代 fresh。

仅在 `relation_inbox.py` 增加只读分类、分组和搜索：

- **需要你决定**：proposed、完整精确端点、fresh=true 且显式空诊断、Core 完整 actionable 业务语义、当前动态本机操作能力齐备；depends_on 有合法 gate 决定时不因 accept_allowed=false 就隐藏。
- **待核查**：Unknown derived lineage、缺字段/端点漂移/无 fresh、未知语义、无权限、request-only 或静态快照，保留具体原因，不推断过期。机械 lineage 无人工接受按钮。
- **历史记录**：仅 current 明确为 accepted/rejected/deferred-unknown/superseded。接受记录不等于当前关系仍有效；暂缓仍为 Unknown。不用日期、发布、名称或具体 ID 分流。

三个入口始终可发现；核查/历史默认折叠且独立计数，当前待办和总记录分开。搜索包含完整原提案/决策/原因，匹配组自动展开；`proposal_id` 查询选择或面板显式选择保留原记录与技术来源，即使搜索不匹配也不丢上下文。刷新保留搜索文本及正常分组/技术详情展开选择。旧 payload 只有 pending_proposals 时明确历史范围未提供，不把部分计数冒充完整历史。

分类不产生写请求、不修改原 payload 或来源权限。展开后的原合法 action 继续使用原 API、proposal_id/expected_revision/required_for；Core 仍核身份、CAS、端点与授权。分类结果不是权限。无自动 defer/accept/reject、消息、通知或新轮询。

## 定向验证

最终命令：

```text
python -m unittest tests.test_personal_relation_triage tests.test_unified_observatory.UnifiedRegistrationTests.test_static_shell_has_navigation_but_no_dynamic_control_script -q
```

结果：**16 PASS / 4.291 秒**，含新文件 15 项（14 项 Node 脚本执行与 1 项 Python 注入检查）及既有纯静态组合回归 1 项。没有运行原生 Git 测试或全 suite。Node 执行真实交付 JavaScript；分类测试使用 Core 生成的 decision_presentation，完整 payload 深冻结及逐值不变检查通过。DOM 为测试内最小模拟，不是浏览器；fetch 是纯内存替身，没有真实 HTTP 或关系写入。POST 断言仅由测试显式点击产生，检查原 CAS body，渲染/分组/搜索/展开为零 POST。

覆盖：当前依赖/责任接管、无接受动作仍有 gate 决定、Unknown 来源、端点不完整/漂移、新鲜度缺失/矛盾、无权限/request-only/静态快照、显式历史/无历史证据、空与混合计数、全量与 pending-only、原对象不变、搜索/选中上下文、折叠及技术详情刷新保持、数据更新后重新分类、合法 gate/defer 请求形状、原来源和脚本文本转义。

首轮 13 项中 12 PASS，1 项注入测试失败：误将搜索标记的源码引用次数写为 5，实际 4。改为检查两个实际 `type="search" data-ri-search` 控件；不是更改产品语义掩盖分类失败。随后 14 项通过，再补权限与 gate/刷新数据变化两项及可读性整理，取得上述最终 16 PASS。

## 体验与未验证边界

沿既有主题、字体和单列卡片布局，以分组/计数/原因明确层级。源码检查了现有颜色变量、控件字体、搜索标签、语义 details/summary、键盘焦点、36px 搜索高度、min-width/wrapping、原移动布局及无新增动画；这些不等于桌面/移动浏览器视觉通过。frontend-design-codex 仅用于保持既有工作台样式和可访问控件；按本 Plan 禁止浏览器自动化及服务启停，不启动预览、不提供虚构截图或视觉验收。

没有重盘真实历史库，没有根据旧 10 条提案制造清理结论；真实项目分组数量、用户服务消费、浏览器布局/交互体验由中央后续另核。没有关闭任务、确认关系、正式验收、发布或真实交付记录写入。候选仍待中央独立审阅、测试路由登记和整合；State/DEVLOG/global index 由中央维护。
