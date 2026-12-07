---
title: "linux0.11 minix文件系统"
date: 2023-02-17T10:16:00+08:00
lastmod: 2023-02-17T15:19:00+08:00
draft: false
categories: ["Linux0.11"]
cnblogsId: 17129213
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17129213.html"
cnblogsMarkdown: true
---

在linux0.11中使用minix文件系统，

minix文件系统布局

![](/images/cnblogs/625882-20230217101525427-1365192720-ed7b05a7f1.png)

-  BlankBlock，也称为BootBlock引导块，引导块是总是存储在第一个块。在系统启动时，它包含了引导加载程序的加载和运行一个操作系统。这个块通常和文件系统没有关系
- SuperBlock，用来存放整个文件系统的元信息, 比如磁盘大小, i节点数目, 虚拟块数目, 数据块起始块，Magic nubmer 等
- i 节点位图, 这些块每个位都对应一个 i 节点,
-
