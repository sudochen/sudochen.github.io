---
title: "禁用Ubuntu Release TLS更新"
date: 2023-10-16T14:34:00+08:00
lastmod: 2024-11-18T09:09:00+08:00
draft: false
categories: ["Linux应用"]
cnblogsId: 17767283
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17767283.html"
cnblogsMarkdown: true
---

在使用ubuntu进行开发，会有如下提示

Welcome to Ubuntu 12.04.5 LTS (GNU/Linux 3.4.0-030400-generic i686)
 * Documentation:  https://help.ubuntu.com/
New release '14.04.1 LTS' available.
Run 'do-release-upgrade' to upgrade to it.

禁用方法：
vim /etc/update-manager/release-upgrades
设置Prompt=never

或者修改自动更新程序的配置文件也可以，同时更新 /etc/apt/apt.conf.d/10periodic 和 /etc/apt/apt.conf.d/20auto-upgrades：

    APT::Periodic::Update-Package-Lists "1";
    APT::Periodic::Unattended-Upgrade "1";

改为

    APT::Periodic::Update-Package-Lists "0";
    APT::Periodic::Unattended-Upgrade "0";
