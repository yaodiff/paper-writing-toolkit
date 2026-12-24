# 大模型与智能体（LLM & Agents）顶会画法规范

> 适用题材：长期/图结构记忆 RAG、多步规划与工具调用 Agent、轨迹反思与自校验（Self-Verification）、离线索引 + 在线推理双阶段框架。
> 参考论文（详见 `PAPERS.md`）：NeurIPS 2024（HippoRAG）、NeurIPS 2025（A-MEM）、ACL 2025（Evaluation Agent）、ICLR 2026（CP-Agent、Hindsight Relabeling）。

## 1. 真实 NeurIPS / ICLR / ACL 视觉语法（勿套 CV 版式）

1. **上下双阶段分带（离线构建 vs. 在线推理验证闭环）**：
   - **上带 `(a) Offline Indexing & Memory Evolution`**：具体文档片段样例（带真实语义短句，而非空标题）→ 步骤圆标 `1` LLM Note & Open-IE 抽取（展示结构化四元组 `Note m_i = (c_i, t_i, K_i, e_i)`、三元组示例与彩色向量条 `e_i ∈ ℝ^d`）→ 步骤 `2` **带权图结构记忆 `G=(V,E)`**（具体节点圆 `m_1..m_6` + 带实数权重如 `0.86 / 0.91` 的边 + 节点语义短标签）→ 步骤 `3` 异步记忆演化（Top-k 邻域更新与剪枝公式 `G^(t+1) ← Evolve(...)`）。
   - **下带 `(b) Online Retrieval, Agent & Verifier`**：具体用户提问卡片 `q` + 梯形 `Query Encoder + NER` + 向量条 `e_q` → 步骤 `4` 混合图检索（嵌入打分公式 `s(q,m_i) = α·cos + (1-α)·PPR` + **Top-3 实数得分条形排序**如 `0.91 / 0.84 / 0.76`）→ 步骤 `5` **多轮 Agent Trajectory 卡片**（具体 `Thought 1` / `Action` / `Draft Ans` + 工具胶囊 `GraphSearch / LogQuery / CodeCalc` + 策略式 `π_θ`）→ 步骤 `6` **忠实度校验器**（`✓ Pass` 输出带引用答案 `[m1][m2,m5]` 并异步写回上带记忆演化；`× Conflict` 沿底部红色虚线回路触发 `Reflect & Re-query`）。
2. **跨带数据流清晰分工**：
   - 上带图记忆 `G` 向下带混合检索的只读路径（实线紫箭 `Read Episodic Graph G`）与右下带结果向上带记忆演化的异步回写路径（虚线紫箭 `Async Episode Write`）分置左右两端，绝不交叉或压过子图标签。
3. **底部通栏紧凑图例**：色块区分 Context/Query、LLM Planner、Episodic Memory、Verified Output、Verifier，线条区分 Forward flow、Memory update、Re-query。

## 2. 真实论文实测色板

| 语义角色 | 浅底 Fill | 描边 / 强调 | 用途 |
|---|---|---|---|
| 上下文 / 文档 / 用户查询 | `#FFFCE2` | `#B5851E` | 输入文档卡片、Query 气泡 |
| LLM 推理 / 编码 / 轨迹 | `#DAE6FC` / `#F3F7FE` | `#3B62A8` | Open-IE、Query Encoder、Agent Trajectory |
| 图结构记忆 / 长期缓存 | `#EAE0F4` / `#F5F2FB` | `#6B3FA0` | Episodic Graph、PPR 检索、Memory Evolution |
| 工具执行 / 校验通过输出 | `#E1F0D9` | `#3A7C22` | Tool 胶囊、Pass 徽章、Grounded Answer |
| 反思校验 / 冲突重检 | `#FCE5D4` / `#FBE2E2` | `#C25E24` / `#B33030` | Verifier 容器、Conflict 卡片、Re-query 虚线回环 |

## 3. 字体与排版

- 衬线字体：`'Times New Roman', 'Liberation Serif', 'STIX Two Text', serif`；
- 图节点短标签放在无边穿过的方位（上方或外侧）；含下标的公式/文本行下方额外多留 `≥ 5px` 行距。
