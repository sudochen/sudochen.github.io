---
title: "hostapd加密方式分析"
date: 2022-02-21T09:39:00+08:00
lastmod: 2022-07-19T16:29:00+08:00
draft: false
categories: ["WLAN"]
cnblogsId: 15917520
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15917520.html"
cnblogsMarkdown: true
---

## 综述

在 hostapd 中，如果配置了算法则使用相应的算法，如果没有指定 hostapd 有其默认的选择机制，如下：

```conf
#wpa=3
wpa_pairwise=CCMP TKIP
nl80211: pairewise_ciphers = CCMP TKIP
nl80211: group_cipher = TKIP
```

```conf
#wpa=3
wpa_pairwise=CCMP
nl80211: pairewise_ciphers = CCMP
nl80211: group_cipher = CCMP
```

```conf
#wpa=3
wpa_pairwise=TKIP
nl80211: pairewise_ciphers = TKIP
nl80211: group_cipher = TKIP
```

```conf
#wpa=3
```

如果 `wpa_pairwise` 不配置，有 RSN 和 WPA 信息元素，单播组播都为 TKIP。

```conf
#wpa=1
```

如果 `wpa_pairwise` 不配置，只有 WPA 信息元素，单播组播都为 TKIP。

```conf
#wpa=2
```

如果 `wpa_pairwise` 不配置，只有 RSN 信息元素，算法都为 TKIP。

组播算法自动选择，如果没有设置组播算法则使用单播的算法，如果有多个算法，则 TKIP 的优先级最高。
