# Fiber Focus Fusion · 纤维显微图像多焦点融合

基于高斯／拉普拉斯金字塔的多焦点图像融合实验项目，使用清晰度权重的指数增强与高斯平滑，将多个焦平面的图像重建为一张融合图像。提供命令行处理、金字塔可视化、同组输入的基线对比和 Flask 本地展示。

> 整理自毕业设计代码，采用 MIT 许可证。提供四张纤维显微示例图，以及明确标注的合成演示模式。

## 快速开始

需要 **标准 CPython 3.10 或更高版本**。Windows 建议使用 Python 官网发行版；如果默认 `python` 指向 MSYS2，请指定标准 CPython 路径。

```bash
python -m venv .venv
```

激活环境（选择适合系统的一条命令）：

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

安装并运行合成演示：

```bash
python -m pip install -e .
python -m fiber_fusion --demo --serve
```

打开终端显示的本地地址，默认 http://127.0.0.1:5000 。终端按 `Ctrl+C` 停止。仅保存处理结果时省略 `--serve`。

## 使用显微示例图片

仓库附带原项目的四张纤维显微图片。使用原脚本的 512×512 缩放设置运行：

```bash
python -m fiber_fusion --inputs examples/fiber/fiber1.bmp examples/fiber/fiber2.bmp examples/fiber/fiber3.bmp examples/fiber/fiber4.bmp --resize 512 512 --serve
```

图片原始尺寸不同，是否需要进一步配准应根据实验要求判断。

## 使用自己的显微图片

输入必须是同一视野、已经配准且尺寸相同的至少两张 8 位图片。程序按 BGR 彩色图片读取，不会自动配准或将缺失图片替换为演示数据；默认严格检查尺寸。16 位／高动态范围科研图像请先自行制定转换方案，本版本不保留其原始位深。

```bash
python -m fiber_fusion --inputs data/fiber1.bmp data/fiber2.bmp data/fiber3.bmp data/fiber4.bmp --output outputs --serve
```

原包图片尺寸略有不同，原脚本统一缩放到 512×512。若需要复用这个预处理步骤，可显式追加 `--resize 512 512`。缩放可能改变长宽比，且不等于配准；请根据成像条件决定是否使用。

中文路径与带空格的路径可以使用，含空格时需要加引号。`data/` 和默认 `outputs/` 已被 Git 忽略。指定其他输出目录时，请自行加入 `.gitignore`。每次运行会覆盖输出目录内的同名结果，保存不同实验时使用不同目录。

```bash
python -m fiber_fusion --inputs data/a.png data/b.png --levels 4 --gamma 2.0 --sigma 2.0 --output outputs/experiment-01
python -m fiber_fusion --help
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--levels` | 4 | 金字塔层数，受最小输入尺寸限制 |
| `--gamma` | 2.0 | 清晰度权重增强指数，范围 `(0, 4]` |
| `--sigma` | 2.0 | 权重高斯平滑标准差，范围 `[0, 20]` |
| `--resize` | 关闭 | 显式指定目标宽高，例如 `512 512` |
| `--output` | outputs | 输出目录 |
| `--serve` | 关闭 | 处理后启动本地只读展示页 |
| `--port` | 5000 | 本地展示端口 |

## 算法与输出

1. 用浮点图像构建高斯金字塔，层间相减得到拉普拉斯金字塔。
2. 在各层上计算拉普拉斯响应的绝对值，并进行指数增强与高斯平滑。
3. 对相同层的输入按清晰度权重归一化融合。全部权重为零时使用该层输入的平均值，保留平坦区域的亮度。
4. 从低频残差逐层上采样并相加，裁剪、取整为 8 位结果。

输出包括 `fused.png`（融合图）、`average.png`（简单平均）、`baseline.png`（ksize=3、gamma=1、sigma=0 的未增强权重基线）、源图、首张输入的金字塔和融合拉普拉斯金字塔。三种方法使用同一组输入。默认融合使用 ksize=5；因此融合结果与基线的差异同时包含核大小、指数和平滑参数的作用，不能作为单个参数的消融结论。

`report.json` 保存输入是否为合成数据、数量、尺寸、参数及实际计算的空间频率 SF、灰度信息熵。指标不能单独证明融合质量优劣。本项目未提供真实数据上的独立评测，也不保证适用于未配准图片、有明显位移的场景或医学诊断。

拉普拉斯可视化按层归一化到 0–255，最后一层为低频残差；显示图片不等同于原始浮点系数。

## 项目结构

```text
fiber_fusion/
  core.py        # 金字塔、融合权重、重建与指标
  io.py          # 中文路径读写、显式合成演示
  pipeline.py    # 输出结果与实验报告
  web.py         # Flask 本地只读展示
  __main__.py    # 统一命令行入口
  templates/     # 展示模板
examples/        # 示例数据说明
tests/           # 算法与运行回归检查
docs/            # 整理记录、发布说明、验证报告
.github/workflows/ci.yml
```

## 验证与贡献

```bash
python -m unittest discover -s tests -v
```

参见 [贡献说明](CONTRIBUTING.md)、[算法整理记录](docs/REFACTOR_NOTES.md) 与 [验证报告](docs/VALIDATION.md)。

## 来源与许可证状态

核心实现整理自原包 `PyramidFusion-main/process1.py`。项目提供者已确认主项目代码与四张示例显微图片可以公开授权。原包的外部 `laplacian_blend-master`、MATLAB 资料与论文材料未随此版本分发。详见 [来源记录](docs/PROVENANCE.md)。

代码、文档与附带的四张示例图片采用 [MIT License](LICENSE)。依赖库遵循各自的许可证；未随仓库分发的外部资料不在本项目授权范围内。
