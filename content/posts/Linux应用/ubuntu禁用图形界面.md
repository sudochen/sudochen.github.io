---
title: "ubuntu禁用图形界面"
date: 2023-10-16T09:58:00+08:00
lastmod: 2023-10-16T09:58:00+08:00
draft: false
categories: ["Linux应用"]
cnblogsId: 17766750
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17766750.html"
cnblogsMarkdown: true
---

![](/images/cnblogs/625882-20231016095522031-1492136917-9ea8473d7b.png)

1，查询默认的启动级别： systemctrl get-default

2，设置命令行模式：systemctrl set-default multi-user.target

3，设置图形模式：systemctl set-default graphical.target
