# 顶会与顶刊论文架构图/机制图取样档案（PAPERS.md）

> **取样方法与合规声明**：
> - 本文档记录的所有 **6 大方向共 31 篇**（每方向 5–6 篇）论文均为近两年（2024–2026，绝大多数为 2025–2026）**已被顶会正式接收**（arXiv 论文以元数据、正文或官方论文集链接确认主会接收为准）或**已在开放获取顶刊正式发表**（Nature Biotechnology / Nature Methods / Nature Cell Biology / Nature Energy / Nature Materials / Nature Communications；全部为开放获取 Open Access，含 CC-BY 及 CC BY-NC-ND 协议，未绕过任何付费墙）。
> - 本仓库**不包含任何论文原图、截图或衍生拼图**；所有 Hex 色值均通过像素级聚类脚本从原图实测取样（区分高明度浅底 fill、饱和强调色 accent、中性背景与深色文字），并经人工逐张目检确认图号与画面确属架构图/机制图/实验流程图（剔除纯折线/散点实验图）。

---

## 方向五：生物医药（Biomedical & Life Sciences，开放获取顶刊）

| # | 论文标题 | 期刊与年份 | DOI | 取样图号 | 实测取样色值（浅底 / 主强调 / 中性） | 提炼画法规律 |
|---|---|---|---|---|---|---|
| 1 | Single-molecule live-cell RNA imaging with CRISPR–Csm | *Nature Biotechnology*, 2025 (OA: CC-BY) | `10.1038/s41587-024-02540-5` | Fig. 1a | 浅底 `#99CCFF` `#FFE699` `#C5E0B4`；主色 `#AEBB4D` `#8497B0` `#00B050`；文字 `#1C1C1C` | 无外框纯白底，左上角加粗小写面板字母 `a`；质粒表达盒用直角启动子箭头 + 五边形色块基因箭；下方分子组装用有机椭圆亚基直接对接单链 RNA 与发夹 crRNA |
| 2 | Functional phenotyping of genomic variants using joint multiomic single-cell sequencing | *Nature Methods*, 2025 (OA: CC-BY) | `10.1038/s41592-025-02805-0` | Fig. 1a | 浅底 `#DAEAF3` `#FCDDCB` `#FBCBB3`；主色 `#FAA51A` `#5FA2CC` `#9C1C1F`；中性 `#BDC1CC` | 顶部通栏 `a` 展示实验线性流程（固定 → 液滴微流控通道封装 → 磁珠编码 → 多重 PCR 核酸链 → 测序文库），右侧单列色条图例；下方 `b–o` 多面板定量网格 |
| 3 | PHLOWER leverages single-cell multimodal data to infer complex, multi-branching cell differentiation trajectories | *Nature Methods*, 2025 (OA: CC-BY) | `10.1038/s41592-025-02870-5` | Fig. 1a–d | 浅底 `#DCCCF3` `#FBD4CA` `#FFC4B4`；主色 `#CB297B` `#8C3BFF` `#D2468D`；文字 `#1C1C1C` | 用高识别度玫红细框线（`#CB297B`）区分「输入矩阵 → 核心拓扑算法（`a–d`）→ 分化树输出」三大域；内部步骤用粉色虚线箭头串联，细胞群与分支轨线不套灰方框 |
| 4 | Nicheformer: a foundation model for single-cell and spatial omics | *Nature Methods*, 2025 (OA: CC-BY) | `10.1038/s41592-025-02814-z` | Fig. 1a–d | 浅底 `#CED1C5` `#EBEEF1` `#D5DCE4`；主色 `#58688C` `#99A9BE` `#E3C55E`；文字 `#1C1C1C` | 顶部实色板岩蓝/灰蓝横向阶段栏（`a` 预训练 / `b` 微调）；极克制的「板岩蓝 + 暖赭黄 + 石灰灰」三色系；细胞以柔和带核有机团块表示，无多余边框 |
| 5 | Space-map: 3D single-cell atlas reconstruction from serial sections | *Nature Methods*, 2026 (OA: CC-BY) | `10.1038/s41592-026-03310-8` | Fig. 1a–d | 浅底 `#D8EFF5` `#BDCBE5` `#9DB1D7`；主色 `#94A9D3` `#D08E90` `#7C2B7C`；文字 `#1C1C1C` | 四列竖向圆角阶段卡，每列顶部配极浅粉彩标题带 + 左端加粗 `a/b/c/d`；列内自上而下展示组织切片/细胞多边形掩膜/三维配准，列间用柔和曲线蓝箭头衔接 |
| 6 | Tissue-wide single-cell CRISPR screening for microproteins unveils hidden regulators of epidermal homeostasis | *Nature Cell Biology*, 2026 (OA: CC-BY) | `10.1038/s41556-026-02131-3` | Fig. 1a, 1d | 浅底 `#A8CEE3` `#F9EEEA` `#D7B9C1`；主色 `#1A7AB6` `#F8BD6D` `#40AA3E`；文字 `#12110C` | 左侧纵列实验时间轴（慢病毒载体基因盒 → 宫内显微注射 → 皮肤切片分层 → 流式分选 FACS → 悬浮单细胞 → 转录组捕获），纯白底细黑直箭头串联，无方框包裹 |

