# sudochen.github.io

基于 Jekyll 的个人博客，通过 GitHub Actions 自动构建并发布到 GitHub Pages。

线上地址：<https://sudochen.github.io>

## 你需要完成的步骤

### 1. 提交并推送代码

在本仓库根目录执行：

```bash
git add .
git commit -m "Add Jekyll personal blog"
git push origin main
```

### 2. 开启 GitHub Pages（用 Actions 部署）

1. 打开仓库：<https://github.com/sudochen/sudochen.github.io>
2. 进入 **Settings → Pages**
3. **Source** 选择 **GitHub Actions**（不要选 “Deploy from a branch”）
4. 保存后，到 **Actions** 标签页确认 `Deploy Jekyll site to Pages` 工作流已成功

首次启用后，通常 1–3 分钟即可访问：

- <https://sudochen.github.io>

### 3. 个性化站点

编辑 `_config.yml`：

- `title`：站点名称
- `description`：一句话简介
- `author.name`：你的名字
- `url`：确认是 `https://sudochen.github.io`

编辑 `about.md` 写自我介绍；替换或删除 `_posts/` 里的示例文章。

### 4. 发布新文章

在 `_posts/` 新建文件，命名规则：

```text
YYYY-MM-DD-slug.md
```

示例：

```markdown
---
layout: post
title: "文章标题"
categories: [技术]
---

正文从这里开始……
```

提交并 `git push` 后，Actions 会自动更新网站。

## 本地预览（可选）

需要先安装 [Ruby](https://rubyinstaller.org/)（Windows 推荐 RubyInstaller，勾选 MSYS2）。

```bash
bundle install
bundle exec jekyll serve
```

浏览器打开 <http://127.0.0.1:4000>。

## 目录说明

```text
_config.yml          站点配置
index.md             首页
about.md             关于页
_posts/              博客文章
_layouts/            页面模板
_includes/           页头/页脚等片段
assets/css/          样式
.github/workflows/   自动部署
```
