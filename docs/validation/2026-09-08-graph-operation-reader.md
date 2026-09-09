# Graph正式记录只读接线：Pending

## 2026-09-09：已签Plan无标题Package兼容候选

任务说明为独立author `6eb21ef5a052127172940b49699614b626ec1024` 中的
`docs/implementation/plans/2026-09-09-plan-heading-compatibility.md`；代码基线为
`279800f513f4acefbd592b9bd58424ddfd78f739`，原6a37正常FF保留e0d7f96及之前候选，不合入独立author。
该基线debt Plan的Q4声明有完整anchor、Package ID和Purpose，但heading为`### Package Q4`；
旧`_plan_blocks`要求冒号和标题，因而未识别该块。真实partial/cursor3及HTTP现象来自中央派发背景，
本Worker未重读HTTP、操作真实记录或改写已签Plan。

当前候选仅使Package起始和相邻包边界兼容省略标题后缀；缺省title使用包ID。
anchor、唯一ID/Purpose、重复拒绝、围栏忽略和原始来源字节/hash处理保持原规则。
只改`planning_context.py`、`tests/test_plan_package_line_endings.py`及本Validation。
完整旧session先备份，公开refresh更新代码身份、participation37 current；通过公开append追加三条已批准路径，
保留原四条expected与历史；fresh无findings后正常本机L2确认，Scope19、local_work_allowed=true、
review_ready_blocked=false才开始产品写入。没有确认Unknown、私写或重建session。

实际执行`python -m unittest tests.test_plan_package_line_endings -v`：**10/10 PASS，0.005s，exit0**。
覆盖279800f实际Q4声明的固定片段、标题缺省回退、无标题/带标题混合相邻包、LF/CRLF/混合换行、
原始字节/hash保留，以及重复块/ID、错anchor/ID、缺失/重复Purpose、围栏伪块和非Package锚的既有负例。
每项测试以subprocess.run拒绝桩保证纯解析执行，不启动Git测试；没有HTTP/UI/模型/服务/真实记录或重签发。
diff检查通过。候选测试通过不代表当前服务已重新加载、真实card eligible/partial已验证或上线；
中央负责整合、服务后续验证及State/DEVLOG/全局观察同步。

## 中央本地源码合流

8b3d42533a5e934478493c29df5ea8c6f8b326c8的精确binding_ref修正已由中央与协调台限定源码复核关闭；普通提交合入693bff8ba56ae32e195bfb3c0a51cfd6059532ea，未补跑tests/lint/自动检查或启动服务，不生成正式freeze/发布PASS。读取locator尚未在真实项目配置，旧预览HTTP不是本次代码或完整自动链验收。自动消费代码本地已接入，受控跨操作验证、真实启用与完整消费者判断仍未完成。

Date: 2026-09-08

Status: Source implementation delivered; automatic validation and new human acceptance pending

Plan: [只读接线](../implementation/plans/2026-09-08-graph-operation-reader.md)。检查只读locator绑定/拒绝write、未配置与过期保留、稳定包ID/版本、completed与pending分离、历史read标识、Unknown消费者锚、既有动效/详情保持。用户禁自动检查仍有效，未执行项目操作或用模拟输入伪造产品事实。代码交付、人工体验、端到端验证、真实启用分别记录。

## 本轮源码交付

- 原恢复树从已验收36a5088正常快进至author589a43e7b48c77c756d9cdcb582ad6af5afa0f2c，保留中央568aa74及后端0d17ca0接口。Scope28先登记Plan七路径；首次fresh两peer Unknown阻塞，协调维护后fresh findings=[]/review_ready_blocked=false，合法本机L2确认allowed=true才写产品。未确认或waive Unknown。
- 新TaskOperationReader只恢复服务所有者显式传入的已有local locator，并通过受支持require_context核descriptor mode=read、adapter=local及服务ROOT/common身份。默认未配置不发现、prepare或签发，不从HTTP参数接受上下文，不创建key/grant，不输出locator。root/template仅增加启动参数--operation-context-ref并传入服务；已有运行服务不会静默采用新locator。
- query_operations完整packages/history与完整receipt前缀进入只读投影。events按cursor完成revision截断，pending_operations单独提示；同源cursor失效最多一次完整重读且原完整前缀必须一致，否则保留旧快照并标过期。最多256完成事件、合并快照2MiB，服务内存保留，不向持久Graph缓存写入授权快照。该限额属于实现约束，未运行边界验证。
- 复用现有健康请求与Graph交付生命周期，5秒共享读取限流；操作快照fingerprint进入既有health key，因此真实变化可以触发现有原子页面更新，不新增scheduler或provider/Git重采集。原ELK/动效/选中恢复逻辑未改。
- 按plan/package稳定键关联，并核registry revision、Plan SHA/path/anchor和显式Workstream绑定。版本、多个绑定或作者交付/验收观察差异保留双方并提示冲突；正式历史不覆盖当前执行/批准。已退出当前registry的包保留独立历史身份，不按标题猜归属。交付/反馈/close/reopen与来源范围可在原详情阅读；bounded-grant-only及Unknown消费者继续保留锚，不自动收拢。
- 实际修改6路径：新增task_operation_projection.py；experience、graph_cache、root/template serve及本Validation。Plan允许的unified_observatory.py无需修改，也未扩大到build入口、Core、schema、planning_context、真实授权或生命周期writer。

## 可体验状态与限制

