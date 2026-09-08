# Graph / 保全 / Q2 本地整合验证

Date: 2026-09-08

Status: Local integration checked; scoped maintainer experience pending

代码整合SHA：`ab108f7fecc8427300ad6a531d7e19d6fa0a8b2e`。在clean中央integration树合入b9539f9祖先链，保留已经整合的Q2修正版与CLI/EXCL；35文件共同增量，无代码冲突，保全Validation自动合并保留双方证据。未push/main、删除或关闭Worker。

中央共同检查：experience、planning_context、TargetedPreservationTests与Q2发送后抛异常负例共38项，首轮37通过/1失败：旧执行计划断言漏DOC-DEMO。只补既定第12项预期，失败用例重跑PASS（0.126s），未放宽产品行为。另在整合树运行正常integration→closed→exact replay隔离用例PASS（70.603s）；没有重跑旧耗时全组，未操作真实close/remove。

实际服务从中央整合树启动，隐藏Python PID263248、127.0.0.1:43871，独立cache key owner-integrated-acceptance，正常两份Plan输入，无额外provider循环。初始bootstrap后，中央reload取得完整统一观测台；health与Graph cache均ready/atomic-refresh-complete。代码来源与DOC-DEMO详情中Plan声明SHA一致为ab108f7。

中央Browser实际检查：执行安排12项可见，画布14条目/21组关系；历史30条目/24组关系/1未核实引用，无已知边24身份可折叠；模块8项/10关系，CI1搜索保留2条目和1引用；DOC-DEMO详情显示稳定Plan身份且非Worker，Escape关闭。1366px无页面横向溢出，390px client/scroll均380，viewport已恢复。首次搜索使用错误AX名称未找到，按实际placeholder重定位成功，不改DOM或注入状态。真实截图已内联检查，非独立文件。

验收边界：这次可体验整合后的统一导航、12项覆盖、历史/模块/搜索/详情。原生运行观察仍有待核对，未映射计划显示待安排（DOC-DEMO的作者归类尚未自动成为native分类）；现有4条件Unknown，真实绿色就绪/修复正例不伪造。自动保全已本地整合并有隔离正常链证据，不表示实际自动清理已启用、生产删除已经执行、完整所有预览场景或多人端到端已验收。演示HTML与真实产品是两份独立产物。
