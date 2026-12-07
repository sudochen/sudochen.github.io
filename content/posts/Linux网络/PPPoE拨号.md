---
title: "PPPoE拨号"
date: 2023-02-06T14:23:00+08:00
lastmod: 2023-02-06T14:23:00+08:00
draft: false
categories: ["Linux网络"]
cnblogsId: 17095308
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17095308.html"
cnblogsMarkdown: true
---

PPPoE（Point to Point Protocol over Ethernet，基于以太网的点对点协议）包含发现（Discovery）和会话（Session）两个阶段，发现阶段是无状态的，以太网类型为0x9963，目的是获取对端的MAC地址并建立一个唯一的Session ID，发现阶段完成后就进入PPP会话阶段会话阶段的以太网烈性为0x8864。

发现阶段

整个阶段流程图如下，

![](/images/cnblogs/625882-20230206142117956-322893844-2d9425138f.png)

![](/images/cnblogs/625882-20230206142200910-1422020505-17dde7d140.png)

参考

https://www.cnblogs.com/michaelchemic/p/16151976.html

https://blog.csdn.net/qq_47529104/article/details/123119381
