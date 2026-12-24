# 论文主表与图注模块（tables）

面向计算机、生物、材料方向研究生的「主结果表 / 消融表 / 图注表注」工具包。
包含中文写作规范、可直接编译的 LaTeX 模板、虚构数据示例与渲染预览。

> 数据诚信：本模块所有示例数据均为**虚构**，仅用于演示排版；作者实验空位使用 `[填：...]`，必须替换为真实统计结果。本次论文样本的统计结论见 [`../research/findings.md`](../research/findings.md)，**禁止编造数字**。

## 目录结构

```
tables/
├── SKILL.md                     # 给 AI 助手读的完整规范（设计、标注、误差、提升量、图注判断）
├── README.md                    # 本文件：使用顺序、复制方法、编译与常见错误
├── LICENSE                      # MIT
├── templates/
│   ├── main_results.tex         # 多方法 × 多数据集主表（best/second、mean±std、提升、显著性占位）
│   ├── ablation.tex             # 消融表
│   └── caption_examples.md      # 10 组图注/表注好坏对照（中文解释 + 英文示例）
└── examples/
    ├── data/
    │   ├── main_results_fictional.csv   # 虚构主表数据（含方向、n、单位）
    │   └── ablation_fictional.csv        # 虚构消融数据
    ├── render_preview.py        # 读 CSV 生成 HTML/PNG 预览（仅依赖标准库；PNG 需 Pillow）
    └── preview/                 # 已生成的 HTML + PNG 预览
```

## 写到哪一步，用哪个文件

| 论文阶段 | 用什么 |
|---|---|
| 还没整理结果，先定表结构与口径 | 读 `SKILL.md` 第 2、3 节；按第 6 节工作流收集 n、误差、检验方法 |
| 做主结果表（多方法 × 多数据集/多指标） | 复制 `templates/main_results.tex` |
| 做组件消融表 | 复制 `templates/ablation.tex` |
| 写图注/表注、判断首句结论还是描述 | 查 `templates/caption_examples.md`（10 组对照）+ `SKILL.md` 第 3、5 节 |
| 想先看排版效果、手头没有 LaTeX | 用 `examples/data/` 格式放数据，跑 `examples/render_preview.py` 生成 HTML/PNG |
| 投稿前终检 | 对照 `SKILL.md` 第 1、7 节：占位符清零、数字一致、标注与表注定义一致 |

## 如何复制到论文

1. 确认目标会议/期刊的官方模板与作者须知（见下方「通用建议 vs 必须服从」）。
2. 复制对应 `.tex` 文件内容到论文主文件，或用 `\input{main_results}` 引入；
   模板自带 `\documentclass` 仅为独立编译演示，**并入论文时删掉文档类与
   `\begin{document}` 外壳**，只保留 `\usepackage`、`\newcommand` 与 `table` 环境。
3. 替换：
   - `Dataset A/B/C`、`Baseline-1/2`、`Ours` 为真实名称；
   - 所有 `[填：...]` 为作者真实数字与统计说明；调研结论已统一写入 `../research/findings.md`，不要在模板中保留待替换的统计占位；
   - 按真实列数增删 `&` 列与 `\multicolumn` 分组；
   - 提升量、显著性、n、误差类型按真实计算填写。
4. 表注（caption）与表内标注规则保持一致：加粗=最好、下划线=次好（或目标模板规定的方式）。
5. 图注参考 `caption_examples.md` 改写为自己的结果；示意图必须保留"不含实验数据"声明。

## 编译命令

模板使用常见宏包 `booktabs`、`multirow`、`makecell`、`array`、`amsmath`。

```bash
# 标准 LaTeX（需要安装 TeX Live / MiKTeX）
pdflatex main_results.tex
pdflatex ablation.tex

# 或用 latexmk 自动处理交叉引用
latexmk -pdf main_results.tex
```

- 模板为英文排版（学术论文通用）；中文论文可改用 `ctexart` 文档类或在目标中文模板中使用，
  但**不要自行引入与目标模板冲突的字体/宏包**。
- 双栏会议模板中主表通常用 `table*` 跨栏；单栏期刊用 `table`。并入官方模板时以其为准。
- 若 `makecell` 未安装，可改用 `\makecell` 的等价 `\shortstack`（模板中 `\perf` 已用 `\shortstack`），
  或安装该宏包。

## 没有 LaTeX 时的预览

模板已用临时安装的 Tectonic 0.17.0（XeTeX 引擎）实际编译通过；`pdflatex`/`latexmk`/`xelatex` 仍需在装有 TeX Live 的环境中复核。可用 Python 生成等价的 HTML/PNG 预览：

