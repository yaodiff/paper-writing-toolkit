# 低饱和自然色板 A / B（真实数据最小示例）

两套色板取自两篇 **CC BY 4.0** 开放获取论文的配图，经像素取样得到 HEX；本目录**不存放、不引用论文原图**，只保留色号、出处与用公开数据重绘的结果。

## 色号

| 套 | 色号（按取色顺序） | 用途 |
|---|---|---|
| A · 粉彩器官芯片 | `#EFA895` 柔珊瑚杏、`#A1C4DB` 雾霾蓝、`#B099BD` 烟灰紫、`#4FAD93` 松石薄荷；浅底 `#D8CCDE` 浅雾丁香 | 多组并列、分组散点/柱/线；浅紫可做区间浅底 |
| B · 冰川青蓝 × 暖杏陶土 | 色号集合：`#5D929F` 深冰川青、`#73A1AC` 静谧岩青、`#C9E6E6` 冰川粉青、`#ECBA96` 柔暖杏桃、`#CD8F6A` 暖陶土赭。分类循环按冷暖交替：`#5D929F → #ECBA96 → #73A1AC → #CD8F6A → #C9E6E6`（浅青最后） | 两组冷暖对比；两个青色很接近，三组以上建议用 A 套 |

A 套四个主色的 CIE L\* 明度约为 **64.7–77.4**（取色记录：薄荷 64.7、紫 66.3、杏 75.2、蓝 77.4），都属中高明度柔和色，**转灰度后明度接近、会混在一起**。因此 `--palette a` 下多组线/点默认同时换线型（实/虚/点划/点）与点形（o/s/^/D/v），并在折线末端直接标注；但这只是辅助编码，**不能宣称黑白打印下仍可完全区分**——请以 `--gray-check` 自检图和目标期刊的真实灰度打印为准。B 套明度跨度更大（约 57.5–89.3），但最浅的 `#C9E6E6` 与白底对比仍偏弱，散点已加细深边。

A 套发散色带由 `#A1C4DB → #FFFFFF → #EFA895` 构成（蓝负、白零、杏正）；B 套相关性热图使用 `#5D929F → #FFFFFF → #CD8F6A`。数据里 `"correlation": true` 时热图固定 `vmin=-1, vmax=1`，保证 0 锁定在白色中点，弱正相关不会因色带中点漂移被误读成负相关。

## 出处（CC BY 4.0）

1. A 套：Sarnai Amartumur, Huong Mai Nguyen, Thuy Huynh, Testaverde S. Kim, Ran-Sook Woo, Eungseok Oh, Kyeong Kyu Kim, Luke P. Lee, *Neuropathogenesis-on-chips for neurodegenerative diseases*, **Nature Communications** (2024), **Fig. 2**，DOI [`10.1038/s41467-024-46554-8`](https://doi.org/10.1038/s41467-024-46554-8)，许可 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
2. B 套：Patrícia R. Pitrez, Luís Miguel Monteiro, Oliver Borgogno, Xavier Nissan, Jérôme Mertens, Lino Ferreira, *Cellular reprogramming as a tool to model human aging in a dish*, **Nature Communications** (2024), **Fig. 1**，DOI [`10.1038/s41467-024-46004-5`](https://doi.org/10.1038/s41467-024-46004-5)，许可 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

色号由上述论文图的大面积纯色区域像素取样得到（取色坐标与 CIE L\* 记录在制作过程中留存，本仓库只公布色号）；色板的使用与署名遵循 CC BY 4.0。

## 示例数据（公开真实数据）

- **UCI Auto MPG**（n=398，1970–1982）：`scatter.csv`（全部 398 个点，产地分组；重量由 lb 换算为 kg）、`bar.json` 与 `line.csv`（按产地 × 年份窗口汇总的均值，误差为均值标准误 SE）。数据集：UCI Machine Learning Repository, *Auto MPG*, DOI [`10.24432/C5859H`](https://doi.org/10.24432/C5859H)，页面标注 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- **UCI Forest Fires**（n=517，葡萄牙东北部）：`heatmap.json` 为 `temp/RH/wind/rain/DMC/DC` 六变量的 Pearson 相关矩阵（由原始数据计算，相关系数范围约 −0.53 至 1.00）。数据集：UCI Machine Learning Repository, *Forest Fires*, DOI [`10.24432/C5D88D`](https://doi.org/10.24432/C5D88D)，页面标注 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)；原始论文：Cortez & Morais (2007), *A data mining approach to predict forest fires using meteorological data*, EPIA 2007。

为控制仓库体积，只提交汇总小表和散点所需的 398 行重量/油耗，不提交完整原始数据集；数值均由 UCI 官方 `data.csv` 计算，未做插值或删点。

## 运行

在 `result-figures/` 目录下：

```bash
bash examples/palettes/run_examples.sh /tmp/palettes
```

脚本对 A、B 两套各出散点、柱状、热图、折线四图（PNG/PDF + 灰度自检），图内英文使用 Times 系（`--font-family serif`，优先 Liberation Serif，与 Times New Roman 度量兼容；缺该字体时回退 DejaVu Serif）。

单独运行任一图：

```bash
python scripts/redraw.py --data examples/palettes/heatmap.json --chart heatmap \
    --style after --palette a --font-family serif \
    --name heatmap_a --formats png,pdf --gray-check --out-dir /tmp/palettes
```

不传 `--palette` 时，`redraw.py` 仍使用原 Okabe-Ito/灰阶方案，输出与旧版本一致。

## 成图预览（A 套；B 套同目录）

| 散点（Auto MPG，n=398） | 柱状（产地 × 年份窗口，±1 SE） |
|---|---|
| ![scatter A](scatter_a.png) | ![bar A](bar_a.png) |
| 热图（Forest Fires，Pearson r 固定 −1～1） | 折线（±1 SE，线型/点形/终点标签） |
| ![heatmap A](heatmap_a.png) | ![line A](line_a.png) |

B 套对应文件为 `*_b.png/.pdf/.gray.png`。`*.gray.png` 是 Rec.601 亮度灰度自检；A 套灰度下三组线仍可借线型/点形/终点标签部分区分，但不能据此宣称黑白可分。

## 生成命令记录

`run_examples.sh` 对 A、B 两套依次执行（输出到脚本参数目录，默认数据同目录）；单图命令见上。PDF 为 TrueType 嵌入、文字可选中；SVG 可在命令中加 `--formats png,pdf,svg`。
