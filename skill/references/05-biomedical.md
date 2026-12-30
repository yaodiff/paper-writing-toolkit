# 生物医药（Biomedical & Life Sciences）画法规范

> 适用：分子/细胞机制、LNP-mRNA / AAV / CAR-T 递送、基因编辑、单细胞/空间组学流程、图文摘要。色板源自 *Nature Biotechnology* / *Nature Methods* / *Nature Cell Biology* 2025–2026 6 篇 OA 论文（见 `PAPERS.md`）。

## 1. Nature 开放多面板语法（严禁套用计算机框图）

1. **纯白开放画布 + 粗体小写 `a / b / c`**：左上角 `20–22px Bold` 无衬线面板字母，配克制顶部分割细灰线（`#CBD5E1`），大面积留白让生物实体成为主角。
2. **手绘真实矢量生物原语（零位图、零 `<clipPath>`）**：
   - 核酸表达盒：严格区分 DNA 载体与成熟 mRNA（成熟 mRNA 仅含 `5' m⁷G Cap → 5' UTR → 五边形 ORF → 3' UTR → Poly(A)`，绝不画 DNA 启动子）；
   - 纳米载体与细胞膜：径向磷脂/胆固醇/表面 Y 形受体配体的 LNP 截面；反平行亲水圆头 + 双疏水尾连续双分子层（可含内陷凹坑与跨膜蛋白）；
   - 内体与翻译：早期/晚期内体（`pH ~6.5 → <6.0`、V-ATPase 泵入渐变 `H⁺` 球、破裂膜弧释放 mRNA；核体独立且注明不入核）；80S 核糖体（mRNA 须从 `60S`/`40S` 裂隙穿过，勿被 `60S` 遮挡）+ `P/A` tRNA + 肽链折叠。
3. **科学准确与校验**：脚本校验配比求和（如脂质摩尔比 = 100%）与 pH/信号方向；右下角保留 `Illustrative mechanism schematic (no experimental data)`，不编造实验曲线或 p 值。

## 2. Nature 实测色板

| 语义角色 | 主色 Hex | 搭配浅底 Hex | 适用实体 |
|---|---|---|---|
| 胞质 / 脂质壳 / 流体 | `#1A7AB6` | `#EDF7FA` / `#C6E4F7` | 胞质浅底、可电离脂质、LNP |
| 膜头基 / 核糖体 / 胞核 | `#58688C` | `#D4E4F2` / `#99A9BE` | 双分子层、60S/40S 核糖体、胞核 |
| 靶点受体 / 配体 | `#CB297B` | `#FCE7F3` | 跨膜受体、Y 形抗体/配体 |
| 核酸（mRNA / sgRNA） | `#D96B27` | `#FEF5E7` / `#FDE68A` | 波浪状核酸链、酸化内体 |
| 活性蛋白 / 编辑位点 | `#00A651` | `#F2FAF5` / `#AEBB4D` | Cap、ORF、肽链与折叠蛋白 |
| 质子 / 酸化破裂强调 | `#DC2626` | `#FEF2F2` | `H⁺` 渐变球、膜破裂弧 |

## 生物零件与小图可读性

在脚本中导入 [bio_primitives.py](../scripts/bio_primitives.py)，把各函数返回的 SVG 片段放入语义分组。以下示例假定已将 Skill 的 scripts 目录加入模块搜索路径。

```python
import bio_primitives as b

cell = b.draw_neuron(65, 60, scale=1.4, angle=-90, axon_len=90, fill="#598BB6")
wall = b.draw_endothelial_cells(20, 110, count=6, cw=28, ch=16)
cargo = b.draw_vesicle(215, 60, r=15, cargo="bdnf", fill="#ACDCCB")
```

- 以白底为主，分带可从白色过渡到低饱和珊瑚色 `#EFA895`、雾蓝 `#A1C4DB`、淡紫 `#D8CCDE` 或薄荷绿 `#93C8B8`。大面柔和，轮廓用同色系深色，主轮廓在目标画布上约 0.9–1.4 px。高对比色留给小面积载荷和病理标记。
- 小图先保留分枝、出芽轮廓和载荷形状，再简化纹理。分枝细胞建议至少约 30 px 宽，单载荷囊泡直径至少 16 px，多载荷按数量放大。按实际版宽目检，分不清时放大局部。斑块用毛刺和斑点，避免与光滑分子圆点混淆。
- `small_arrow(x1, y1, x2, y2, head=5)` 用独立线段和三角形固定尖端大小，极短线自动限制头长。导出后两者可分别编辑，移动时一起选中。通用转换器对 SVG marker 仍用中号箭头，短线请直接用这个函数。结构检查无法确认桌面演示软件中的视觉效果。
