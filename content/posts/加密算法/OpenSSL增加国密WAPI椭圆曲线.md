---
title: "OpenSSL增加国密WAPI椭圆曲线"
date: 2023-10-10T09:31:00+08:00
lastmod: 2025-01-02T09:41:00+08:00
draft: false
categories: ["加密算法"]
cnblogsId: 17753779
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17753779.html"
cnblogsMarkdown: true
---

增加WAPI椭圆曲线先增加OID，OpenSSL的增加OID非常简单，如下

1, cd openssl/crypto/objects

2，vim objects.txt 增加如下图格式的参数

![](/images/cnblogs/625882-20231010092748433-1369576932-d73cd02e60.png)

如上图所示，左半部分是OID，右半部分是名字

3, make update

![](/images/cnblogs/625882-20231010092822497-1355799469-3c3561d897.png)

 忽略错误，我们主要目的是生成obj_mac.num obj_mac.h obj_data.h等文件

4，grep 192v4 * -r -n

![](/images/cnblogs/625882-20231010092840292-703415641-2db6d05dd7.png)

5，到此WAPI曲线的OID已经加入代码了，再结合GmSSL的早期版本增加椭圆曲线即可
