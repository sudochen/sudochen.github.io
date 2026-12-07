---
title: "notepad++每两个字符添加一个空格"
date: 2024-01-22T10:14:00+08:00
lastmod: 2024-01-22T10:14:00+08:00
draft: false
categories: ["VIM"]
cnblogsId: 17979400
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17979400.html"
cnblogsMarkdown: true
---

使用notepad的正则

查找目标

([0-9]|[a-f]|[A-F])([0-9]|[a-f]|[A-F])

替换为

($1$2 )
