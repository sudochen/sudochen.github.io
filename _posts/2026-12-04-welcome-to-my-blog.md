---
layout: post
title: "欢迎来到我的博客"
categories: [随笔]
excerpt: "第一篇文章：如何用 Jekyll 在 GitHub 上发布个人博客，以及之后怎么写新文章。"
---

这是站点上线后的第一篇文章。如果你能看到它，说明 Jekyll 已经成功构建并部署到了 GitHub Pages。

## 之后怎么写新文章

在 `_posts/` 目录新建 Markdown 文件，文件名格式：

```text
YYYY-MM-DD-英文或拼音标题.md
```

例如：

```text
2026-03-10-jekyll-tips.md
```

文件开头写上 front matter：

```yaml
---
layout: post
title: "文章标题"
categories: [技术]
---
```

正文用 Markdown 写即可。保存后提交并推送到 `main` 分支，GitHub Actions 会自动重新构建站点。

## 本地预览（可选）

如果你安装了 Ruby，可以在仓库根目录执行：

```bash
bundle install
bundle exec jekyll serve
```

然后打开 [http://127.0.0.1:4000](http://127.0.0.1:4000) 查看效果。

祝写作愉快。
