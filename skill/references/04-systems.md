# 系统（Systems）画法规范

> 色板源自 OSDI / ASPLOS 2025–2026 5 篇论文（见 `PAPERS.md`）。默认宽 `1280–1340px`、全英 Times 衬线体、正文 `14.5–16px`。

## 1. 真实硬件/数据结构细节 + 去看板化分层

- **上带 `(a)` 系统架构（纯白开放，拒绝多层套框、编号文字墙与底部图例条）**：
  - 左侧多租户请求画真实逻辑 KV 块序列（区分共享前缀块 `P_0` 与各自解码块）；
  - 中间逻辑-物理页表画真实映射条目（逻辑块 → 物理槽位 + `RO, ref=3` 引用计数与状态，**不缩水成空框**）；
  - 右侧 GPU HBM 与 Host DRAM 物理池画带 3D 顶面厚度的槽位阵列，槽内清晰标出块号与三区角色（`Sink/Prefix`、`History Top-K / Cold`、`Recent`、`Free`）及 `85%` 高水位红虚线；
  - 控制面画紧凑视觉模块（如触发器 + 评分器内部小环节，只写核心条件 `HBM > 85%` 与公式 `A_j = Σ_q attn(q, k_j)`，**绝不写 4 条编号说明段落**）；
  - 跨 `PCIe` 虚线边界的 `D2H Evict`、`H2D Prefetch` 与页表回收用同色平滑弧线并在弧线旁就近短标，**不放底部通栏图例条**。
- **下带 2 块纯白底细框（`1.1–1.2px`）+ 细虚线引线（不用大浅色底板和大楔形，不重复画上带结构）**：
  - `(b)` 注意力累计打分与三区保留演算：从 HBM 历史候选槽位用细虚线引线引出，用精简真实矩阵（如 `q_1..q_3 × B_1..B_4 → A_j → Top-K Keep / Evict`）算出累计分、保留/驱逐决定与水位前后变化（如 `7/8 (87.5%) → 5/8 (62.5%)`）；
  - `(c)` `Compute–DMA Overlap` 流水线对比：双轨甘特示意对比 `Sync Paging`（GPU 层间出现红色 `Stall` 空转）与 `Async Overlap`（`PCIe DMA` 轨的 `Evict / Prefetch` 与下一层 GPU 计算并行隐藏停顿）。**只展示重叠机理与阶段对齐，严禁标出 `1.30× Speedup` 等像已跑出实验结果的加速比数字或徽章**。

## 2. OSDI / ASPLOS 实测色板

| 语义角色 | 浅底 Fill | 描边 / 强调 | 典型用途 |
|---|---|---|---|
| GPU HBM / 计算轨 / Recent | `#DCEAF7` / `#F3F8FD` | `#2F5E8E` | HBM 槽位、Recent 窗口、Compute 块 |
| 异步预取 / 命中 | `#D8ECD4` / `#F4FAF3` | `#3A7440` | H2D Prefetch 弧线、热块 |
| 重击手 / 控制策略 | `#FCE2C8` / `#FEF7F0` | `#BA6120` | Top-K Heavy-Hitter、控制模块 |
| 共享前缀 / 页表元数据 | `#E6DCF0` / `#F5F2FB` | `#5F4382` | Zero-Copy Pinned Prefix、Page Table |
| 驱逐 / 水位 / 停顿 | `#FFEAED` / `#FDF3F2` | `#B83227` | Cold Evict 弧线、85% 水位线、Sync Stall |
| Host DRAM / PCIe 边界 | `#EAEFF4` | `#526071` | DRAM 池、PCIe 虚线边界 |
