# sudochen.github.io

基于 **Hugo + [hugo-book](https://github.com/alex-shpak/hugo-book)** 的个人博客，通过 GitHub Actions 自动发布到 GitHub Pages。

线上地址：<https://sudochen.github.io>

## 本地预览

需已安装 [Hugo Extended](https://gohugo.io/installation/)。

```bash
git submodule update --init --recursive
hugo server -D
```

打开 <http://127.0.0.1:1313>。

## 写新文章

```bash
hugo new content/posts/my-post.md
```

编辑 front matter 与正文后：

```bash
git add .
git commit -m "Add new post"
git push origin main
```

## GitHub Pages 设置

1. 仓库 **Settings → Pages**
2. **Source** 选 **GitHub Actions**
3. 推送后在 **Actions** 查看 `Deploy Hugo site to Pages`

## 目录说明

```text
hugo.toml            站点配置
content/posts/       博客文章
content/about.md     关于页
themes/hugo-book/    主题（submodule）
static/              静态资源（图片等）
.github/workflows/   自动部署
```

## 批量迁入旧文章

把 Markdown 放到 `content/posts/`，去掉 Jekyll 的 `layout:`，补上 `date`，例如：

```yaml
---
title: "标题"
date: 2024-01-01T12:00:00+08:00
draft: false
categories: ["技术"]
tags: ["笔记"]
---
```
