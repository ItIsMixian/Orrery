# AI设置接口兼容修复

Date: 2026-09-08

Status: Isolated route checks passed; preview deployed; settings-read experience accepted

2026-09-08维护者在部署后刷新并明确反馈“消失了，可以了”：接受本轮设置读取not-found消失的页面体验。此处为中央根据本会话明确反馈的作者记录，不是自动记录链生成的反馈收据；不外推真实模型连接、保存配置、删除凭据、公开发布或整个AI模块验收。

已定位：实际43872页面调用旧/api/ai-config，GET实测404；统一handler只接新版地址并拒绝其他/api/。中央补root/template四行精确兼容变化，保留旧父handler与所有授权检查。没有读取用户Key或请求真实设置/测试/删除写接口。

计划见[AI设置修复](../implementation/plans/2026-09-08-ai-settings-route-fix.md)。待隔离路由和预览更新；不能把父handler mock路由通过当模型连接或凭据功能已验证。

中央从root/template真实UnifiedHandler AST提取三个路由方法，以mock父handler和拒绝门验证旧/新四种请求共32项通过；不启动服务、不访问keyring或provider。首次检查误选LegacyCompatibleHandler导致NameError，纠正目标类后通过，非产品失败。git diff --check通过。真实设置读取/用户体验仍待预览更新；未请求真实POST/DELETE。

预览部署回执：原W7.4执行者报告阻塞Unknown经协调支持维护解除，fresh findings=[]、review_ready_blocked=false，再经支持入口L2确认Scope22 allowed=true。仅将f25b8cfc四行兼容补丁应用到恢复树root/template两文件，原dirty保留、未提交；核对自有实例后重启43872，当前回执PID384188、health ready，43871未动。上述是执行者运行回执，非中央独立重测。用户可刷新手开设置验收；执行者未读取设置/Key、未真实POST/DELETE或模型连接、未跑UI/tests/lint。服务健康不代表真实凭据/模型功能通过。旧“待预览更新”为该回执前停点。
