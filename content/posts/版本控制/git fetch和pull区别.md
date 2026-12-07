---
title: "git fetch和pull区别"
date: 2022-04-24T14:25:00+08:00
lastmod: 2022-09-14T15:11:00+08:00
draft: false
categories: ["版本控制"]
cnblogsId: 16185608
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16185608.html"
cnblogsMarkdown: true
---

git中的fetch和pull都是从远程仓库拉取代码到本地，其不同点如下

git pull会自动合并，而git fetch需要手动合并

``` c
git fetch origin master:dev　　从origin的master分支获取代码到本地的dev分支
git diff master dev　　　　　　 比较master和dev分支，这样可以清楚的看到修改记录
git merge dev　　　　　　　　　　将dev分支合并到master（此时必须在master分支下）
git branch -d dev　　　　　　　 删除dev分支

而
git pull orgin master　　　　　会将上面所有的一步完成
```
