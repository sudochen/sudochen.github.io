---
title: "OpenWRT QSDK"
date: 2022-03-04T11:16:00+08:00
lastmod: 2022-07-19T16:12:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 15963526
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15963526.html"
cnblogsMarkdown: true
---

QSDK(QCA Softeware Development Kits)，是高通基于OpenWRT增加自有代码的开发套件，使用QSDK首先需要repo工具，如何获取repo工具，自行搜索

# 使用repo获取QSDK

本文以IPQ40xx平台在QSDK SPF11.3为例进行说

repo工具需要一个`manifest文件，此文件是一个xml的文件，不同的芯片以及版本有不同的文件，详细可参考高通的文档。`

repo init -u git://codeaurora.org/quic/qsdk/releases/manifest/qstak -b release -m caf_AU_LINUX_QSDK_NHSS.QSDK.11.3_TARGET_ALL.12.0.5871.00.6148.xml

repo sync -j8 --no-tags -qc

以上命令获取QSDK框架，命令执行时间较长，执行完毕后的文件结构如下：

```text
meta-scripts   存放用于生成高通single和apps镜像的配置和脚本
qsdk           OpenWRT源码
skales         存放一些开源工具和自由工具，make-arm,package等
tools          一些配置和（xml）和相关工具
```

执行完毕后根据高通的手册进行文件拷贝和编译，首次编译需要时间较长，在双核2.9GHz的CPU上编译5个小时。
