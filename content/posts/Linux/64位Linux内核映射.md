---
title: "64位Linux内核映射"
date: 2022-05-11T14:06:00+08:00
lastmod: 2022-05-11T14:06:00+08:00
draft: false
categories: ["Linux"]
cnblogsId: 16257714
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16257714.html"
cnblogsMarkdown: true
---

对于Linux 64位系统，理论上，64bit内存地址可用空间为0x0000000000000000 ~ 0xFFFFFFFFFFFFFFFF（16位十六进制数），这是个相当庞大的空间，Linux实际上只用了其中一小部分（256T）。

Linux64位操作系统仅使用低47位，高17位做扩展（只能是全0或全1）。所以，实际用到的地址为空间为0x0000000000000000 ~ 0x00007FFFFFFFFFFF（user space）和0xFFFF800000000000 ~ 0xFFFFFFFFFFFFFFFF（kernel space）,其余的都是unused space。

user space 也就是用户区由以下几部分组成：代码段，数据段，BSS段，heap，stack

![](/images/misc-linux64-kernel-map-user-space-ye-jiu-shi-yong-hu-qu-you-yi-xia-ji-bu-fen-zu-cheng-dai-ma-duan-shu-ju-duan-bssduan-h-01.png)

 ![](/images/misc-linux64-kernel-map-user-space-ye-jiu-shi-yong-hu-qu-you-yi-xia-ji-bu-fen-zu-cheng-dai-ma-duan-shu-ju-duan-bssduan-h-02.png)

————————————————
版权声明：本文为CSDN博主「rayylee」的原创文章，遵循CC 4.0 BY-SA版权协议，转载请附上原文出处链接及本声明。
原文链接：https://blog.csdn.net/hbuxiaofei/article/details/109517919
