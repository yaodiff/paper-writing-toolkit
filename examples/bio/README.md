# 用 SVG 零件绘制生物机制图

[零件源码](../../skill/scripts/bio_primitives.py) · [总览绘制代码](mini.py) · [器官芯片代码](draw.py) · [逐图标核对表](counts.md)

![16 种生物与微流控零件](overview.png)

## 复现

在仓库根目录运行。使用 Python 3.10 或更新版本、Pillow 和命令行可用的 Chromium。安装 Liberation Sans 可减少字体替换。生成脚本会覆盖本目录下的同名成品，无须下载论文。只生成器官芯片 SVG 可用 `python3 examples/bio/draw.py --svg-only`。

```sh
python3 examples/bio/draw.py
python3 examples/bio/mini.py
python3 skill/scripts/audit_svg.py examples/bio/redraw.svg
python3 skill/scripts/audit_svg.py examples/bio/overview.svg
python3 skill/scripts/audit_svg.py examples/bio/transport.svg
python3 skill/scripts/inspect_pptx.py examples/bio/redraw.pptx
```

## 从一个神经元开始

![沿轴突向末梢运输含 BDNF 的囊泡](transport.png)

[可编辑小图](transport.svg) 用全新的单轴突布局说明顺向运输。上方从左侧胞体追踪到右侧轴突末梢，下方放大虚线框中的轴突。三枚绿色囊泡各含一个橙色三角，表示脑源性神经营养因子（BDNF）。紫色驱动蛋白（kinesin）的尾部连接囊泡，两个运动头沿下方微管向正端（+）移动，方向从胞体一侧的负端（−）指向轴突末梢。图中省略了连接货物的适配蛋白，微管只画出侧面可见的部分原丝。运输方向与运动蛋白结构参考 [Guillaud 等，图 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7531239/)。数量、间距和大小仅为示意，不代表测量值或运输速度。

新图默认使用低饱和色和渐细分枝。复现器官芯片旧图时，[draw.py](draw.py) 单独指定原色，并用 `tapered=False` 保留旧轮廓、`centered=False` 保留原图载荷位置。

在 [mini.py](mini.py) 中修改 `transport()` 即可试画。所有参数以 SVG 画布单位计，原点在左上角。下表函数除 `gradient_wedge` 外均带 `draw_` 前缀。

| 零件 | 定位与大小 | 颜色及变体 |
| --- | --- | --- |
| neuron | cx, cy, scale，轴突长度 axon_len 单独指定 | fill、stroke，angle 为 0 时轴突朝下 |
| microglia、astrocyte | cx, cy, scale, angle（用关键字） | color、stroke |
| endothelial_cells | 左上 x, y，数量 count，单格 cw, ch | fill、stroke、nuc，damaged_indices 从 0 起 |
| spheroid、amyloid_plaque | cx, cy, r | color |
| muscle_fiber | 中心线点列 pts、粗细 sw | color、edge、light、shade |
| amyloid_beta、nft、psyn | cx, cy, scale, angle | color |
| vesicle | cx, cy, r | fill，cargo 可选 none、bdnf 或 prmt6，后者 cargo_count 为 1–3 |
| yeast、cell_trap、osmotic_pump | cx, cy, scale | fill，酵母可加 with_psyn=True |
| port | cx, cy, r，标签字号 font_size | fill、stroke、text_fill |
| gradient_wedge | 左上 x, y，宽高 w, h | color 或传入已有渐变的 grad_id，high_left 控制高端方向 |

## 器官芯片改绘与署名

[SVG](redraw.svg) · [PNG](redraw.png) · [可编辑 PPTX](redraw.pptx) · [零件总览 SVG](overview.svg)

改绘自 Amartumur et al., “Examples of microfluidic chips for NDs modelling”, *Nature Communications* **15**, 2219 (2024), [Fig. 2](https://doi.org/10.1038/s41467-024-46554-8)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。保留四条疾病分带、14 个面板与 18 项图例，重画细胞与器件轮廓，调整配色、字体和线宽，简化 c 图小端口支管，修正 Amyotrophic 拼写。总览与小图重新组合了这些改绘图标。复用图标时请保留来源、许可链接和改动说明。

![四类神经退行性疾病的器官芯片模型](redraw.png)

原版式保留 150 处文字，审计会提醒标签密集。请按整页或放大阅读，排入窄栏时建议拆分疾病带。短箭头使用固定几何尖端，详见[小图规范](../../skill/references/05-biomedical.md)。PPTX 结构检查不覆盖桌面软件中的字体替换与排版。
