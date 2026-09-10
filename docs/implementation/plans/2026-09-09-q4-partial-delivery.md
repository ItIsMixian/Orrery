# Q4真实部分交付登记

Status: Authorized by maintainer — 2026-09-09

维护者明确允许“仅登记已验证来源容量修复，保留日常自动登记/长期读取未完范围，不写验收或关闭”。本阶段沿原Q4及W8.4稳定身份，不新建任务/会话。旧registry5仅bind试接入保留为历史；registry6明确真实部分范围后建立新版本绑定，不修改旧事件。

## 范围与证据

<a id="package-Q4"></a>
### Package Q4: 已登记部分与剩余范围

Package ID: Q4
Purpose: 展示已有正式交付所覆盖的容量修复及仍未完成的正常记录、长期读取范围，不改变原交付或验收结论。

2026-09-10当前真实接续：[registry7正常CLI交付与读取选择](2026-09-10-q4-normal-workflow-activation.md#package-Q4)。本文件下列旧partial是历史实际记录，不提前改为新交付。

2026-09-09范围落实：scope-q4-persistent-reading经维护者确认，采用[持续读取完整交付Plan](2026-09-09-q4-persistent-reading.md#package-Q4)及ADR-0055；仍未实现，不改变真实partial记录。

- 已交：scope-q4-source-capacity（来源容量修复），对应c978a91acd9f84bdc8c9a0b1a07612c156767b88的最终来源清单容量/冲突去重修复。中央实际InventoryCapacityTests 8/8 PASS0.029s，并在该代码真实prepare/bind成功；不据此宣称整条Q4完成。
- 未交：scope-q4-normal-recording（正常工作流完整正式登记）及scope-q4-persistent-reading（重启后长期读取）。两项都列remaining_scope，completeness必须partial。
- 验证来源为已准备的git-private/orrery/operation-validation-inputs/q4-source-capacity-c978a91.json，正式author授权后由受支持record_source核对并签发，不用fixture、自述或假定测试代替；文件只表示上述限定已发生检查。

## 执行

维护者后续明确：已发生的partial保留为内部结果，不作为Q4停止条件或反复人工验收点。Q4完整收口仍需正常流程登记与长期读取完成；不能通过缩小原工作包、删除remaining或调色来宣布完成。后续先复用现有已实现入口核对完整调用路径及真正权限差异，再形成一次完整执行范围，不重做CAS/容量/HTTP等已交子项。

中央先同一版本提交registry6、仅当前6的14项作者观察（旧5全部保全到历史）、inputs绑定6及本范围，再固定integration至本阶段结束。原6178沿公开原生门取得实际当前Scope/身份，不变产品范围/代码；实际必要peer观察维护沿已有九树与两owner许可，不confirm Unknown/Direct、不重建、不改完成/验收/expected，不循环重试。

中央独立author只为同一Q4/member/host/platform签发当前native Scope与Plan版本的bind/delivery权限及精确验证input_ref；review mode=required、mappings为空，不据此宣称技术审阅或用户接受。原bind-only grant由新revision替代，不恢复旧写权；actor不能自改grant。源验证只允许上述检查，不添加反馈、close/reopen、carry-forward等权限。

原6178只调用一次合法prepare；成功后先查当前版本绑定/幂等键，无重复再bind新版本。record_source(validation)通过后写一次delivery，绑定新ref，覆盖仅容量scope、remaining为上述两项；回读精确operation/cursor，失败保留结果不盲试。旧bind历史不删，不把最高时间/Scope当唯一当前依据。

中央通过既有ROOT专用read路径及实际HTTP验证当前registry6/唯一当前绑定与partial记录；必要显式重建ROOT短期read引用并受控重启已知服务属于本次交付验证，不启自动续期，不改保存AI设置/模型调用。没有人类接受或收尾写入；最小当前部分交付可见不等于长期自动更新上线。