**生物医药方向提炼规律**：
- **构图**：以多面板小写字母 `a / b / c / d` 为骨架，常见「左→右实验阶段流」或「上→下体内/细胞流程 + 多面板机制拆解」，绝不使用计算机式的嵌套灰框模块栈。
- **实体原语**：核心是有机生物图形（脂质双分子层、纳米颗粒、细胞多边形与细胞核、Y 形抗体/跨膜受体、质粒基因箭、微流控通道），所有 SVG 图形均须自主矢量绘制。
- **色彩**：白底高留白，以浅天蓝 `#D8EFF5`、板岩蓝 `#58688C`、荧光绿 `#00B050`、暖琥珀 `#F8BD6D`、受体玫红 `#CB297B` 为高频组合，全图饱和主色不超过 3–4 种。

---

## 方向六：材料与化学（Materials & Chemistry，开放获取顶刊）

| # | 论文标题 | 期刊与年份 | DOI | 取样图号 | 实测取样色值（浅底 / 主强调 / 中性） | 提炼画法规律 |
|---|---|---|---|---|---|---|
| 1 | Single-atom-doped zeolite electrolyte for quasi-solid-state zinc-iodine batteries | *Nature Communications*, 2026 (OA: CC BY-NC-ND) | `10.1038/s41467-026-78832-y` | Fig. 1a–c | 浅底 `#BAD2DE` `#FCDEBC` `#F5C0BC` `#F2F8EC`；电极灰 `#9CA3AF` / `#1F2937` | 经典三栏机制演进对比（`a` 传统 → `b` 现有改进 → `c` 本研究）：顶部低饱和纯色标题条、中段「金属负极—多孔晶体电解质—碳正极」剖面 + 3D 球形离子与虚线迁移/红叉阻断箭头、底部同色要点总结框与统一物种图例条 |
| 2 | Flux-mediated ligand exchange restructures metal–organic framework glasses | *Nature Materials*, 2026 (OA: CC-BY) | `10.1038/s41563-026-02712-5` | Fig. 1a–c | 主色 `#AB6AEC` `#9354D2`（配位四面体）、深钴蓝 N 球、银灰 C 球；黑细线骨架 `#1C1C1C` | 纯白无边框开放画布；面板 `a` 呈现三维周期晶体骨架，面板 `b` 配位有机杂环键线式，面板 `c` 局部配位多面体 + 反应箭头（`phen`）展示 4 配位→3 连接→5 配位结构演化 |
| 3 | An integrated cathode-electrolyte architecture with Cu dual active-sites for Li–CO₂ batteries | *Nature Communications*, 2026 (OA: CC BY-NC-ND) | `10.1038/s41467-026-78929-4` | Fig. 1a | 浅底 `#E6F1F6` `#D2DEF1`；主色 `#02B1F2` `#355D8D` `#5B9AB9` `#471869` | 典型「宏观器件剖面 → 虚线亮蓝放大框（`#02B1F2`）→ 微观三相催化界面」双尺度联动布局，界面内用虚线弯箭头标示 `Li⁺` 与 `e⁻` 传输路径，底部设紧凑物种图例 |
| 4 | Electron delocalization-driven high dielectric electrolyte for solid-state lithium batteries | *Nature Communications*, 2026 (OA: CC BY-NC-ND) | `10.1038/s41467-026-77650-6` | Fig. 1a–f | 浅底 `#EDF1F9` `#D3E4F4` `#A6C1DE`；主色 `#B273E5` `#E2645D` `#E3863C` | 多面板 `a–f` 融合溶剂化壳层虚线圆放大、三元性能权衡三角、微电容偶极（`δ⁻/δ⁺`）色带与电极 SEI 界面，使用冷蓝-暖橙渐变热区表达局域电场强弱 |
| 5 | Production of hydrogen and carbon nanotubes from methane using a multi-stage reactor | *Nature Energy*, 2026 (OA: CC-BY) | `10.1038/s41560-025-01925-3` | Fig. 1a–c | 浅底 `#D4E8C6` `#FFECB2` `#D0C9A3`；主色 `#6CDAE7` `#D3EA74`；线条 `#1C1C1C` | 工艺图文摘要（`a`）+ 多尺度表征窗 + 性能对照（`b, c`）：核心反应器剖面用暖橙热梯度呈现高温裂解区，循环气路用青绿粗箭 `#D3EA74`，目标工艺用亮青 `#6CDAE7` 从浅灰基线中跳出 |

