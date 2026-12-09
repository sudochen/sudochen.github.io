---
title: "build-target-host"
date: 2022-02-24T09:52:00+08:00
lastmod: 2022-07-19T16:00:00+08:00
draft: false
categories: ["Linux"]
cnblogsId: 15930368
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15930368.html"
cnblogsMarkdown: true
---

我们需要在x86下编译一个运行于arm上的编译器gcc，这个gcc产生mips平台的目标代码。那么我们的配置方式是： --build=x86 --host=arm --target=mips （仅是示意，方便理解，具体写法请google）
