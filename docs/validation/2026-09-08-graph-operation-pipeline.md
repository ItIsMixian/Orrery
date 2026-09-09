# 正式记录到Graph隔离联调

Date: 2026-09-08

Status: Isolated data/API verification passed; production activation not performed

Plan: [债务收口](../implementation/plans/2026-09-08-debt-closeout.md)。本次明确授权隔离数据/API联调，UI自动测试仍禁。真实Core记录/签发只在临时项目，读only context到reader和Graph交付变化；覆盖completed/pending、幂等/失效/越权/多binding/close-reopen，未知消费者不收拢。证据不足不称生产已启用，禁止调用模型和用户服务。

## 范围与准入

Exact author：`755adb628e908cab9bcbb04eb00027a9a95cce90`，实施线二。原恢复树合入为 `39642d00ac557f0d35ab21374c25b856eca4831a`，保留已验收的 `fc71b42` / `f16169f`。登记5路径Scope34；两个peer Unknown经协调台机械维护后，fresh/confirm会话88321返回findings为空、review_ready_blocked=false、L2 allowed=true，Scope35。未确认或豁免Unknown。

实际新增两个测试文件与本记录；没有修改允许范围内的reader/cache产品源码，也没有修改experience、Core、schema或服务配置。此前正式记录链是“未配置”，本轮使用真实临时签发与记录填补隔离联调证据，不把现有用户项目强行配置为ready。

## 实际执行

Windows / `C:/Users/1/anaconda3/python.exe`，原恢复树运行：

```text
python -X utf8 -m unittest tests.test_task_operation_projection tests.test_graph_operation_pipeline -v
```

最终会话90922：exit0，**5 tests，104.348s，OK**。由协调台分配独占重Git测试窗口，结束后立即释放。所有Git仓库、授权锚、签发密钥与正式操作记录均由既有LocalProject夹具建立在系统临时目录，使用真实Core API；夹具正常清理临时项目，Graph后台worker注册close清理。没有mock ready来源或修改任务状态取得成功。

| 检查 | 实际边界与结果 |
| --- | --- |
| 完整链路 | 真实prepare write/read、bind、delivery、规范化接受反馈、close、reopen，经TaskOperationReader和WorkstreamGraphDelivery进入实际UnifiedState.graph_delivery_payload数据方法；实际Core relation provider与projector生成底图，API指纹与browser_delivery projection_hash随记录变化。PASS |
| 未完成与幂等 | 仅在临时文件原子发布后注入OSError，保留真实pending intent；完成cursor停在bind，delivery未提前出现；同key恢复与再次重放不重复事件/指纹。PASS |
| 失效来源 | 撤销临时read locator后保留之前packages/events，状态变stale且指纹变化，不授予执行能力。PASS |
| 越权隔离 | write locator、异项目root和不匹配common均返回unavailable；正常read为ready，事件不泄漏context_ref，页面不包含read locator。PASS |
| 多binding | 临时独立作者修订与Scope2正常登记后，保留同一包两个真实binding；各自scope_revision和binding_reference完全匹配，显示多绑定冲突而非任选；消费者仍unknown。PASS |
| 不回写缓存信任 | 正式操作仅在服务内存投影叠加，底图与持久化缓存projection不含task_operations；close后Graph保留unknown锚点，reopen保留两段历史。PASS（完整链路用例内） |

## 中间失败与限制

首轮5项中3项通过，2项夹具错误：修改grant scope_revision未同步临时Scope登记；反馈note非空被Core“仅规范化决定”规则拒绝。修正夹具后，完整链路通过；第二次绑定仍携带旧binding_ref被Core正确拒绝，修正bind调用后单项通过。最终使用修正后的完整两文件重跑5项全通过；未放宽任何产品批准或strict schema门。

这里验证的是API交付数据方法与其生成的browser_delivery内容，不是HTTP路由覆盖、JavaScript执行、浏览器视觉或真实用户反馈验收。没有运行旧UI/几何/全suite/lint或自动浏览器检查；没有启动loopback测试服务，未操作8765/43872/43871，未调用模型/雷达/外网。真实项目grant/key/反馈/close与生产启用仍未执行、未授权；普通源码提交不是正式跨平台Candidate Freeze或发布。
# 2026-09-09 卡片进度覆盖复核

中央读取task_operation_projection.py的attach_operation_records与GraphOperationPipelineTests：前者附正式记录和说明但未投影卡片status/visual；后者验证receipt数据、hash、历史与Unknown锚点，未断言卡片交付/验收进度自动变化。原五项PASS仍有效，但不能证明当前卡片自动进度完整结果。graph-operation-reader Plan追加后续五路径收口范围；待原Graph当前消费者候选交付后顺序执行，本段尚未实现/测试，也未修改真实来源配置。
