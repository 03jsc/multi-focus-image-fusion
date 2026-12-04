# GitHub 发布步骤

## 许可证与数据

提供者已确认主项目代码及四张示例图片可以公开授权，仓库已加入 MIT LICENSE。示例图来源记录在 `docs/PROVENANCE.md`。外部参考项目与毕业个人材料不随仓库分发。

## 上传哪个文件夹

只上传当前 `fiber-focus-fusion` 文件夹。父目录里的 `original-project`、清单、测试运行环境和原 ZIP 均不是发布内容。

建议 GitHub 仓库名：`fiber-focus-fusion`。

建议描述：`General-purpose multi-focus image fusion for all-in-focus reconstruction using Laplacian pyramids; fiber microscopy images are included as examples.`

建议 Topics：`image-fusion`、`multi-focus`、`microscopy`、`laplacian-pyramid`、`opencv`、`python`。

## 本地 Git 与推送

仓库使用 main 分支，公开仓库地址为 `https://github.com/03jsc/fiber-focus-fusion`。后续更新可在项目目录提交并推送。以下为首次发布所用步骤（已经完成的步骤无需重复执行）：

```bash
git status --short
git add .
git diff --cached --stat
git commit -m "Prepare multi-focus image fusion project"
git remote add origin https://github.com/03jsc/fiber-focus-fusion.git
git push -u origin main
```

创建空仓库时不要在网页额外初始化 README、LICENSE 或 .gitignore，以免与本地文件冲突。

GitHub Actions 将在 push／pull request 时运行安装、回归测试和合成演示。不包含自动部署。
