---
title: "useradd和adduser"
date: 2023-01-04T09:28:00+08:00
lastmod: 2024-11-07T14:29:00+08:00
draft: false
categories: ["Shell"]
cnblogsId: 17023959
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17023959.html"
cnblogsMarkdown: true
---

首先说结论，创建用户和删除用户

创建用户：adduser

删除用于：userdel -r

区别，在Federa，Centos，Redhat下，useradd和adduser是没有区别的，都会创建用户，并在/home下创建目录，但是在Debian，Ubuntu下，useradd不会在/home下自动创建与用户名同名的用户目录，不会自动选择shell版本，也没有设置密码，那么这个用户是不能登录的，需要使用passwd命令修改密码。userdel只能删除用户，但是不能删除用户用户，使用userdel -r可删除用户目录
