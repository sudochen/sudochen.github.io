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

![](/images/linux-drivers-spi-protocol-cpol-1-kong-xian-zhuang-tai-shi-sclkbao-chi-gao-dian-ping-01.png)

**CPHA就是决定数据位传输是从第一个时钟(SCLK)边沿开始，还是第二个从二个时钟(SCLK)边沿开始。**

CPHA=0：数据从第一个时钟(SLCK)边沿开始采集

CPHA=1：数据从第二个时钟(SLCK)边沿开始采集

![](/images/linux-drivers-spi-protocol-cpha-1-shu-ju-cong-di-er-ge-shi-zhong-slck-bian-yan-kai-shi-cai-ji-02.png)

# **模式0(CPOL=0，CPHA=0)**

模式0特性：

CPOL = 0：空闲时是低电平，第1个跳变沿是上升沿，第2个跳变沿是下降沿

CPHA = 0：数据在第1个跳变沿（上升沿）采样

![](/images/linux-drivers-spi-protocol-mo-shi0-cpol-0-cpha-0-03.png)

# **模式1(CPOL=0，CPHA=1)**

模式1特性：

CPOL = 0：空闲时是低电平，第1个跳变沿是上升沿，第2个跳变沿是下降沿

CPHA = 1：数据在第2个跳变沿（下降沿）采样

![](/images/linux-drivers-spi-protocol-mo-shi1-cpol-0-cpha-1-04.png)

# **模式2(CPOL=1，CPHA=0)**

CPOL = 1：空闲时是高电平，第1个跳变沿是下降沿，第2个跳变沿是上升沿

CPHA = 0：数据在第1个跳变沿（下降沿）采样

![](/images/linux-drivers-spi-protocol-mo-shi2-cpol-1-cpha-0-05.png)

# **模式3(CPOL=1，CPHA=1)**

CPOL = 1：空闲时是高电平，第1个跳变沿是下降沿，第2个跳变沿是上升沿

CPHA = 1：数据在第2个跳变沿（上升沿）采样

![](/images/linux-drivers-spi-protocol-mo-shi3-cpol-1-cpha-1-06.png)

 原文地址：https://baijiahao.baidu.com/s?id=1725712261516963030𝔴=spider&for=pc
