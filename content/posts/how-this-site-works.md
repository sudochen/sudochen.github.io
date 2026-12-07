---
title: "这个站点是怎么跑起来的"
date: 2026-12-04T11:00:00+08:00
draft: false
categories: ["技术"]
tags: ["Hugo", "GitHub Pages"]
summary: "Hugo、GitHub Actions 与 GitHub Pages 如何协作。"
---

1. Markdown 写在仓库里  
2. push 到 `main`  
3. Actions 用 Hugo 构建  
4. 发布到 GitHub Pages  

本地预览：`hugo server -D`。
