---
title: "ubuntu 64位系统运行32位程序"
date: 2022-09-26T16:58:00+08:00
lastmod: 2022-09-26T16:58:00+08:00
draft: false
categories: ["Linux应用"]
cnblogsId: 16731563
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16731563.html"
cnblogsMarkdown: true
---

以下方法在ubuntu16.04实测通过，需安装如下软件包

```bash
apt-get install libc6:i386
apt-get install lib32stdc++6:i386
apt-get install libstdc++6:i386
apt-get install libncurses5:i386
apt-get install libgpm2:i386
apt-get install zlib1g:i386
apt-get install libmpc-dev:i386
```
