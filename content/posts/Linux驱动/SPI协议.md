---
title: "SPI协议"
date: 2024-05-06T09:09:00+08:00
lastmod: 2024-06-18T08:53:00+08:00
draft: false
categories: ["Linux驱动"]
cnblogsId: 18174258
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/18174258.html"
cnblogsMarkdown: true
---

**CPOL就是决定SCLK这个时钟信号线，在没有数据传输的时候的电平状态。**

CPOL=0：空闲状态时，SCLK保持低电平

CPOL=1：空闲状态时，SCLK保持高电平

![](/images/cnblogs/625882-20240506090538825-957015544-7ac5aba94f.png)

**CPHA就是决定数据位传输是从第一个时钟(SCLK)边沿开始，还是第二个从二个时钟(SCLK)边沿开始。**

CPHA=0：数据从第一个时钟(SLCK)边沿开始采集

CPHA=1：数据从第二个时钟(SLCK)边沿开始采集

![](/images/cnblogs/625882-20240506090547562-172981914-4b8eacee5a.png)

# **模式0(CPOL=0，CPHA=0)**

模式0特性：

CPOL = 0：空闲时是低电平，第1个跳变沿是上升沿，第2个跳变沿是下降沿

CPHA = 0：数据在第1个跳变沿（上升沿）采样

![](/images/cnblogs/625882-20240506090642039-508227329-3f61bc5a2d.png)

# **模式1(CPOL=0，CPHA=1)**

模式1特性：

CPOL = 0：空闲时是低电平，第1个跳变沿是上升沿，第2个跳变沿是下降沿

CPHA = 1：数据在第2个跳变沿（下降沿）采样

![](/images/cnblogs/625882-20240506090657672-122318822-46537b9619.png)

# **模式2(CPOL=1，CPHA=0)**

CPOL = 1：空闲时是高电平，第1个跳变沿是下降沿，第2个跳变沿是上升沿

CPHA = 0：数据在第1个跳变沿（下降沿）采样

![](/images/cnblogs/625882-20240506090716388-634212704-df0716ea09.png)

# **模式3(CPOL=1，CPHA=1)**

CPOL = 1：空闲时是高电平，第1个跳变沿是下降沿，第2个跳变沿是上升沿

CPHA = 1：数据在第2个跳变沿（上升沿）采样

![](/images/cnblogs/625882-20240506090732767-1456487010-65eaca9fb2.png)

 原文地址：https://baijiahao.baidu.com/s?id=1725712261516963030𝔴=spider&for=pc
