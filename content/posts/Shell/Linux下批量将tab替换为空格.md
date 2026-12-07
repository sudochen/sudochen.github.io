---
title: "Linux下批量将tab替换为空格"
date: 2022-09-23T09:28:00+08:00
lastmod: 2022-09-23T09:31:00+08:00
draft: false
categories: ["Shell"]
cnblogsId: 16721588
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16721588.html"
cnblogsMarkdown: true
---

网上找到命令，实测有效记录一下

find . -type f -exec sed -i.orig 's/\t/    /g' {} +

如果是所有的c文件

find . –name *.c -exec sed -i.orig 's/\t/    /g' {} +
