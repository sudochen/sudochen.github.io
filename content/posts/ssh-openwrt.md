---
title: "免密 SSH 登录 OpenWrt"
date: 2026-01-26T13:49:00+08:00
draft: false
categories: ["OpenWRT", "Shell"]
tags: ["SSH", "dropbear"]
---

测试文章：同一篇文章可属于多个分类。

1. `ssh-keygen -t rsa`
2. 把公钥拷到 `/etc/dropbear/authorized_keys`
3. 再登录即可免密