正常启动前只读43872无监听，旧marker保留但未盲杀PID。新隐藏服务PID122112，入口http://127.0.0.1:43872/#workstream-relation-graph，沿原隔离cache key及fixed planning来源fe70e578。首次health为ready，Graph generation30/cached-stale/refreshing，operation_reader_status=not-configured。没有提供或创建实际read locator，不能声称真实交付/反馈/close自动链已启用；服务就绪也不等于新交互验收。

没有运行UI/tests/lint/diff--check/语法/几何/自动浏览器或模拟项目操作。源码中的write拒绝、过期保留、cursor恢复、冲突处理和动态刷新仍待获准后的受控验证及人工体验。只交普通源码提交，不伪造正式freeze receipt、自动验证PASS、中央已整合或生产自动链完成。中央43871未操作。

随后正常GET交付已为ready/ready/generation31，operation_reader_status仍not-configured；返回workstream-graph-browser-delivery-v1，projection_hash为2a1658b7c5752546a022707321ed6d951f753f3c058e12bd7d3c8b0235f6453d。证明页面资产已交付，不替代人工浏览器体验。

## 独立源码复核 P2：精确定位绑定来源

44f9544的bind定位只比较任务/包/Plan与registry版本，两个不同scope_revision的合法binding可能都选中第一条来源。本次复用Core既有binding_reference(workstream_id, payload)对完整bind payload回算，并要求与该条record.binding_ref精确相等；Core未修改。

源码语义：同Plan/registry但Scope不同会进入各自binding_ref的精确匹配，各条entry保留自己的完整Scope/Plan/anchor；multiple-operation-bindings仍明确保留。没有精确匹配时binding为null、binding_status=unavailable并保留binding-version-unavailable，不回退到近似首条。以上是源码说明，不是动态PASS或用例执行结果。

首写前支持fresh为l0/allowed=true/findings=[]/review_ready_blocked=false。仅修改projection adapter和本Validation；未跑tests/lint/自动检查，未启用真实locator/grant/key或重启服务。之前generation31交付的是修正前进程，不以旧服务回执声称本补丁已加载或验收。
# 2026-09-09 CRLF用途解析兼容：Candidate验证通过

Graph实际管线暴露合法CRLF Plan在_plan_blocks的Package ID捕获中带尾部CR而被误拒绝。
按graph-operation-reader Plan三路径完成局部修复及严格拒绝回归，8项纯解析测试通过；中央整合及真实Graph管线复验未在本任务执行。

## CRLF Worktree 实施与新发现（2026-09-09）

原6a37以`fc813b8073ab261a78e6bc569aa3e275251a2ecf`为任务说明及基线。无损窄维护前保留原始session备份，
仅更新获准字段并逐值检查其它字段未变；未重建session或补丢失历史。恢复阶段两peer Unknown保留并由协调台处理，
最终标准fresh/L2取得Scope16、findings=[]、local_work_allowed=true、review_ready_blocked=false，
integration观察`7425398a218dfe1e713bb444b2e18eb65d757ac6`后才写产品。

首轮修改仅在`_plan_blocks`局部解析视图将CRLF替换为LF，不改变文档读取、原始字节/hash/blob、版本或权限。
新增纯解析owner `tests/test_plan_package_line_endings.py`，拦截subprocess.run禁止Git/子进程。
首次运行6项、0.003s：5项PASS；重复块用例的LF/CRLF/混合三子例FAIL，未宣称完整通过。
等价换行、围栏伪块、错误ID/anchor、缺失/重复Purpose、单独CR不放宽均通过。

新发现是原有块边界缺口：`BLOCK + BLOCK`（相同A用途块紧邻，中间无额外标题）只返回一个A而不报重复。
首块body吞入第二块anchor，停止在第二个`### Package`之前，后续finditer失去第二个anchor。
纯内存对照移除新增CRLF替换，原解析器同样返回`['A']`；本修复未引入该缺口。
修正相邻块边界会改变本轮禁止扩展的其它解析语义，已提交最小反例待中央决定；未删负例或将失败标PASS。
当前没有真实授权/操作记录/服务/网络，无候选提交或完整链验收。账户codex周窗口检查为1%，未使用reset。

以上为首轮停止点。中央按原Plan“重复仍拒绝”的明确要求，将相邻合法Package边界修正认定为已授权排错；这不是维护者另行接受了一个新决定。
随后仅在body终止条件增加下一完整Package anchor+heading前瞻，避免吞掉下一anchor；没有增加新的标记语言。
相邻不同ID全部读取，相同ID继续拒绝；非Package anchor不成为终止符，围栏伪块仍不参与用途声明。

最终执行`python -m unittest tests.test_plan_package_line_endings -v`：**8/8 PASS，0.002s**。
LF/CRLF/混合换行逐项覆盖等价读取、相邻同/不同ID、重复ID字段、错误ID/anchor、缺失/重复Purpose、
围栏伪块与非Package标记；独立CR不被换行规范化放宽。测试拦截subprocess.run，没有Git/子进程或服务。
输入原始字节在调用前后相同，不同换行源仍有不同hash；源码变更仅限`_plan_blocks`，未修改reader的
raw/hash/blob计算、版本比较或准入权限。三路径diff检查通过；原失败证据保留，不重跑无关owner或全项目矩阵。

中央与协调台完成限定源码审阅后，整合4e657df为b7ea155382983c88c0f921e143e56959cae6613f；整合树实际执行`python -B -m unittest tests.test_plan_package_line_endings -v`，8/8 PASS，0.002s。未重跑411秒Graph管线，未配置真实读取或重启服务；解析兼容完成不等于真实自动更新已启用。
