---
title: "Linux延时关机"
date: 2022-02-24T10:10:00+08:00
lastmod: 2022-02-24T10:10:00+08:00
draft: false
categories: ["Linux应用"]
cnblogsId: 15930473
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15930473.html"
cnblogsMarkdown: true
---

04.shutdown +2 "The machine will shutdown" # 2min 后关机，并通知在线者
05.shutdown -h now      立刻关机，其中now相当于时间为0,halt,poweroff也可以关机,或者直接init 0
06.shutdown -h 20:30    系统将在今晚的8:30关机
07.shutdown -h +10      系统再过十分钟后自动关机.