**材料与化学方向提炼规律**：
- **构图**：三大高频范式——① 三栏演化对比（`a/b/c` 顶部色条 + 物理剖面 + 底部要点卡）；② 宏观器件剖面 + 虚线放大框展开原子/分子界面；③ 无框纯白球棍/多面体反应机理图。
- **实体原语**：3D 径向高光球形离子、半透明配位多面体/周期晶格、金属负极-电解质-多孔正极截面、键线式有机分子环、虚线离子/电子迁移曲线与阻断红叉、底部物种图例。
- **色彩**：电解质浅冰蓝 `#E6F1F6` / `#02B1F2`、配位/偶极紫 `#9354D2` / `#B273E5`、热区与中间态暖橙 `#FCDEBC` / `#E3863C`、目标对比珊瑚红 `#F5C0BC` / `#E2645D` 与中性金属灰 `#9CA3AF`。

---

## 方向一：视觉与多模态（CV & Multimodal，CVPR / ICCV 顶会）

| # | 论文标题 | 会议与年份 | arXiv 号 | 取样图号 | 实测取样色值（浅底 / 主强调 / 中性） | 提炼画法规律 |
|---|---|---|---|---|---|---|
| 1 | Logits DeConfusion with CLIP for Few-Shot Learning | CVPR 2025 | `2504.12104` | Figure 2 | 浅底 `#F4F9EF` `#C8D4EF` `#FBE6D4` `#DBF0FC` `#F5B7BE`；主色 `#F55522`；中性 `#F3F2F2` | 虚线模块分区框配顶部实色角标标签（`#C8D4EF`）；冻结编码器标锁头/冰晶、可训练适配器标火焰（🔥 `#F55522`）；斜纹特征条 + 彩色方块 Logits 列 + 底部四列组件展开与损失函数栏 |
| 2 | SpeeDiff: Scalable Pixel-Anchored End-to-End Latent Diffusion Model | CVPR 2026 | `2610.36419` | Figure 2 | 浅底 `#DFEAF6` `#D9F1D0` `#FED2CC` `#FFFED5`；中性 `#F2F2F2`；文字 `#000000` | 左→右端到端编码-扩散-解码主干：浅冰蓝 `#DFEAF6` 主干模块 + 浅薄荷 `#D9F1D0` 视觉基础模型/适配器；隐变量用竖排拼色胶囊块（粉红/鹅黄）拼接；顶部虚线弓箭标示重建与扩散损失，右下角配浅灰图例卡 |
| 3 | ElasticFormer: Detecting Objects in HRW Shots via Elastic Computing Vision Transformer | CVPR 2026 | `2610.39946` | Figure 2 | 浅底 `#E0F7E2` `#96DCF8` `#FBE3D6` `#A6CAEC` `#D1EFC6`；主色 `#47D45A` `#89B07A` `#E97131` `#80340E` | 上部 4 阶段骨架总览 + 下部核心模块（Elastic Selection）放大剖析；使用 `3×3` 特征图 patch 网格、绿色评分热力矩阵与虚线未选中网格直观表达空间稀疏计算 |
| 4 | RoSAMDepth: Robust Self-supervised Depth Estimation Leveraging Segment Anything Model | CVPR 2026 | `2610.38587` | Figure 2 | 浅底 `#EFF8F9` `#D2E1F4` `#F4C7BD` `#EAD4A3`；主色 `#1E8493` `#0C0787`；中性 `#F1F1F1` | 梯形编码器与多尺度特征金字塔切片；极浅冰青大区容器（`#EFF8F9`）配居中白底胶囊区标题；暖杏/柔桃模块卡配斜体公式引用（`Eq. (4-6)`）与右下角隐空间超球面拉推对比微图 |
| 5 | Bootstrap Your Own AV-Proxies: Adaptive Contrastive and Prototype Learning | CVPR 2026 | `2611.09191` | Figure 2 | 浅底 `#FCE6D5` `#E1E4FF` `#B6C7EA`；中性 `#F3F3F3`；线条 `#000000` | 经典 `(a) / (b) / (c)` 对比法：上方两栏呈现基线方法，下方整栏突出 `Ours`；暖杏梯形编码器（`#FCE6D5`）+ 浅薰衣草投影/聚类模块（`#E1E4FF`）+ 虚线 `offline / online` 域界 + 原型聚簇星标散点微图 |

