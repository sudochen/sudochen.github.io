---
title: "i2ctools工具使用"
date: 2024-05-22T15:24:00+08:00
lastmod: 2024-06-17T14:36:00+08:00
draft: false
categories: ["Linux驱动"]
cnblogsId: 18206359
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/18206359.html"
cnblogsMarkdown: true
---

用i2cdetect检测有几组i2c总线在系统上，输入：./i2cdetect -l

![](/images/linux-drivers-i2ctools-i2ctools-01.png)

用i2cdetect检测挂载在i2c总线上器件，输入 ./i2cdetect -r -y 0

![](/images/linux-drivers-i2ctools-i2ctools-02.png)

我们可以看到有0x50，0x51，0x56三个地址可以用

用i2cdump查看器件所有寄存器的值，这个很有用，输入 ./i2cdump -f -y 0 0x56

![](/images/linux-drivers-i2ctools-i2ctools-03.png)

用i2cget读取单个寄存器值

![](/images/linux-drivers-i2ctools-i2ctools-04.png)

用i2cset设置单个寄存器值，

![](/images/linux-drivers-i2ctools-i2ctools-05.png)
