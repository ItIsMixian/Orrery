# ADR-0047: 按交付版本记录反馈覆盖范围

Status: Accepted — isolated implementation first; no automatic acceptance authority

Date: 2026-09-08

Amends: [ADR-0038](0038-durable-task-identity-and-resumption.md)

Preserves: [ADR-0017](0017-workstream-relation-capture-and-confirmation-authority.md)、[ADR-0040](0040-quiet-notification-and-delivery-routing.md)

## 问题与决定

维护者已确认一次反馈可覆盖多份具体交付、只对问题范围返工且历史接受记录不被抹去，并要求补齐K3。现有单review package不表达该覆盖，通知送达也不能作为接受。因此增加版本化反馈记录，而非修改旧review批准的含义。

一次反馈具有稳定ID与幂等键、修订链、明确来源和被覆盖的(task、delivery reference、exact HEAD、scope reference、decision)集合。记录持久化、来源是否可信、覆盖是否被接受、任务生命周期分别表达。未验证来源只能作为reported/unverified反馈；Agent自填human/accepted不产生确认权。首段只在隔离fixture中测试可信来源适配器，真实宿主未具备验证能力时不宣称已接入。

同一幂等请求不重复写，不同内容同键拒绝；前序hash/CAS拒绝跳号或覆盖。新交付版本不继承旧版本接受，局部失败不否定无关版本/范围；有意替代须引用被替代反馈及版本，仅作用于共同覆盖，冲突来源没有明确解决依据就并列待核对，不以最后到达取胜。

反馈记录不直接调用session transition、关闭/回收、确认依赖或通知发送。旧review、history-v1/v2与事件-v1严格字段不变。Q2只消费既有支持的消息契约，不为K3假造旧event type；反馈通知桥接及真实宿主来源适配在相应完整接线范围单独验证。

## 取舍与落地

扩写单review package会混淆单候选审阅与用户多交付体验；只保存自由文本难以可靠重试/定位版本。采用独立反馈记录/只读归约，并引用原交付和证据，不另存任务数据库。代价是需来源适配、版本冲突和幂等验证；当前不新增团队决定权、数据库或自动生命周期动作。

[K3完整安排](../implementation/plans/2026-09-08-k3-feedback-coverage.md)固定字段与范围；[Pending验证](../validation/2026-09-08-k3-feedback-coverage.md)区分记录实现、隔离可信源和真实宿主接通。
