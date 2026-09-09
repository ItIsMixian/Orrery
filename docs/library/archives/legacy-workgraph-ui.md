# 旧工作图UI归档索引

Archive reference: `3af3ae0ef0aa4aa4ebecebd6e4cd4fdc9c6ccbf2`

Date: 2026-09-08

本页只记录退出默认界面的旧实现，不是现行产品权威。[ADR-0046](../../decisions/0046-preview-aligned-workgraph-and-legacy-ui-archive.md)与新Design决定当前行为。

归档对象：旧观览台多入口壳中的工作图导航，四项画布选择、旧关系lens/Program/Series控制、旧版布局切换和以协议元数据为主的卡片呈现。精确源码可从上述Git对象的`workstream_graph_presentation.py`、`workstream_relation_graph.py`及root/template `build_unified_observatory.py`读取。交付归档说明不等于实际页面已完成替换。

保留：全部任务/关系/模块/计划/历史数据、未提交成果、有效安全机制；聚焦交互和稳定ID状态恢复迁入新界面。没有工作树删除、关闭、迁移或清空记录。未受新切片影响的独立后端工具保持原有权限，不因默认导航隐藏而失效。
