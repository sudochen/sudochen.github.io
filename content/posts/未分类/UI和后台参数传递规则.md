---
title: "UI和后台参数传递规则"
date: 2022-02-21T09:48:00+08:00
lastmod: 2022-07-19T16:31:00+08:00
draft: false
categories: ["未分类"]
cnblogsId: 15917551
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15917551.html"
cnblogsMarkdown: true
---

发现的一个问题
UI->CGI->后台配置系统
UI上没有a参数，后台CGI发现UI没有a参数则给了a一个模式参数a=1，然后后台就把a=1配置进入了
我们预想的是如果UI上没有a参数，这后台的a保持不变，但是由于CGI设置了一个默认参数导致a变化

由于有多个UI（多个）同时通过CGI进行配置，因此对于UI没有的参数，CGI不应当设置默认参数，这样后台配置系统检测不到此参数则保持不变，对于UI上需要配置或者删除的参数，则参数一定要有一个明确的值
