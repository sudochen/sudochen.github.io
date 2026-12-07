---
title: "qsdk编译，make menuconfig 出问题"
date: 2022-05-16T09:38:00+08:00
lastmod: 2022-07-19T16:11:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 16275824
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16275824.html"
cnblogsMarkdown: true
---

# 原文链接：https://segmentfault.com/q/1010000014899536

# [qsdk编译，make menuconfig 出问题](https://segmentfault.com/q/1010000014899536)

发布于 2018-05-17

```bash
hades @hades :~/repo/qsdk $ make menuconfing Collecting package info:
done make[ 2]: Entering directory '/home/hades/repo/qsdk/scripts/config' zconf.tab. o: In function `zconflex': zconf.tab.c:(.text+0x22f5): undefined reference to `kconf_id_lookup ' zconf.tab.c:(.text+0x2447): undefined reference to `kconf_id_lookup' collect2: error: ld returned 1 exit status : recipe for target 'conf' failed make[ 2]: *** [conf] Error 1 make[ 2]: Leaving directory '/home/hades/repo/qsdk/scripts/config' /home/hades/repo/qsdk/ include/toplevel. mk: 80: recipe for target 'scripts/config/conf' failed make[ 1]: *** [scripts/config/conf] Error 2 /home/hades/repo/qsdk/ include/toplevel. mk: 146: recipe for target 'menuconfing' failed make: *** [menuconfing] Error 2 hades @hades :~/repo/qsdk $
```

无解，找不出问题！！

[openwrt](https://segmentfault.com/t/openwrt)[linux](https://segmentfault.com/t/linux)[高通](https://segmentfault.com/t/%E9%AB%98%E9%80%9A)

[![](/images/cnblogs/2365965135-590a935f393f1_big64-45e3b0de15.img)**hades**](https://segmentfault.com/u/hades_5907f30ef07ed)

- 57

[发布于 2018-05-17](https://segmentfault.com/q/1010000014899536/a-1020000014901204)

✓ 已被采纳

在scripts/config/
zconf.hash.c
zconf.hash.c_shipped
两个文件中`kconf_id_lookup`前加入：

#ifdef __GNUC_STDC_INLINE__ __attribute__ ((__gnu_inline__)) #endif

![](/images/cnblogs/625882-20220516093744283-1527335650-9de46d9f42.png)

[回复](https://segmentfault.com/q/1010000014899536###)

[**iChenwin**](https://segmentfault.com/u/ichenwin)：

编译Openwrt时也碰到同样问题，此方法有效，谢谢?

[回复](https://segmentfault.com/q/1010000014899536###)2019-08-27
