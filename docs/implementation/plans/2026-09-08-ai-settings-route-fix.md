# AI设置旧入口兼容修复

Status: Approved

Date: 2026-09-08

依据：维护者要求快速修复设置not-found；沿[ADR-0044](../../decisions/0044-outcome-scoped-dispatch-and-material-amendments.md)和原统一壳安全边界，不改凭据或产品授权。

结果：旧设置面板GET/POST /api/ai-config、POST /api/ai-config/test、DELETE /api/ai-config/key到达与新版/api/v1/ai/settings相同的既有handler，不再被统一壳404截断。Host、mutation/cookie/origin及父处理器凭据检查保留；未知API仍404。无新provider/模型/付费/密钥存储行为。

中央维护root与发布模板的scripts/docsite/serve_orrery.py两处相同补丁并做隔离路由检查。原Graph执行者在正确恢复树仅将这四行兼容变化应用到同两路径，保留原dirty文档阅读/图状态等所有修改；原模型/Scope安全检查保持。可更新自有43872服务，不能动43871。该修复不占后端原6178写集。

验证：[路由验证](../../validation/2026-09-08-ai-settings-route-fix.md)。只mock父处理器检查路由与拒绝门，不运行UI测试，不读密钥，不发送真实POST/DELETE/模型请求。预览恢复后由用户打开设置验证；不以截图默认字段推断原凭据丢失。后续不顺手实现个人工作台精简。
