# 真实验收补登与Graph收口验证

Status: Pending

## 2026-09-18 本批八项人工关闭与执行收敛：已实际核实

已提交批次legacy-user-closeout-20260918，八项均经实际Core读取为closed/reasons空（不是task-operation伪造回执）。可见8765更新后HTTP ready/generation161、manual_closures8项，页面数据均含人工关闭来源。

使用真实HTTP页面模型运行同一纯experienceView逻辑：默认执行视图收起C0、EXCL、DOC-DEMO；K0/B/C/E/K3因仍有未关闭下游保留锚点。八项均可从历史找到，定点聚焦均能恢复，不删记录/工作树。此为真实服务载荷+实际视图函数验证，不冒称浏览器截图验收。33定向检查已通过，无代理/大矩阵或旧对话追查。

这批历史例外完成；未来正常任务仍需正常交付/验收/close，不从accepted自动生成manual记录。Q3主动宿主通知与Q5完整真实反馈闭环等未完成能力不由此转完成。

## 2026-09-18 人工关闭实现与本批记录

当前会话按ADR0063直接实现独立legacy-manual-closeout标记（每批最多8条），只消费已提交配置来源、存在的依据文件、精确接受版本、完整已交/已接受观察、package定义摘要和原范围文档摘要；缺失/冲突/变动不沿用。原正常操作账本不改，普通accepted不自动close，新正式记录优先。

已将本次八项人工关闭批次加入原进度文档，关闭日期为本次日期，不倒填或重查旧会话。依赖收敛看完整未过滤计划与输入组，未闭下游/未知来源/原生活动依赖/当前执行均保留锚点；历史、搜索、聚焦保留。顶部仍一个状态，人工记录显示“已关闭”，不赋执行/发布/删除权。

定向33PASS/0.341s（新增12独立规则/JS行为及1个提交源读取检查），无新Agent、无生产操作重放。首轮旧planning测试夹具不支持现有ls-tree调用而13ERROR，修正夹具Git读取协议后通过；没有为测试放宽产品读取。实际8765消费与收敛条目另核，不把纯测试当页面结果。

## 2026-09-18 八项历史人工关闭：Pending实现

维护者明确批准本批人工关闭并停止追查缺失旧记录。依ADR0063记录独立人工关闭，不假称八项task-operation close已存在；计划项无需伪造执行身份。收敛保留下游/未知原生依赖，正常未来任务不自动走例外。

## 2026-09-18 当前会话自行集中核现有技术证据

复用已提交独立审阅/中央验证/安装证据，当前中央会话给Q2原范围、D受控接续、SMALL-CHANGE首段、SKILL-WORKFLOWS四项技术验收结论，见central-technical-acceptance当日表。package-progress-observations保留原观察并追加更高修订、精确candidate和依据，source_class仍author-recorded；不是正式操作账本close或人工反馈。实际Core parser与_bind_progress核四项均recorded/accepted无冲突；未重跑这些包旧测试、不委派、不改Q4 cursor10或grant。

## 2026-09-18 Q4真实Graph消费：已核实

默认单源修复e239181已审阅整合，记录源5f11175876a1a00ddceb43696222dd569aa44aa8。通过same-origin正常stop更新原8765，用户要求可见命令行；随后实际监听PID261732（可见Console启动），health正常。冷启动先cached-stale/not-configured，随后reader ready/cursor10，约一轮proof准备后实际Graph GET约1450ms返回ready/fresh、cursor10原hash、bound_plan_proofs ready、binding matched、migration_applicability matched。

中央从实际HTTP browser_delivery.panel_html的data-wx-source解析到唯一Q4：status“运行待核对 · 已交付 · 按既定责任已验收”，visual accepted，operation_progress eligible=true/acceptance accepted/closure closed，closure_current valid，三范围technical passed。原registry11身份保留，当前registry12经精确迁移适用；非浏览器自动化截图验证。底图generation154。

消费者域仍unknown/can_collapse=false，因此保留Q4节点，不伪造无消费者或自动回收。其他包未由本批验收；全图收口仍Pending。原本机草稿、签名归档与订阅保留，没有新的重复写入。

## 2026-09-18 Q4正式技术验收与收尾：账本完成，页面待核

