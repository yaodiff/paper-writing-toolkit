# 快速示例提示词（Examples & Prompts）

> 全部 6 个方向的定稿可编辑 SVG、2x 高清 PNG 与原生可编辑 PPTX 成品位于仓库根目录的 `examples/` 文件夹。文中与示例图中的方法名、架构与数值均为演示虚构的示意案例，不含实测实验数据。

## 示例 1：视觉与多模态（CVPR 顶会风格）

> 用 `paper-architecture-figure` Skill，按视觉与多模态（`cv`）方向画一张顶会论文方法图，输出 SVG、PNG 和可编辑 PPTX：
>
> 输入街景图像经冻结 Patch Embed 与三级多尺度骨干（Stage 1/2/3，分辨率逐级减半、通道逐级翻倍）提取特征，接梯形 FPN 检测头输出多目标检测框；核心模块为自适应 Token 路由器（Linear–GELU–Linear–σ 生成 4×4 重要性打分矩阵，Top-k 保留 ρ=0.5 走完整 FFN、跳过 Token 走轻量 Adapter 再残差融合），上方汇总检测损失与预算损失。

## 示例 2：大模型与智能体（NeurIPS / ICLR / ACL 风格）

> 用 `paper-architecture-figure` Skill，按大模型与智能体（`llm`）方向画一张方法图，输出 SVG、PNG 和可编辑 PPTX：
>
> 上半区为离线图记忆构建（日志抽取三元组与嵌入向量、构建带权图结构记忆并做 Top-k 演化更新）；下半区为在线推理校验闭环（查询编码 + 稠密与 PPR 混合图检索 + 多轮 Thought/Action 工具轨迹 + NLI 忠实度校验，通过则输出带引用答案并异步写回记忆，冲突则走底部虚线回路重检）。

## 示例 3：机器学习方法（ICLR / ICML 风格）

> 用 `paper-architecture-figure` Skill，按机器学习方法（`ml`）方向画一张方法图，输出 SVG、PNG 和可编辑 PPTX：
>
> 左侧为局部 1-hop 与全局扩散双视图图编码器及跨视图滤波器，经门控融合输入中间的低秩子空间 E-M 分解与潜空间原型拉推几何；右侧上下对比单视图 Baseline 损失与本文联合紧凑性+一致性 KL 损失，并附分布直方图对照。

## 示例 4：系统（OSDI / ASPLOS 风格）

> 用 `paper-architecture-figure` Skill，按系统（`sys`）方向画一张架构图，输出 SVG、PNG 和可编辑 PPTX：
>
> 左侧数据面展示 Prefill/Decode 批次、GPU 并发车道、连续虚拟 KV 块经页表映射至非连续 GPU HBM 物理页，下方以 PCIe/CXL 虚线边界分隔 Host DRAM 前缀缓存与异步 DMA/NVMe 冷存储；右侧控制面包含同步负载均衡调度器与异步 HBM 水位/预取调优器；底部附静态分页与本方案的执行时间轴对照。

## 示例 5：生物医药（Nature 系列顶刊风格）

> 用 `paper-architecture-figure` Skill，按生物医药（`bio`）方向画一张 Nature 多面板（`a / b / c`）机制示意图，输出 SVG、PNG 和可编辑 PPTX：
>
> （a）修饰成熟 mRNA 结构元件与四组分靶向 LNP 组装横截面；（b）受体介导的网格蛋白内吞、V-ATPase 泵入 H⁺ 酸化及 H_II 非双层相内体逃逸（胞质释放、不入核）；（c）80S 核糖体翻译多肽链与蛋白折叠及下游表征。纯矢量绘制，右下角注明概念示意。

## 示例 6：材料与化学（Nature 材料/能源顶刊风格）

> 用 `paper-architecture-figure` Skill，按材料与化学（`mat`）方向画一张 Nature 三栏演化对比（`a → b → c`）机制图，输出 SVG、PNG 和可编辑 PPTX：
>
> 对比充电锂沉积过程中的（a）传统液态电解质枝晶与阴离子极化、（b）常规复合电解质曲折路径、（c）有序开放金属位点 MOF 固态电解质（MO₆ 配位八面体 + 苯环配体 + OMS 锚定 TFSI⁻ 阻断迁移，直通孔道实现高速均匀 Li⁺ 沉积），附统一物种图例与概念示意说明。
