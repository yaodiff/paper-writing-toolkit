# 图注里容易写过头的 8 个词

写之前先查。查不到依据，就换右边的说法。

| 写了这个 | 先查什么 | 站不住就改成 |
|---|---|---|
| 逐年 | 后一年减前一年，有没有负数 | 总体上 |
| 大多数 | 别看平均值，直接数过没过一半 | 写清占几成 |
| 都 | 找反例，一个就够 | 除某某外 |
| 导致 | 有没有做干预，或者排除别的原因 | 与某某相关 |
| 显著 | 有没有做检验，p 值是多少 | 只写差了多少 |
| 无差异 | p 大于 0.05 不等于两组一样 | 未检出显著差异 |
| 优于 | 是不是每个数据集、每个指标都赢了 | 在某指标上更高 |
| 首次 | 查过哪些库、用什么词、哪天查的 | 据我们检索 |

## 前三个词和 n 可以直接算

在仓库的 `figure-review/` 目录运行，只需要 Python 3.8+：

```bash
python3 scripts/check_claim.py trend  examples/captions/auto_mpg.csv --x model_year --y mpg
python3 scripts/check_claim.py share  examples/captions/forest_fires.csv --col area_ha --op "<" --value 1
python3 scripts/check_claim.py groups examples/captions/penguins.csv --x bill_length_mm --y bill_depth_mm --by species
python3 scripts/check_claim.py unit   examples/captions/voice_recordings.csv --id subject
```

`share` 数的是行。同一个人测了多次，要先整理成一人一行再数，否则「大多数患者」会变成「大多数记录」。

四份真实数据的结果：

| 数据 | 容易写成 | 算出来 |
|---|---|---|
| 汽车油耗 | 逐年变好 | 相关系数 0.884，但 12 次变化里有 4 次回落 |
| 林火面积 | 平均 12.85 公顷，看着都不小 | 517 条里 274 条（53.0%）不到 1 公顷 |
| 企鹅的嘴 | 嘴越长越薄 | 合并是 −0.235；三种分开都是正的，越长越厚 |
| 录音 | n = 5875 | 5875 条录音来自 42 个人 |

不想跑脚本，用表格也行。数值放 A 列，A1 是表头：

```text
有多少条    =COUNT(A2:A518)
不到 1 的   =COUNTIF(A2:A518,"<1")
占几成      =B2/B1
```

后五个词脚本查不了，要回到实验设计、检验结果和检索记录。

改完图注，去摘要、引言和结论里搜一遍原来那个词，旧句子多半还在。

## 数据来源

CSV 只留了示例用到的列。

- 汽车油耗：[Auto MPG](https://archive.ics.uci.edu/dataset/9/auto+mpg)，R. Quinlan，CC BY 4.0
- 林火：[Forest Fires](https://archive.ics.uci.edu/dataset/162/forest+fires)，P. Cortez、A. Morais，CC BY 4.0
- 录音：[Parkinsons Telemonitoring](https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring)，A. Tsanas、M. Little，CC BY 4.0
- 企鹅：[palmerpenguins](https://allisonhorst.github.io/palmerpenguins/)，CC0
