# WeChat Editorial Cards

面向微信公众号的叙事驱动型贴图 Skill。适合工程复盘、技术解释、研究笔记与知识型文章。

**先提出叙事候选并与用户确认、再拆页、再选表达方式、评审图形、最后用 Tufte 信息设计排版。** 不绑定 Mermaid/UML、不强制每页画图、不采用手绘风格。

## 使用

将本目录作为一个 Agent Skill 放入所用客户端支持的 Skills 目录，或让支持读取本地文件的 Agent 先读取 `SKILL.md`。安装位置因客户端而异。可使用以下提示：

> 使用 wechat-editorial-cards Skill，将这篇文章转为 3:4 微信公众号贴图。先通过必要的提问比较叙事候选，与我确认主线后，再确认六页左右的拆解；逐页展示候选技术图形，确认后使用 Tufte 边栏风格进行确定性制图。不要手绘，不虚构数据。

原文是素材，贴图叙事可以重组。每次反馈均评估是否需要更新可复用的 Skill 规则；区分单篇修改与长期规则。

正式发布任务默认随图提供可直接使用的发布文案，按叙事、项目写作风格和目标平台灵活组织。

## 结构

- `SKILL.md`：主入口及完整工作流。
- `references/`：叙事、逐页计划、表达选型、Tufte 风格和 QA 规范。
- `assets/`：可选 HTML/CSS 起始样式（非固定模板）。
- `examples/`：虚构教学案例的六页规划及一张可渲染的示例。
- `scripts/render.py`：使用 Playwright 截取 1080×1440 PNG 并生成联排预览。

## 可选渲染器

安装 Python 依赖与 Chromium：

```sh
pip install -r requirements.txt
python -m playwright install chromium
python scripts/render.py examples/02-architecture.html --out output
```

本地已有 Chromium 时可用 `--chromium /path/to/chromium`。安装适当的中文字体（推荐 Noto Serif/Sans CJK SC），然后检查渲染结果。使用 `--inline` 可将本地 CSS 内联后渲染自包含 HTML/SVG（外部图片需预先嵌入；不支持依赖相对路径的其他资源）。脚本只负责渲染，不会自动完成叙事、选型或事实审核。

验证范围：架构示例使用本地 Chromium 的 `--inline` 模式完成了 PNG 和预览导出；完整文章的自动生成、其他图形工具和默认文件导航模式未做端到端验证。

## 设计来源

- Segel & Heer, [Narrative Visualization: Telling Stories with Data](https://doi.org/10.1109/TVCG.2010.179) (2010)
- Edward Tufte, Visual Explanations, Envisioning Information, The Visual Display of Quantitative Information
- [Tufte CSS](https://github.com/edwardtufte/tufte-css)
- [Tufte Skills](https://github.com/jpoindexter/tufte-skills)
- [Guizang Social Card Skill](https://github.com/op7418/guizang-social-card-skill)（生产流程参考）

这是独立整合的工作流，不是上游项目的官方实现。示例和模板是独立编写，未包含用户私人原稿。暂未指定开源许可证。

## 示例效果

[架构示例 HTML](examples/02-architecture.html)，使用上述渲染命令生成 PNG。
