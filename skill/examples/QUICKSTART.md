# 快速示例提示词（Examples & Prompts）

> 全部 6 个方向的定稿可编辑 SVG、2x 高清 PNG 与原生可编辑 PPTX 成品位于仓库根目录的 `examples/` 文件夹。文中与示例图中的方法结构与小数字均为用于演示计算的虚构玩具案例，不含实测实验数据。生物医药（`05`）与材料化学（`06`）示例保留之前的 Nature 画风。

## 示例 1：视觉与多模态（CVPR 风格，`examples/01_cv_change_detection.*`）

> 用 `paper-architecture-figure` Skill，按视觉与多模态（`cv`）方向画一张双时相遥感变化检测论文方法架构图，输出 SVG、2x PNG 和原生可编辑 PPTX：
>
> 输入同一区域两个时期影像 T1、T2（256×256×3），经权值共享孪生编码器 E_θ（Conv1 → Conv2 → Deep 递减层）提取特征 F1、F2（64×64×128），计算逐元素绝对差 D = |F1 − F2|；随后并行送入三分支 3×3 空洞卷积（r=1/2/3，感受野 3×3、5×5、7×7，各输出 64×64×32 特征 G1/G2/G3）并拼接为 G（64×64×96）；最后经 1×1 卷积、4× 双线性上采样、Sigmoid 概率图与 p ≥ 0.5 阈值输出 256×256 变化掩膜。下带用同源 3×3/7×7 小数字演示差分、空洞采样与 Sigmoid 二值化。

## 示例 2：大模型与智能体（NeurIPS / ICLR / ACL 风格，`examples/02_llm_agent_memory.*`）

> 用 `paper-architecture-figure` Skill，按大模型与智能体（`llm`）方向画一张图记忆 RAG 与忠实度自校验智能体架构图，输出 SVG、2x PNG 和原生可编辑 PPTX：
>
> 上带左侧为离线图记忆构建（日志经 LLM Open-IE 抽取三元组与嵌入向量，写入带实数边权的图记忆 G=(V,E) 并做权重衰减 γ=0.9 与 Top-k/阈值修剪）；右侧为在线推理校验（查询编码 + 稠密相似度与 PPR 线性融合混合检索 Top-2 子图 + 紧凑 Thought/Action/Obs 推理轨迹 + NLI 忠实度门控 p_ent ≥ 0.85，通过则输出带引用答案并异步写回图记忆，冲突则走底部虚线回路重检）。下带展开候选打分表与多步轨迹/NLI 门控演算。

## 示例 3：机器学习方法（ICLR / ICML 风格，`examples/03_ml_lossfree_moe.*`）

> 用 `paper-architecture-figure` Skill，按机器学习方法（`ml`）方向画一张无辅助损失动态偏置稀疏 MoE 路由架构图，输出 SVG、2x PNG 和原生可编辑 PPTX：
>
> 输入 N 个 token 表示 x_i 经线性门控得到亲和度 s_i = Softmax(x_i W_g)；路由器用带非梯度动态偏置的路由分 r_{i,e} = s_{i,e} + b_e 选取 Top-k（k=2）专家集合 T_i，聚合阶段仅用原始无偏亲和度在 T_i 内重归一化权重 g_{i,e} 加权输出 y_i；批末统计各专家负载 c_e 并按符号步长异步更新偏置 b_e ← b_e + γ·sign(c̄ − c_e)，无辅助损失 L_aux 干扰主任务梯度。下带分三块演算单 token 路由重归一化、批次负载更新与梯度隔离示意。

## 示例 4：系统（OSDI / ASPLOS 风格，`examples/04_sys_kv_eviction.*`）

> 用 `paper-architecture-figure` Skill，按系统（`sys`）方向画一张前缀感知重击手分页 KV-Cache 驱逐与调度系统架构图，输出 SVG、2x PNG 和原生可编辑 PPTX：
>
> 多租户并发请求共享零拷贝只读系统前缀块（Zero-Copy Prefix Pinning），经逻辑-物理页表映射至有限容量 GPU HBM 物理槽位；当 HBM 占用率超过 85% 高水位线时，异步驱逐控制器按历史累计注意力分 A_j = Σ_q attn(q, k_j) 执行三区保留（锁定 Sink/Prefix、保留 Recent 窗口、历史区保留 Top-K 重击手），将冷块经异步 PCIe DMA 换出至 Host DRAM 并回收槽位更新页表，同时将 DMA 换出与热块预取重叠于下一层 Transformer 计算以隐藏停顿。下带展开累计注意力打分演算与定性 Compute–DMA 重叠流水线。

## 示例 5：生物医药（Nature 系列顶刊风格，`examples/05_bio_lnp_mrna.*`）

> 用 `paper-architecture-figure` Skill，按生物医药（`bio`）方向画一张 Nature 多面板（`a / b / c`）机制示意图，输出 SVG、PNG 和可编辑 PPTX：
>
> （a）修饰成熟 mRNA 结构元件与四组分靶向 LNP 组装横截面；（b）受体介导的网格蛋白内吞、V-ATPase 泵入 H⁺ 酸化及 H_II 非双层相内体逃逸（胞质释放、不入核）；（c）80S 核糖体翻译多肽链与蛋白折叠及下游表征。纯矢量绘制，右下角注明概念示意。

## 示例 6：材料与化学（Nature 材料/能源顶刊风格，`examples/06_mat_mof_electrolyte.*`）

> 用 `paper-architecture-figure` Skill，按材料与化学（`mat`）方向画一张 Nature 三栏演化对比（`a → b → c`）机制图，输出 SVG、PNG 和可编辑 PPTX：
>
> 对比充电锂沉积过程中的（a）传统液态电解质枝晶与阴离子极化、（b）常规复合电解质曲折路径、（c）有序开放金属位点 MOF 固态电解质（MO₆ 配位八面体 + 苯环配体 + OMS 锚定 TFSI⁻ 阻断迁移，直通孔道实现高速均匀 Li⁺ 沉积），附统一物种图例与概念示意说明。

## 示例 7：带参考图的版式与配色迁移（可选模式）

> 用 `paper-architecture-figure` Skill，参考我提供的这张图的版式与配色（只学布局与色板，不照抄文字、模块和数值，也不继承套框与底部图例条），为下面这段方法画一张论文架构图，用小数字演示每步计算并输出 SVG、PNG 和可编辑 PPTX：
>
> （附参考图 + 贴你的方法描述）
