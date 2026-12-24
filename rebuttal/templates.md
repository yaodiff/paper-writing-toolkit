# Rebuttal 回复模板（11 类）

> 每节的论文、方法、设置、结果、数字和位置都是虚构例子。方括号里的内容换成自己的。例句假设实验已经做完；如果没做完，用第 9 类“对照在回复期做不完”的写法说明现在能证明什么。

这些模板按审稿人常见问题排序，打开就能抄。先直接回答问题，再给可核对的证据和正文修改位置。一次有几个问题，就按原意见编号逐条回答，每段只解决一个。

**每节的论文、方法、设置、结果、数字和位置均为虚构。** 方括号里的内容要换成自己的。例句中的实验都假定已经做完。若没做，请用第 9 节的写法交代证据边界。每节英文都可以独立复制修改。

先写一句能直接回答原问题的话。再给审稿人一处能查的证据，如同设置对照、图表的具体行、可检验的定义或最小反例。最后写清正文改了哪一处、改成什么。一次有几个问题，用原意见的顺序编号，每段只解决其中一个。

> **通用英文骨架**<br>
> **[Concern in a few words].** [Direct answer, including the scope of the answer]. We checked [specific evidence] under [controls], and found [result and uncertainty]. We [have revised / will revise] [location] to state [specific change or remaining limit].
>
> **中文对照**<br>
> **[质疑简写]。** [直接回答，写明适用范围]。我们在[对照条件]下用[证据]核查，得到[结果和不确定性]。我们[已在／拟在][位置]改写为[具体改动或仍有的限制]。

## 1. 漏了最直接的基线

**差的写法**

- **中**　我们的方法优于许多基线，漏掉的基线不会改变结论。
- **EN**  Our method outperforms many baselines, so adding the omitted baseline would not change the conclusion.

**好的写法**

- **中**　补上您指出的基线后，我们的方法只在长输入设置下仍有优势。我们用同一数据划分和训练预算重跑，长输入得分为 74.1 对 72.6，短输入的差距在随机种子的波动内。修订表 2 增加了两行对照，摘要里的结论已限定到长输入。
- **EN**  With the requested baseline included, our method retains an advantage only for long inputs. Using the same splits and training budget, we obtain scores of 74.1 versus 72.6 on long inputs, while the short-input difference is within seed-to-seed variation. We added both comparisons to Table 2 and restricted the claim in the abstract to long inputs.

**理由**　正面回答漏掉的基线是否改变论文结论，顺带交代短输入的结果。<br>
**Why it works**　It shows exactly which claim survives the missing comparison.

## 2. 消融看不出哪个组件起作用

**差的写法**

- **中**　两个模块都重要，去掉任一模块都会掉点。
- **EN**  Both modules are important, as removing either one decreases performance.

**好的写法**

- **中**　在等参数量的四组对照里，模块 A 的收益主要出现在启用模块 B 时。两者都开得 81.2，只开 A 得 78.6，只开 B 得 78.9，都关得 78.5。这只能说明在该设置下观察到了组合收益。修订表 3 补齐四组，正文也改掉了「A 独立带来提升」的说法。
- **EN**  In a parameter-matched four-way ablation, most of A’s gain appears when B is enabled. The scores are 81.2 with both modules, 78.6 with A only, 78.9 with B only, and 78.5 with neither. This supports a benefit from combining the modules in this setting. Table 3 now includes all four conditions, and we revised the claim about A’s standalone contribution.

**理由**　补齐交互所需的对照，审稿人能用表格自己判断。<br>
**Why it works**　The full comparison lets the reviewer distinguish a joint effect from a standalone gain.

## 3. 提升可能只是随机波动

**差的写法**

- **中**　提升稳定，我们用多个随机种子重复了。
- **EN**  The improvement is stable, and we repeated the experiment with multiple seeds.

**好的写法**

