# 图注 / 表注好坏对照（Caption Examples）

> 本文件提供 **10 组**对照，覆盖：结果折线图、误差棒、热力图、主结果表、消融表、
> 生物实验图、材料实验图、效率/系统图、机制示意图、多面板图。
> 每组先给中文解释（为什么好/坏、首句该结论还是描述、误差与 n、提升量分母），
> 再给英文示例。示例中的方法名、数据集名与数字均为**虚构**，仅演示写法；
> 真实投稿时所有统计数字必须替换为实测值，需要统计而暂无数据的位置保留
> `[填：...]` 占位，不得编造。
>
> 通用原则见 `../SKILL.md` 第 3、5 节；**目标会议/期刊模板优先于本文件的风格建议**。

---

## 目录

1. 结果折线图（首句结论 vs 描述）
2. 误差棒柱状图（误差含义与 n）
3. 热力图（色阶、范围、方向）
4. 主结果表（表注完整性与提升量分母）
5. 消融表（控制变量与变化口径）
6. 生物实验图（生物学重复 vs 技术重复）
7. 材料实验图（测试条件与归一化）
8. 系统/效率图（硬件与测量协议）
9. 机制示意图（描述式首句）
10. 多面板图（面板对应与统一口径）

---

## 1. 结果折线图：首句写结论还是描述

**场景**：不同训练步数下的验证准确率曲线，三条方法。

- 坏例问题：首句只描述图里有什么（"图中展示了三条曲线"），读者要自己找结论；且没有说明阴影是什么、n 是多少。
- 好例判断：这是**定量结果图**，可结论先行；本次样本中只有 6/65 篇图注首句直接给结论，因此这是可读性建议而非普遍惯例。结论必须有数据支撑；若差异不显著或趋势不稳定，改为限定性描述句。

**Bad（英文）**

> Figure 3. Curves of accuracy versus training steps for three methods. The x-axis is training steps and the y-axis is accuracy. There are three lines.

问题：无结论、无误差/重复说明、无轴单位与阴影含义。

**Good（英文，结论先行）**

> **Figure 3.** Our method converges faster and reaches a higher final validation accuracy than both baselines on the synthetic benchmark. Lines show the mean over `[填：n=__ independent seeds]`; shaded bands are `[填：±1 SD / 95% CI]` across seeds. The x-axis is training steps and the y-axis is accuracy (%). All methods use the same data split and training budget. `[填：若最终差异未做检验，改为：The final gap is descriptive and was not tested for significance.]`

**Good（英文，条件性描述首句——差异不显著时）**

> **Figure 3.** Validation accuracy over training steps for the three methods. The curves largely overlap after step 20k; the final difference is `[填：__ pp, 95% CI [__, __]]` and is not statistically significant (`[填：test, p=__]`).

---

## 2. 误差棒柱状图：误差含义与 n

**场景**：四种方法在某数据集上的 mAP 柱状图，每柱带误差棒。

- 坏例问题：只写"误差棒表示标准差"但不写 n、重复单元；或用 SEM 却不说明，让棒看起来更小。
- 好例要点：明确 SD/SEM/CI、n 与重复单元（种子/批次/样品）；显著性括号对应正确比较对。

**Bad（英文）**

> Figure 4. Comparison of mAP. Error bars show standard deviation. Our method is the best.

问题：无 n、无重复单元、无检验；"best"未说明是数值最高还是显著最优。

**Good（英文）**

