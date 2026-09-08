# ADR-0046: 工作图按预览统一，旧视图退出默认界面

Status: Accepted

Date: 2026-09-08

Amends: [ADR-0016](0016-unified-observatory-shell-and-single-local-entry.md)、[ADR-0023](0023-explicit-legacy-graph-layout-fallback.md)

Preserves: [ADR-0022](0022-elkjs-workstream-graph-layout-engine.md)、[ADR-0029](0029-explicit-workstream-classification-and-dispatch-registration.md)、[ADR-0043](0043-versioned-delivery-conditions-and-stage-readiness.md)

## Context

维护者明确拒绝在旧页面上局部叠加关系接线，要求默认界面完全按照已认可的持续演化预览；旧视图/关系/模块入口暂时归档，后续新层次在新结构内建设。同时明确保留旧版的聚焦效果。要决定的是默认信息架构与旧UI退出方式，不是删除项目知识或改变批准权。

## Decision

1. 当前本地候选的主工作图采用预览的信息架构与整页视觉：顶层只有执行视图、历史脉络；历史内提供任务演化和模块结构。不能继续把旧版关系追溯、系列/程序/关系lens与新入口平铺。
2. 旧图形界面和非本轮所需的旧导航从默认工作入口退出，按确切源码版本及归档说明可追溯；不删除任务、关系、模块、Plan、历史和未提交成果，不自动关闭/回收工作树。原数据/API与独立安全工具保留，不将前端归档误作产品数据迁移。
3. 保留并改进聚焦：点击任务/关系或选择链路可突出关联内容、淡化其它内容，允许一键恢复全局；刷新维持稳定ID、选中、展开与视口，新来源不存在该ID才明确退出，不以旧快照对象充当当前详情。
4. 主图展示人的工作语言，技术ID/版本/hash/证据长段放详情；复用已有任务编号和明确模块短标签，不重新推理命名。未知当前性的旧任务进入明确的待核对区域，不能假装正在执行，也不能悄悄删除已确定未完成安排。
5. ELK仍是唯一正常布局引擎。旧几何及旧UI以可恢复源码归档，不要求在新默认工具栏继续暴露旧引擎入口；失败显示同事实清单/错误与显式重试，绝不静默回退。旧公开发行物不被追溯改写，本次不发布。
6. 预览中的模拟时间轴、模拟反馈按钮和虚构任务不进入真实产品事实。缺少当前交付/状态依据时明确缺口，AND/阶段门/部分等待只按真实已定义条件显示；不能以用户认可视觉为由自动确认关系或开放网页真实验收。

## Alternatives and consequences

继续在旧壳叠加可复用代码最多，但已反复导致信息层级混乱；完全删除旧功能/数据会破坏追溯，不采用。选择新默认工作图＋归档旧UI，保留数据与独立能力，代价是一次整页接线和回归检查。近期不新建多个默认模式，后续层次在新工作图内按实际需求增加。

## Mapping

- [Approved Design](../design/preview-aligned-workgraph.md)
- [实施Plan](../implementation/plans/2026-09-07-task-model-graph-and-coordination.md)
- [Pending Validation](../validation/2026-09-07-task-model-graph-and-coordination.md)
- [旧UI归档索引](../library/archives/legacy-workgraph-ui.md)
