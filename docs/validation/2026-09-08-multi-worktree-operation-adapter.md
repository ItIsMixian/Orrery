# 有界多工作树操作适配：Pending

Date: 2026-09-08

Status: Pending implementation

范围：[本机适配Plan](../implementation/plans/2026-09-08-local-operation-adapter.md)的下一完整交付与[Design](../design/local-operation-adapter.md)后续。前序仅单linked通过，不外推多peer支持。

待证据：临时primary+至少3linked的正式prepare/resume/操作可用；双向定位/Unknown/Direct/L3/成员变更失败关闭；仅本次相关输入失效，无关源码/独立历史不误触发；枚举早停，普通路径Git0。原安全检查不可mock为允许来代替正向；focused负例可注入竞争/非法输入。真实项目默认不启用，消费者/Graph另记。
