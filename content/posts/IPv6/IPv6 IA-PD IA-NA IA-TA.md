---
title: "IPv6 IA-PD IA-NA IA-TA"
date: 2022-02-25T10:21:00+08:00
lastmod: 2024-06-18T17:16:00+08:00
draft: false
categories: ["IPv6"]
cnblogsId: 15934773
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15934773.html"
cnblogsMarkdown: true
---

**名词说明**

IPv6中的IA代表"Identity Association"，而PD、NA和TA则为IA的子类型：

- IA-PD（Identity Association for Prefix Delegation）：用于代表IPv6路由器向用户分配IPv6地址前缀的标识关联。通常在IPv6路由器向辖域内的设备提供IPv6地址前缀时使用。

- IA-NA（Identity Association for Non-temporary Address）：用于代表IPv6地址的标识关联，这些地址不是临时地址，而是固定的全局IPv6地址。这通常用于为设备分配固定的IPv6地址。

- IA-TA（Identity Association for Temporary Address）：用于代表IPv6临时地址的标识关联，这些地址是一种保护隐私的地址，通常在设备需要匿名性时使用。

这些标识关联（IA）以及它们的子类型在IPv6协议中用于管理和配置IPv6地址，以满足不同场景下对IPv6地址分配的需求。
