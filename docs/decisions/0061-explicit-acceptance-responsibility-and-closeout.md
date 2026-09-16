# ADR-0061: 按既定验收责任判定正式收尾

Status: Accepted — 维护者2026-09-16明确“确认采用”；尚未实现
Date: 2026-09-16
Origin: PO-DEC-01a06c88-explicit-acceptance-responsibility
Amends: [ADR-0047](0047-version-bound-feedback-coverage-records.md)
Preserves: [ADR-0051](0051-agent-transcribed-user-acceptance.md)、[ADR-0050](0050-recoverable-history-preservation-before-cleanup.md)

## 具体缺口

已有Design区分中央技术审阅与明确用户体验节点，但task_operations.close(completed)一概要求coverage的feedback decision accepted，technical-review并不满足。只能写技术文档不能完成此类正式收尾；不能把Agent技术审阅伪装成用户反馈解决。

## Decision

独立作者按原批准Plan为每个验收范围显式绑定责任和完成条件：仅技术验收、仅用户体验、或二者均需。技术验收仅由该范围授权的审阅/验收者以精确版本/coverage的可核证据完成；用户验收仅依已有明确反馈和ADR0051有效代录。二者存储/显示不相互冒充，不能因为缺用户证据临时改成技术验收。

close仍要求完整当前交付、所有原required scopes的指定条件满足、无未解决返工/冲突且保全证据完整；不缩范围、不利用cancelled/superseded绕门。单独技术结果与用户反馈分别可追溯；缺责任配置的旧记录不自动迁移成技术通过，由原Plan证据明确补齐。新增版本不盲目继承，撤销与覆盖规则保持。

维护者已确认本篇边界，将已约定责任落实为持久契约，不假称现有writer已经支持。实现前冻结字段、旧读者兼容和精确产品范围。验收通过不自动删除工作树，图收拢/消费者和native安全回收仍独立校验。

## Alternatives and consequences

把所有技术结果转为用户反馈会伪造接受，不采用；只在文档里区分责任仍无法合法正式收尾，也不采用。选择独立作者配置责任、按真实证据判定对应范围完成；代价是新增版本化契约及旧记录显式对齐，缺配置继续保守，不能自动降级人工门。

## Implementation and validation

纯技术范围在已授权中央证据齐全后可正式completed-close，无伪user-feedback；需人工的范围即使技术通过也拒绝close；混合范围按各自版本/coverage逐项满足，旧未配置/撤销/冲突保守。只有真实操作账本与Graph读回通过才称落地。

范围与资源分工见[Plan](../implementation/plans/2026-09-16-acceptance-and-read-source-contracts.md)。不追认已被维护者拒绝的新配色，不改变发布或工作区删除门。
