---
title: "OpenWRT 下配置IPv6 NAT"
date: 2022-02-25T09:56:00+08:00
lastmod: 2022-07-19T15:11:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 15934641
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15934641.html"
cnblogsMarkdown: true
---

1. 安装kmod-ipt-nat6
opkg update
opkg install kmod-ipt-nat6
2. 关闭sourcefilter
uci set network.wan6.sourcefiter=0
uci commit network
ifup wan6
3. 设置IPv6前缀
这里的前缀会分配给内网主机，设置为
dc00::/48	这样大多数浏览器会优先使用IPv6
fc00::/48	则大多数浏览器会优先使用IPv4
这是因为dc00::/48是以2开头的公网地址，因此浏览器会优先IPv6
4. 设置DHCPv6
是能总是通告默认路由
5. 增加NAT规则
ip6tables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
这里的eth0是wan口的物理地址
