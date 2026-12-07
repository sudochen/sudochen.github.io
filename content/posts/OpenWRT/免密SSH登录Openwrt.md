---
title: "免密SSH登录Openwrt"
date: 2026-01-26T13:49:00+08:00
lastmod: 2026-01-26T13:49:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 19532974
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/19532974.html"
cnblogsMarkdown: true
---

1，在本地使用ssh-keygen生成rsa keygen， ssh-keygen -b 1024 -t rsa

2，拷贝公钥到目标板上，scp ~/.ssh/id_rsa.pub root@IP:/etc/dropbear/authorized_keys

3，使用ssh登录一次，后续就可免密登录了
