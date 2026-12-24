# paper-result-figures

把一份 CSV/JSON 实验数据重绘成可直接放进论文的结果图（柱状图、折线图、热力图），默认输出 **before/after 前后对照**、300 dpi PNG 与矢量 PDF，并附灰度自检图。面向计算机、生物、材料等方向的研究生；不生成架构示意图，不引用任何论文原图。

> **示例数据全部为虚构（FICTIONAL EXAMPLE DATA）**，仅用于演示绘图规范，不代表任何真实实验结果。真实使用时请替换为自己的数据。本次 67 篇样本的结论是：仅 1/44 篇严格采用“自己彩色、其他全灰”，22/44 篇把自己与基线同等对待；10/59 篇画了误差，其中 5 篇未解释误差含义；27/50 篇未在主文与附录找到重复次数；6/65 篇图注首句直接给结论；4/22 篇柱状基线非 0 且无断轴标记，16/22 篇柱顶未标数值。这些是样本观察，不是“效果最好”的证明。作者自己的实验数值、样本量、误差口径等统一写成 `[填：……]`，脚本不会编造统计。

## 目录结构

```
result-figures/
├── README.md                 # 本文件：安装、运行、输出、通用/期刊差异
├── SKILL.md                  # 给 AI 助手读的操作规范（规则与数据格式）
├── LICENSE                   # MIT
├── styles/
│   └── paper.mplstyle        # after 样式：字体、配色、坐标轴、导出参数
├── scripts/
│   └── redraw.py             # 唯一入口：读 CSV/JSON -> 三类图
└── examples/
    ├── bar/                  # 柱状图：data.json + before/after 各 png/pdf/gray
    ├── line/                 # 折线图：data.csv + before/after 各 png/pdf/gray
    └── heatmap/              # 热力图：data.json + before/after 各 png/pdf/gray
```

每组示例目录还含 `commands.txt`，记录该组的实际生成命令。

## 安装

仅依赖 Python 3.9+ 与 matplotlib、numpy（CSV 用标准库解析）：

```bash
pip install matplotlib numpy
```

若环境无法联网安装，可使用任意已包含 matplotlib/numpy 的 Python 环境，或把该环境的 `site-packages` 目录加入 `PYTHONPATH`；脚本本身不依赖任何特定机器路径。

## 运行

在 `result-figures/` 目录下：

> 示例命令默认把图写到数据文件所在目录；若不想覆盖仓库自带示例，先加 `--out-dir /tmp/paper-figures`。

```bash
# 一次生成 before + after（PNG/PDF + 灰度自检）
python scripts/redraw.py --data examples/bar/data.json --chart bar \
    --both --name bar --formats png,pdf --gray-check \
    --out-dir /tmp/paper-figures/bar

# 只出规范样式（after），并额外导出可编辑 SVG
python scripts/redraw.py --data examples/line/data.csv --chart line \
    --style after --name line --formats png,pdf,svg \
    --out-dir /tmp/paper-figures/line

# 热力图（--chart auto 也可，按数据结构推断）
python scripts/redraw.py --data examples/heatmap/data.json --chart heatmap \
    --both --name heatmap --gray-check \
    --out-dir /tmp/paper-figures/heatmap
```

常用参数：

| 参数 | 说明 |
|---|---|
| `--data` | 输入 `.csv` / `.json`，格式见 `SKILL.md` 第 1 节 |
| `--chart` | `auto` / `bar` / `line` / `heatmap` |
| `--style` | `after`（默认，规范样式）/ `before`（matplotlib 默认风格对照） |
| `--both` | 同时输出 `*_before.*` 与 `*_after.*` |
| `--name` | 输出文件名前缀（默认数据文件名） |
| `--out-dir` | 输出目录（默认与数据同目录） |
| `--formats` | 逗号分隔：`png,pdf,svg` |
| `--dpi` | PNG 分辨率，默认 300 |
| `--gray-check` | 额外输出 `*.gray.png` 灰度自检图 |
| `--panel` | 面板标签，如 `(a)` |

## 输出

- `*.png`：300 dpi 位图，用于预览与投稿位图通道；
- `*.pdf`：矢量图，`pdf.fonttype=42`（TrueType 嵌入，文字可选中、可编辑）；
- `*.svg`（可选）：文字保持文本，便于在矢量编辑器中修改；
- `*.gray.png`（可选）：按 Rec.601 亮度转换的灰度图，用于黑白打印自检。

`before` 刻意保留默认色循环、图内图例、完整框线与（热力图的）`jet` 色带，作为反面参照；`after` 应用 `paper.mplstyle`：提供一种“主角蓝色 + 灰阶”的可尝试方案，也可用 `color_mode: multi` 保留多方法颜色，同时去上右边框、横向浅网格、线尾标签防重叠、柱状从 0 起、误差棒/误差带、`viridis` 色带、统一字体与导出参数。“自己彩色、其他全灰”在本样本中仅 1/44 篇严格采用，不是顶会惯例。

## 哪些是通用规则，哪些要按目标会议/期刊调整

**通用（本模块默认，跨 CS / 生物 / 材料）**：

- 一个主角可用强调蓝 `#0072B2` + 灰阶；本样本仅 1/44 篇严格这样做，因此这是可选画法而非惯例。多组并列且都需保留颜色时用 Okabe-Ito 色板，并配合线型/标记/直接标签；
- 折线 ≤4 条优先线尾标签，脚本自动防重叠；图例不遮数据；
- 柱状纵轴从 0 起；误差棒/误差带必须在图注注明 SD/SEM/CI 与样本量；
- 热力图用 `viridis`，禁用 `jet/rainbow`；跨子图比较统一色标范围；
- 300 dpi + 矢量 PDF（字体可编辑）；出图后做灰度自检；
- 定量结果图图注可结论先行；本样本仅 6/65 篇首句直接给结论，因此这是建议而非惯例。作者自己的实验数字用 `[填：……]`，不编造。

**需按目标会议/期刊调整**（详见 `SKILL.md` 第 4 节）：图宽（单/双栏英寸或 mm）、衬线/无衬线字体与字号、导出格式（EPS/TIFF/指定 dpi）、品牌配色、误差口径、面板标签样式、热力图归一化与色标范围。改样式优先编辑 `styles/paper.mplstyle`，不要改绘图逻辑。

## 数据与统计声明

- `examples/` 下所有数值均为**虚构示例**，由脚本/数据文件人工构造，不对应任何真实实验、论文或数据集。
- 脚本只做可视化，不做统计检验；显著性、p 值、置信区间、样本量等必须由作者用真实数据计算后填入图注。
- 真实数据请直接替换数据文件，不要修改示例文件；CSV 首列可作为横轴，`列名_err` 为误差，`# highlight: 名称` 指定主角。

## 许可证

MIT，见 [LICENSE](LICENSE)。

## 依赖

- Python 3.9+
- `matplotlib>=3.5`
- `numpy`

安装：

```bash
python3 -m pip install matplotlib numpy
```
