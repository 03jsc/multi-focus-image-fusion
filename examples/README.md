# 示例数据

这些图片用于演示通用多焦点图像融合。算法可处理符合条件的其他场景，不要求输入包含纤维。

## 纤维显微图像

`fiber/fiber1.bmp` 至 `fiber/fiber4.bmp` 来自原毕业设计项目。项目提供者于 2026-12-04 确认代码和图片均可公开授权，并选择 MIT 许可证；这四张图片随项目采用根目录的 MIT 许可证。

原始图片尺寸略有不同，复用原脚本的统一缩放方式：

```bash
python -m fiber_fusion --inputs examples/fiber/fiber1.bmp examples/fiber/fiber2.bmp examples/fiber/fiber3.bmp examples/fiber/fiber4.bmp --resize 512 512 --output outputs --serve
```

缩放不等同于配准。本仓库未额外验证样本的采集设备、空间尺度或生物学标注。

`python -m fiber_fusion --demo` 使用固定随机种子生成合成演示图，不读取这四张真实图片；演示模式和结果报告均有明确标记。自有图片可放在被 Git 忽略的 `data/` 目录。

## 普通照片：戒指静物

`photography/step0.jpg` 至 `step5.jpg` 是 Charles McGuinness 提供的六张真实调焦照片，原始字节保持不变。其配准与裁剪版本位于 `photography/aligned/`，均为 736×544。原照片和图像衍生作品采用 Apache-2.0，完整许可和来源见 [NOTICE](photography/NOTICE.md)。

```bash
python -m fiber_fusion --inputs examples/photography/aligned/step0.png examples/photography/aligned/step1.png examples/photography/aligned/step2.png examples/photography/aligned/step3.png examples/photography/aligned/step4.png examples/photography/aligned/step5.png --output outputs/photography --serve
```

安装依赖后，可用 `python scripts/generate_photography_assets.py` 从原图重做配准和融合，并生成 README 的对比图。仿射矩阵、裁剪参数和 SHA-256 记录在 `docs/images/photography/report.json`。配准仅由该示例脚本完成，主融合入口不自动配准。
