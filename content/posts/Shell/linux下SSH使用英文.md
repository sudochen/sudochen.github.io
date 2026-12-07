---
title: "linux下SSH使用英文"
date: 2022-09-15T10:50:00+08:00
lastmod: 2022-09-15T10:50:00+08:00
draft: false
categories: ["Shell"]
cnblogsId: 16695788
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16695788.html"
cnblogsMarkdown: true
---

有时候为了方便使用，安装Linux时使用中文，但是在SSH又希望使用英文

修改~/.bashrc文件，在最后加上如下即可

export LANGUAGE=en_US:en

export LANG=en_US.UTF-8
