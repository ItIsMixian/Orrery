# C：工作包状态与颜色一致

Status: Approved implementation scope
Date: 2026-09-16
Package: C, original Graph owner
Validation: [Pending](../../validation/2026-09-16-graph-package-state-colors.md)

## 维护者确认的体验

蓝色表示当前实施/调查/验证；黄色表示确实受阻；紫色表示已明确提请且等待验收；绿色表示已有对应版本/范围验收通过。部分交付是独立附加说明，不代替运行状态。灰色仅用于尚未开始、暂停或证据无法核实，必须显示具体原因；这些不同情况仍应以文字/线型区别。技术审阅不冒充人工验收，未提请的已交付不伪造pending或accepted。

已有实现对多包同Worker直接降为runtime unknown，pending验收映射ready，导致用户无法辨识。修复需核包级来源，不将共享会话active套到所有包；明确当前包/范围及新鲜证据才能蓝色，真实阻塞才能黄色。未知权限/过期证据不能靠配色掩盖。

## 范围、顺序

接在2026-09-16-graph-response-reliability之后由原Graph owner实施，不另建包/会话。先给该候选独立提交便于分别审阅；普通范围内测试/修正不另问用户。

精确产品写集：packages/project-orrery-observatory/src/project_orrery_observatory/workstream_experience.py、tests/test_workstream_relation_graph_observatory.py、tests/test_task_operation_projection.py、本同名Validation。复用现有原生/正式操作/作者观察数据，source可信度及事实作用域保持；可在上述测试文件新增纯显示与来源组合用例，不改持久schema/权限/生命周期writer。

如现有输入不能定位正在执行的具体包，先给出最小缺失字段及真实生产者/消费路径，由中央补精确接线范围；不得仅交颜色常量就宣称包级运行已修好，也不伪造作者/正式状态。不得顺便重新开发来源系统或扩大所有Worker权限。

交付轴与运行轴分别显示：有已核实执行时蓝色且保留partial；明确阻塞显示黄色及原因；版本有效且明确待验收显示紫色；已验收绿色只覆盖对应已接受范围，新返工/新版本不沿用旧绿。并发运行与已接受子范围可用主状态+附加标签表达，不抹去任一事实。等待审阅、未提请验收、暂停/Unknown各有准确文本，图例与详情保持一致。

定向纯例覆盖单包/多包明确归属与缺归属、进行中部分交付、阻塞/等待输入区分、明确pending/未提请/技术review区分、接受旧版本与新返工、过期/冲突证据；截图中的C/E/Q3/Q4场景只以真实来源判定，不硬编码包ID颜色。遵守当前不做浏览器自动化要求，真实用户服务更新由中央另核，不改HTML生成物。不重跑全suite、不动Q4记录/订阅、不发通知或发布。返回exact候选与不能覆盖的来源缺口。
