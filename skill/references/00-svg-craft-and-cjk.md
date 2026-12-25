# 通用 SVG 工程规范、顶会比例与 PPTX 保真准则

适用于全部 6 大方向及参考图风格迁移模式（只列工程细节，核心原则见 `SKILL.md`）。

## 1. 顶会画布比例、字号与字体栈

- **画布与字号（按双栏 `504 pt` 反推，靠去重和紧凑构图放大字，不靠删细节）**：
  - 默认宽 **`1280–1340px`**，高 `660–760px`；避免 `1460px+` 过宽画布稀释阅读字号。
  - 字号阶梯：面板标题 `18–20px Bold`、核心模块名 `15.5–17px Bold`、常规标签/公式/格内数字 `14.5–16px Regular`、次级短注/刻度 `13.5–14px Regular`（浅灰 `#526071`）。目标双栏中位字号 `≥ 5.2pt`、最小 `≥ 4.8pt`。
  - **去冗余不删内容**：合并重复维度标、删掉解释性长句与底部通栏图例条（改在模块或箭线旁就近内嵌短标），但**保留真实层名、维度、采样率、关键公式与格内算术**。
- **字体栈与排印（SVG 与 PPTX 严格一致）**：
  - **默认全英衬线**：`'Times New Roman','Liberation Serif',Times,serif`；用户明确要中文时加 `'Noto Serif CJK SC','Songti SC','SimSun'`（严禁混入黑体/`Noto Sans CJK`）。
  - **机理型无衬线（`bio`/`mat`）**：`'Arial','Liberation Sans','Noto Sans CJK SC','PingFang SC','Microsoft YaHei',sans-serif`。
  - 粗体占比 `≤ 30%`；数学变量 `<tspan font-style="italic">`，上下标统一 `<tspan baseline-shift="sub/super" font-size="70%">`（含下标行留 `≥ 22px` 基线行距防碰撞）。宽度估算：中文 `≈1.04×fs`，大写 `≈0.68×fs`，小写/数字 `≈0.54×fs`。

## 2. 顶会结构与引线原语

- **纯白细框 + 细虚线引线（替代大底板与大楔形）**：
  - 总览 `(a)` 直接画在纯白开放画布上；需要分组的并行模块（如多尺度分支、预测头）可用极简细虚线框（`stroke-width="1.2–1.3"`, `stroke-dasharray="5 3"`, 白底 `#FFFFFF`）。
  - 下方局部放大区用**纯白底圆角细框**（`fill="#FFFFFF"`, `stroke="#94A3B8"`, `stroke-width="1.2"`），与总览之间用**细虚线引线**（`stroke-width="1.15"`, `stroke-dasharray="4 3"`）经由开放留白走廊相连，**引线绝不横跨其他模块或文字**；不要使用大面积有色底板和宽大投影楔形。
- **实体细节与曲线**：编码/投影用多级递减 3D 层片（`iso_cube` / `stacked_layers`）或梯形（`trapezoid`）；特征张量画带空间热力格的叠层块；卷积/注意力画真实采样格；分支汇入、旁路与反馈用平滑贝塞尔弧线（`curve_arrow` / `smooth_curve_path`），拒绝清一色直角折线。

## 3. Compute-Then-Draw 与机制纯净度

- 玩具输入写入 `draw.py` 常量，所有中间值与输出由 Python 算出并 `assert` 校验打印 `[MATH OK]`；跨面板数据同源一致。
- **严禁实验化包装**：不放加速比徽章（`1.30× Speedup`）、信噪比增益（`SNR 1.78×→5.35×`）、仿真收敛折线或 `✓/×` 优劣清单；基线对照只画定性机制示意并标 `schematic`。

## 4. PPTX 100% 原生保真与走线纪律

1. **禁 `<image>`、禁 `<clipPath>`、禁 `<text>` 内 Emoji**：真实感场景、热力图、色条（`linearGradient`）、小图标一律用原生矢量路径，所有坐标严格落在框内。
2. **文字色单源 & 竖排居中**：局部变色用 `style="fill:..."` 或 `<tspan fill="...">`；竖排文字 `transform="rotate(-90 cx cy)"` 且 `cx = X + W/2 + fs*0.34`。
3. **无遮挡走线**：禁白底浮签盖箭线/小图；并行轨间距 `≥ 14px`；用 `<g id="...">` 语义分组。