**视觉与多模态方向提炼规律**：
- **构图**：经典「左输入图像/多模态源 → 中段虚线分组编解码/融合主干 → 右输出 + 底部展开详情与图例」，或「上总览下局部放大 / 上基线下 Ours」。
- **视觉原语**：梯形 Encoder/Decoder、特征金字塔切片、patch 网格热力块、冻结（❄️/🔒）与可训练（🔥）状态角标、张量胶囊条、虚线损失回传弓箭。
- **色彩**：高明度冰蓝 `#DFEAF6` / `#C8D4EF`（主干/编码器）、暖桃杏 `#FBE6D4` / `#FCE6D5`（可训练适配器/融合）、薄荷绿 `#D9F1D0` / `#E0F7E2`（基础模型/选择门控）、极浅冰青 `#EFF8F9`（大区底色）+ 清晰纯黑 1.2–1.5px 线框。

---

## 方向二：大模型与智能体（LLM & Agents，NeurIPS / ICLR / ACL 顶会）

| # | 论文标题 | 会议与年份 | arXiv 号 | 取样图号 | 实测取样色值（浅底 / 主强调 / 中性） | 提炼画法规律 |
|---|---|---|---|---|---|---|
| 1 | HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models | NeurIPS 2024 | `2405.14831` | Figure 1 | 浅底 `#F8CAAD` `#FF999A` `#DEDEE1`；主色 `#6C86B5` `#662D91` `#8C1515`；中性 `#F2F2F2` | 纵线分隔「离线索引（Offline Indexing）」与「在线检索（Online Retrieval）」，上下三行横向对比常规 RAG / 人脑记忆 / 本方案，用紫红实体徽章与对勾/红叉直指检索痛点 |
| 2 | Evaluation Agent: Efficient and Promptable Evaluation Framework for Visual Generative Models | ACL 2025 Main (Oral; [ACL Anthology 2025.acl-long.374](https://aclanthology.org/2025.acl-long.374/)) | `2412.09645` | Figure 1 | 浅底 `#F5ECF4` `#E3DDE2`；主色 `#9F2B92` `#3A7C22` `#C00000`；中性 `#E8E8E8` | 左侧用户云泡分叉进入「上方绿色细框基线」vs「下方紫红主框多轮 Thought/Action 卡片链」，每轮附小智能体图标与高光关键词，直观呈现多步交互与反思收敛 |
| 3 | A-MEM: Agentic Memory for LLM Agents | NeurIPS 2025 | `2502.12110` | Figure 1 | 浅底 `#D1C4E9`；主色 `#2196F3` `#1574C0` `#CDDC39`；中性 `#F4F4F4` | 极简无框三节点闭环（Environment ↔ Agent ↔ 3 层叠薰衣草 Memory 栈），用清晰双向标签箭（Interaction / Write / Read）刻画智能体记忆读写闭环 |
| 4 | CP-Agent: Context-Aware Multimodal Reasoning for Cellular Morphological Analysis | ICLR 2026 | `2606.03435` | Figure 1 | 浅底 `#B8DBEC` `#FAE4D5` `#E1EFD9` `#E7DCEF` `#ECE0BD`；中性 `#EDEDEE` | 上下双层结构：上层虚线 Agent 容器内以低饱和粉彩卡片串起「感知 → 工具调用 → 思考与行动 → 报告生成」；下层展示支撑该智能体的多模态表征主干，两层用虚线竖箭联动 |
| 5 | Spinning Straw into Gold: Relabeling LLM Agent Trajectories in Hindsight for Successful Learning | ICLR 2026 | `2607.04235` | Figure 2 | 浅底 `#FFFCE2` `#D7DFFD` `#EFF1F9`；主色 `#23A8FE` `#FF0000`；中性 `#F5F5F5` | 左右非对称两栏：左侧紧凑闭环管道（虚线轨迹回路连接 Policy / Goal / Environment / Relabeler），右侧竖排淡蓝 Action-Observation 与奶油黄 Achieved Goals 配对轨迹卡片 |

**大模型与智能体方向提炼规律**：
- **构图**：三列或双层闭环骨架（上下文/语料输入 → 规划路由与工具调用中枢 → 验证/记忆回环与结构化输出），强烈依赖带编号的顺序流与反思回环虚线箭。
- **视觉原语**：步骤圆标（`1/2/3`）、Tool 胶囊条、多轮轨迹/对话框微卡、叠层记忆库、校验通过/回环补检状态标签。
- **色彩**：奶油黄 `#FFFCE2`（输入与轨迹）、冰蓝 `#D7DFFD` / `#B8DBEC`（推理中枢）、薄荷绿 `#E1EFD9`（工具执行与输出）、薰衣草紫 `#E7DCEF` / `#D1C4E9`（长期记忆/缓存）、柔杏 `#FAE4D5`（校验与反思）。

---

## 方向四：系统（Systems，OSDI / ASPLOS 顶会）

| # | 论文标题 | 会议与年份 | arXiv 号 | 取样图号 | 实测取样色值（浅底 / 主强调 / 中性） | 提炼画法规律 |
|---|---|---|---|---|---|---|
| 1 | vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention | ASPLOS 2025 | `2405.04437` | Figure 1 | 浅底 `#FDE3D6` `#D9F3D0` `#CAEEFE` `#AEBBC0`；主色 `#446577`；线条 `#000000` | 左→右分层内存映射图（动态 KV 块 → Block-Tables → 虚拟内存 → OS 页表 → 物理内存），用等宽页格阵列与粉彩分类色块区分不同请求的页表映射与显存占用 |
| 2 | KPerfIR: Towards an Open and Compiler-centric Ecosystem for GPU Kernel Performance Tooling on Modern AI Workloads | OSDI 2025 | `2505.21661` | Figure 1 | 浅底 `#E3F1FC` `#FFEAED` `#BBDDFA` `#FFCCD1`；主色 `#B1001B`；线条 `#000000` | 典型上下分层系统栈对比（Prior Profiler Arts vs. KPerfIR）：自上而下清晰划分 Workloads → Profiler/IR → Multi-level Compiler → Hardware 四层，用蓝/红高对比区分原有割裂方案与统一编译期生态 |
| 3 | LAER-MoE: Load-Adaptive Expert Re-layout for Efficient Mixture-of-Experts Training | ASPLOS 2026 | `2602.11686` | Figure 3 | 浅底 `#FCE5CD` `#C1E5F5` `#9ED0FF` `#C9B7A4`；主色 `#E2717C` `#FDB96A` `#87CFA4` | 执行面（Executor 数据流水 `shard → unshard → reshard`）与虚线包裹的控制面（Planner：同步 Token Dispatcher + 异步 Expert Layout Tuner）严格分离，控制策略用虚线箭头跨边界回写执行面 |
| 4 | Nemo: A Low-Write-Amplification Cache for Tiny Objects on Log-Structured Flash Devices | ASPLOS 2026 | `2603.09605` | Figure 1 | 浅底 `#FFEBC2` `#A7D2B9` `#A6DDEA` `#F3A49A`；线条 `#000000` | 水平虚线清晰切分上层 `DRAM` 与下层 `FLASH` 两个存储层级，左右对比 `(a) 基线写入放大` 与 `(b) Nemo 分组缓存`，用并列槽位格和范围括号标注哈希映射与写放大差异 |
| 5 | CacheMind: From Miss Rates to Why — Natural-Language, Trace-Grounded Explanation of Cache Behavior | ASPLOS 2026 | `2602.12422` | Figure 1 | 中性灰 `#CCCCCC` `#FFFFFF`；主强调 `#0066CC` `#009900` `#FF3333`；线条 `#000000` | 非对称双栏系统管道：左栏竖向条件过滤与元数据检索链（带 `Yes/No` 分支与漏斗过滤器原语），右栏堆叠结构化模板面板，用极简黑白框架配高亮语法占位符色 |

**系统方向提炼规律**：
- **构图**：横向分层栈（控制面 / 执行面 / 存储面）+ 左端实色层标头，或明确以虚线隔离「控制规划面」与「高频数据执行面 / 内存存储层级」。
- **视觉原语**：内存页/KV 槽位条、请求队列格、并发工作池胶囊、分层存储边界线、数据面实线箭 vs 控制面虚线回环箭。
- **色彩**：钢蓝/冰蓝 `#446577` / `#E3F1FC` / `#CAEEFE`（调度与执行）、薄荷绿 `#D9F3D0` / `#A7D2B9`（快路径/缓存命中）、暖杏/警示红 `#FDE3D6` / `#FFEAED` / `#B1001B`（高开销队列/写放大/控制告警）、中性岩灰 `#CCCCCC` / `#334155`（硬件与底层存储）。

---

## 方向三：机器学习方法（ML Methods，ICLR / ICML / NeurIPS 顶会）

| # | 论文标题 | 会议与年份 | arXiv 号 | 取样图号 | 实测取样色值（浅底 / 主强调 / 中性） | 提炼画法规律 |
|---|---|---|---|---|---|---|
| 1 | SimPO: Simple Preference Optimization with a Reference-Free Reward | NeurIPS 2024 | `2405.14734` | Figure 1 | 浅底 `#F6EFEF` `#F4F4F4`；对比主色 `#D8939A`（DPO 基线玫瑰红）vs `#93AFD8`（SimPO 本文钢蓝） | 经典「核心目标函数对比卡 + 增益柱对照」范式：上下两张细框公式卡分别用玫瑰红与钢蓝高对比框选基线与本文损失函数，内部用浅色高亮块精确标出改动的数学项 |
| 2 | Logic-Logit: A Logic-Based Approach to Choice Modeling | ICLR 2025 | `2610.05501` | Figure 1 | 浅底 `#FCF9EA` `#E4E6F7` `#F6EDC1` `#E5F6DA`；线条 `#000000` | 双层迭代优化循环图：上层奶油黄容器包裹内环 `Column Generation`（矩形步 + 菱形终止条件判断 `Yes/No`），下层薄荷绿/薰衣草胶囊串联外环主问题更新 |
| 3 | Not all solutions are created equal: An analytical dissociation of functional and representational similarity in deep linear neural networks | ICML 2025 | `2609.38998` | Figure 2 | 浅底 `#AAD8F4` `#E6BCD2` `#EBAE81` `#F7F2A0`；主色 `#81CFB9` `#66A8CF` `#76A579` | 左侧 `A` 展示 3D 权重解流形与双层网络图；右侧 `B–E` 四栏用半透明彩色梯形流带与深灰占用/空闲竖条对比不同正则化下的子空间投影，并内嵌线性代数表达式 |
| 4 | Map as a Prompt: Learning Multi-Modal Spatial-Signal Foundation Models | ICLR 2026 | `2607.15713` | Figure 2 | 浅底 `#EAE7FC` `#E7F0DD` `#F6C9AC` `#82E5FC`；主色 `#388BD1` `#EA8B44` `#F7630C` | 左→右三栏总架构（Data → 上下分层 Pretrain / Finetune → Tasks），用橙色虚线与蓝色虚线清晰区分预训练流与微调提示流，内嵌 `⊗` 算子圆与竖排 Prompt Token 条 |
| 5 | Compactness and Consistency: A Conjoint Framework for Deep Graph Clustering | ICLR 2026 | `2610.11506` | Figure 1 | 浅底 `#FFF2EF` `#FFF2CC` `#DDE791` `#9DC3E6`；主色 `#8EAADC` `#74B74B` `#FFC700` | 左→右四阶段双支路图学习架构（`Local` 翠绿 + `Global` 暖棕经中央 `Filter` 双向桥接 → `Compactness Learning` 灰色子空间重构 → `Consistency Learning` 鹅黄损失），密集嵌入 `Z^l / Z^g / E-M Step / L` 数学符号 |

**机器学习方法方向提炼规律**：
- **构图**：三大高频范式——① 上下或左右 `Baseline vs. Ours` 高对比消融与公式对照；② 迭代优化/双支路收敛管道；③ 多栏子空间/概率流分布对比。
- **视觉原语**：印刷体目标函数对比卡（含高亮改动项）、算子圆徽章（`⊕ / ⊗ / ∑`）、门控概率柱微图、菱形停止判据、对勾/错叉瓶颈对比。
- **色彩**：高对比双色区分基线与本文（玫瑰红 `#D8939A` vs 钢蓝 `#93AFD8`、或薰衣草蓝 `#EAE7FC` / `#3E4DAB` vs 翠绿 `#E7F0DD` / `#74B74B`），辅以奶油黄 `#FCF9EA` / `#FFF2CC` 承载损失函数与优化循环。
