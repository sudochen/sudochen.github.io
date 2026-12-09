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

```bash
# 2min 后关机，并通知在线者
shutdown +2 "The machine will shutdown"

# 立刻关机，其中 now 相当于时间为 0；halt、poweroff 也可以关机，或者直接 init 0
shutdown -h now

# 系统将在今晚的 8:30 关机
shutdown -h 20:30

# 系统再过十分钟后自动关机
shutdown -h +10
```
