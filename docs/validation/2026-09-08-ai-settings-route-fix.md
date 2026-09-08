# AI设置接口兼容修复

Date: 2026-09-08

Status: Isolated route checks passed; preview deployment pending

已定位：实际43872页面调用旧/api/ai-config，GET实测404；统一handler只接新版地址并拒绝其他/api/。中央补root/template四行精确兼容变化，保留旧父handler与所有授权检查。没有读取用户Key或请求真实设置/测试/删除写接口。

计划见[AI设置修复](../implementation/plans/2026-09-08-ai-settings-route-fix.md)。待隔离路由和预览更新；不能把父handler mock路由通过当模型连接或凭据功能已验证。

中央从root/template真实UnifiedHandler AST提取三个路由方法，以mock父handler和拒绝门验证旧/新四种请求共32项通过；不启动服务、不访问keyring或provider。首次检查误选LegacyCompatibleHandler导致NameError，纠正目标类后通过，非产品失败。git diff --check通过。真实设置读取/用户体验仍待预览更新；未请求真实POST/DELETE。
