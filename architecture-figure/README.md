# Paper Architecture Figure

给 AI 助手一段文字、论文方法段或代码仓库，直接画出**能放进真实顶会 / 顶刊论文里不突兀**的方法架构图和机制图。一次输出三份：

- **SVG**：原生矢量源文件，无位图嵌入，可用 Illustrator、Figma、Inkscape 自由编辑
- **PPTX**：100% 原生可编辑元素（保留衬线/无衬线字体、竖排文字居中旋转、数学/化学上下标、每个图形与连接线），零图片嵌入
- **PNG**：2 倍高清预览

不需要文生图 API，也不需要付费绘图软件。

## 新版六方向成品预览

| 视觉与多模态（CVPR 风格） | 大模型与智能体（NeurIPS / ICLR / ACL 风格） |
|---|---|
| ![视觉与多模态示例](../examples/01_cv_sparse_det.png) | ![大模型与智能体示例](../examples/02_llm_agent_memory.png) |

| 机器学习方法（ICLR / ICML 风格） | 系统（OSDI / ASPLOS 风格） |
|---|---|
| ![机器学习方法示例](../examples/03_ml_spectral_gating.png) | ![系统示例](../examples/04_sys_kv_scheduler.png) |

| 生物医药（Nature 系列风格） | 材料与化学（Nature 系列风格） |
|---|---|
| ![生物医药示例](../examples/05_bio_lnp_mrna.png) | ![材料与化学示例](../examples/06_mat_mof_electrolyte.png) |

完整 SVG、PNG、PPTX 成品见 [`examples/`](../examples/)。

> **示意声明**：示例图中的方法名、框架结构与数字（`RouteDet`、`MemVerify-Agent`、`SpecAlign`、`FlexKV` 等）均为演示虚构；生物医药与材料化学两张为机制概念示意图，不含实测实验数据。

## 六个方向怎么画

配色、构图与原语规律总结自近两年 31 篇顶会与开放获取顶刊论文，逐篇出处见 [`skill/PAPERS.md`](../skill/PAPERS.md)。仓库中不包含任何论文原图。

| 方向 | 参考来源 | 核心画法与原语 |
|---|---|---|
| 视觉与多模态 | CVPR | 学术衬线体；真实感输入输出、分辨率递减竖条层、梯形检测头、特征热力格与具体打分矩阵、局部放大区与总损失收口 |
| 大模型与智能体 | NeurIPS / ICLR / ACL | 学术衬线体；上带离线图记忆构建（带权节点与嵌入条）+ 下带在线混合检索、多轮 Trajectory 与校验重检回环 |
| 机器学习方法 | ICLR / ICML / NeurIPS | 学术衬线体；双视图编码与 3D 层片、低秩子空间与潜空间拉推散点、右侧上下对比 Baseline 与 Ours 公式及分布柱图 |
| 系统 | OSDI / ASPLOS | 学术衬线体；左数据面（GPU 车道、虚拟-物理页表、PCIe 存储边界）+ 右控制面异步调度 + 底部执行时间轴对比 |
| 生物医药 | Nature 系列开放获取 | 无衬线开放 `a/b/c` 多面板；手绘成熟 mRNA 表达盒、四组分 LNP、磷脂双分子层、V-ATPase 内体逃逸与 80S 核糖体 |
| 材料与化学 | Nature 系列开放获取 | 无衬线三栏演化对比 `a → b → c`；金属电极剖面、3D 渐变离子球、周期性配位八面体与苯环有机配体、物种图例 |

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

需要 Python 3.8+，全部脚本只用标准库。导出 PNG 需要系统装有 Chrome / Chromium、`rsvg-convert` 或 Inkscape 之一。

## 使用

```text
用 paper-architecture-figure，按视觉与多模态方向，把下面这段方法画成顶会论文架构图，
输出 SVG、PNG 和可编辑 PPTX：
（贴你的方法段）
```

六个方向的完整示例提示词见 [`skill/examples/QUICKSTART.md`](../skill/examples/QUICKSTART.md)。

也可以单独将任意纯矢量 SVG 转为原生可编辑 PPTX（支持仿射变换、衬线/无衬线字体与竖排旋转文字）：

```bash
python3 skill/scripts/svg_to_pptx.py input.svg output.pptx
python3 skill/scripts/inspect_pptx.py output.pptx --svg input.svg
```

## 已知限制

- 六张案例 PPTX 均已通过 LibreOffice Impress 渲染并与 PNG 逐张核对（字体、竖排文字、下标与缩略图尺寸一致），尚未在真实 Microsoft PowerPoint 和 WPS 中逐一打开；不同系统字体微差可能导致极轻微换行变化。
- `audit_svg.py` 可拦截绝大多数文字溢出、重叠、遮挡、上下标碰撞和连线冲突，但不能替代人眼放大审图。
- 科学内容由 AI 协助绘制，投稿前请自行核对所有数学符号、维度、分子原子数、生物元件与电化学方向。
- 各会议与期刊对 AI 辅助制图的披露政策不同，投稿前请查阅目标出版方规定。

## License

[MIT](LICENSE)
