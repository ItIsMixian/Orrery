# 真实验收补登与Graph收口验证

Status: Pending
Authority: [Plan](../implementation/plans/2026-09-16-live-acceptance-closeout.md)

初始事实：用户权限下subscription-inspect返回enabled/revision3/Q4原绑定/include_future=true；沙箱无ACL访问时同命令误报not-configured，不能据该结果重建配置。真实HTTP Graph generation109/ready，但operation_reader_status=checking，尚未恢复完整正式消费。C/DOC-DEMO具体历史绑定和反馈授权输入正在原owner核对，尚无本轮新feedback/close/工作树移除。

须逐批记录exact source/authority/code、操作意图和cursor前后、真实接受覆盖、未覆盖项、query读回、服务消费及consumer/history保全。不能把partial接受视为整包close；任何删除须另核精确目标门。
