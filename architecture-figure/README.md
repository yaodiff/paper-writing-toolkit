# Paper Architecture Figure

给 AI 助手一段文字、论文方法段、代码仓库或可选参考图，直接画出**放进真实顶会 / 顶刊论文里不突兀**的方法架构图和机制图。一次输出三份：

- **SVG**：原生矢量源文件，无位图嵌入，可用 Illustrator、Figma、Inkscape 自由编辑
- **PPTX**：100% 原生可编辑元素（保留衬线/无衬线字体、竖排文字居中旋转、数学/化学上下标、每个图形与连接线），零图片嵌入
- **PNG**：2 倍高清预览

不需要文生图 API，也不需要付费绘图软件。

画细胞机制或器官芯片时，可从[生物零件总览与示例](../examples/bio/)选取 SVG 零件，按图中位置、尺寸和配色组合。

## 六方向成品预览

| 视觉与多模态（CVPR 风格） | 大模型与智能体（NeurIPS / ICLR / ACL 风格） |
|---|---|
| ![视觉与多模态示例](../examples/01_cv_change_detection.png) | ![大模型与智能体示例](../examples/02_llm_agent_memory.png) |

| 机器学习方法（ICLR / ICML 风格） | 系统（OSDI / ASPLOS 风格） |
|---|---|
| ![机器学习方法示例](../examples/03_ml_lossfree_moe.png) | ![系统示例](../examples/04_sys_kv_eviction.png) |

| 生物医药（Nature 系列风格） | 材料与化学（Nature 系列风格） |
|---|---|
| ![生物医药示例](../examples/05_bio_lnp_mrna.png) | ![材料与化学示例](../examples/06_mat_mof_electrolyte.png) |

完整 SVG、PNG、PPTX 成品见 [`examples/`](../examples/)。

> **示意声明**：前四张计算机方向示例（双时相遥感变化检测、图记忆自校验智能体、无辅助损失动态偏置 MoE 路由、前缀感知分页 KV-Cache 驱逐与调度）为新版 Skill 生成，图中全部小数字均为用于演示计算过程的虚构玩具数据（经脚本验算，非真实实验结果）；生物医药与材料化学两张保留之前的 Nature 机制概念示意画风，不含实测实验数据。

## 六个方向怎么画

配色、构图与原语规律总结自近两年 31 篇顶会与开放获取顶刊论文，逐篇出处见 [`skill/PAPERS.md`](../skill/PAPERS.md)。仓库中不包含任何论文原图。

| 方向 | 参考来源 | 核心画法与原语 |
|---|---|---|
| 视觉与多模态 | CVPR | 学术衬线体、纯白开放总览 + 细框数值拆解；矢量双时相输入、逐级递减 3D 孪生编码器、叠层热力特征图、内置 `7×7` 空洞采样图案与 `G1/G2/G3` 特征栈、`4×` 上采样梯形、概率热图色条与掩膜，下带演示差分/空洞/Sigmoid 小数字演算 |
| 大模型与智能体 | NeurIPS / ICLR / ACL | 学术衬线体；上带离线 Open-IE 与带权图记忆（含衰减与修剪边）衔接在线查询编码、混合打分、Reasoning Agent 轨迹与 NLI 校验闭环（异步写回 + 冲突虚线回路），下带展开 `cos + PPR` 精确打分表与多步轨迹/门控演算 |
| 机器学习方法 | ICLR / ICML / NeurIPS | 学术衬线体；上带 3D 输入矩阵、梯形门控 `W_g`、动态偏置路由器内柱条与 Top-k 线、含双层瓶颈的 3D 专家池与无偏旁路/异步更新弧线，下带分三块演示单 token 路由重归一化、批次负载符号步长更新与梯度隔离示意 |
| 系统 | OSDI / ASPLOS | 学术衬线体；上带多租户逻辑块、零拷贝逻辑-物理页表、3D GPU HBM 槽位与 85% 水位线、三阶段异步驱逐控制器及跨 PCIe 3D Host DRAM 池，下带展开累计注意力打分三区保留演算与定性 Compute–DMA 重叠流水线 |
| 生物医药 | Nature 系列开放获取 | 保留之前画风：无衬线开放 `a/b/c` 多面板；手绘成熟 mRNA 表达盒、四组分 LNP、磷脂双分子层、V-ATPase 内体逃逸与 80S 核糖体 |
| 材料与化学 | Nature 系列开放获取 | 保留之前画风：无衬线三栏演化对比 `a → b → c`；金属电极剖面、3D 渐变离子球、周期性配位八面体与苯环有机配体、物种图例 |

## 安装

从仓库根目录把 [`skill/`](../skill/) 复制到所用工具的 Skill 目录。

```bash
git clone https://github.com/yaodiff/paper-writing-toolkit.git
cd paper-writing-toolkit

# Claude Code
mkdir -p ~/.claude/skills && cp -r skill ~/.claude/skills/paper-architecture-figure

# Codex 等读取 ~/.agents/skills 的工具
mkdir -p ~/.agents/skills && cp -r skill ~/.agents/skills/paper-architecture-figure
```

想一次装齐仓库里的 5 个 Skill，见[首页的安装说明](../README.md#安装-skill)。

需要 Python 3.8+，全部脚本只用标准库。导出 PNG 需要系统装有 Chrome / Chromium、`rsvg-convert` 或 Inkscape 之一。

## 使用

```text
用 paper-architecture-figure，按视觉与多模态方向，把下面这段方法画成顶会论文架构图，
输出 SVG、PNG 和可编辑 PPTX：
（贴你的方法段）
```

也可以附带一张参考图，让 Skill **只学宏观版式与配色、绝不照抄内容，也不继承套框和底部图例条**：

```text
用 paper-architecture-figure，参考这张图的版式和配色（只学布局与色板，不照抄内容），
把下面这段方法画成论文架构图，输出 SVG、PNG 和可编辑 PPTX：
（附参考图 + 贴你的方法段）
```

六个方向的完整示例提示词见 [`skill/examples/QUICKSTART.md`](../skill/examples/QUICKSTART.md)。

也可以单独将任意纯矢量 SVG 转为原生可编辑 PPTX（支持仿射变换、衬线/无衬线字体与竖排旋转文字）：

```bash
python3 skill/scripts/svg_to_pptx.py input.svg output.pptx
python3 skill/scripts/inspect_pptx.py output.pptx --svg input.svg
```

## 已知限制

- 新替换的四张计算机方向示例（`01`–`04`）均已通过 `audit_svg.py` 与 `inspect_pptx.py --svg` 自动化校验（零错误、零位图嵌入、字体与逐字配色匹配），并用 LibreOffice Impress 渲染后逐张看过版式；**尚未在真实 Microsoft PowerPoint 和 WPS 中打开验证**，不同系统字体微差可能导致极轻微换行变化。
- 生物医药（`05`）与材料化学（`06`）两张示例仍沿用之前的 Nature 机制图画风，未在本次同步重画。
- `audit_svg.py` 可拦截绝大多数文字溢出、重叠、遮挡、上下标碰撞和连线冲突，但不能替代人眼放大审图。
- 科学内容由 AI 协助绘制，投稿前请自行核对所有数学符号、维度、分子原子数、生物元件与电化学方向。
- 各会议与期刊对 AI 辅助制图的披露政策不同，投稿前请查阅目标出版方规定。

## License

[MIT](LICENSE)
