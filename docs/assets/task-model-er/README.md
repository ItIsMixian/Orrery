# 任务概念 ER 图资产

这些资产服务于[讨论收口](../../design/task-model-and-execution-experience.md)和[图索引](../../design/task-model-er.md)，不是生产 Schema 或执行状态。

## 文件分工

- `build-concept-er.py`：作者生成源，包含模型、字段与布局定义；使用 Python 标准库。
- `orrery-logical-er-model.json`：上述模型的生成快照，供检查；不要与 Python 中的模型分别维护。
- `orrery-er-*.svg`：可缩放、可查看原始文本的五幅源图输出。
- `orrery-er-*.png`：供 Markdown 内嵌阅读的图片。
- `orrery-logical-er.html`：内嵌全部 SVG 的单文件图册，无脚本、无外部依赖。
- `render-png.cjs`：可选 PNG 渲染工具，使用运行环境已有的 `sharp`；不会安装依赖。

## 更新

1. 修改 `build-concept-er.py` 中的拟议模型或布局。
2. 运行 `python docs/assets/task-model-er/build-concept-er.py`，同步生成 SVG、模型 JSON 和 HTML。
3. 使用已有 Sharp 环境运行 `node docs/assets/task-model-er/render-png.cjs`；必要时通过 `NODE_PATH` 指向已有包目录，不向产品自动安装依赖。
4. 检查 XML、端点、标签与实体边界，打开 PNG 做视觉复核；同步 Markdown 说明与本目录资产。

当前图片在本轮整理前已做静态 SVG 检查和逐图视觉复核，计划区的标签遮挡已修正。复制入文档不代表产品验收、数据库决定或发布完成。

这些图不含真实任务快照、会话正文、代码 diff、凭据或本机进程记录。临时 HTML 的位置不是文档唯一来源。
