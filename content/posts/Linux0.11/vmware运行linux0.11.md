---
title: "vmware运行linux0.11"
date: 2023-02-22T10:21:00+08:00
lastmod: 2023-02-22T10:27:00+08:00
draft: false
categories: ["Linux0.11"]
cnblogsId: 17143414
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/17143414.html"
cnblogsMarkdown: true
---

在使用vmware运行linux0.11之前，需要使用qemu-img工具将raw格式的硬盘转化为vmdk格式，如下

qemu-img convert -f raw -O vmdk rootfs/hdc-0.11.img rootfs/hdc-0.11.vmdk

1，配置使用软盘镜像文件，文件选择编译的内核文件

2，配置硬盘使用现有的硬盘，也就是使用qemu-img工作转换后的vmdk文件，使用IDE接口硬盘

3，新建虚拟机选择“其他”操作系统，内存16MB即可

虚拟配置如下：

![](/images/cnblogs/625882-20230222101803294-1304735900-7903f36098.png)

配置完成后启动如下，使用vmware15：

![](/images/cnblogs/625882-20230222102530801-429548218-289cf60dcb.png)

以上例子使用硬盘作为根文件系统，也可以根据配置使用RAMDISK或者软盘。
