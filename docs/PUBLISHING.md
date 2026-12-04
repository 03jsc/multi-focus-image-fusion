# GitHub 发布步骤

## 许可证与数据

提供者已确认主项目代码及四张示例图片可以公开授权，仓库已加入 MIT LICENSE。示例图来源记录在 `docs/PROVENANCE.md`。外部参考项目与毕业个人材料不随仓库分发。

## 上传哪个文件夹

只上传项目仓库目录（从 GitHub 克隆后默认名为 `multi-focus-image-fusion`）。父目录里的 `original-project`、清单、测试运行环境和原 ZIP 均不是发布内容。

GitHub 仓库名：`multi-focus-image-fusion`。

建议描述：`Laplacian-pyramid multi-focus image fusion for registered images of the same scene at different focus distances, combining sharp regions to extend the range of sharp detail. Includes ordinary photography and fiber microscopy examples.`

建议 Topics：`image-fusion`、`multi-focus`、`focus-stacking`、`computational-photography`、`microscopy`、`laplacian-pyramid`、`opencv`、`python`。

## 本地 Git 与推送

仓库使用 main 分支，公开仓库地址为 `https://github.com/03jsc/multi-focus-image-fusion`。后续更新可在项目目录提交并推送。以下为首次发布所用步骤（已经完成的步骤无需重复执行）：

```bash
git status --short
git add .
git diff --cached --stat
git commit -m "Prepare multi-focus image fusion project"
git remote add origin https://github.com/03jsc/multi-focus-image-fusion.git
git push -u origin main
```

创建空仓库时不要在网页额外初始化 README、LICENSE 或 .gitignore，以免与本地文件冲突。

GitHub Actions 将在 push／pull request 时运行安装、回归测试和合成演示。不包含自动部署。

## 仓库重命名后的本地同步

2026-12-05，GitHub 仓库由 `fiber-focus-fusion` 更名为 `multi-focus-image-fusion`。已有本地副本可更新 origin 后继续使用：

```bash
git remote set-url origin https://github.com/03jsc/multi-focus-image-fusion.git
git remote -v
```

Python 模块名仍为 `fiber_fusion`；文件夹名称不影响 `python -m fiber_fusion` 的运行。
