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

![](/images/cnblogs/625882-20240522152125100-552462264-588bea453c.png)

用i2cdetect检测挂载在i2c总线上器件，输入 ./i2cdetect -r -y 0

![](/images/cnblogs/625882-20240522152145060-1981543352-4c8d3bd7da.png)

我们可以看到有0x50，0x51，0x56三个地址可以用

用i2cdump查看器件所有寄存器的值，这个很有用，输入 ./i2cdump -f -y 0 0x56

![](/images/cnblogs/625882-20240522152224711-115282090-c2b3f16f9e.png)

用i2cget读取单个寄存器值

![](/images/cnblogs/625882-20240522152312691-1239803462-71ac5caea8.png)

用i2cset设置单个寄存器值，

![](/images/cnblogs/625882-20240522152300941-2061391829-5fd4afd9d8.png)
