# Q4正常CLI交付与读取选择接续

Status: Authorized bounded execution preparation; exact author grant precedes writes
Date: 2026-09-10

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
