# Multi-Focus Image Fusion · 多焦点图像融合与全清晰重建

**简体中文** | [English](README.en.md)

[![Tests](https://github.com/03jsc/multi-focus-image-fusion/actions/workflows/ci.yml/badge.svg)](https://github.com/03jsc/multi-focus-image-fusion/actions/workflows/ci.yml)
[MIT License](LICENSE) · Python ≥ 3.10 · OpenCV · Flask

基于拉普拉斯金字塔的多焦点图像融合工具，将**同一场景中已配准、焦点不同**的多张图像进行融合，整合各自的清晰区域，扩大结果图像的清晰范围。仓库提供普通静物照片和纤维显微图像作为示例。

算法可处理满足输入条件的普通摄影、近摄和显微图像，不依赖纤维类别或专门的纤维识别模型。实际效果受焦点覆盖、位移、噪声和参数影响；如果某个区域在所有输入中都失焦，不能保证恢复其缺失细节。“全清晰（all-in-focus）”表示融合目标，不保证所有场景都能达到这一效果。

项目整理自本科毕业设计，提供命令行入口、Flask 本地展示页、示例图片与可复现的效果对比。

- 支持两张或更多已配准的输入图像，融合计算在本地完成，无需 API Key。
- 输出融合图、同组输入的基线对比、金字塔可视化和实测指标。
- 提供普通静物照片、纤维显微图像两组真实示例，以及独立标记的合成演示模式。

[效果对比](#效果对比) · [快速开始](#快速开始) · [处理自己的图片](#处理自己的图片) · [参数与输出](#参数与输出) · [复现对比图](#复现对比图)

## 效果对比

### 普通照片示例：戒指静物

六张真实照片拍摄同一枚戒指，焦点由前侧宝石逐步移至后侧戒圈。它们来自 Charles McGuinness 的 [focusstack 项目](https://github.com/cmcguinness/focusstack)，原始照片与本组图像衍生作品按 **Apache-2.0** 分发，详见[署名与修改记录](examples/photography/NOTICE.md)。

![六张普通戒指照片与简单平均、基线和多焦点融合结果对比](docs/images/photography/overview.png)

前两行为六张输入，最后一行依次为 **Average（简单平均）／Baseline（未增强权重基线）／Fusion（本项目默认融合）**。下面展示同一位置的局部细节，可对照前侧宝石、金属镶爪与后侧戒圈的清晰度变化。

![六张普通照片与融合结果在相同区域的细节对比](docs/images/photography/detail.png)

[查看完整融合结果](docs/images/photography/fused.png) · [参数、配准矩阵和文件校验值](docs/images/photography/report.json)

原始照片均为 1521×1141，先按比例缩小并取整到 768×576，再以第三张照片为参考做 **ECC 仿射配准**，最后每侧裁掉 16 像素的边界，得到 736×544 的共同有效视野。配准用于减轻调焦引起的位置和尺度变化，位于示例预处理脚本中；主命令行仍要求输入预先配准。六张处理后的输入保存在 `examples/photography/aligned/`。

融合沿用默认参数 `levels=4, gamma=2.0, sigma=2.0, ksize=5`。所有比较均使用同一组配准后输入，不额外锐化或单独调节对比度。

| 方法 | 空间频率 SF | 灰度信息熵（bit） |
| --- | ---: | ---: |
| 简单平均 | 7.9396 | 5.1870 |
| 未增强权重基线 | 9.6465 | 5.2118 |
| 增强和平滑权重融合 | 9.4765 | 5.1968 |

这些指标描述本组输出，不代表默认方法在每个指标或场景下都最优；基线与融合的差别也包括核大小、指数和平滑设置。

运行这组普通照片示例：

```bash
python -m fiber_fusion --inputs examples/photography/aligned/step0.png examples/photography/aligned/step1.png examples/photography/aligned/step2.png examples/photography/aligned/step3.png examples/photography/aligned/step4.png examples/photography/aligned/step5.png --output outputs/photography --serve
```

### 纤维显微图像示例

以下以纤维显微图像为例展示通用的多焦点融合过程，使用仓库中 `examples/fiber/fiber1.bmp` 至 `fiber4.bmp` 的真实图片。**Input 1–4 为融合前输入，Simple average 为四图平均，Pyramid fusion 为本项目的融合结果。**不同输入的清晰区域有所差异，可结合纤维边缘和交叉区域观察融合前后的变化。

![四张显微输入、简单平均与金字塔融合结果的完整视野对比](docs/images/fusion-overview.png)

#### 同一区域的细节

以下六个面板取自上图各图的相同位置：在 512×512 处理图中，以左上角为原点，裁剪 `x=128, y=144, width=192, height=192`。裁剪用于观察局部纤维纹理与边缘，不额外锐化或增强对比度。

![同一纤维交叉区域在四张输入、简单平均和融合结果中的细节对比](docs/images/fusion-detail.png)

[查看完整融合结果 PNG](docs/images/fused.png) · [查看参数、指标与输入文件校验值](docs/images/report.json)

本次展示统一将输入缩放为 **512×512**，使用 `levels=4`、`gamma=2.0`、`sigma=2.0`、`ksize=5`。缩放沿用原脚本的预处理方式，可能改变长宽比；本次没有额外执行图像配准。比较面板保持相同显示尺度，没有对单张图片单独进行亮度、锐度或对比度调整。

#### 同组输入的指标

下表由本次运行实际计算，三种方法均使用全部四张输入。

| 方法 | 空间频率 SF | 灰度信息熵（bit） |
| --- | ---: | ---: |
| 简单平均 | 4.1701 | 6.2798 |
| 未增强权重基线 | 6.9968 | 6.3098 |
| 增强和平滑权重融合 | 7.5099 | 6.2798 |

SF 描述灰度的空间变化，信息熵描述灰度分布；**二者不能单独证明融合质量优劣**。本表只描述这组示例，不代表独立数据集上的评测。基线使用 `ksize=3, gamma=1, sigma=0`，与默认融合同时存在核大小、指数和平滑参数的差异，因此该比较不是单参数消融实验。

## 快速开始

需要 **标准 CPython 3.10 或更高版本**。Windows 若默认 `python` 指向 MSYS2，请指定标准 CPython 路径。

### 1. 获取项目并创建环境

```bash
git clone https://github.com/03jsc/multi-focus-image-fusion.git
cd multi-focus-image-fusion
python -m venv .venv
```

激活环境，按系统选择一条：

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

```bash
python -m pip install -e .
```

GitHub 仓库与安装包名称为 `multi-focus-image-fusion`；Python 模块入口沿用 `fiber_fusion`，下方命令可直接使用。

### 2. 运行示例（纤维显微图像）

```bash
python -m fiber_fusion --inputs examples/fiber/fiber1.bmp examples/fiber/fiber2.bmp examples/fiber/fiber3.bmp examples/fiber/fiber4.bmp --resize 512 512 --serve
```

打开 [http://127.0.0.1:5000](http://127.0.0.1:5000)，即可查看源图、融合结果、对比指标和金字塔分解。终端按 `Ctrl+C` 停止。仅保存结果时省略 `--serve`；默认结果写入 `outputs/`。

原始示例图片尺寸略有不同，因此该命令显式缩放到 512×512。**统一尺寸不等于图像配准**，使用自己的图片时应根据成像条件决定预处理方式。

### 3. 合成演示（可选）

```bash
python -m fiber_fusion --demo --serve
```

该模式由固定随机种子生成四张合成图像，不读取普通照片或真实显微示例；网页与 `report.json` 均标注为合成演示。上方 README 对比图来自真实示例，不来自此模式。

## 处理自己的图片

准备至少两张**同一场景、不同焦点**、已经配准且尺寸相同的 8 位图片，放入 `data/` 等本地目录。可以使用自己拍摄的静物、近摄或显微焦点堆栈，输入无需包含纤维：

```bash
python -m fiber_fusion --inputs data/a.png data/b.png data/c.png --output outputs/experiment-01 --serve
```

- 不同输入应提供互补的清晰区域；如果某个区域在所有输入中都失焦，融合不能保证恢复其缺失细节。
- 图片按 BGR 彩色读取，中文路径可用；含空格的路径请加引号。
- 默认严格检查尺寸。需要显式缩放时追加 `--resize WIDTH HEIGHT`，程序不会自动配准。
- 缺失或无法解码的输入会报错，不会替换为演示图片。
- 16 位／高动态范围图像请先制定合适的转换方案；本版本不保留原始位深。
- `data/` 与默认 `outputs/` 已被 Git 忽略。使用其他输出目录时，请自行补充 `.gitignore`。每次运行会覆盖同名结果，保存多次实验请使用不同目录。

## 参数与输出

```bash
python -m fiber_fusion --inputs data/a.png data/b.png --levels 4 --gamma 2.0 --sigma 2.0 --output outputs/experiment-02
python -m fiber_fusion --help
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--inputs` | 与 `--demo` 二选一 | 两张或更多输入图片 |
| `--demo` | 关闭 | 使用明确标注的合成图像 |
| `--levels` | 4 | 金字塔层数，受最小输入尺寸限制 |
| `--gamma` | 2.0 | 清晰度权重增强指数，范围 `(0, 4]` |
| `--sigma` | 2.0 | 权重高斯平滑标准差，范围 `[0, 20]` |
| `--resize` | 关闭 | 显式指定目标宽高，例如 `512 512` |
| `--output` | outputs | 结果目录 |
| `--serve` | 关闭 | 处理后启动本地只读展示页 |
| `--port` | 5000 | 本地展示端口 |

| 输出文件 | 内容 |
| --- | --- |
| `fused.png` | 增强和平滑权重后的融合图 |
| `average.png` | 同组输入的简单平均图 |
| `baseline.png` | 未增强权重基线的融合图 |
| `source_*.png` | 实际参与处理的输入图像（如指定缩放，则为缩放后图像） |
| `gaussian_*.png` | 第一张输入的高斯金字塔 |
| `laplacian_*.png` | 第一张输入的拉普拉斯金字塔可视化 |
| `fused_laplacian_*.png` | 融合拉普拉斯金字塔可视化 |
| `report.json` | 合成模式标记、输入数量与尺寸、融合参数、实测指标及图片索引 |

拉普拉斯可视化按层归一化到 0–255；最后一层是低频残差。显示图片不等同于原始浮点系数。

## 算法流程

1. 全程使用浮点图像构建高斯金字塔，通过相邻层相减得到拉普拉斯金字塔。
2. 在各层上计算拉普拉斯响应的绝对值，进行指数增强与高斯平滑，形成清晰度权重。
3. 在同一尺度对输入按归一化权重融合；全部权重为零的位置使用图层平均值，保留平坦区域亮度。
4. 从低频残差逐层上采样并相加，裁剪、取整为 8 位结果。

本项目用于图像融合实验与学习，尚未提供真实数据上的独立质量评估。明显位移、焦距变化造成的几何形变或噪声都可能影响结果；配准、去噪和高位深处理不在当前流程内。

## 复现对比图

安装项目依赖后，在仓库根目录运行：

```bash
python scripts/generate_readme_assets.py
```

脚本会重新处理四张显微示例，并生成：

- `docs/images/fusion-overview.png`：四张输入、简单平均与融合结果总览。
- `docs/images/fusion-detail.png`：相同区域的细节对比。
- `docs/images/fused.png`：完整融合结果。
- `docs/images/report.json`：参数、指标、裁剪坐标、输入 SHA-256 和融合 PNG 校验值。

处理过程的其他输出保存在被 Git 忽略的 `outputs/readme/`。

重新配准普通照片并生成其对比图：

```bash
python scripts/generate_photography_assets.py
```

脚本只读取仓库已附带的六张原图，无需下载；重建 `examples/photography/aligned/` 中的配准输入，并生成 `docs/images/photography/` 下的总览、局部对比、融合 PNG 与报告。中间结果位于 `outputs/readme-photography/`。数值与变换由代码实际计算，不同依赖版本可能造成细微差异。

## 项目结构

```text
fiber_fusion/
  core.py        # 金字塔、融合权重、重建与指标
  io.py          # 中文路径读写与合成演示
  pipeline.py    # 处理流程、结果与报告
  web.py         # Flask 本地展示
  __main__.py    # 命令行入口
  templates/     # 展示模板
examples/fiber/  # 四张显微示例图片
examples/photography/ # 六张静物原照片、配准输入与第三方许可
scripts/         # README 对比图生成脚本
docs/images/     # 对比图与复现记录
docs/            # 来源、整理记录、验证与发布说明
tests/           # 算法与运行回归检查
.github/workflows/ci.yml
```

## 验证与贡献

```bash
python -m unittest discover -s tests -v
```

GitHub Actions 在 Python 3.10 和 3.12 上运行安装、回归检查及合成演示。参见 [贡献说明](CONTRIBUTING.md)、[算法整理记录](docs/REFACTOR_NOTES.md) 和 [验证报告](docs/VALIDATION.md)。

## 来源与许可证

核心实现整理自原包 `PyramidFusion-main/process1.py`。项目提供者已确认主项目代码与四张示例显微图片可以公开授权。原包的外部 `laplacian_blend-master`、MATLAB 资料与个人毕业材料未随本仓库分发，详见 [来源记录](docs/PROVENANCE.md)。

主项目代码、文档、原有四张纤维示例图片及其对比图采用 [MIT License](LICENSE)。新增的普通照片及其配准版本、对比图和融合图保留 **Apache-2.0** 许可与 Charles McGuinness 的署名，见 [第三方许可与修改说明](examples/photography/NOTICE.md)。依赖库遵循各自的许可证。
