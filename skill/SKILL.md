---
name: paper-architecture-figure
description: 从一段文字、论文方法段或代码仓库直接生成可放进真实顶会/顶刊论文的原生可编辑矢量 SVG 方法架构图与机制图，并默认同步输出 2x 高清 PNG 与原生可编辑 PPTX（零图片嵌入，每个文本框、图形、曲线、箭头均可直接在 PPT 中选中修改）。按 6 大研究方向（视觉与多模态、大模型与智能体、机器学习方法、系统、生物医药、材料与化学）匹配真实论文实测取样的画风、构图骨架、领域实体原语与字体规范。
---

# Paper Architecture Figure Skill（顶会/顶刊论文方法图与机制图技能）

本 Skill 以**原生矢量 SVG 作为唯一源文件**（零文生图 API、零位图嵌入、零第三方版权素材），默认同步产出 **2x 高清 PNG** 和 **100% 原生可编辑 PPTX**，目标是画出**放进真实顶会/顶刊论文里不突兀**的学术图，而不是只有圆角方框加长句的「产品流程图」。

## 一、核心画风红线（开工前必读）

1. **禁止产品流程图风**：
   - **禁止**在图顶画 PPT 封面式大标题横幅、右上角「XX 顶会风格」胶囊、或底部「色板源自 XX 论文」角标（真实论文标题在 LaTeX `\caption` 里，图内只用 `(a) / (b) / (c)` 子图标题或 Nature 粗体小写 `a / b / c`）。
   - **禁止**空壳圆角方框 + 长段解释文字：每个模块内部必须有**具体、真实、可核对的科学或计算原语**（如真实感输入/输出场景、特征热力格、具体打分矩阵、递减分辨率竖条层、梯形编解码头、向量条、带权图节点、页表映射格、磷脂双分子层、核糖体、3D 渐变离子球、周期性配位多面体等）。
2. **按领域匹配真实版式与字体，禁止六个方向套同一张版式**：
   - **计算机四大方向（`cv` / `llm` / `ml` / `sys`）**：使用学术**衬线字体** `'Times New Roman', 'Liberation Serif', 'STIX Two Text', serif`（中文混排后接 `'Noto Sans CJK SC'`）；数学变量用斜体（`<tspan font-style="italic">`），上下标用 `<tspan baseline-shift="sub/super" font-size="70%">`；优先用紧凑的学术英文/数学符号标签（中文请求时可做中英混排，但仍须保留数学符号、维度与损失公式）。
   - **生物医药与材料化学（`bio` / `mat`）**：遵循 *Nature* 系列期刊风格，使用简洁**无衬线字体** `'Arial', 'Liberation Sans', 'Helvetica Neue', sans-serif`（中文混排后接 `'Noto Sans CJK SC'`）；白底开放画布、左上角加粗小写面板字母 `a / b / c`，**严禁套用计算机虚线模块框**，必须手绘真实生物结构或物理/化学剖面与晶体骨架。
3. **符号、数字与科学关系前后一致**：
   - 图中所有维度、采样率、分数矩阵与掩膜格（如 `16 tokens → 8 kept, ρ=0.5`）、损失项、索引映射与图例必须严格前后一致。
   - 示例方法与示意数字须在伴随说明中写明「示例/示意」；生物和材料图须在右下角保留克制的示意声明（`Illustrative schematic (no experimental data)` 或「概念示意图 · 不含实测实验数据」），且**生物与材料科学机理必须准确**（例如成熟 mRNA 不含 DNA 启动子；电化学充放电离子迁移方向与原子数必须严格正确）。
4. **100% PPTX 原生可编辑保真约束**：
   - **严禁依赖 `<clipPath>` 裁切超出边界的图形**：绘制缩略场景或剖面时，所有坐标须精确落在边界内，确保 SVG 与转换后的 PPTX 视觉一致。
   - `svg_to_pptx.py` 完整支持 2D 仿射变换（`translate`/`scale`/`rotate`）、衬线/无衬线/等宽字体映射与竖排文字中心旋转对齐。

## 二、触发与方向路由（第一步必须先定方向）

根据用户方法描述或代码仓库判断所属研究方向，并**必读** `references/00-svg-craft-and-cjk.md` + 对应方向手册：

