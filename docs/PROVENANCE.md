# 代码与数据来源

项目提供者于 2026-12-04 明确确认 `PyramidFusion-main` Python 代码及 `fiber1.bmp` 至 `fiber4.bmp` 显微图片均可以公开授权，并选择 MIT 许可证。此处记录的是提供者的授权确认；本次整理没有独立核验其历史创作过程。

- 主实现：来自用户提供 ZIP 中的 `PyramidFusion-main/process1.py`，本次抽取并整理核心函数。
- 原 process.py、process1_1.py、process2.py：用于比对功能和问题，未作为额外独立项目重复发布。
- 四张示例图片：原包 `PyramidFusion-main/fiber1.bmp` 至 `fiber4.bmp`，原样复制到 `examples/fiber/`，采用根目录的 MIT 许可证。
- 合成演示输入：由 `demo_images()` 按固定种子生成，不读取示例图片，不作为科研实测数据。
- 文档、展示模板、整理脚手架及测试：本次整理产生。
- `laplacian_blend-master`：外部参考目录，未分发其中的 Notebook、图片或代码。
- `图像融合资料/Matlab Pyramid`：参考资料与 MATLAB 代码，未分发。
- 毕业论文、查重报告、答辩材料、其他图片及参考论文：不属于本仓库分发内容。

依赖包遵循其各自的许可证。如后续发现适用的上游许可声明，应保留并补充。

## 新增普通照片示例（2026-12-05）

- 原始照片：Charles McGuinness，[cmcguinness/focusstack](https://github.com/cmcguinness/focusstack)，固定提交 `4159421da9503b6a75de1cc4003e6b9ebd3e5ee8` 的 `Input/step0.jpg` 至 `step5.jpg`。上游 README 明确提供这些样例照片，项目采用 Apache-2.0。
- 原始 JPEG 未更改；配准输入由本项目脚本缩放、ECC 仿射配准和统一裁剪产生。README 的普通照片融合图由本项目算法计算。
- 上游完整许可证与 README 分别保留在 `examples/photography/LICENSE-APACHE-2.0.txt` 和 `UPSTREAM_README.md`；[NOTICE](../examples/photography/NOTICE.md) 记录署名与各项修改。普通照片和图像衍生作品按 Apache-2.0 分发，不纳入根目录 MIT 的授权声明。
