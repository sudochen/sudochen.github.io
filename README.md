# 笨拙的海鸥

基于 **Hugo** 的个人博客（`sudochen.github.io`），当前主题为本地 `page`（由 `book` 去掉书本效果）。

线上地址：<https://sudochen.github.io>

## 本地预览

```bash
hugo server -D
```

打开 <http://127.0.0.1:1313>。

## 写新文章

```bash
hugo new content/posts/my-post.md
```

## 目录

```text
hugo.toml                 站点配置
content/_index.md         首页（通用）
content/page-home.md      首页（book，优先）
content/book-home.md      首页（book，备用）
content/lxui-home.md      首页（lxui）
content/about.md          关于
content/posts/            文章
static/images/            图片
themes/book/              主题（当前使用）
themes/lxui/              主题（左侧栏卡片布局）
.github/workflows/hugo.yml
```

推送到 `main` 后由 GitHub Actions 自动构建并发布到 GitHub Pages。