| 方向 ID | 适用题材与关键词 | 对应规范文件 | 参考来源（详见 `PAPERS.md`） |
|---|---|---|---|
| `cv` | 视觉与多模态：多尺度骨干、Patch/Token 网格、检测/分割/深度、扩散、图文对齐 | `references/01-cv-multimodal.md` | CVPR 2025–2026（5 篇） |
| `llm` | 大模型与智能体：离线索引与在线检索、图记忆、多轮 Trajectory、工具调用、反思校验 | `references/02-llm-agents.md` | NeurIPS / ICLR / ACL 2024–2026（5 篇） |
| `ml` | 机器学习方法：双支路/子空间分解、对比拉推微图、Baseline vs Ours 公式与分布对照 | `references/03-ml-methods.md` | ICLR / ICML / NeurIPS 2024–2026（5 篇） |
| `sys` | 系统：数据面与控制面分离、虚拟/物理页表映射、分级存储边界、并发车道与时间轴对比 | `references/04-systems.md` | OSDI / ASPLOS 2025–2026（5 篇） |
| `bio` | 生物医药：开放多面板 `a/b/c`、基因表达盒、脂质纳米颗粒、双分子层、内吞逃逸、核糖体翻译 | `references/05-biomedical.md` | Nature Biotech / Methods / NCB 2025–2026 OA（6 篇） |
| `mat` | 材料与化学：三栏机理演化或宏微观放大、电极剖面、3D 渐变离子球、配位多面体与有机配体 | `references/06-materials-chemistry.md` | Nature Energy / Materials / Comm 2026 OA（5 篇） |

## 三、标准五步工作流

### Step 1：语义提炼与实体原语规划
- 先明确这张图要让读者一眼看懂的**核心创新机制**（1 个主结构 + 1 个核心模块局部放大或机理对比）。
- 为每个模块指派**具体视觉原语**（不要用普通文字框凑数）：例如输入画什么具象图/样本/结构、中间画什么张量/矩阵/页表/分子、输出画什么预测/分布/产物、损失或指标放在哪里收口。

### Step 2：加载通用规范与方向手册
- 必读 `references/00-svg-craft-and-cjk.md` + 对应 `references/0X-*.md`。
- 严格采用对应方向从真实论文取样的低饱和浅底与对应深色描边，纯白画布 `#FFFFFF`，全图主色系控制在 3–5 组。

### Step 3：用脚本或手写生成原生可编辑 SVG
- 复杂图（网格、双分子层、周期晶格、页表、场景）推荐写轻量 Python 脚本生成干净 SVG，便于精确对齐坐标与反复微调。
- 严格使用语义 `<g id="...">` 分组（如 `panel-a-...`、`panel-b-...`、`legend`），严禁 `<image>` 与 `<clipPath>` 裁切依赖。
- 排版紧凑：避免右上角或局部放大区下方出现大块空洞；放大引线不得贴近小标题；图例底边距边框 `≥ 16px`；箭头分支标签距方框 `≥ 10px`。

### Step 4：强制静态审计、2x 渲染与原生 PPTX 校验（不可跳过）
每次生成或修改 SVG 后，必须立即执行以下四步并全部通过：
```bash
python3 <skill_dir>/scripts/audit_svg.py output.svg
python3 <skill_dir>/scripts/render_svg.py output.svg output.png --scale 2
python3 <skill_dir>/scripts/svg_to_pptx.py output.svg output.pptx
python3 <skill_dir>/scripts/inspect_pptx.py output.pptx
```
- 硬性退出条件：`audit_svg.py` 返回码 `0`（`errors=0`）且 `inspect_pptx.py` 返回码 `0`（`images=0`，`colors` 逐字全匹配）。

### Step 5：放大视觉目检与闭环修正（不可跳过）
必须打开 `output.png` 放大逐区检查：
1. **构图与密度**：是否真的像目标顶会/顶刊的方法图（而非产品流程图）？有无大块空白、贴边、文字压线或溢出？
2. **连线与层次**：每条箭头起止是否准确指向具体模块/存储/离子？有无两条连线重合、箭头穿字、放大虚线压到子图标题？
3. **字体与符号**：上下标是否清晰无碰撞？数学符号、维度、数字、图例项是否前后一致？竖排文字是否居中？
4. **科学严谨性**：生物/材料图的膜结构、细胞器位置、分子原子数、电化学迁移方向是否准确？是否附带克制的示意声明？
5. 发现任何瑕疵立即修改 SVG 并重跑 Step 4，确认无误后交付 `.svg`、`.png`、`.pptx` 三件套。
