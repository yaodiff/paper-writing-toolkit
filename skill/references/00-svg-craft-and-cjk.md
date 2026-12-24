# 通用原生 SVG 工程规范、学术排版与 PPTX 保真准则

本规范适用于全部 6 大研究方向，确保输出的 SVG 具备**真实顶会/顶刊论文的视觉密度与质感**，同时在 Illustrator / Figma / Inkscape / PowerPoint / WPS 中 **100% 矢量可编辑**。

## 1. 学术论文图视觉底线（区别于产品流程图）

1. **去掉「幻灯片包装」**：不要在画布顶部放带副标题的大横幅或右上角「XX 风格」标签；真实论文图的图题在正文 `\caption` 里，图内只放简洁的子图标题 `(a) ... / (b) ...`（计算机）或加粗小写面板字母 `a / b / c`（生物/材料）。
2. **用具体内容替代空壳方框**：
   - 网络层用**竖条**（`rotate(-90)` 居中竖排标签）并随阶段体现分辨率/通道变化（高度递减、宽度递增）；
   - 编解码器与检测/预测头用**梯形**（`<polygon>`）；
   - 特征与打分用**真实热力格、具体数值矩阵、彩色张量条、迷你分布柱图、图节点或内存页槽**；
   - 整体架构配**核心创新模块局部放大**（虚线锥形引线，注意置于底层且与 `(a)` 小标题留足 `≥ 20px` 间距）；
   - 必须有**紧凑图例**（区分数据流、损失/控制虚线、冻结 ❄ / 可训练 🔥、或物种/离子图标）。
3. **紧凑均衡，消灭空洞**：
   - 推荐宽幅画布 `1480×740` 或 `1480×760`（16:8 论文跨栏黄金比例）；
   - 若上方主链右侧出现空白，用总损失公式框（如 `L = L_det + λ L_budget`）或异步控制模块自然收口；
   - 局部放大区下方如有余白，嵌入核心残差/更新公式条收紧底部；
   - 图例最后一行距外框底边保持 `≥ 16px` 留白。

## 2. 学科字体栈与数学/化学排版

1. **计算机 4 方向（CV / LLM / ML / Systems）——学术衬线字体**：
   ```xml
   font-family="'Times New Roman','Liberation Serif','STIX Two Text',serif"
   ```
   （中英混排时在 `serif` 前追加 `'Noto Sans CJK SC'`）。
   - 变量/符号（`x, z, s, ρ, λ, L, G`）用 `<tspan font-style="italic">`；
   - 避免生僻数学字符（如 U+2112 `ℒ` 在部分精简环境会回退成无衬线字体），损失函数优先使用**斜体 `L`** 配下标（`<tspan font-style="italic">L</tspan><tspan baseline-shift="sub" font-size="70%">det</tspan>`）。
2. **生物医药与材料化学（Bio / Mat）——Nature 简洁无衬线字体**：
   ```xml
   font-family="'Arial','Liberation Sans','Helvetica Neue',sans-serif"
   ```
   （中英混排时追加 `'Noto Sans CJK SC'`）；面板字母 `a / b / c` 使用 `20–22px Bold`。
3. **字号阶梯与防溢出预算**：
   - 子图标题 `(a)/(b)/(c)`：`17–19.5px Bold`；面板内模块标题：`15–16.5px Bold`；正文与公式：`12.5–15px`；次级注释：`11.5–12.5px`（尽量不低于 `11px`）。
   - 宽度预算：中文 `≈ 1.04×fs`，大写英文字母 `≈ 0.70×fs`，小写/数字 `≈ 0.56×fs`；卡片内边距左右各留 `≥ 12px`。
   - **上下标硬规则**：统一使用 `<tspan baseline-shift="sub/super" font-size="70%">`；含下标的行与下一行之间额外多留 `≥ 5–6px` 行距；不要在 SVG 中直接手写原始 LaTeX（如 `L_{det}`、`Li^+`）或容易缺字的 Unicode 上下标字符。

## 3. PPTX 100% 原生可编辑保真规范

1. **禁止依赖 `<clipPath>` 裁切越界元素**：PowerPoint DrawingML 无法直接复现 SVG `<clipPath>`。画缩略图、街景、电极剖面时，所有坐标必须严格位于矩形框内部。
2. **变换与竖排文字**：`svg_to_pptx.py` 完整支持嵌套 `<g transform="translate(...) scale(...) rotate(...)">`。画竖排模块条时，标准写法为：
   ```xml
   <rect x="X" y="Y" width="W" height="H" rx="5" .../>
   <text x="X + W/2 + fs*0.34" y="Y + H/2" font-size="fs" text-anchor="middle" transform="rotate(-90 X+W/2+fs*0.34 Y+H/2)">Self-Attn</text>
   ```
   该写法在浏览器渲染与 PPTX 中心旋转文本框中均严格居中。
3. **文字颜色只写一处**：CSS class 的 `fill` 优先级高于同元素 `fill="..."` 属性；局部变色请用内联 `style="fill:..."` 或 `<tspan fill="...">`。

## 4. 防遮挡与走线纪律

1. **禁止白底浮签盖在线上**：连线标注文字直接放在箭头上方或旁侧空白区（距线 `≥ 8px`），不要用不透明白底矩形盖住连线。
2. **双线隔离**：并行或反向信号线（如请求/策略、写/读、预取/淘汰）须分配在不同坐标轨道（间距 `≥ 14px`），避免同向重合。
3. **语义分组**：按 `panel-a-...`、`panel-b-...`、`legend` 划分 `<g id="...">`，禁止 `<image>` 嵌入。
4. **强制四步门禁**：`audit_svg.py`（0 error）→ `render_svg.py --scale 2` → `svg_to_pptx.py` → `inspect_pptx.py`（`images=0`、颜色全匹配），再放大目检 PNG。
