# 验证记录

记录仓库脚本和示例实际跑过什么、结果如何，以及哪些还没验证。

## 已验证

| 内容 | 命令 | 结果 |
|---|---|---|
| 柱状图、折线图、热力图前后对比 | `python3 scripts/redraw.py --data <数据> --chart <类型> --both`（在 `result-figures/` 下） | 退出码 0，生成 PNG、PDF 和灰度检查图 |
| 表格预览 | `python3 examples/render_preview.py --out-dir <目录>`（在 `tables/` 下） | 退出码 0，生成 HTML 和 PNG |
| 自查脚本：正常样例 | `python3 scripts/check_submission.py examples/sample_paper`（在 `checklist/` 下） | 退出码 0 |
| 自查脚本：故意写错的样例 | `python3 scripts/check_submission.py examples/broken_paper` | 退出码 1，报出 8 项错误、4 项提醒 |
| 统计计数 | 用本地逐条编码表重算 `findings.md` 中的主要计数（编码表不公开） | 一致 |
| 文档试用 | 让没参与编写的 AI 只读 README，试用结果图和表格模块 | 能跑通，卡住的说明已补上 |

结果图脚本的运行环境为 Python 3.11、matplotlib 3.11.2、numpy 2.4.6。

## 未验证

- `pdflatex`、`latexmk` 和各场会的官方模板尚未测试。下文记录了 Tectonic 的编译结果。
- 架构图示例的 PPTX 没有在 PowerPoint 或 WPS 中打开确认。


## 第 5 轮 LaTeX 编译验证

- 在仓库外的临时目录安装 Tectonic 0.17.0（x86_64 Linux 免 root，经代理下载），未写入仓库、未安装系统包。
- 用 Tectonic/XeTeX 编译 `tables/templates/main_results.tex` 与 `ablation.tex`：初次编译发现中文全角冒号/汉字在默认 monospace 字体中缺字，且 `__` 未转义导致 `Missing $ inserted`；已把可编译模板中的宏输出改为 ASCII `[FILL: ...]`、转义下划线，并为宽表加入 `graphicx` 与 `\resizebox{\textwidth}{!}`。
- 修复后两个模板均退出码 0，各生成 1 页 PDF；渲染 PNG 目检：表格完整落在页宽内，加粗/下划线、表注、占位符和上下标可见。PDF 只保存在仓库外的临时构建目录，未进入仓库。
- 仍未验证：`pdflatex`/`latexmk`/`xelatex` 与目标会议/期刊官方模板；PPTX 未在 Office/WPS 打开。


## 第 6 轮：三块内容整合与收口

| 检查 | 命令/来源 | 结果 |
|---|---|---|
| 拒稿理由汇总复算 | `analyze_reviews.py`、`analyze_meta_reviews.py`、`summarize_readings.py` 读取公开快照 | 退出码均为 0；生成的 `summary.json`、`meta_summary.json`、`review_stats.csv`、`paper_stats.csv`、`subscore_stats.csv`、`reading_summary.json` 与验收汇总一致 |
| 回复全量计数复算 | `iclr2025_population.py` 读取公开 JSONL | 退出码 0；23,603 条后续留言、5,814 条提分表态及时间桶计数一致；分层录用需要完整 `papers.jsonl` 方向元数据，本地仅有 reviews 快照，未复现该分层。**注（2026-12-31）**：此处 5,814 为旧规则复算值，新规则结果为明确提分 6,629、方向不明 1,608，见 `../rebuttal/FINDINGS.md` 更正说明；本行为当时验证记录 |
| 回复精读编码复算 | `rebuttal.py summarize` 读取本地匿名编码 | 退出码 0；覆盖计数、77/89 深读样本和作者编码一致 |
| 章节汇总核对 | `presentation_summary.json`、`abstract_summary.json`、`summary.json` | 与验收文件逐字段一致；只含聚合数字 |
| 投稿检查脚本 | `check_submission.py examples/sample_paper` / `broken_paper` | 退出码 0 / 1；问题样例 `FAIL=8 WARN=4` |
| 结果图脚本 | bar、line、heatmap、multi 示例输出到 `/tmp` | 均退出码 0，生成 PNG/PDF；未覆盖仓库示例 |
| 表格预览 | `render_preview.py --out-dir /tmp/...` | 退出码 0，生成 HTML/PNG |
| Python 语法 | 所有仓库 `.py` 脚本 `compileall` | 通过；检查后已删除 `__pycache__` |
| 相对链接 | 扫描 Markdown 链接和 HTML 本地资源 | 90 个 Markdown/HTML 相对链接，0 个缺失 |
| 脱敏 | 工作区全文件扫描 + `public-repo-guard/check.py repo` | 通过；无内部路径、邮箱、ID 或公司敏感词 |
| 数据边界 | 检查仓库 CSV/JSON | 移除图表逐条编码 CSV 和逐篇元数据 CSV；公开数据只保留汇总、`PAPERS.md` 官方出处和匿名聚合 |
| 干净上下文试用 | 未看过编写过程的 Agent 只读最终 README | 指出 61 篇表述歧义、多标签相加、67/68 分母、匹配率口径和小样本边界；已在 README 与详细页修正/说明 |

LaTeX 模板的 Tectonic/XeTeX 编译沿用第 5 轮结果：两个模板均退出码 0、各 1 页；本轮未改动模板。

## 章节模板返工复核

- 核对七篇原稿与仓库定稿的占位符文本、137 个英文单元、表格行列及数值顺序。200 处占位符恢复，英文单元全部一致。用返工前的文件跑同一核对，七篇都报出占位符和英文内容差异。
- 同一核对覆盖回复模板、十分钟自查、通用清单和清单使用说明，总计 11 份文件通过。
- 另一会话只读引言和方法，用虚构论文实写两段英文。中文说明据此补了固定规则、约束句、比较条件、读数位置和证据范围的写法。
- 重新安装依赖并实跑结果图的柱状、折线、热力和多方法示例。架构图示例生成 PNG 和 PPTX，PPTX 检查得到 81 个文本框、0 张嵌入图片。投稿自查正常样例为 0 项错误，问题样例为 8 项错误、4 项提醒。
- Tectonic 重跑两个表格，各生成 1 页 PDF。主结果表有 `Underfull \hbox` 排版提示。PPTX 未在 PowerPoint 或 WPS 打开。
