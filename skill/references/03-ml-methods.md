# 机器学习方法（ML Methods）顶会画法规范

> 适用题材：新型表征/图学习框架、低秩/谱子空间分解、对比/原型拉推几何、优化循环、Baseline vs. Ours 目标函数与分布对照。
> 参考论文（详见 `PAPERS.md`）：NeurIPS 2024（SimPO）、ICLR 2025（Logic-Logit）、ICML 2025（Deep Linear Networks）、ICLR 2026（CoCo、Map as a Prompt）。

## 1. 真实 ICLR / ICML / NeurIPS 视觉语法（勿套 CV/LLM 版式）

1. **三列深度递进骨架：`双视角编码 (a)` → `数学核心机制与潜空间几何 (b)` → `Baseline vs. Ours 目标函数与分布对照 (c)`**：
   - **左列 `(a)`**：真实画出**双视图输入结构**（如局部 1-hop 翠绿图 vs. 全局扩散暖橙虚线图），接入**斜切 3D 堆叠层片**（unshared GNN/MLP 编码器）与中间双向 `Cross-View Filter H_ω`，输出彩色分段**嵌入矩阵 `Z^l, Z^g ∈ ℝ^(N×d)`**，底部写门控融合式，右侧经 `⊕` 算子汇入 `(b)`。
   - **中列 `(b)`**：展示**核心算法与几何直觉**——上方画迭代优化环（如 `E-Step ↔ M-Step` 弯箭闭环 + 斜切半透明低秩子空间基底片 `Λ_1 + Λ_2 + Λ_3 → Ẑ`）；下方画**二维潜空间原型拉推散点微图**（虚线簇边界椭圆、星标原型 `μ_1/μ_2/μ_3`、实线 `Pull` 与虚线 `Push` 箭）+ 紧凑子损失公式条 `L_comp`。
   - **右列 `(c)`（高辨识度对照卡）**：借鉴 SimPO 与 CoCo，上下直接对比：
     - 上方玫瑰粉红 `Baseline` 卡：完整印刷体基线损失 `L_base` + 平坦模糊的迷你概率柱状图 + `×` 痛点列表；
     - 下方高亮钢蓝 `Ours` 卡：联合目标公式 `L = L_rec + β L_comp + γ KL(p^l ‖ p^g)`（创新项用双色字高亮，不用遮挡式色块底）+ 并排尖峰对齐分布微柱图 `p^l` 与 `p^g`（中间 `KL` 桥接）+ `✓` 收敛优势。
2. **公式、算子与微图并重**：绝不只有概念名词；每个阶段均附真实数学符号、分布柱图或几何示意图。

## 2. 真实论文实测色板

| 语义角色 | 浅底 Fill | 描边 / 强调 | 用途 |
|---|---|---|---|
| 局部视角 / 正向增益 | `#E5F3DC` | `#4B8B3B` | Local 支路、Pull 箭、收敛结论卡 |
| 全局视角 / 第二支路 | `#FCE5CF` | `#C46A24` | Global 扩散支路、对比分布 `p^g` |
| 本文创新主干（Ours） | `#DAE6F8` / `#F6F9FE` | `#355C96` | 子空间分解区、Ours 核心对照框 |
| 基线对照（Baseline） | `#F8E3E5` | `#B84755` | Baseline 痛点对照框、Push 排斥箭 |
| 桥接过滤 / 目标损失 | `#EAE6FA` / `#FCF8E3` | `#5347A8` / `#A68216` | Cross-View Filter、联合损失与 KL 锚点 |

## 3. 字体与排版

- 衬线字体：`'Times New Roman', 'Liberation Serif', 'STIX Two Text', serif`；
- 上下标严禁直接写 Unicode `₁/₂`，统一使用 `<tspan baseline-shift="sub/super" font-size="70%">`；算子徽章（`⊕`/`⊗`）放在连线交汇点，文字绝不压线。
