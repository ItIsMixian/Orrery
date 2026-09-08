# 完整交付授权的分发规则修正

Status: Pending

Date: 2026-09-07

Authority: [ADR-0044](../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)、[S0 dated scope](../implementation/plans/2026-08-30-s0-orrery-dispatch-skill.md)

验证仓库与本机Dispatch Skill保留既有功能、采用相同的授权粒度和实质修订边界；quick_validate检查结构，人工正反例检查语义，不冒充独立运行行为测试。普通范围内排错/测试/恢复同authority不新增批准；越白名单、新权限/发布/真实冲突仍停止。Core独占资源检查保持原样，已在进行的任务范围不扩大。
