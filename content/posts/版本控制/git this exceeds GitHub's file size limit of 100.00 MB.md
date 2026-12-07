---
title: "git this exceeds GitHub's file size limit of 100.00 MB"
date: 2022-09-14T17:21:00+08:00
lastmod: 2022-09-14T17:21:00+08:00
draft: false
categories: ["版本控制"]
cnblogsId: 16693834
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16693834.html"
cnblogsMarkdown: true
---

rootfs/hdc-0.11.img为提示过大的文件

在网上找的命令如下

git filter-branch -f --index-filter "git rm -rf --cached --ignore-unmatch rootfs/hdc-0.11.img" -- --all、

执行完成后继续push即可
