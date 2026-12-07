---
title: "minigui编译"
date: 2016-10-10T13:49:00+08:00
lastmod: 2016-10-10T13:49:00+08:00
draft: false
categories: ["未分类"]
cnblogsId: 5945514
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/5945514.html"
cnblogsMarkdown: true
---

1, libminigui修改单
file: src/kernel/desktop.c 
func: def_mouse_handler 
keywords: MSG_DT_RBUTTONUP break;
取消libminigui的右键菜单

2, 编译选项
./configure --prefix=/usr --disable-screensaver --disable-splash --disable-static
--disable-screensaver 不要屏保
--disable-splash 不要初始化的splash界面
--disable-static 不要静态库
