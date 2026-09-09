# 模块范围与各视图绘制体验：Pending

Date: 2026-09-08

Status: Implemented; Pending maintainer experience

Plan: [模块范围与绘制](../implementation/plans/2026-09-08-module-focus-and-shared-entry-motion.md)，author `9ee876268c32ab05cd1c554cf867d877d6a2d4cb`。

## 实施范围

仅修改 `workstream_experience.py` 与本记录。模块下钻使用固定主模块身份种子，默认展示内部关系与直接跨模块端点；不通过外部端点递归扩张，不默认绘制外部之间的关系。本模块孤立身份不折叠。外部卡片明确标注“外部上下文”，范围提示列出本模块、外部数量。

搜索与点选保留模块种子，只对搜索命中/选中身份增加直接一跳；额外身份与外部关系数量明确展示。模块聚焦不提供全局连通链下拉，清除局部聚焦不退出模块；完整关系继续由任务演化提供，未改模型中的身份、关系或历史分类。

历史任务演化、模块总览、模块下钻复用有限约 900ms 入场描线、节点出现、后显箭头/标记与正交保守回退。导航键与搜索/语言/缩放分开，后者不重新触发入场。保留暂停、重播、低动效、快速切换版本取消、隐藏/移除停止及原视图状态恢复。历史页不产生执行活动亮段；执行活动证据门槛未放宽，模块聚合边不生成 AND。

## 准入与交付边界

重启后从原 Scope31 继续。fresh 返回 L2、findings 为空、review_ready_blocked=false；随后 native confirm_l2 成功 allowed=true，进程会话83620 exit0。暂停前被中断的15988不作为成功凭据。

仅正常启动自有43872；启动前未发现该端口监听，使用新隐藏进程59324，未复用旧PID。未触及8765、43871、Core、reader、缓存或服务源码、离线演示、凭据、网络配置或模型设置，未配置真实操作授权。

正常交付读取 `/api/v1/workstreams/graph` 返回 status=ready、cache_state=ready、generation=36、operation_reader_status=not-configured，携带本次页面脚本。体验入口为 `http://127.0.0.1:43872/#workstream-relation-graph`。此为HTTP交付事实，不是浏览器运行或动效验收结论。

## 待维护者体验

本轮遵守用户要求：没有运行 tests、lint、编译/语法/几何检查或自动浏览器检查。正常启动与HTTP交付状态仅说明预览可获取，不代表 UI/动效通过。待维护者查看模块范围、点选/搜索例外、各视图描线、暂停/重播/低动效及切换返回体验；不得沿用前一执行动效验收为本轮所有视图通过，也不将普通源码提交称为正式 Candidate Freeze。
