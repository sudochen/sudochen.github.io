---
title: "欢迎来到我的博客"
date: 2026-12-04T10:00:00+08:00
draft: false
categories: ["随笔"]
tags: ["博客", "Hugo"]
summary: "第一篇文章：如何用 Hugo 在 GitHub 上发布个人博客，以及之后怎么写新文章。"
---

这是站点迁到 Hugo 后的说明文。如果你能看到它，说明 Hugo 已经成功构建并部署到了 GitHub Pages。

## 之后怎么写新文章

在 `content/posts/` 目录新建 Markdown 文件，例如：

```text
content/posts/hugo-tips.md
```

文件开头写上 front matter：

```yaml
---
title: "文章标题"
date: 2026-12-10T12:00:00+08:00
draft: false
categories: ["技术"]
tags: ["Hugo"]
---
```

正文用 Markdown 写即可。保存后提交并推送到 `main` 分支，GitHub Actions 会自动重新构建站点。

## 本地预览

在仓库根目录执行：

```bash
hugo server -D
```

然后打开 [http://127.0.0.1:1313](http://127.0.0.1:1313) 查看效果。

祝写作愉快。