```bash
cd examples
python3 render_preview.py
# 默认输出到脚本旁的 preview/；也可指定输出目录：
python3 render_preview.py --out-dir /tmp/table-preview
# 输出 preview/main_results_preview.html、ablation_preview.html 及同名 .png
```

脚本只依赖 Python 标准库；PNG 输出需要 Pillow（当前环境已具备）。`--out-dir` 可避免在只读目录或试用时改写仓库内预览。
预览会自动按列计算 best/second（加粗/下划线）与相对最强基线的提升量，
但它**不是 LaTeX 渲染**，列宽、换行、字体与最终 PDF 会有差异，不能替代编译检查。

## 通用建议 vs 必须服从目标模板

**必须服从（硬性）**：目标会议/期刊/学校官方模板与作者指南，包括但不限于：

- 表宽、字号、是否允许跨栏 `table*`、是否允许 `\resizebox`；
- caption 位置（表上/表下）、长度与风格（部分期刊要求描述式 caption）；
- 是否允许彩色、是否要求灰度可辨、显著性标记的具体符号；
- 参考文献与图表编号方式、是否要求补充材料/附录；
- 生物/材料期刊对 n、重复类型、统计检验与数据可用性的专门要求。

**通用建议（默认，可被官方规则覆盖）**：

- 加粗=最好、下划线=次好；mean±std；报告 n 与误差类型；
- 提升量同时给绝对差（pp/单位）与相对百分比并写明分母；
- 定量结果图可结论先行（本样本仅 6/65 篇采用，不是普遍惯例），示意图/探索图首句描述；
- 不用颜色作为唯一区分手段，不整行强调，不截断纵轴而不声明。

无法确认目标要求时，在交付说明中列出待核对项，不要臆测。

## 常见错误

1. **编造统计数字**：没有重复就写 ±std，没有检验就放星号。一律用 `[填：...]` 占位或删除主张。
2. **提升量分母不明**：把相对弱基线的百分比写成"提升 X%"；准确率用相对百分比冒充百分点。
   正确：80.0%→82.0% 是 +2.0 pp（相对 +2.5%）；错误率 20%→18% 是相对降低 10%。
3. **跨指标比较**：在不同单位/不同定义的指标间标注 best；只应在同一"数据集×指标"列内比较。
4. **并列处理错误**：显示精度相同却强行只加粗一个；应同时加粗并在表注说明并列。
5. **误差口径不一致**：表中 SD、图中 SEM、正文 CI 混用；技术重复被当成生物学重复。
6. **消融不控制变量**：一行同时改多个组件，或训练预算/种子不同，导致掉点无法归因。
7. **整行加粗/整行底色**：把"本文方法"整行强调，误导读者以为每列都最优；强调只落在具体单元格。
8. **宽表硬塞**：缩小字号到不可读；应精简列、分组、跨栏或移附录。
9. **图注缺要素**：不写 n、误差棒含义、轴单位、面板对应、测试条件（生物/材料尤其常见）。
10. **示意图下结论**：架构图/机理图的图注写"显著提升性能"；示意图首句应描述组成并声明无实验数据。
11. **占位符遗留**：投稿稿中残留 `[填：...]`、`\FILL{...}` 或任何未替换的统计占位；定稿前必须清零。
12. **数字不一致**：摘要、正文、表、图中同一指标小数位或数值不同；提升量应用未舍入均值计算。
13. **效率数字不可比**：延迟/吞吐不写硬件、精度、batch、warm-up 与计时协议。
14. **复制模板时保留文档类外壳**：并入论文时重复 `\documentclass`/`\begin{document}` 导致编译错误。

## 验证状态（如实说明）

- 已执行：`python3 examples/render_preview.py`，成功生成 HTML 与 PNG 预览；
  并对 `.tex` 做了静态结构检查（环境/括号配对）。
- **未执行：LaTeX 实际编译**——制作环境无 `pdflatex`/`latexmk`/`xelatex`/`tectonic`。
  模板按标准 `booktabs`/`makecell` 语法编写，但首次在你的环境编译时仍可能因宏包版本、
  目标模板冲突报错；请按「编译命令」实际编译并目检 PDF。
- 预览 PNG 由 Pillow 绘制，仅用于核对数据组织与标注逻辑，不代表最终排版。

## 许可

MIT License，见 `LICENSE`。示例数据与方法名称均为虚构，不引用任何已发表论文的原图或原表。
