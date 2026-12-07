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

#简述
wpa_supplicant
配置WPA，此时只有WPA一个信息元素
配置pairwise为TKIP，pairewise为TKIP，group为TKIP
配置pairwise为CCMP，pairewise为CCMP，group为CCMP
配置pairwise为CCMP TKIP，配置GROUP为CCMP，pairewise为CCMP，group为CCMP
配置pairwise为CCMP TKIP，配置GROUP为CCMP TKIP，pairewise为CCMP，group为TKIP
配置WPA，默认不配置：单播CCMP，组播：TKIP
配置RSN：默认不配置，单播CCMP，组播：TKIP
不配置RSN和WPA。默认使用RSN，单播CCMP，组播TKIP
wpa = 1 WPA
wpa = 2 RSN
wpa = 3 WPA/RSN
