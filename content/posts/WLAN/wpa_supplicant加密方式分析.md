---
title: "wpa_supplicant加密方式分析"
date: 2022-02-21T09:32:00+08:00
lastmod: 2022-07-19T16:29:00+08:00
draft: false
categories: ["WLAN"]
cnblogsId: 15917493
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15917493.html"
cnblogsMarkdown: true
---

## 简述

wpa_supplicant：

- 配置 WPA，此时只有 WPA 一个信息元素
- 配置 pairwise 为 TKIP，pairwise 为 TKIP，group 为 TKIP
- 配置 pairwise 为 CCMP，pairwise 为 CCMP，group 为 CCMP
- 配置 pairwise 为 `CCMP TKIP`，配置 GROUP 为 CCMP，pairwise 为 CCMP，group 为 CCMP
- 配置 pairwise 为 `CCMP TKIP`，配置 GROUP 为 `CCMP TKIP`，pairwise 为 CCMP，group 为 TKIP
- 配置 WPA，默认不配置：单播 CCMP，组播：TKIP
- 配置 RSN：默认不配置，单播 CCMP，组播：TKIP
- 不配置 RSN 和 WPA。默认使用 RSN，单播 CCMP，组播 TKIP

```conf
wpa = 1   # WPA
wpa = 2   # RSN
wpa = 3   # WPA/RSN
```
