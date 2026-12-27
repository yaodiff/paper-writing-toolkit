# 交图前核对

查两件事：结构图有没有画错，图注有没有写过头。

- [结构图核对表](references/diagram-check.md)：尺寸、箭头、汇合点、图例、百分比、小图
- [8 个容易写过头的词](references/caption-words.md)：先查什么，站不住改成什么
- [`scripts/check_claim.py`](scripts/check_claim.py)：拿 CSV 核对趋势、占比、分组方向和样本数，只用标准库
- [`SKILL.md`](SKILL.md)：给 AI 助手用，安装见[仓库首页](../README.md#安装-skill)

## 例子：一张 AI 画的 U-Net

| AI 直接生成，圈出 6 处 | 重画后 |
|---|---|
| ![AI 初稿的 6 处问题](examples/unet/ai_draft_marked.png) | ![重画的 U-Net](examples/unet/unet.png) |

[`examples/unet/`](examples/unet/) 里有：

| 文件 | 用途 |
|---|---|
| `unet.pptx` | 改字、改色、挪箭头用。文字、方块、箭头都是原生形状，只有特征图、输入和输出是图片 |
| `unet.svg`、`unet.pdf` | 矢量文件，特征图部分是位图 |
| `draw_unet.py` | 出图脚本，一次生成上面几种格式 |
| `features.npz` | 小模型的真实特征图 |
| `train_unet.py` | 训练小模型的脚本，数据要自己下载 |
| `ai_draft.png` | AI 直接生成的原图，只作反面例子 |

重新出图：

```bash
python3 -m pip install -r figure-review/requirements.txt
python3 figure-review/examples/unet/draw_unet.py /tmp/unet
```

说明：结构参考 [U-Net 论文](https://arxiv.org/abs/1505.04597)，加了 BN，通道数更少。细胞图来自 [BBBC039](https://bbbc.broadinstitute.org/BBBC039)（CC0）。小模型只训练了 50 步，用来画图，不能当分割效果看。

另一张 [MAE 初稿](examples/mae_ai_draft.png)写着遮 75%，16 格里只遮了 10 格；右下角原图是树林，遮完却露出蓝天。

重画的图也由 AI 写代码完成，再逐处核对。PPT 在 Mac 版 WPS 里试过：显示正常，改字、改色、挪箭头后保存，重新打开都在。没在 PowerPoint 里试过。
