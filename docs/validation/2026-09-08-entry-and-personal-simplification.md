# 来源标识与个人工作台精简：待视觉验收

Date: 2026-09-09

Status: Implemented; ordinary source delivery; visual acceptance pending

中央收录：14c03c7eebc1fee9160da611d50c8ef2349d7702的四路径普通提交经协调台及中央限定源码复核，未见阻止本轮体验的具体问题，已合流03bf76198557931b88d403f5b38d664da9afb553。未独立跑tests/lint/自动浏览器，未重启用户根服务或调用模型。功能体验与正常模式正例仍待确认，不把固定预览或源码合流称为全部验证通过。

作者依据：9da6934b5e6f22fc322bc1649a97c11e0a736d43，debt-closeout Plan「后续UI收尾」。原 W7.4 owner 在 recovery 工作树接续，仅修改获准的三个展示文件和本 Validation。

## 展示改动

- Graph 与 Personal 读取既有 source_mode / planning.authority_sha，固定来源明确标「固定版本预览」并显示计划版本，不改启动参数、来源配置或缓存口径。
- 正常来源区分最新已发布快照与更新中保留的旧快照。Graph 对共享加载器的成功提示按来源模式标记，保留失败/未核实状态；观察器仅监听状态节点和交付属性，不监听逐帧 SVG 动效。
- Personal 默认保留本机工作入口、明确需人处理区域与刷新。全量任务、计划映射、数量、历史和来源技术详情移到可展开记录，不删除 API 数据，不以 CSS 隐藏唯一诊断入口。
- 待处理仅采用正常来源、可用发布快照、当前无冲突任务观察及同身份本机位置明确 waiting-for-user 的记录；结束阶段不列入。固定预览、Unknown、作者待验收不自动变为用户待办。无可靠事项时明确「未提供」，不声称全完成。

## 交付与边界

只正常启动原有 43872 命令行预览。启动前旧 PID 已不存在、端口无监听；未停止其它服务。固定版本 fe70e5785e1f8628e9550d28abe91d4b76faab64 及既有四个 planning inputs 保持不变。

正常 HTTP 交付元数据读取：Graph 从 refreshing/cached-stale 转为 ready/ready（generation 41）；Personal 为 ready，source_mode=fixed-authority，cache_state=ready。operation_reader_status=not-configured，未为本次 UI 启用真实操作记录。

未运行 tests、lint、编译/语法检查、几何或自动浏览器检查；未宣称视觉 PASS。正常来源模式、等待事项正例、刷新交互及页面最终视觉效果仍待用户验收。已验收动效与跨模块卡片逻辑未重做。未修改真实记录、授权、模型配置、Core/schema、reader/cache 或服务源码。此为普通源码交付，不是正式 Candidate Freeze 或生产发布。
