# 有界多工作树操作适配：Pending

Date: 2026-09-08

Status: Reviewed and locally integrated; real project activation pending

## 2026-09-09 实际布局容量检查

容量修复Pending：local-operation-adapter Plan新增三路径，拟由空闲EXCL原执行者承接；18个规范布局及32/33边界尚未验证。当前仍是16上限，不能将派发当修复完成。

中央只读`Get-ChildItem -LiteralPath '.git/worktrees' -Directory | Measure-Object`得到18；现有local_operation_adapter.py:355仍为`_MAX_LINKED = 16`，tests/test_local_operation_adapter.py:698/707明确覆盖第17项拒绝。由代码与实际目录数可确认真实布局超过当前支持容量；未调用真实prepare或读取授权/密钥，不声称已完成真实原生准入测试。后续需有界容量修复、18项规范双向布局正例及新边界早停负例，保留其它身份/Scope/审阅和输入总量门；不能删除或忽略peer使测试看似通过。

候选0d17ca01b78976a42464bee6d8186571e5e121c6经协调台独立限定源码复核未发现阻塞；维护者已明确确认ADR0053，中央读取完整产品diff后在干净integration树合流为44ebdef116f5896deda282d5896dba644256ab01。整合树DirectoryBoundTests五项及query不授源码权限一项共6/6 PASS 0.960s，diff检查通过。真实多linked/原生review耗时矩阵复用Worker逐阶段证据，中央未重复运行，不称跨平台或整个真实项目通过。

支持至多16规范linked与有界显式记录，metadata-recording-v1不授源码权限；消费者仍bounded-grant-only/Unknown，真实grant/key及Graph绑定未启用，无发布。

当前契约按ADR-0053明确记录currentness与源码准入分离；原“相关变化”指本操作实际消费的授权/来源/身份/审阅证据，不承诺普通Git0发现全部未登记peer源码。待验证：新签名快照profile/旧context拒绝静默升级、输出not-granted源码权限、无关peer未登记文件不误阻断不相关记录，但显式prepare仍真实发现冲突；相关来源hash/Scope/author/grant/native target或决定变化保持拒绝。无运行watcher或真实项目放权。

范围：[本机适配Plan](../implementation/plans/2026-09-08-local-operation-adapter.md)的下一完整交付与[Design](../design/local-operation-adapter.md)后续。前序仅单linked通过，不外推多peer支持。

待证据：临时primary+至少3linked的正式prepare/resume/操作可用；双向定位/Unknown/Direct/L3/成员变更失败关闭；仅本次相关输入失效，无关源码/独立历史不误触发；枚举早停，普通路径Git0。原安全检查不可mock为允许来代替正向；focused负例可注入竞争/非法输入。真实项目默认不启用，消费者/Graph另记。
