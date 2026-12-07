---
title: "Vim TAB和空格互转"
date: 2019-12-06T10:09:00+08:00
lastmod: 2023-09-22T17:58:00+08:00
draft: false
categories: ["VIM"]
cnblogsId: 11993623
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/11993623.html"
cnblogsMarkdown: true
---

最近遇到一个问题： 
源文件文件原来的缩进是2空格，现在想把它变成4个空格。（注意，源文件中的缩进都已经用空格替换了）。

空格转TAB

:set ts=4
:set noexpandtab
:%retab!

TAB转空格
:set ts=4
:set expandtab
:%retab!

使Tab可见
:setlocal list

--------------------- 
作者：	轮子学长 
来源：	CSDN 
原文：	https://blog.csdn.net/windeal3203/article/details/67638038
