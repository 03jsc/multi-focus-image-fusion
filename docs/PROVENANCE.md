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