- **中**　在相同的 8 个种子下，配对得分差的均值为 +1.2，95% 区间为 +0.4 到 +2.0。最差一次为 −0.1，因此正文只报告平均提升。我们把每个种子的配对结果、区间计算方法和失败运行的处理规则放在修订表 4 下。
- **EN**  Across 8 matched seeds, the mean paired score difference is +1.2, with a 95% interval of +0.4 to +2.0. The worst run is −0.1, so the revised text claims an average improvement. We report the paired results, the interval procedure, and the handling of failed runs beneath Table 4.

**理由**　交代比较单位、波动范围和最差结果，审稿人可以复核「稳定」到底指什么。<br>
**Why it works**　It gives the unit of comparison and qualifies the claim with the observed variability.

## 4. 怀疑用了测试集信息

**差的写法**

- **中**　我们遵守标准设置，没有泄漏。
- **EN**  We follow the standard protocol and there is no data leakage.

**好的写法**

- **中**　阈值只在验证集确定，测试集也未参与检查点筛选。为核对，我们在锁定阈值和检查点后重跑评估，得到 68.4，对照原报告的 68.5。修订第 3 节列出了数据划分、选模型和评估的顺序，表 1 更新为可复核的重跑值。
- **EN**  We select the threshold on the validation split only, and the test split is excluded from checkpoint selection. In an audit run with both choices frozen before evaluation, the score was 68.4 versus the originally reported 68.5. Section 3 now specifies the order of splitting, model selection, and evaluation, and Table 1 reports the audited run.

**理由**　把每一步能看到哪批数据写出来，再用核查结果闭合疑问。<br>
**Why it works**　It makes the information flow checkable and backs it up with an audit run.

## 5. 换环境就掉点，泛化写大了

**差的写法**

- **中**　我们的框架通用，其他环境留作未来工作。
- **EN**  The framework is general, and we leave other settings to future work.

**好的写法**

- **中**　目前的结果支持在同类环境间迁移。换到远域时，优势从 +3.1 降到 −0.7。我们已把远域结果和同预算对照一起加到表 5，并将摘要里的泛化表述缩到训练时覆盖的环境类型。
- **EN**  The current results support transfer between environments of the same type. On the distant domain, the margin drops from +3.1 to −0.7. Table 5 now reports the distant-domain result alongside the matched-budget baseline, and the abstract limits the generalization claim to the types of environments covered during training.

**理由**　写出可用的范围和具体失败条件，让结论跟现有证据对齐。<br>
**Why it works**　The failure case sets a concrete boundary on the claim.

## 6. 审稿人理解成每次推理都要重训练

**差的写法**

- **中**　审稿人误解了算法，请再读一遍附录。
- **EN**  The reviewer misunderstood our algorithm. Please see the appendix again.

**好的写法**

- **中**　部署时模型权重是固定的，每条输入只更新一个临时状态，运行结束随即清空。修订算法 1 的第 6 行已注明「只更新临时状态」，并在第 3 节加了一张训练和推理的状态对照表。
- **EN**  Model weights are frozen at deployment. Each input updates only a temporary state, which is cleared at the end of inference. We labeled the state-only update on line 6 of Algorithm 1 and added a table in Section 3 that shows what changes during training and inference.

**理由**　首句就回答「推理时到底改什么」，再给出可以定位的文字修订。<br>
**Why it works**　The first sentence answers what changes at inference, and the revision puts that answer where readers need it.

## 7. 和最相近工作看起来是同一个方法

**差的写法**

- **中**　据我们所知，这是全新的。现有工作和本文的动机不同。
- **EN**  To our knowledge, this is completely new. Existing work has a different motivation.

**好的写法**

- **中**　我们与[工作 A]用了相同的选择规则。本文新增的是在反馈延迟时更新阈值的步骤。在无延迟时两者结果接近，在延迟两个周期时，匹配预算的得分为 65.8 对 62.4。修订第 2 节把差异限定在延迟设置，并在表 2 标出相同组件。
- **EN**  We use the same selection rule as [Work A]. Our contribution is the threshold update under delayed feedback. The methods perform similarly without delay. With a two-cycle delay and matched budgets, the scores are 65.8 versus 62.4. Section 2 now limits the distinction to delayed feedback, and Table 2 identifies the shared components.

