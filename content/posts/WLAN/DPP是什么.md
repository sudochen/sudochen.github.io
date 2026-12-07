---
title: "DPP是什么"
date: 2024-01-03T15:12:00+08:00
lastmod: 2024-01-03T15:12:00+08:00
draft: false
categories: ["WLAN"]
cnblogsId: 17943244
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17943244.html"
cnblogsMarkdown: true
---

CONFIG_DPP

Android 10支持WiFi Easy Connect，也称为（Device Provisioning Protocol - DPP）
WiFI Easy Connect由WiFi联盟推出，是WPS的替代方案，WPS在Android 9已经禁用
WiFi Easy Connect提供了一种简单且安全的方法用于将WiFI设备连接到网络
支持 DPP 需要滿足以下條件：
    支持 DPP 的 Linux 核心补丁：
        cfg80211
        NL80211
    支持 DPP 的wpa_supplicant
    支持 DPP 的 Wi-Fi 驱动程序
    支持 DPP 的 Wi-Fi 软件
如果需要支持WiFi Easy Connect，需在wpa_supplicant的配置中打开CONFIG_DDP=y
