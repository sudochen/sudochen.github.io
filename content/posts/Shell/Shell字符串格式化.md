---
title: "Shell字符串格式化"
date: 2022-02-24T09:38:00+08:00
lastmod: 2022-02-24T09:42:00+08:00
draft: false
categories: ["Shell"]
cnblogsId: 15930289
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15930289.html"
cnblogsMarkdown: true
---

介绍下 Shell 中的 `${}`、`##` 和 `%%` 使用范例，本文给出了不同情况下得到的结果。

假设定义了一个变量为：

```bash
file=/dir1/dir2/dir3/my.file.txt
```

可以用 `${ }` 分别替换得到不同的值：

- `${file#*/}`：删掉第一个 `/` 及其左边的字符串：`dir1/dir2/dir3/my.file.txt`
- `${file##*/}`：删掉最后一个 `/` 及其左边的字符串：`my.file.txt`
- `${file#*.}`：删掉第一个 `.` 及其左边的字符串：`file.txt`
- `${file##*.}`：删掉最后一个 `.` 及其左边的字符串：`txt`
- `${file%/*}`：删掉最后一个 `/` 及其右边的字符串：`/dir1/dir2/dir3`
- `${file%%/*}`：删掉第一个 `/` 及其右边的字符串：(空值)
- `${file%.*}`：删掉最后一个 `.` 及其右边的字符串：`/dir1/dir2/dir3/my.file`
- `${file%%.*}`：删掉第一个 `.` 及其右边的字符串：`/dir1/dir2/dir3/my`

记忆的方法为：

- `#` 是去掉左边（键盘上 `#` 在 `$` 的左边）
- `%` 是去掉右边（键盘上 `%` 在 `$` 的右边）
- 单一符号是最小匹配；两个符号是最大匹配

- `${file:0:5}`：提取最左边的 5 个字节：`/dir1`
- `${file:5:5}`：提取第 5 个字节右边的连续 5 个字节：`/dir2`

也可以对变量值里的字符串作替换：

- `${file/dir/path}`：将第一个 `dir` 替换为 `path`：`/path1/dir2/dir3/my.file.txt`
- `${file//dir/path}`：将全部 `dir` 替换为 `path`：`/path1/path2/path3/my.file.txt`
