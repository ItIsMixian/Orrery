# 完整交付授权的分发规则修正

Status: Local instruction update verified; Core gate unchanged; runtime behavior not independently tested

Date: 2026-09-07

Authority: [ADR-0044](../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)、[S0 dated scope](../implementation/plans/2026-08-30-s0-orrery-dispatch-skill.md)

验证仓库与本机Dispatch Skill保留既有功能、采用相同的授权粒度和实质修订边界；quick_validate检查结构，人工正反例检查语义，不冒充独立运行行为测试。普通范围内排错/测试/恢复同authority不新增批准；越白名单、新权限/发布/真实冲突仍停止。Core独占资源检查保持原样，已在进行的任务范围不扩大。

## 实际结果

- 仓库与本机SKILL定向新增同一授权粒度段，修改第4步“任何恢复前都新提交”的歧义。仓库既有reference-notice/inspection条款、本机较旧的手动回退、UI metadata均保留；不是整个安装版本升级。
- quick_validate首次因Windows默认GBK解码已有UTF-8中文失败，明确使用Python `-X utf8`后两个路径各一次PASS；未修改验证器或文件编码规避内容检查。
- 两份新增粒度条款逐字比较一致，git diff --check通过。仅结构/静态语义检查，不是独立Agent行为测试、生产Scope改造或公开发布。
- 人工走查：同一批准范围内修测试失败→继续原任务；普通暂停恢复→同authority+必要漂移检查；已授权自有服务正常更新→范围内执行；精确白名单外新增文件→仍须范围变更；新发布权限/跨组件契约→正式修订；schema独占L3→既有bootstrap而非忽略。六种情形与ADR/Design/Skill边界一致。
- 当前Worker原四路径任务继续原authority，不因本次文档提交强制导入或中断；后续完整交付授权再采用新粒度。Core独占授权的安全模型、失效和竞争测试尚未实现，不在本轮小改中放宽。
