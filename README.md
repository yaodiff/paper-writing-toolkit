# 论文写作工具箱

给研究生的本地写作工具：从章节、图表、表格到投稿前自审和审稿回复，都有可复制的模板、示例和检查脚本。

> 配套图库 [paper-figure-redraws](https://github.com/yaodiff/paper-figure-redraws) 有 293 组论文图改前改后、可编辑 PPTX/SVG 和 30 件零件，每组附原作者、期刊、图号、DOI 与许可；本仓库 `figure-gallery/` 收了其中 18 组精选。

## 改前改后

下面三组取自本仓库 `figure-gallery/`，左为论文原图，右为改绘后版本；点图看大图，每组可下载 PPTX/SVG 自己改。

<p>
  <strong>01 光充锌电池的复合电极</strong>（化学与材料）<br>
  <a href="figure-gallery/01-solar-zinc/before.png"><img src="figure-gallery/01-solar-zinc/before.png" width="430" alt="光充锌电池复合电极 论文原图"></a>
  <a href="figure-gallery/01-solar-zinc/after.png"><img src="figure-gallery/01-solar-zinc/after.png" width="430" alt="光充锌电池复合电极 改绘后"></a><br>
  Peng Chen 等（2022），<em>Nature Communications</em>，图 1，DOI <a href="https://doi.org/10.1038/s41467-021-27791-7">10.1038/s41467-021-27791-7</a>，原图 © The Author(s) 2022，<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>；改绘后为本库练习版本，非原图复制。
</p>

<p>
  <strong>08 斑马鱼肾单位再生</strong>（生物医学）<br>
  <a href="figure-gallery/08-nephron/before.png"><img src="figure-gallery/08-nephron/before.png" width="430" alt="斑马鱼肾单位再生 论文原图"></a>
  <a href="figure-gallery/08-nephron/after.png"><img src="figure-gallery/08-nephron/after.png" width="430" alt="斑马鱼肾单位再生 改绘后"></a><br>
  Hannah M. Wesselman、Rebecca A. Wingert（2023），<em>eLife</em>，图 1，DOI <a href="https://doi.org/10.7554/eLife.86268">10.7554/eLife.86268</a>，原图绘制 Hannah Wesselman，© 2023 Wesselman and Wingert，<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>；改绘后为本库练习版本。
</p>

<p>
  <strong>07 酵母线粒体分裂</strong>（生物医学）<br>
  <a href="figure-gallery/07-fission/before.png"><img src="figure-gallery/07-fission/before.png" width="430" alt="酵母线粒体分裂 论文原图"></a>
  <a href="figure-gallery/07-fission/after.png"><img src="figure-gallery/07-fission/after.png" width="430" alt="酵母线粒体分裂 改绘后"></a><br>
  Catherine L. Nezich、Richard J. Youle（2013），<em>eLife</em>，图 1，DOI <a href="https://doi.org/10.7554/eLife.00804">10.7554/eLife.00804</a>，原图绘制 Catherine L. Nezich，Copyright © 2013 Nezich and Youle，<a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>；改绘后为本库练习版本。
</p>

更多学科的 18 组见 [`figure-gallery/README.md`](figure-gallery/README.md)；完整 293 组与 30 件可编辑零件在[配套图库](https://github.com/yaodiff/paper-figure-redraws)。

## 先看这六条

1. 先检查最重要的结论有没有被直接验证。在均分 5.5 到 6.5 的 140 篇拒稿里，67 篇被主席指出缺少关键验证，61 篇被质疑贡献。详见 [`why-rejected/FINDINGS.md`](why-rejected/FINDINGS.md)。
2. 论文的总分、贡献和可靠性评分相近时，表达分高一点，录用率几乎一样（55.65% 对 55.99%）。先补关键证据，再逐句润色。[匹配口径和组内人数](why-rejected/FINDINGS.md#表达分接近时微调文字的差别很小)
3. 写清你比最接近的工作多做了哪一步，这一步有什么用。61 篇贡献受质疑的稿件里，40 篇被认为新增价值有限，25 篇被认为主要是组合、移植或小改。同一篇可能两项都算。详见 [`why-rejected/FINDINGS.md`](why-rejected/FINDINGS.md)。
4. 回审稿意见时先回答问题，字数不用凑。作者答复后，同一位审稿人继续留言的 23,603 条评审里，按文本规则识别出 6,629 条（28.09%）明确提分，另有 1,608 条（6.81%）改分方向不明；规则有误报和漏报，更正说明见 [`rebuttal/FINDINGS.md`](rebuttal/FINDINGS.md)。抽样细读时，审稿人留言表示加分和明确保留原分的两组，作者首条回复的中位数分别是 314 词和 325 词。
5. 手上已有关键证据，写进这次回复。审稿人明确说保留原分、没加分的往来中，18/89 把关键证据留到终稿再补。审稿人说已加分或会加分的往来中，8/77 这样写。详见 [`rebuttal/FINDINGS.md`](rebuttal/FINDINGS.md)。
6. 让读者能顺着论文读下去，也能说清你和最接近的工作差在哪。研究方向和技术评分相近的 32 对稿件中，表达分较低组更常被指出结构、重复或措辞问题（20/32 对 9/32），也更常被问和前人具体差在哪（13/32 对 4/32）。详见 [`sections/相关工作.md`](sections/相关工作.md)。

这六条来自 ICLR 2025 的公开记录和特意选出的细读样本，只反映这一届这批稿件里的关联。AI 逐篇阅读并归类主席给出的理由，另抽 40 篇盲读，其中首要理由和方向都一致的有 28 篇。

## 按写作流程找工具

| 阶段 | 模块 | 能拿到什么 |
|---|---|---|
| 理清贡献和章节 | [`sections/`](sections/) | 标题、摘要、引言、相关工作、方法、实验、局限的写法和虚构例子 |
| 画开题技术路线图 | [`roadmap-template/`](roadmap-template/) | 两套可编辑 PPT 骨架，中英文各一份 |
| 画方法图、架构图 | [`architecture-figure/`](architecture-figure/) | 可编辑 SVG / PPTX / PNG、Skill 和六个方向的示例 |
| 画生物机制图 | [生物零件与示例](examples/bio/) | 用可调色、可缩放的细胞、蛋白和微流控零件绘制轴突运输与器官芯片图 |
| 对照论文图、取零件 | [`figure-gallery/`](figure-gallery/) | 六个学科的 18 组改前改后、可编辑图稿和 30 件自绘零件 |
| 做图形摘要 | [`graphical-abstract/`](graphical-abstract/) | 先选结论再画的步骤、五个专业的改前改后 |
| 画结果图 | [`result-figures/`](result-figures/) | matplotlib 样式、改图脚本、前后对比、多方法颜色示例，以及两套 CC BY 4.0 低饱和自然色板（含 UCI 真数据四图） |
| 整理表格和图注 | [`tables/`](tables/) | LaTeX 模板、数值标记、提升量写法和图注好坏对照 |
| 交图前核对 | [`figure-review/`](figure-review/) | 结构图核对表、8 个容易写过头的词、拿 CSV 核图注的脚本、可编辑的 U-Net |
| 投稿前先查内容 | [`checklist/REJECTION_PRECHECK.md`](checklist/REJECTION_PRECHECK.md) | 十分钟八项自审：验证、贡献、范围、对比、正确性和可读性 |
| 投稿前查格式 | [`checklist/`](checklist/) | 完整人工清单和可运行的占位符、引用、图片检查脚本 |
| 回复审稿意见 | [`rebuttal/`](rebuttal/) | 一页要点和 11 类中英回复模板 |
| 核对数据和出处 | [`research/`](research/) | 汇总统计、官方论文出处、抽样方法和部分全量统计脚本 |

拒稿原因的完整说明在 [`why-rejected/FINDINGS.md`](why-rejected/FINDINGS.md)，十分钟自审表在 [`checklist/REJECTION_PRECHECK.md`](checklist/REJECTION_PRECHECK.md)。

## 安装与试跑

先克隆仓库，在仓库根目录执行下面的命令。

```bash
git clone https://github.com/yaodiff/paper-writing-toolkit.git
cd paper-writing-toolkit
```

### 安装 Skill

仓库里有 5 个给 AI 助手用的 Skill，一条命令全装上：

```bash
sh install.sh                    # Claude Code
sh install.sh ~/.agents/skills   # Codex 等
```

| Skill | 什么时候用 | 源码 |
|---|---|---|
| `paper-architecture-figure` | 从文字、代码画方法图、架构图 | [`skill/`](skill/) |
| `paper-graphical-abstract` | 做图形摘要，或者改掉 PPT 味 | [`graphical-abstract/`](graphical-abstract/) |
| `paper-result-figures` | 柱状图、折线图、热力图重画 | [`result-figures/`](result-figures/) |
| `paper-tables-captions` | 主结果表、消融表、图注 | [`tables/`](tables/) |
| `paper-figure-review` | 交图前查错，查图注有没有写过头 | [`figure-review/`](figure-review/) |

只想装一个，就把对应目录复制过去，目录名改成表里的 Skill 名。遇到同名目录，脚本会停下，不覆盖。架构图的可编辑示例在 [`examples/`](examples/)，用法见[架构图使用说明](architecture-figure/README.md)。

### 核对图注

```bash
python3 figure-review/scripts/check_claim.py trend \
  figure-review/examples/captions/auto_mpg.csv --x model_year --y mpg
```

会列出哪几年是回落的。占比、分组方向和样本数的查法见 [8 个容易写过头的词](figure-review/references/caption-words.md)。

### 结果图

```bash
python3 -m pip install -r result-figures/requirements.txt
python3 result-figures/scripts/redraw.py --data result-figures/examples/bar/data.json \
  --chart bar --both --out-dir /tmp/paper-figures
```

命令会在 `/tmp/paper-figures` 生成改前和改后的 PNG、PDF。无法联网安装时，可把已有 matplotlib、numpy 的 `site-packages` 加入 `PYTHONPATH`。

### 表格预览

```bash
python3 -m pip install Pillow
python3 tables/examples/render_preview.py --out-dir /tmp/table-preview
```

`.tex` 模板可直接复制到论文项目；没有 LaTeX 引擎时可用上面的脚本生成 HTML/PNG 预览。

### 投稿检查

```bash
python3 checklist/scripts/check_submission.py checklist/examples/sample_paper
python3 checklist/scripts/check_submission.py checklist/examples/broken_paper
```

正常样例退出码为 0；问题样例退出码为 1。脚本只做可自动判断的启发式检查，不能替代科学判断和官方作者指南。

### 章节和回复模板

Markdown 文件可直接复制到论文目录；`sections/` 按章节顺序阅读，`rebuttal/templates.md` 按审稿意见类型取用。模板中的方法名、数字和示例均为虚构。

## 效果图

下面的架构图、结果图和表格示例，数据均为虚构；`figure-review/` 和 `graphical-abstract/` 用的是公开数据或自己跑的仿真，来源写在各自目录里。架构图有六个方向的完整示例：

| 视觉与多模态 | 大模型与智能体 |
|---|---|
| ![视觉示例](examples/01_cv_change_detection.png) | ![LLM 示例](examples/02_llm_agent_memory.png) |

| 机器学习方法 | 系统 |
|---|---|
| ![ML 示例](examples/03_ml_lossfree_moe.png) | ![系统示例](examples/04_sys_kv_eviction.png) |

| 生物医药 | 材料与化学 |
|---|---|
| ![生物示例](examples/05_bio_lnp_mrna.png) | ![材料示例](examples/06_mat_mof_electrolyte.png) |

结果图提供柱状图、折线图和热力图的前后对比：

| 柱状图 | 折线图 | 热力图 |
|---|---|---|
| ![柱状改前](result-figures/examples/bar/bar_before.png) | ![折线改前](result-figures/examples/line/line_before.png) | ![热力改前](result-figures/examples/heatmap/heatmap_before.png) |
| ![柱状改后](result-figures/examples/bar/bar_after.png) | ![折线改后](result-figures/examples/line/line_after.png) | ![热力改后](result-figures/examples/heatmap/heatmap_after.png) |

多方法都需要保留颜色时，可参考 [`line_multi.png`](result-figures/examples/line/line_multi.png)，用线型、标记、线宽和线尾标签突出本文方法。

表格模板和预览：

| 主结果表 | 消融表 |
|---|---|
| ![主结果表预览](tables/examples/preview/main_results_preview.png) | ![消融表预览](tables/examples/preview/ablation_preview.png) |

## 数据口径与来源

- [`research/findings.md`](research/findings.md)：图表样本的 12 条结论。
- [`research/PAPERS.md`](research/PAPERS.md)：取样论文的官方出处和纳入状态。
- [`research/METHOD.md`](research/METHOD.md)：图表样本的选样、编码和盲重编口径。
- [`research/sections/`](research/sections/)：章节写法研究的汇总和方法说明。
- [`research/rebuttal/`](research/rebuttal/)：审稿回复研究的汇总和统计脚本。
- [`research/why-rejected/`](research/why-rejected/)：主席理由、拒稿及低分录用的汇总和盲读一致率。

所有逐条编码、审稿原文、回复原文、句子级位置表和可反查到具体论文的样本明细都不放进公开仓库；公开目录只保留汇总、官方论文出处和部分全量统计脚本；逐篇编码与原文不公开。上述研究样本的论文 PDF、原图和工作文件也不进入仓库。

各会议、期刊和学校的模板、AI 披露与数据政策不同，投稿前以官方要求为准。

## 验证记录

脚本实际运行命令、退出码、编译验证和未验证项见 [`research/VERIFICATION.md`](research/VERIFICATION.md)。

## License

[MIT](LICENSE)。[论文图改绘对照](figure-gallery/README.md#使用许可)中的论文图和自绘零件另按各自标注的 CC BY 许可使用。
