---
title: "以太网 EthernetII / LLC / SNAP 判断"
date: 2026-04-17T11:50:00+08:00
draft: false
categories: ["Linux网络", "WLAN"]
tags: ["Ethernet", "LLC", "抓包"]
---

测试文章：Linux网络 / WLAN 分类。

| 字段 | Ethernet II | 802.3 + LLC/SNAP |
|------|-------------|------------------|
| 第 3 字段 | Type | Length |
| LLC/SNAP | 无 | 有（共 8B） |
