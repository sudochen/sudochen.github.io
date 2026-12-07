---
title: "ipq95xx rdp433 烧写运行 openwrt25"
date: 2026-08-14T15:57:00+08:00
draft: false
categories: ["OpenWRT", "QSDK"]
tags: ["IPQ95xx", "bootargs", "刷机"]
---

测试文章：OpenWRT / QSDK 分类。

注意不要直接用默认 `bootipq`，它会自动追加 bootargs。可参考：

```text
bootargs=console=ttyMSM0,115200n8 ubi.mtd=rootfs rootfstype=squashfs rootwait
```
