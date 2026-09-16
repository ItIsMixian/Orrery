# C：个人工作台关系待办分流

Status: Approved implementation scope; source-field check and native admission required before implementation
Date: 2026-09-16
Package: C, no new workstream
Validation: [Pending](../../validation/2026-09-16-personal-relation-triage.md)

## 结果

维护者要求统一整理历史债务并明确实施。个人工作台默认突出今天可处理的人类决定，机器待核/当前权限不足/历史记录另有清晰入口和独立计数，不能把全部pending_proposals称为用户待办。不是批量defer/accept/reject，不删除或重建关系链、任务或工作树。

只读盘点显示10条proposed中7条目标版本缺失，另有端点漂移；历史Plan可支持部分语义，但不足以形成当前有效门。不得把这些具体ID硬编码隐藏，也不依据旧日期/标题就判历史或过期。

## 精确范围

- packages/project-orrery-observatory/src/project_orrery_observatory/relation_inbox.py
- tests/test_personal_relation_triage.py（新增独立测试）
- docs/validation/2026-09-16-personal-relation-triage.md

优先只用既有local_confirmation、decision_presentation、proposal状态与已给出的端点当前性。默认待办必须具备当前有效决策语义与操作能力；Unknown derived lineage只进机器核查，不能当可由人接受。只有defer/reject可用不自动证明属于当前业务决定。无可信历史标记时称“待核查”而非伪装“已过期”。实际可操作depends_on决定保留可见，不因缺接受动作就无条件丢弃用户仍需决定的事项。区分纯request-only/权限不足与历史，明确原因。

若payload缺少判断当前适用性所必需的字段，先报告确切producer/字段与最小只读扩展，不新增权威事实，不只靠CSS把全部藏起。尚未具备该来源时按“待核查”保留，不能声称全部历史已清完。

页面有“需要你决定”“待核查”“历史记录”可发现入口；核查/历史默认折叠且显示数量，展开可见原来源/原因/原有合法动作。搜索或明确选中记录不得因折叠丢失上下文。当前计数仅计当前待办，总数独立；空待办准确提示不等于无历史债务。刷新应保持折叠选择，分类不产生任何写请求。

## 验证与并行

纯测试覆盖可操作当前依赖、Unknown来源、端点缺失/漂移、无权限、request-only、superseded/deferred、无历史证据、空列表/混合计数，确保不改变原数据及动作授权。运行可用的无浏览器DOM/脚本测试或纯分类测试，不只匹配文案；遵守不做浏览器自动化，不跑大suite。真实服务更新由中央另核。

与Graph可靠性七路径分离，不修改test_unified_observatory.py。实施须在隔离已授权工作树由唯一owner登记范围，先提交本Plan及Pending/原包引用。Graph候选462942d已达自然交付边界，c751c0c冻结结束；本范围可正常安排。中央负责提交、全局登记/State/测试路由，不扰正在执行者。无模型/通知/关系写入/工作树删除或发布。
