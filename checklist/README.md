# 投稿前自查清单（Pre-submission Checklist）

一套面向计算机、生物、材料等方向研究生的投稿前自查模块，包含：

- [`REJECTION_PRECHECK.md`](REJECTION_PRECHECK.md)：投稿前十分钟先查主张、验证、贡献、范围和对比，再做格式检查。
- `CHECKLIST.md`：按「结果图 / 表格与图注 / 统计与误差 / 数据与代码 / 格式与合规 / 投稿包」分组的可勾选清单，区分**必查 / 建议 / 按要求**。
- `scripts/check_submission.py`：仅依赖 Python 3 标准库的启发式扫描脚本，输出 PASS/WARN/FAIL 报告。
- `examples/sample_paper/`：一个干净的自造示例论文（含自造 PNG 与 `checklist-status.md`）。
- `examples/broken_paper/`：一个故意埋入问题的示例论文，用于演示 FAIL/WARN。
- `examples/make_fixtures.py`：重新生成示例 PNG 的小工具（仅标准库）。

## 快速开始

```bash
# 扫描一个论文目录（文本报告，输出到终端）
python3 scripts/check_submission.py path/to/paper

# 扫描单个 .tex 文件（自动扫描其所在目录）
python3 scripts/check_submission.py path/to/paper/main.tex

# 生成 Markdown 报告并写入文件
python3 scripts/check_submission.py path/to/paper --format markdown -o report.md
```

退出码：

| 退出码 | 含义 |
| --- | --- |
| `0` | 没有 FAIL（可能有 WARN，需人工确认） |
| `1` | 发现至少一个 FAIL，必须修复 |
| `2` | 用法或输入路径错误 |

脚本会扫描目录下所有 `.tex`（含子目录，跳过 `.git`、`node_modules` 等），
跨文件收集 `\label` / `\ref` / `\cite`，因此多文件论文也能检查。

## 脚本检查什么

### FAIL（明确问题）

- `.tex` 中残留 `TODO` / `FIXME` / `XXX` / `TBD` / `placeholder` / `lorem ipsum` / `???`，以及未填充的调研统计占位符 `{{STAT:...}}`、作者空位 `[填：...]` 或 LaTeX 模板的 `[FILL: ...]`。
- 未定义的 `\ref` / `\eqref` / `\cref` 等交叉引用。
- 重复的 `\label`。
- 有 `.bib` 时，未在文献库中找到的 `\cite` key。
- `figure` / `table` 环境缺少 `\caption`。
- `\includegraphics` 引用的图片文件不存在（支持省略扩展名与 `figures/` 等常见目录）。

### WARN（需要人工确认）

- PNG 按 `width` 选项（支持 `in/cm/mm/pt` 与 `\columnwidth`/`\textwidth`）估算的有效分辨率低于常见 300 dpi；未声明宽度时按单栏 3.5 in 保守估算。
- JPG/TIFF/GIF 等位图：脚本无法可靠读取 dpi，提示人工确认。
- PDF 中检测到图像 XObject（可能是整页位图嵌入），提示确认是否矢量、字体是否嵌入。
- PNG 含 `tEXt/iTXt/zTXt` 元数据块（双盲投稿前检查作者信息）。
- 图注首句过短、未提及误差含义或样本量 `n`（启发式，无误差棒的图可忽略）。
- 图表环境出现 best/second-best 比较，但 caption 未说明加粗/下划线等标记规则（启发式）。
- 检测到 `\cite` 但没有 `.bib`（可能使用 `.bbl` 或手工文献表）。
- 未找到勾选状态文件，或清单仍有未勾选项。

### INFO

- 清单勾选进度（如 `checklist-status.md` 中 `[x]`/`[ ]` 的统计）。

### 图片检查的边界

- 脚本只解析 PNG 的 IHDR 宽高与文本块；**无法**读取 JPEG/TIFF 的真实 dpi、无法判断 PDF/EPS 是否真正矢量、无法识别图中文字是否转曲。
- 「有效 dpi」是按声明排版宽度的估算值，不等于最终 PDF 中的实际采样；请以目标 venue 作者指南和最终 PDF 为准。
- 脚本不会检查纵轴是否从 0、色盲友好、黑白可读性、图注是否陈述结论等视觉/内容问题——这些必须人工对照 `CHECKLIST.md`。

## 如何使用清单

1. 复制 `CHECKLIST.md` 到你的论文目录，可改名为 `checklist-status.md`：

   ```bash
   cp CHECKLIST.md /path/to/paper/checklist-status.md
   ```

2. 逐项勾选；建议在投稿前由第二人独立复核一遍。
3. 运行脚本，把自动检查结果与人工清单合并使用：

   ```bash
   python3 scripts/check_submission.py /path/to/paper --format markdown -o precheck.md
   ```

4. 脚本会自动发现 `checklist-status.md`（也支持 `checklist_status.md`、
   `submission-checklist.md`、`CHECKLIST.status.md`）并统计勾选进度。
   注意：脚本无法区分「必查 / 建议 / 按要求」，未勾选项需要你自行判断优先级。

## 检查边界（重要）

本模块是**辅助自查工具**，不能替代：

- 目标会议/期刊/学校的官方作者指南与模板（页数、字体、分辨率、补充材料、AI 政策、伦理要求等均以官方为准）；
- 统计方法与科学内容的专业判断（重复类型、伪重复、多重比较、效应量、异常值处理等）；
- 图像诚信、数据可用性、版权与隐私合规的人工审查；
- 实际编译结果（脚本不运行 LaTeX，无法发现宏包缺失、编译错误、引用未解析的最终日志）。

脚本中的关键词启发式（best/second-best、误差、`n` 等）可能产生误报或漏报，
所有 WARN 都应人工确认，而不是机械修改。

## 复现示例

```bash
# （可选）重新生成示例 PNG
python3 examples/make_fixtures.py

# 干净示例：退出码 0，无 FAIL
python3 scripts/check_submission.py examples/sample_paper --format markdown
# 报告已保存在 examples/sample_paper/report.md

# 问题示例：退出码 1，报告 7 个 FAIL
python3 scripts/check_submission.py examples/broken_paper --format markdown
# 报告已保存在 examples/broken_paper/report.md
```

示例论文中的作者、数字、文献均为自造占位内容，不对应任何真实论文或图片。

## 目录结构

```
checklist/
├── CHECKLIST.md
├── README.md
├── LICENSE
├── scripts/
│   └── check_submission.py
└── examples/
    ├── make_fixtures.py
    ├── sample_paper/        # 干净示例（main.tex / references.bib / figures / 状态文件 / report.md）
    └── broken_paper/        # 故意有问题的示例（main.tex / figures / report.md）
```

## 许可

MIT License，见 `LICENSE`。
