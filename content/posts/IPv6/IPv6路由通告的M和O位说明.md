---
title: "IPv6路由通告的M和O位说明"
date: 2022-02-25T09:28:00+08:00
lastmod: 2022-07-19T15:11:00+08:00
draft: false
categories: ["IPv6"]
cnblogsId: 15934534
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15934534.html"
cnblogsMarkdown: true
---

在IPv6的环境里，Router的介面会定期的使用multicast发出Router Advertisement (RA)。

这个RA包含了ipv6 prefix信息。 电脑的网路卡收到RA之后，会利用这个Prefix再加上网路卡的Interface ID (通常是使用EUI-64来取得)组合成128 bits的IPv6位址。

在RA里面有两个重要的位，M bit与O bit。

M: Managed Address Configuration 这个bit 如果是1，代表要请电脑另外再去跟DHCPv6 要IPv6 Prefix

O: Other Configuration 这个bit 如果是1，代表请电脑去跟DHCPv6 要DNS 等等资讯。

我们常听到的stateful DHCPv6 与stateless DHCPv6，就是由M bit 与O bit 的组合不同而来的。

M=1, O=0 or 1:所有资讯(包括Prefix、DNS等等资讯)都请电脑使用DHCPv6取得。( Stateful DHCPv6 )

M=0, O=1:使用RA里面的Prefix，但是DNS等等资讯请电脑使用DHCPv6取得。( Stateless DHCPv6 )

M=0, O=0:电脑将只得到Prefix，无法取得DNS等资讯。( Stateless autoconfiguration )
