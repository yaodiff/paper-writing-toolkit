# 视觉与多模态（CV & Multimodal）顶会画法规范

> 适用题材：多尺度视觉骨干、Token 剪枝/路由、目标检测/分割/深度估计、扩散/潜在表示模型、跨模态对齐。
> 参考论文（详见 `PAPERS.md`）：CVPR 2025（Logits DeConfusion with CLIP）与 CVPR 2026（SpeeDiff、ElasticFormer、RoSAMDepth、AV-Proxies）。

## 1. 真实 CVPR 论文视觉语法

1. **上总览 `(a)` + 下核心模块局部放大 `(b)` + 右下角视觉案例与图例 `(c)`**：
   - 上半区：真实感输入图像（带 `4×4` Patch 划分与维度 `x ∈ ℝ^(H×W×3)`）→ `Patch Embed` 竖条 → 多阶段骨干 `Stage 1 / Stage 2 / Stage 3` → 梯形 `FPN & Detection / Decoding Head` → 带置信度检测框（如 `Car 0.94`、`Ped 0.91`）或分割/深度结果的输出 `ŷ`。
   - **多阶段必须体现分辨率与通道变化**：Stage 1→2→3 的竖条高度逐级递减、宽度逐级加厚，阶段间标 `↓2×` 与特征符号 `z_0, z_1, z_2, z_3`，底部注 `H/4×W/4·C` → `H/8×W/8·2C` → `H/16×W/16·4C`，可配下方细虚线多尺度 `FPN skip`。
   - **右上角总损失收口**：各阶段辅助损失（如 `L_budget`）与输出监督损失（如 `L_det`）沿顶部和右侧红色虚线汇入右上角总损失公式卡（`L = L_det + λ L_budget`），消除右上角空白。
   - **局部放大关系**：从被放大阶段底部拉出极淡半透明绿底梯形锥 + 虚线边框连向 `(b)`；**`(a) Overall architecture` 放在左上角**，彻底避开放大虚线。
2. **具象输入/输出场景（禁止卡通简笔画）**：
   - 纯矢量手绘城市街景/目标场景时，使用柔和低饱和天际渐变、建筑剪影、透视路面、层次化车身玻璃反射与阴影，所有坐标严格控制在 `[0, 160]×[0, 160]` 内（不依赖 `<clipPath>`）。
3. **局部放大区 `(b)` 必须画具体数值与矩阵**：
   - 左侧 `4×4` 特征热力网格 `z_l` → 竖排 `Linear / GELU / Linear` 路由器（配 🔥）→ `σ` → `4×4` 具体数值打分矩阵 `s_l ∈ [0,1]^(4×4)` → `Top-k (ρ=0.5, k=8)` → 保留/跳过掩膜格 `M`（实色保留 vs 虚线白格跳过）→ 双路分流（`kept` 进 `FFN`、`skipped` 进轻量 `Adapter`，文字在箭头上方留足间距）→ `⊕` 融合 → 输出网格 `z_(l+1)`，右下嵌入残差融合公式条收紧留白。
4. **案例与图例区 `(c)` 严格呼应数据**：
   - 顶部放「全量 16 tokens → 保留 8 tokens（掩膜遮盖低分背景格）」缩略对比，保留的 8 个格子必须与 `(b)` 中 Top-8 最高分坐标完全一致；下方放紧凑两列图例（Kept / Skipped / ❄ Frozen / 🔥 Trainable / Data / Skip / Loss / FPN skip），底边距外框 `≥ 18px`。

## 2. 真实论文实测色板

| 语义角色 | 浅底 Fill | 描边 / 强调 | 用途 |
|---|---|---|---|
| 视觉骨干 / 编码头 | `#CFE0F5` / `#DFEAF6` | `#355C8A` | Self-Attn 竖条、梯形 FPN/Detection Head |
| 路由 / 稀疏门控 / 放大区 | `#D7EBD0` / `#F7FBF4` | `#4A7C38` | Router 竖条、Stage 2 强调框、Panel (b) 浅底 |
| 可训练 FFN / 适配器 | `#FBE2CA` / `#FCE6D5` | `#BA6525` | Dual FFN、Router Linear、🔥 模块 |
| 轻量化 / 冻结基座 | `#EAECEF` | `#5A6270` | ❄ Patch Embed、轻量 Adapter |
| 损失监督信号 | `#FDF4F3` | `#B83227` | 顶部/右侧虚线 `L_budget`、`L_det` 与总损失框 |

## 3. 字体与排版

- 衬线字体：`'Times New Roman', 'Liberation Serif', 'STIX Two Text', serif`；
- 竖排网络层文字用 `rotate(-90)` 居中排布；所有公式变量斜体，上下标用 `<tspan baseline-shift="sub/super" font-size="70%">`。
