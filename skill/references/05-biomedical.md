# 生物医药（Biomedical & Life Sciences）顶刊画法规范

> 适用题材：分子/细胞机制、纳米载体与核酸递送（LNP-mRNA / AAV / CAR-T）、基因编辑、单细胞/空间组学流程、图文摘要（Graphical Abstract）。
> 参考论文（详见 `PAPERS.md`）：*Nature Biotechnology* 2025（CRISPR-Csm）、*Nature Methods* 2025–2026（SDR-seq、PHLOWER、Nicheformer、Space-map）、*Nature Cell Biology* 2026（Microproteins），均为开放获取论文。

## 1. 真实 Nature 生物顶刊视觉语法（严禁套用计算机框图）

1. **纯白开放画布 + 粗体小写面板字母 `a / b / c`**：
   - 不用计算机式的嵌套虚线方框或厚边框模块栈；每个面板左上角放加粗小写无衬线字母 `a` / `b` / `c`（`20–22px Bold`），配极克制的顶部分割细灰线（`#CBD5E1`），大面积留白让生物实体成为视觉主角。
2. **自主手绘真实生物实体原语（零位图、零第三方版权素材）**：
   - **成熟 mRNA / 质粒线性表达盒**（借鉴 *Nature Biotech* 2025 Fig. 1a）：严格区分 DNA 载体元件与成熟 mRNA 元件（成熟 mRNA 只能有 `5' m⁷G Cap → 5' UTR → 五边形基因箭 ORF → 3' UTR → Poly(A)`，**绝不能**把 T7/CMV DNA 启动子画进成熟 mRNA！）；
   - **4 组分脂质纳米颗粒（LNP）横截面**：外圈径向排布圆头 + 双疏水尾的磷脂/可电离脂质、胆固醇、表面 Y 形靶向配体/抗体、内部卷曲波浪状 mRNA 链；
   - **连续磷脂双分子层细胞膜**：上下两排反平行亲水圆头 + 双疏水尾沿平滑膜曲率（含网格蛋白内陷凹坑 `clathrin pit`）排布，跨膜受体真实嵌在膜缺口中；
   - **内吞与 pH 响应逃逸**：早期内体（`pH ~6.5` + 跨膜 `V-ATPase` 泵入带高光 `H⁺` 球）→ 晚期内体酸化（`pH < 6.0`）→ 缺口破裂膜弧（`+ / − H_II` 非双层相）释放完整波浪状 mRNA 进入胞质；胞核画在胞质独立角落并注明不入核/不整合；
   - **80S 核糖体翻译复合物**：`60S` 大亚基 + `40S` 小亚基夹持 `5' → 3'` 带密码子刻度的 mRNA、`P/A` 位点 tRNA、出口隧道伸出的彩色氨基酸珠串多肽链 → 折叠为三维缎带状成熟蛋白。
3. **科学准确与示意声明**：
   - 所有细胞器定位、pH 数值、受配体结合与信号方向必须符合分子生物学常识；
   - 概念机制图须在右下角保留克制斜体标注 `Illustrative mechanism schematic (no experimental data)`（或「概念示意图 · 不含实测实验数据」），绝不编造实验曲线或 p 值。

## 2. 真实论文实测色板

| 语义角色 | 主色 Hex | 搭配浅底 Hex | 适用生物实体 |
|---|---|---|---|
| 胞质 / 脂质壳 / 流体 | `#1A7AB6` | `#EDF7FA` / `#C6E4F7` | 胞质浅渐变、可电离脂质、LNP 核心 |
| 膜头基 / 核糖体 / 胞核 | `#58688C` | `#D4E4F2` / `#99A9BE` | 磷脂双分子层、60S/40S 核糖体、细胞核 |
| 靶点受体 / 配体 | `#CB297B` | `#FCE7F3` | 跨膜受体、Y 形抗体/适配体配体 |
| 核酸（mRNA / sgRNA） | `#D96B27` | `#FEF5E7` / `#FDE68A` | 波浪状 mRNA 链、3' UTR、酸化内体 |
| 活性蛋白 / 基因编辑位点 | `#00A651` | `#F2FAF5` / `#AEBB4D` | 5' Cap、ORF 基因箭、新生肽链与折叠蛋白 |
| 质子 / 酸化破裂强调 | `#DC2626` | `#FEF2F2` | `H⁺` 渐变球、内体膜破裂弧 |

## 3. 字体与排版

- Nature 无衬线字体栈：`'Arial', 'Liberation Sans', 'Helvetica Neue', sans-serif`（中文混排后接 `'Noto Sans CJK SC'`）；
- 基因名与拉丁术语（*in vivo*, *NOTCH2*）斜体；上下标（`m⁷G`, `N¹-meΨ`, `Poly(A)₁₂₀`, `H⁺`, `H_II`, `CD8⁺`）统一用 `<tspan baseline-shift="super/sub" font-size="72%">`；底部设开放式微图标物种图例。