**理由**　先承认重合，再给一个对方方法和本文作出不同预测的设置。<br>
**Why it works**　It makes one precise distinction and ties it to a comparison that can test it.

## 8. 定理的假设太强，反例成立

**差的写法**

- **中**　我们相信结论在更一般条件下也成立，会补一个证明。
- **EN**  We believe the result holds more generally and will add a proof.

**好的写法**

- **中**　您给的反例成立。原结论需要各次采样独立。样本共享同一个噪声源时，证明里的乘积等式不成立。我们已把独立性写进命题 1，将正文推论限定到独立采样，并补上共享噪声的失败例。
- **EN**  Your counterexample is valid. The result requires independent samples. With a shared noise source, the product identity used in the proof fails. We added independence to Proposition 1, restricted the corollary to independent sampling, and included the shared-noise failure case.

**理由**　定位断掉的推理，说明改动会影响哪些结论。<br>
**Why it works**　It identifies the broken proof step and narrows the affected claims.

## 9. 对照在回复期做不完

**差的写法**

- **中**　我们会在终稿补完大模型实验，请相信结果一致。
- **EN**  We will add the large-model experiment in the final version. We expect the same conclusion.

**好的写法**

- **中**　当前证据只覆盖两种小规模设置，大规模对照在回复期内尚未跑完。现有的等预算对照可回答小规模下的效果，大规模下的排序仍未知。我们已把摘要里的规模外推删掉，并在表 4 下标明已测规模和待验证的规模。
- **EN**  The current evidence covers two small-scale settings. The large-scale comparison is incomplete at the rebuttal deadline. The matched-budget results establish the small-scale behavior, while the ranking at larger scale remains unknown. We removed the extrapolation from the abstract and labeled the tested and untested scales beneath Table 4.

**理由**　给现在能核实的内容和稿件改动，审稿人无需替你假定未完成的结果。<br>
**Why it works**　It separates the current evidence from an open question and updates the manuscript accordingly.

## 10. 要求改指标，但保留主指标有理由

**差的写法**

- **中**　这个指标是标准做法，我们坚持保留。
- **EN**  This is the standard metric, and we will keep it.

**好的写法**

- **中**　我们保留每请求延迟为主指标，因为任务约束是单次请求的时限。在相同批量设置下，修订表 2 补报您建议的吞吐量。两种指标对第二个基线的排序不同，因此摘要只保留「单请求延迟降低」的结论。
- **EN**  We retain per-request latency as the primary metric because the task imposes a per-request deadline. Table 2 now also reports the requested throughput metric at the same batch sizes. The two metrics rank the second baseline differently, so the abstract now claims a reduction in per-request latency only.

**理由**　保留原设计时交代它对应的任务约束，同时验证审稿人提出的视角。<br>
**Why it works**　It justifies the retained design and makes the alternative view available for inspection.

## 11. 实验设置细节缺失，别人没法复现

**差的写法**

- **中**　参数和预处理会随代码发布，请到时候查看。
- **EN**  We will release the settings and preprocessing with the code. Please refer to the release.

**好的写法**

- **中**　缺失的设置是输入截断长度，我们对所有方法都固定为 256。复跑时将长度改到 128 后，两个最接近方法的排序互换。修订表 1 列出完整配置，表 3 同时报两种截断设置，并将主结论限定在 256 的设置。
- **EN**  The missing setting is input truncation. We used a limit of 256 for every method. Rerunning at 128 reverses the ordering of the two closest methods. Table 1 now lists the full configuration, Table 3 reports both limits, and the main claim is scoped to the 256-token setting.

**理由**　把缺失设置和它对结论的实际影响一起给出。<br>
**Why it works**　It provides the missing setting and shows whether it matters to the result.

## 提交前的三处核对

1. 审稿人的担忧是「有没有」「是否公平」还是「结论是否还成立」？检查第一句有没有回答那个问题。
2. 新实验能不能用一句话说清对照、条件和结果？把细节放在表里，写出表的位置和哪一行。
3. 有负结果时，找摘要、主张、图表或定理中应该收窄的那一句。稿件暂不能编辑时，用将来时写明拟改内容。