> **Figure 4.** Our method achieves the highest mean mAP（IoU 0.5:0.95） (`[填：__ ± __]`, mean ± SD over `[填：n=__ independent random seeds]`; each seed uses the same split). Error bars are ±1 SD across seeds, not the standard error of the mean. The bracket marks the comparison against the strongest baseline; `[填：paired t-test, p=__ after Holm correction; * p<0.05, ** p<0.01]`. The absolute gain is `[填：__ pp]` and the relative gain is `[填：__%]` over `[填：baseline name]` (denominator: that baseline's mean).

中文提醒：若 n=1（单次运行），应写"single run; no uncertainty estimate"，**不要画误差棒或伪造 ±**。

---

## 3. 热力图：色阶、范围与方向

**场景**：混淆矩阵或注意力权重热力图。

- 坏例问题：不写色阶范围与方向；用彩虹色阶制造虚假梯度；不同子图色阶不一致导致不可比。
- 好例要点：注明数值含义、归一化方式（行/列/全局）、色阶范围、是否对称；多面板必须共用同一色标。

**Bad（英文）**

> Figure 5. Heatmap of the attention weights. Darker colors mean higher values.

问题：未说明归一化、范围、方向、是否共享色标。

**Good（英文）**

> **Figure 5.** Attention-weight matrices for the baseline (a) and our method (b) on the same sample. Each row is normalized to sum to 1 (row-normalized); color maps to weight in `[0, 1]` with a shared linear scale across (a) and (b), so colors are directly comparable. Diagonal blocks correspond to same-region attention. `[填：若为混淆矩阵：Rows are true labels and columns are predicted labels; values are recall per row (%).]`

中文提醒：若两面板各自自动缩放色阶，即使颜色相同数值也不同，必须统一色标或明确标注各自范围。

---

## 4. 主结果表：表注完整性与提升量分母

**场景**：多方法 × 三数据集主表（对应 `main_results.tex`）。

- 坏例问题：表注只写"加粗为最优"，不写误差口径、n、提升分母、显著性定义；提升百分比未说明相对谁。
- 好例要点：按 SKILL 第 3 节清单写全；提升同时给绝对差与相对%，分母写明"最强可比基线"。

**Bad（英文）**

> Table 1. Main results. Bold indicates the best result. Our method improves by 10%.

问题："10%"分母不明（相对哪个基线？相对还是百分点？）；无 mean±std、n、检验、数据集口径。

**Good（英文）**

> **Table 1.** Main results on Datasets A–C. **Bold** marks the best and *underlined* the second-best value within each dataset–metric column; ties are both bold. Values are mean ± SD over `[填：n=__ independent seeds]`. The second line in each cell reports the absolute difference in percentage points (pp) and the relative gain `100×(ours−baseline)/baseline` against the strongest comparable baseline in that column (`[填：baseline name]`); for lower-is-better metrics the reduction is shown as a negative change. `[填：Significance: paired t-test, Holm correction, * p<0.05; remove if not tested.]` "--" denotes not measured.

中文提醒：准确率 80.0%→82.0% 是 **+2.0 pp**，相对提升只有 **2.5%**；错误率 20%→18% 相对降低 **10%**。两个数字不能混用，分母必须写清。

---

## 5. 消融表：控制变量与变化口径

**场景**：去掉各组件后的性能表（对应 `ablation.tex`）。

- 坏例问题：变体同时改了多个因素；不写训练预算是否一致；变化量相对谁不清；完整模型无条件加粗。
- 好例要点：一次只改一个因素；注明相同种子/预算；变化相对完整模型；完整模型仅在真实最优单元格加粗。

**Bad（英文）**

> Table 2. Ablation study. Removing our module drops performance significantly.

问题：无具体数值、n、对照条件；"significantly"无检验支撑；未说明是否只改一个变量。

**Good（英文）**

> **Table 2.** Component ablation on Dataset A. Each variant removes or replaces exactly one component; all variants share the data split, training schedule, hyperparameters and `[填：n=__ seeds]`. Values are mean ± SD; the second line is the absolute change (pp) relative to the full model. `[填：paired t-test vs. full model with Holm correction; * p<0.05]`. The full model is bold only where it is the column maximum. Single-component ablations do not rule out interactions between components.

---

## 6. 生物实验图：生物学重复 vs 技术重复

**场景**：细胞活力或蛋白表达柱状图，带误差棒与散点。

- 坏例问题：把 3 个技术重复当成 n=9 的独立样本；不写细胞系/批次/对照组；误差类型不明。
- 好例要点：区分生物学重复（独立培养/动物/批次）与技术重复（同一样本多次测量）；报告 n 与统计单位；注明归一化基准与检验。

**Bad（英文）**

> Figure 6. Cell viability after treatment. Error bars show standard deviation of 9 replicates. *p<0.05.

问题：若 9 是同批细胞的 3 次技术重复×3 次测量，不能当作 9 个生物学重复；未写细胞系、剂量、对照与检验。

**Good（英文）**

> **Figure 6.** Cell viability of `[填：cell line]` after `[填：dose/time]` treatment, normalized to the vehicle control (100%). Bars show the mean of `[填：n=__ independent biological replicates (separate cultures/batches)]`; dots are individual biological replicates, and each replicate is the mean of `[填：__ technical wells]`. Error bars are ±SD across biological replicates. `[填：test, e.g. one-way ANOVA with Dunnett correction vs. control; p=__]`.

中文提醒：技术重复用于降低测量噪声，不能增加推断的样本量；图上散点应画在生物学重复层面。

---

## 7. 材料实验图：测试条件与归一化

**场景**：电池循环容量保持率或材料电导率曲线。

- 坏例问题：不写温度、电流密度、电压窗口、样品数；不同批次曲线混在一起不说明；只给"性能提升"无分母。
- 好例要点：注明完整测试条件、独立样品数、误差/离散、归一化基准（如相对首圈容量）。

**Bad（英文）**

> Figure 7. Cycling performance of our material. It shows much better stability than the control.

问题：无电流密度/温度/电压窗口/圈数/样品数；"much better"无量化与统计。

**Good（英文）**

> **Figure 7.** Capacity retention over `[填：__ cycles]` at `[填：current density, e.g. 1 C]` and `[填：temperature]` within `[填：voltage window]`. Retention is normalized to the first-cycle discharge capacity of each cell. Lines show the mean over `[填：n=__ independent cells/batches]`; shaded bands are `[填：±SD]`. `[填：报告第 __ 圈 retention 均值±SD 与相对对照组的绝对差/相对提升，分母为对照组均值]`.

中文提醒：材料性能对测试条件极敏感，条件不同的数字不能直接比较；跨论文对比必须确认条件一致或在表注中声明差异。

---

## 8. 系统/效率图：硬件与测量协议

**场景**：延迟-吞吐曲线或不同 batch size 下的加速比。

- 坏例问题：只写"加速 3×"，不写硬件、精度、batch、warm-up、测量次数；基线与本文测量条件不一致。
- 好例要点：注明硬件型号、软件栈、数值精度、batch size、warm-up 与计时迭代数、重复次数；加速比的分母明确。

**Bad（英文）**

> Figure 8. Our system is 3× faster than the baseline.

问题：无硬件/精度/负载条件；"3×"分母与测量方法不明。

**Good（英文）**

> **Figure 8.** Latency–throughput trade-off on `[填：hardware, e.g. GPU model]` with `[填：precision, e.g. FP16]`, batch sizes `[填：__]`, and `[填：workload]`. Each point is the median over `[填：n=__ timed runs after __ warm-up iterations]`; bars/shaded area show `[填：range or SD]`. At batch size `[填：__]`, our median latency is `[填：__ ms]` versus `[填：__ ms]` for the baseline measured under the same protocol, a speedup of `[填：__×]` (baseline latency / our latency).

中文提醒：加速比 = 基线耗时 / 本文耗时；若用吞吐表示，分母方向相反，必须写清公式。

---

## 9. 机制示意图：描述式首句

**场景**：方法流程图、架构图、反应机理示意（无实验数据）。

- 坏例问题：在示意图图注里写"本文方法显著提升了性能"——图本身没有数据，结论应在结果图/正文。
- 好例要点：首句描述图的组成与面板；注明"示意图，不含实验数据"；机制描述与正文术语一致。

**Bad（英文）**

> Figure 9. Our proposed framework achieves state-of-the-art performance.

问题：示意图不含结果数据，结论无依据且与图内容不符。

**Good（英文）**

> **Figure 9.** Overview of the proposed pipeline. (a) The encoder produces `[填：representation]` from the input; (b) the `[填：module]` performs `[填：operation]`; (c) the decoder outputs `[填：result]`. Arrows denote data flow; dashed arrows indicate optional paths. This is a conceptual schematic and contains no experimental data.

中文提醒：生物/材料机理图还需保证科学关系正确（如离子迁移方向、分子结构），并在图注声明示意性质；详见架构图模块的规范。

---

## 10. 多面板图：面板对应与统一口径

**场景**：一张图含 (a)(b)(c) 三个子图，分别是不同数据集/条件。

- 坏例问题：图注不逐面板解释；各面板误差口径/单位不一致；读者无法把正文引用的 (a) 对应到内容。
- 好例要点：逐面板说明；统一误差类型与 n；若某面板条件不同（如不同温度），明确指出。

**Bad（英文）**

> Figure 10. Results on different datasets. (a) (b) (c) show the results.

问题：未说明每个面板是什么、口径是否一致。

**Good（英文）**

> **Figure 10.** Performance across three evaluation settings. (a) Dataset A, `[填：metric]`; (b) Dataset B under `[填：condition]`; (c) Dataset C with `[填：condition]`. All panels report mean ± `[填：SD/CI]` over `[填：n=__]` independent runs and share the same y-axis scale where indicated. `[填：若某面板条件不同：Panel (c) uses a different temperature; do not compare its absolute values directly with (a)/(b).]`

---

## 首句选择速查

| 图类型 | 首句 | 原因 |
|---|---|---|
| 结果折线/柱状/性能对比 | 结论（差异有统计支撑时） | 读者需要快速知道发现 |
| 结果但差异不显著/趋势不稳 | 描述 + 限定条件 | 避免过度概括 |
| 原始散点/分布/热力图 | 描述为主 | 结论需读者判断或正文论证 |
| 机制/架构/流程示意图 | 描述 | 图中无数据，结论无依据 |
| 生物/材料定量实验图 | 结论 + 完整条件与统计 | 条件敏感，需同时给口径 |
| 多面板图 | 可结论，但须逐面板解释 | 防止面板混淆与错误比较 |

## 提升量与百分比速查

- 绝对差（百分点）：`82.0% − 80.0% = +2.0 pp`（准确率类指标）。
- 相对提升：`(82.0 − 80.0) / 80.0 × 100% = 2.5%`。
- 越低越好指标（错误率/延迟）：`(20 − 18) / 20 = 10%` 相对降低；写"降低 10%"，不要写"+10%"。
- 加速比：`基线耗时 / 本文耗时`；分母必须是同一硬件、同一协议下的基线。
- 所有提升量用**未舍入均值**计算，再按表中精度显示；跨数据集"平均提升"必须说明加权方式。
