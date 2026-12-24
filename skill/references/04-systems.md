# 系统（Systems）顶会画法规范

> 适用题材：分布式 LLM 推理/训练引擎、虚拟化与分页 KV-Cache 内存管理、分层缓存与存储栈、并发调度、数据面/控制面协同架构。
> 参考论文（详见 `PAPERS.md`）：ASPLOS 2025（vAttention）、OSDI 2025（KPerfIR）、ASPLOS 2026（LAER-MoE、Nemo、CacheMind）。

## 1. 真实 OSDI / ASPLOS 视觉语法（勿套 CV/ML 版式）

1. **左执行数据面 `(a) Data Plane (§3.1)` + 右异步控制规划面 `(b) Control Plane (§3.2)` + 底部时序对比 `(c)`**：
   - **左区数据面（冷钢蓝虚线框 + 深钢蓝顶牌）**：
     - 展示真实资源与内存布局：彩色请求批处理芯片（`Req A / B / C`）→ `GPU 0..3` 并行计算车道条 → **三列虚拟-物理地址翻译结构**（连续 `Virtual KV Blocks` → 指针点阵 `Page Table` → 非连续 `Physical GPU HBM` 槽位 + 虚线 `Free` 空页）；
     - 中下部拉一条醒目水平虚线 **`PCIe Gen5 / CXL Tier Boundary`**，明确切分上层 GPU HBM 与下层 `Host DRAM Prefix Cache`（带槽位格与命中率）+ `Async DMA Engine & NVMe Cold Blocks`；
     - 跨层级垂直箭头必须指向语义精确的目标：**`Evict cold` 须从已占用页面（非 Free 页！）流出至冷存储，`DMA prefetch` 从 DMA 引擎指回热缓存/块区**，左右分道绝不穿过标题。
   - **右区控制规划面（暖杏橙虚线框 + 砖橙顶牌）**：
     - 上半 `Sync Dispatcher`：用具体彩色圆点阵列可视化「倾斜队列 `Skewed Queue` → `Re-pack` → 均衡车道 `Balanced Lanes` (`CV=0.08`)」；
     - 下半 `Async Placement & Watermark Tuner`：带红色 `85% cap` 阈值线的 HBM 水位条 + `High-Water Trigger` / `Prefetch Policy` 双规则卡；
     - 数据面 ↔ 控制面之间严格分配 4 条不同高度的跨面信号线（`Queue` / `Policy` / `Stats` / `Swap`），实线与虚线分明。
   - **底栏时序对比 `(c)`**：直观上下对比 `Static Paging`（带刺眼红色 `Swap Stall` / `Alloc Stall` 空洞）与 `Ours`（紧凑计算条 + 下方重叠 `Async DMA Prefetch (hidden)` 掩盖轨），一目了然证明吞吐收益。

## 2. 真实论文实测色板

| 语义角色 | 浅底 Fill | 描边 / 强调 | 用途 |
|---|---|---|---|
| 数据面 / GPU HBM / 计算 | `#E3F1FC` / `#F5FAFE` | `#35587A` | Data Plane 容器、Prefill/Compute 块 |
| 异步 DMA / 热路径 | `#CAEEFE` / `#D9F3D0` | `#2C5E7A` / `#2F7A4A` | DMA 引擎、Prefix Hit、Req B、Prefetch |
| 控制面 / 调度策略 | `#FCE5CD` / `#FFFBF5` | `#B8641F` | Control Plane 容器、Req A、Policy 虚线 |
| 页表 / 元数据 / 共享前缀 | `#E6DCF0` | `#5F4382` | Page Table、Req C |
| 换出 / 停顿告警 | `#FFEAED` | `#B11D2B` | Swap Stall、High-Water Trigger、Evict 虚线 |
| 底层 DRAM / NVMe 存储 | `#EAEFF4` | `#475569` | Host DRAM、NVMe Cold Blocks、PCIe 边界 |

## 3. 字体与排版

- 衬线字体：`'Times New Roman', 'Liberation Serif', 'STIX Two Text', serif`；
- 严格区分数据面实线箭、控制面暖橙虚线箭、异步换出砖红虚线箭，并在底栏图例一一列出。
