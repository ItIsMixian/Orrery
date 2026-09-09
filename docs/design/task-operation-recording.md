# 正常任务操作的自动记录与历史投影

## 2026-09-09 当前来源推进时的Plan内容核验

Graph当前实现把绑定authority_sha与当前规划来源commit直接比较；普通无关提交也会令卡片降为待核对。固定SHA测试不能证明正常自动跟随可用。本补齐保持版本校验，但以已核实的绑定Plan内容与当前同一路径/正式anchor的内容相等作为跨提交复用依据；Plan真正变化仍Unknown，不直接删除SHA检查而无替代证据。

Core在既有operation_consumer_sources模块内复用/提炼有界绑定Plan预核能力，供卡片读取单独消费，不要求用户先声明完整consumer-domain才能显示进度。输入只能是已有同ROOT/common/project的真实Local read context；Plan路径和绑定版本来自其完整receipt前缀，不接受调用者版本表、任意路径或complete布尔。当前版本固定为受支持配置integration_ref，历史regular Plan blob与当前内容、正式anchor逐项核验；维持当前文档/历史版本128与256KiB单份等现有界限，未知/新绑定不猜有效。opaque状态和输出明确区分“绑定内容一致证据”与“消费者域完整性”，前者不能授权收拢。

必要Git仅在现有Graph后台启动/来源刷新工作中完成准备，不在HTTP/snapshot/health普通读取中同步执行；复用现有工作队列，不新增常驻服务/轮询器，不为新receipt反复重建整个provider。后台准备期间不持有会阻塞普通快照返回的长锁，失败保留可解释的旧记录/Unknown。普通查询以已核opaque证据复查来源与read能力，Git0；跨版本缓存证据不得与另一代图混用，固定历史预览不能借当前证明冒充当前就绪。

卡片只在原registry revision、任务映射、路径/anchor、来源ready等门仍成立时，使用与本次规划来源SHA及内容指纹匹配的绑定证明。旧绑定SHA和当前来源SHA都保留可追溯，未变内容可沿用，真正变更/撤销/未知/多绑定/冲突仍待核对。原精确同版本路径保持；不更改执行/整合维度、自动收拢、原始文档或记录。不得把本补齐解释成保存locator、自动续签或真实项目授权；这些仍独立待确认。

Status: Approved

Date: 2026-09-08

Decisions: ADR-0039/0040/0041/0047/0048/0050/[0051](../decisions/0051-agent-transcribed-user-acceptance.md)

## 一个链路，不是另一个调度器

单会话与多Agent使用同一正式操作入口：准备受控上下文→绑定任务/包→登记交付→登记必要技术审阅→登记明确用户反馈→局部返工/新版交付→显式收尾→同源进度/历史投影。Agent不维护HTML，Orrery不猜聊天。角色合并不改变权限，独立审阅只按任务既定要求。

## 受控上下文

operation_context由prepare入口产生，不能让调用者随便给一个目录/JSON布尔获得写入权。prepare核对真实项目/工作树/执行身份、有效Plan/package/范围、既有支持的Scope与成员/宿主绑定，保存相关版本/hash和受控store locator，必要Git检查仅此阶段有界执行。使用模块签发的进程内opaque capability；跨进程持久context引用必须重新验证签发记录和撤销/相关版本状态，不能凭读取JSON就采信。来源/撤销检查若暂不具备真实适配，先明确needs-revalidation/unsupported，不伪造能力。

普通bind/delivery/feedback/rework/close/query只消费有效受控上下文、精确证据与持久游标，Git和模型调用均0；失效返回needs-revalidation，不隐式启动Git或旧全量provider。真实代录按ADR0051需有效项目政策、已授权执行者、明确反馈引用及exact交付语义hash。来源标agent-transcribed，不是host-authenticated；旧feedback fixture仅保兼容，不能成为生产权限。

## 操作记录与兼容

明确重开补充：新增reopen kind，仅表示用户明确要求重新打开已收尾包的指定范围，不要求伪造负面反馈。payload绑定close_operation_id、close_revision、close_event_sha256、coverage、reason和evidence_refs。Core核对旧close确实有效、同一绑定包及对应交付版本，coverage为原close覆盖的明确子集，当前授权和明确用户请求依据成立；空/越界/旧hash/已被替代关闭拒绝，重复幂等。部分重开只改变相应范围，保留原close及后续重开历史；多个矛盾重开请求不last-write-wins。reopen不创建新bind、不把原任务所有包重开、不恢复旧工作树权限，不执行remove或发布。已有rework仍用于反馈定位后的返工。

独立task-operation-v1追加记录绑定operation_id、revision/previous hash、幂等键、recorded_at、workstream_id、context_ref、binding_ref、kind和payload。kind仅bind、delivery、technical-review、feedback、rework、acceptance-carry-forward、close。每种payload由Core严格验证固定字段，拒绝未知项；中央资源shape不代替语义验证。旧history-v2/feedback-v1/event-v1不塞新字段，不能伪造旧event type。

bind：plan_id/package_id/registry_revision、authority_sha/path/anchor、scope_ref/revision、目标说明及证据引用。delivery：稳定交付ref、版本head或artifact hash、实际覆盖/未完成范围、验证/技术审阅引用。technical-review必须引用现有授权review结果，不从Agent声明passed自造；无要求时不强加中央审阅。

feedback：复用K3反馈record与独立source receipt，明确代录执行者/项目政策版本/反馈引用/语义hash；缺任何可信关联只能reported/unverified。rework仅作用被反馈/定位明确的包和输入，未定位不全链回退。carry-forward需要old/new exact交付和未受影响覆盖的明确证据，不改旧验收记录。close是显式工作包范围收尾，不是会话结束，也不等于工作树remove或工作线结束；必须满足该范围既定条件，记录撤销/重开历史。

可靠回执先于图绘制。先记稳定意图，再各owner CAS落盘，固定子幂等键；断点重放只补未成功步，已落盘丢回执返回原结果，不重复批准或生命周期。所有原成果保留，失败显示登记待补齐。临时/坏链/冲突锁不作为成功，不能偷锁。源记录是唯一事实，索引/游标可重建。

## 历史收录是必交结果

工作包显式收尾后，历史中能按原稳定包键查到当时用途/Plan版本、交付/验收及输入关系，任务/工作线关联保留。执行图仅在仍有下游消费者或用户正在查看时保留简短锚点，无需时收拢；不删事实。已交付/已验收不是无条件自动closed，全部任务结束也不证明工作线目标已结束。历史关系不套用当前输入问号；未核实来源仍明确未核实。

原有底层任务保全并不替代该package历史。与作者过渡观察并列时保版本/来源，冲突不last-write-wins；禁止仅从当前registry删除工作包来冒充收录。旧Plan缺收尾记录时保留Unknown，不补造过去闭合。

## 安全与交付边界

零网络Personal默认。只读UI不得触发批准；数据不含完整prompt/transcript/源码/凭据/绝对私有路径。新增真实确认能力只能按明确政策接入，不能借代录授权放开资源/发布/删除。受限源文档reader保持独立。Graph消费同源增量记录，合并短时变化，保focus/zoom，不调用旧Git invalidate重采集。
