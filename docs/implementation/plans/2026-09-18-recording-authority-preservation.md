# 记录流程收尾：保留未变授权下的既有技术验收

Status: Approved in-scope regression correction for RECORDING-REPAIR closeout
Date: 2026-09-18
依据：已确认的按实际相关范围检查、ADR-0060旧来源保全、ADR-0062中央技术验收；不改变源码写入或新交付权限。

## 实际回归与完整结果

新任务已完成bind/delivery/technical-acceptance/close，revision14、closure valid；旧Q4原grant/证据/事件字节未变，但task_operations的技术验收当前性只比较整个author_source，新增无关grant也将旧验收标invalidated。必须修正此读回回归才能交付，不通过重写Q4验收或回退作者来源掩盖问题。

来源改变时，只有当前独立作者来源已被真实prepare核实并留下签名快照，且原grant仍唯一、active、全部内容/hash/revision不变，才保留旧技术决定的有效性。核当前锚与签名高水位、候选快照签名/内容、完整policy摘要及项目身份；没有当前来源证明、证明冲突、grant撤销/修改/缺失、原context撤销或原技术证据改变仍拒绝。旧write context的author_source精确检查不变；这是验收读回，不是续写权或免源码准入。普通路径Git0，不新增后台服务或全局授权缓存。

## 精确写集与验证

由当前中央在已有隔离树自行完成；仅Core local_operation_adapter.py、task_operations.py，以及tests/test_existing_delivery_recording.py和当前Validation。新增路径先公开登记/交接；不派Agent，不新增工作树，不改冻结的recording-flow-closeout Plan/原全局registry JSON/旧grant/旧账本。

纯正反例核未变grant、明确撤销/修改/缺失、作者/高水位回退、签名/快照破坏和冲突拒绝；复用既有权限测试。用真实只读ROOT来源核Q4与本次任务均closed/valid、旧writer仍不能被复活。整合后只更新现有可见8765服务并核Graph，不重跑原179秒实现链或新增业务交付。

真实两来源冷/暖汇总暴露重复高水位验签超时（102.127/60.379/92.251秒，未发布ready）。同四路径内补有界已验签材料复用：每次仍完整读取/比对高水位和发行档案内容集合、当前密钥身份，改变/新增/删除/篡改即完整重验；不缓存授权PASS、不跳过动态当前性、不调整60秒背景或8秒读回上限。该项是使本次真实读回通过的性能补漏，不重跑业务实现链。
