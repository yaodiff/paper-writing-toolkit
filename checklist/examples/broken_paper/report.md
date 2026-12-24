# 投稿前自查报告

- 扫描目标: `examples/broken_paper`
- 时间: 2026-12-24 21:39:55
- 统计: .tex 文件 1 个，图片引用 2 处；**FAIL=8**，WARN=4，PASS=0，INFO=1

## FAIL（8）

- `main.tex:12` TODO 标记：TODO
- `main.tex:24` figure 环境缺少 \caption（图表必须有图注/表题）
- `main.tex:26` \includegraphics 引用的图片不存在：figures/does_not_exist.png
- `main.tex:31` 未填充的调研统计占位符 {{STAT:...}}：{{STAT:mean_improvement}}
- `main.tex:31` 未填充的作者空位 [填：...]：[填：p value]
- `main.tex:32` FIXME 标记：FIXME
- `main.tex:43` 重复的 \label{tab:dup}（首次出现于 main.tex:33）
- `main.tex:46` 未定义的交叉引用 \ref{tab:ghost}

## WARN（4）

- `checklist-status.md` 仍有 6 项未勾选；请确认其中【必查】项已处理（脚本无法区分必查/建议/按要求，需人工核对）
- `examples/broken_paper` 检测到 \cite 但未找到 .bib 文件；若使用 .bbl 或手工文献表请人工确认。
- `figures/small.png` PNG 尺寸 300x200px，按声明宽度 3.50in 估算约 86 dpi，低于常见 300 dpi 要求；若为矢量内容请改用 PDF/EPS/SVG
- `main.tex:17` figure 图注未提及误差含义或样本量 n；若图中无误差棒可忽略，否则必须说明

## INFO（1）

- `checklist-status.md` 清单勾选进度：1/7 已完成，6 项未勾选

---
**结论：存在 FAIL，必须修复后再投稿。**

> 本报告由 `scripts/check_submission.py` 生成，仅为启发式机检，不能替代人工复核、统计判断与目标会议/期刊的官方要求。
