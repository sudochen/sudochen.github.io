---
title: "Linux work线程命名"
date: 2020-11-26T09:28:00+08:00
lastmod: 2022-02-25T16:01:00+08:00
draft: false
categories: ["Linux驱动"]
cnblogsId: 14040592
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/14040592.html"
cnblogsMarkdown: true
---

https://www.kernel.org/doc/Documentation/kernel-per-CPU-kthreads.txt
https://lkml.org/lkml/2013/3/19/661

根据kernel.org，语法为kworker/%u:%d%s (cpu, id, priority)。 u指定一个特殊的CPU，即未绑定的cpu，这意味着kthread当前未绑定。

具有负值良好值的工作队员工人的名字后缀为“H”。 （来源）

作者:Ramesh,Jan
