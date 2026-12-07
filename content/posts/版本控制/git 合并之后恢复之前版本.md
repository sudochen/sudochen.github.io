---
title: "git 合并之后恢复之前版本"
date: 2022-10-08T09:05:00+08:00
lastmod: 2022-10-08T09:06:00+08:00
draft: false
categories: ["版本控制"]
cnblogsId: 16767916
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16767916.html"
cnblogsMarkdown: true
---

1.  第一步：git checkout  [分支]    切换到要恢复的分支上
2.  git reflog     查看历史版本号，找到要恢复的版本号
3.  git reset --hard  <版本号>    将本地代码回退到指定版本
4.  git push -f   将本地代码强制提交，覆盖远程git服务器代码
