---
title: "Gobinet和QMI-WWAN"
date: 2023-06-21T09:19:00+08:00
lastmod: 2023-06-21T09:19:00+08:00
draft: false
categories: ["Linux驱动"]
cnblogsId: 17495423
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17495423.html"
cnblogsMarkdown: true
---

高通Gobi无线宽带芯片技术，只需一个模块即可支持多种移动宽带网络

QMI是Qualcom Message Interface的简称，Gobinet和QMI-WWAN的作用是一样的

都是Linux上高通模块的驱动程序，分界线就是linux3.4内核，

之前高通的QMI-WWAN并没有添加到linux内核中，

所以高通就开发了Gobinet软件包，包括4G驱动和4G拨号程序，

但是linux3.4内核已经把QMI添加到内核中，

所有以3.4以后的内核使用高通方案的4G模块就不需要这么麻烦了，

3.4的Gobinet驱动名字就叫做qmi_wwan