独立作者3c6192825cf9479dcb7fceec248cac2d3579b97d、grant revision2、实际Scope86；原binding ea3820e8b9ea31b592107d87fc0e318f/registry11/Scope64与fe5f480交付保持。原执行者公共prepare后按固定幂等批次写acceptance-policy revision8、technical-acceptance revision9、completed-close revision10。最终cursor10/hash889d16ab6eb6d9eed073f6603099b8ee7aeba36c3089d45a28a5ca2579109856，pending空，三scope均technical passed/satisfied，closure_current valid/reasons空；不伪写human反馈（user仍unverified，责任为technical）。

中央已读取本机完整最终回执并独立核事件文件8/9/10存在；关闭operation-4328f5569d2b5cbf17c96482e1b3af65，receipt28136481a1fd6e457d6f8856be9b56a31041c68fb6d3ec36972e046840a996c4。原14账本文件和subscription原字节保全，订阅rev3/hash96b96d7c50e7a5aaa81ab75d3d4b8f7685f6cd789294081c036f58bef17f3351未改；原执行者订阅读回确认close valid。没有重放bind/delivery，没有发布或删除工作区。

中央主目录integration参与登记经公共CAS从rev5到rev6，临时干净窗口使用指定stash6137d37b60b3acc2406cf4415aba59d10fa378cc保全两份用户草稿。操作结束后两份均按原SHA256恢复，stash保留；不把恢复后有用户草稿的operational目录伪称始终clean/current。

按用户要求在项目目录启动可见cmd窗口（启动PID38848），8765 health ready；实际Graph generation150返回operation-source-busy/checking，页面Q4仍作者fallback。已交原Graph做一次只读诊断；尚未证明当前验收在页面显示，不把账本完成说成整个Graph完成。C/DOC-DEMO等其它包与消费者域仍未据本批完成，协作流程改造按用户要求后置。

## 2026-09-16 实际读源恢复与回归登记

Graph饥饿修复371d193已独立审阅、中央62测试PASS1.321s后本地整合，通过原same-origin停止接口停旧服务61448，核唯一端口释放后正常启动503780（本次进程可选AI禁用，未改保存设置）。原订阅rev3及cursor7不动。实际generation113读回ready/fresh/cursor7/package1；后台完成后bound_plan_proofs ready、bound/current blob均2d2efea8835573f031a60bb589d2632d455aca0f，registry11→12等价交付matched，不沿用接受。原owner实测卡片eligibletrue/已交3/剩余0。期间一次checking经12秒退避恢复，不能声称所有响应始终ready或消费者域完整。

Goal继续首轮补登记最近Q3/Graph/关系分流67项测试映射及相关路径映射：66个非原生用例在当前整合树PASS3.155s；1个原生例仅登记promotion/120s预算，沿用先前临时证据不重跑。没有全仓CI通过声明，既存未登记/旧夹具债务另存。

尚未完成：C/DOC-DEMO尚无正式绑定/交付；需正确原范围/记录执行身份及独立作者输入。现有close把accepted反馈作为所有完成条件；多包reader单槽限制未改，两项聚焦Proposed待维护者明确决定，不能视本记录为接受。未删除工作树或签发新权限。
Authority: [Plan](../implementation/plans/2026-09-16-live-acceptance-closeout.md)

初始事实：用户权限下subscription-inspect返回enabled/revision3/Q4原绑定/include_future=true；沙箱无ACL访问时同命令误报not-configured，不能据该结果重建配置。真实HTTP Graph generation109/ready，但operation_reader_status=checking，尚未恢复完整正式消费。C/DOC-DEMO具体历史绑定和反馈授权输入正在原owner核对，尚无本轮新feedback/close/工作树移除。

须逐批记录exact source/authority/code、操作意图和cursor前后、真实接受覆盖、未覆盖项、query读回、服务消费及consumer/history保全。不能把partial接受视为整包close；任何删除须另核精确目标门。
# 2026-09-16 原包机器范围归一化准备

中央在C原task-model Plan和DOC-DEMO原演示Plan增加唯一包锚点、Package ID、Purpose及完整scope映射，原文保留。独立只读审阅确认未漏原结果、未把质量检查另拆用户产品、未扩大36a5088/5944d64旧接受范围；此为grant准备，不是正式验收/close。当前仍缺真实绑定及精确每scope证据。

原默认Q4订阅已用公共inspect只读核：enabled、revision3、sha256 96b96d7c50e7a5aaa81ab75d3d4b8f7685f6cd789294081c036f58bef17f3351、selection仅binding:ea3820e8b9ea31b592107d87fc0e318f、include_future=true；未更新或重建。真实启用仍待continuation公共材料检查/CAS入口及Graph联调，旧来源保全以此读回基线复核。
