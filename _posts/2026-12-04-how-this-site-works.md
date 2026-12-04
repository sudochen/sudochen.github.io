---
layout: post
title: "这个站点是怎么跑起来的"
categories: [技术]
excerpt: "简要说明 Jekyll、GitHub Actions 与 GitHub Pages 三者如何协作。"
---

本站的发布流程很简单：

1. 你在仓库里用 Markdown 写内容。
2. 推送到 `main` 分支。
3. GitHub Actions 用 Jekyll 把源码编译成静态 HTML。
4. 产物发布到 GitHub Pages，对外提供访问。

## 关键目录

| 路径 | 作用 |
|------|------|
| `_config.yml` | 站点标题、网址、插件等全局配置 |
| `_posts/` | 博客文章（按日期命名） |
| `_layouts/` | 页面骨架（首页、文章、普通页） |
| `_includes/` | 可复用片段（页头、页脚） |
| `assets/` | CSS、图片等静态资源 |
| `.github/workflows/` | 自动构建与部署工作流 |

改样式主要看 `assets/css/main.css`；改站点名称与简介则编辑 `_config.yml`。
