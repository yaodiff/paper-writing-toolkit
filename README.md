# Paper Architecture Figure

给 AI 助手一段文字、论文方法段或代码仓库，直接画出论文风格的架构图和机制图。一次输出三份：

- **PPTX**：每个文本框、方框、连线和箭头都能单独选中修改，没有嵌入图片
- **SVG**：矢量源文件，可用 Figma、Illustrator、Inkscape 编辑
- **PNG**：2 倍高清预览

不需要文生图 API，也不需要付费绘图软件。

| 大模型与智能体 | 生物医药 |
|---|---|
| ![大模型与智能体示例](examples/02_llm_agent_prismrag.png) | ![生物医药示例](examples/05_biomedical_lnp_mrna.png) |

更多成品见 [`examples/`](examples)。图中的 PrismRAG 是为演示虚构的框架，生物和材料图是概念示意，不含实验数据。

## 六个方向

配色和构图规律来自 31 篇论文，逐篇出处见 [`skill/PAPERS.md`](skill/PAPERS.md)。仓库里没有论文原图。

| 方向 | 参考来源 | 画面特点 |
|---|---|---|
| 视觉与多模态 | CVPR | 虚线分区、梯形编解码器、特征网格 |
| 大模型与智能体 | NeurIPS / ICLR / ACL | 编号步骤、工具分支、记忆与校验回环 |
| 机器学习方法 | ICLR / ICML / NeurIPS | 基线与本文方法对照、公式、分布小图 |
| 系统 | OSDI / ASPLOS | 分层结构、缓存与队列、数据流与控制流 |
| 生物医药 | Nature 系列开放获取论文 | a/b/c 多面板、细胞膜、纳米颗粒、核糖体 |
| 材料与化学 | Nature 系列开放获取论文 | 机理对比、离子与晶格、器件剖面 |

## 安装

```bash
git clone https://github.com/yaodiff/paper-architecture-figure.git
cd paper-architecture-figure

# Claude Code
mkdir -p ~/.claude/skills && cp -r skill ~/.claude/skills/paper-architecture-figure

# Codex 等读取 ~/.agents/skills 的工具
mkdir -p ~/.agents/skills && cp -r skill ~/.agents/skills/paper-architecture-figure
```

需要 Python 3.8+，脚本只用标准库。导出 PNG 还需要 Chrome / Chromium、`rsvg-convert` 或 Inkscape 之一。

## 使用

```text
用 paper-architecture-figure，按大模型与智能体方向，把下面这段方法画成架构图，
输出 SVG、PNG 和可编辑 PPTX：
（贴你的方法段）
```

更多提示词见 [`skill/examples/QUICKSTART.md`](skill/examples/QUICKSTART.md)。

也可以单独把 SVG 转成 PPTX：

```bash
python3 skill/scripts/svg_to_pptx.py input.svg output.pptx
python3 skill/scripts/inspect_pptx.py output.pptx --svg input.svg
```

## 已知限制

- PPTX 用 LibreOffice 核对过，尚未在 Microsoft PowerPoint 和 WPS 中逐一验证；字体不同时，换行可能有细微差别。
- 自动检查能发现大部分文字溢出、重叠和连线穿字，不能代替人看图。
- 科学内容由 AI 生成，投稿前请自己核对每个术语、箭头和分子结构。
- 各期刊对 AI 辅助制图的要求不同，投稿前请查目标期刊的规定。

## License

[MIT](LICENSE)
