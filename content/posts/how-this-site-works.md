---
title: "这个站点是怎么跑起来的"
date: 2026-12-04T11:00:00+08:00
draft: false
categories: ["技术"]
tags: ["Hugo", "GitHub Pages"]
summary: "简要说明 Hugo、GitHub Actions 与 GitHub Pages 三者如何协作。"
---

本站的发布流程很简单：

1. 你在仓库里用 Markdown 写内容。
2. 推送到 `main` 分支。
3. GitHub Actions 用 Hugo 把源码编译成静态 HTML。
4. 产物发布到 GitHub Pages，对外提供访问。

## 关键目录

| 路径 | 作用 |
|------|------|
| `hugo.toml` | 站点标题、主题、菜单等全局配置 |
| `content/posts/` | 博客文章 |
| `content/about.md` | 关于页 |
| `themes/hugo-book/` | 主题（git submodule） |
| `static/` | 图片等静态资源（可放到 `static/images/`） |
| `.github/workflows/` | 自动构建与部署工作流 |

改站点名称与简介编辑 `hugo.toml`；写新文章放进 `content/posts/`。
