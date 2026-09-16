# Q4正常CLI交付与读取选择接续

Status: Authorized bounded execution preparation; exact author grant precedes writes
Date: 2026-09-10

## 2026-09-15：当前登记版本的既有交付重新核对

### 正式prepare接收已核实peer冲突观察：同目标接口修复

实际author f7c85c09/Scope62调用先被primary旧观察拒绝；中央临时保全非活动作者草稿并公开更新自身operational观察后，一次重试仍被fresh native overlap or participation blocked拒绝，未签context或写任何事件，草稿已逐字节恢复。中央只读对照：unavailable=[]、本任务findings=[]、expansion L0/allowed；11条peer保留Unknown但conflict_observation available。local_operation_adapter.prepare_local_context的全量status!=current判定尚未消费19113a4/ADR-0057的受控观察，是当前记录流程的接线缺口。

沿ADR-0053按操作当前性及ADR-0057只读证据边界补此接口，不新增权限类型/规则、不把peer观察当该peer执行授权。原6178唯一writer，精确三路径：packages/project-orrery-core/src/project_orrery_core/local_operation_adapter.py、tests/test_local_operation_adapter.py、docs/validation/2026-09-09-q4-persistent-reading.md。其它Core/schema/源writer/Graph/服务只读；中央维护State/CI/全局入口。

仅在真实原生overlap返回完整peer inventory、无unavailable、对应诊断由既有collector产生有效且专用peer-conflict-observation-only证据时，允许它参与本次记录prepare的冲突核验。诊断仍Unknown，execution_authority仍false；不能把输入JSON布尔值或未经核实的字典当证据，不更改通用participation reader。保留本任务session/participation current、Scope/指纹、角色/生命周期、实际findings、primary条件、独占/Direct/L3和原独立作者签发检查。无有效观察、缺项/重复/错用途/真实漂移仍拒绝；不以新代码给自己源码准入自放行。

先定向纯测试覆盖原current peer兼容、受控观察正例、所有拒绝条件、自己stale/Scope未准入仍拒绝及不增写权限；必要一个临时原生案例最多500子进程，不跑大矩阵。候选独立审阅整合后再核真实流程。旧f7c85c09授权与b262 input保留，不用其覆盖修复后新版本；中央届时按新实际Scope/代码和证据更新独立作者，再执行原固定工作流的新版本请求。未授权更多peer维护或记录伪造。

维护者已明确“先做Q4，做完继续小修改快速通道”并要求安排。沿本Plan既有正式入口流程，目标更新为当前registry11；下面registry7/14包文字是此前执行历史，不作为本次版本输入。原Q4主范围、三required scopes、Workstream及实际平台绑定不变，不新建任务或产品写集。全局仍15包。

本次实际缺口：只读订阅可读旧registry7完整交付，但E生产者scope_ref已改变，c48291e等价证明按规则拒绝沿用。先核该变化是否影响Q4三个交付范围及其输入，逐项复用可适用验证；不以界面颜色为由删依赖、改required或复制旧passed。若发现实际未交内容，记录缺口，不登记complete。

原6178先做有界只读核对及自身公开条件观察/准入，保留全部历史；正常本包L2由中央按维护者委托判断，Unknown/Direct/L3不覆盖，不维护其它peer。给中央适用的交付证据、三范围覆盖/剩余和精确自身条件，不输出密钥，也不先写新正式记录。

中央据实际条件提交独立作者policy/grant，仅原Q4当前registry11的bind/delivery及必要read，review-required不伪造通过；沿既有签发/prepare/CLI工作流一次登记，查询前缀与幂等语义保持。原Worker不能自签作者授权。旧5/6/7事件不改，验收/close/reopen、其它包、源码权限、公开发布均不授。

新正式结果成功后中央沿现有同包subscription-update显式选择新binding，保留旧设置/历史。正常本机观测台只启动一个实例、仅loopback、关闭本轮AI生成、不改保存的AI设置，再核真实HTTP cursor/来源/卡片；不做浏览器自动测试。当前8765未运行，不以旧PID启动或停止未知进程。失败保全，不盲目重放写入。

完成条件：实际记录、当前读取选择和Graph读回一致，明确覆盖及未验收状态；不把本次完成等同全E、所有宿主自动Hook或消费者收拢完成。之后进入小修改快速通道的具体边界/接口核查与计划，不等待其它债务全结束，不把尚未批准的快速通道实现混入本次。

<a id="package-Q4"></a>
## Package Q4: 正常交付登记与Graph读取

Package ID: Q4
Purpose: 使用已实现的正式CLI完成真实Q4交付，再经显式同包读取选择更新，使普通观测台显示新记录；旧记录保留，不自动验收或收尾。

沿ADR0055、既有delivery-workflow Plan和持续读取Plan2026-09-10修订；不新增包、任务身份或权限种类。registry7保持14包及required三范围，旧registry6作者观察归档，正式事件原样保留。原Q4主范围仍docs/implementation/plans/2026-09-08-debt-closeout.md#package-Q4；不为图颜色改该已签主Plan。

## 顺序与唯一责任

1. 原6178以本批稳定整合基线核实际身份/Scope/原生门。仅必要已授权公开维护，保留expected/历史/dirty，单次定向校准真实过期peer，不确认Unknown/Direct/L3。产品不再写。给中央当前条件一次；不先prepare新write或创建input/事件。
2. 中央唯一独立作者提交下一policy/grant：仍原member/host/workstream/platform会话、bind+delivery、三required scopes、review-required且不伪造review通过；registry7和本批准确Plan版本/实际Scope。仅新增与已验证整合代码相符的validation input，保留旧input/授权历史。签名来源与操作执行分离，不以消息替代已提交grant。
3. 原6178在明确新作者版本后使用现有prepare获得合法write context，固定意图/请求与验证来源，通过CLI delivery-workflow一次调用；先query真实前缀，重复同结果不增事件，indeterminate保全且不盲重试。不能手写source/交付数据库、回退Scope或使用旧授权。
4. 新binding作为registry7当前版本，旧6历史不删。中央从真实新来源取得ROOT只读上下文，通过subscription-update预期revision显式选择同包新binding；新部署reader必须支持v2，不让旧reader误消费。不删重建设置、不自动扩包、required范围或false→true。
5. 中央实际HTTP核新cursor、唯一current binding、coverage/remaining、proof与卡片；用户服务普通启动继续沿已保存选择。源记录中passed只表示已完成的工具/容量/持续读取代码验证，不能预记本次真实调用成功；真实调用成功单独记Validation。没有用户接受/feedback/close权限。

## 证据和完成边界

可用整合候选e465160f8d54eaa108b62cb5c831cdf2fa385dc6包含容量、完整显式workflow、持续读取和选择更新。依据已存在的对应Validation及中央定点检查：workflow已有真实临时正例，持续读取真实重启/越旧到期已核，选择更新97bcbe3中央30纯PASS0.156s、Owner同包原生PASS53.966s/299Git。覆盖声明必须注明这些层次，不冒称Linux/真实掉电/所有宿主自动Hook。

若声明累计三范围交付，应以当前整合版本和完整上述证据建立输入，不使用旧505版本覆盖后来的实现，不以删required实现complete。只有实际CLI/query/Graph相符才认本次真实调用通过；交付complete不等于已验收或工作线已收尾。

本次不新增产品写集。中央维护作者/验证/全局入口与私有受支持配置；原6178仅执行既有工具，协调台仅单线路由/必要窗口。不运行UI/旧大矩阵、不触发模型/Team/发布。基线一次提交后固定，独立作者更新不移动产品integration；普通维护不转发，真实拒绝一次列明。
