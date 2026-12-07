---
title: "mtd mtdblock"
date: 2022-05-19T11:03:00+08:00
lastmod: 2023-10-18T11:41:00+08:00
draft: false
categories: ["MTD"]
cnblogsId: 16287769
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16287769.html"
cnblogsMarkdown: true
---

# MTD设备

/dev/mtdN设备/dev/mtdN 是MTD架构中实现的mtd分区所对应的字符设备(将mtd设备分成多个区，每个区就为一个字符设备，其里面添加了一些ioctl，支持很多命令，如MEMGETINFO，MEMERASE等。
mtd-utils中的erase write readl等工具，就是以这些ioctl为基础而实现的工具

# MTDBLOCK设备

/dev/mtdblockN设备
/dev/mtdblockN，是Flash驱动中用add_mtd_partitions()添加MTD设备分区，而生成的对应的块设备。MTD块设备驱动程序可以让flash器件伪装成块设备，实际上它通过把整块的erase block放到ram里面进行访问，然后再更新到flash，用户可以在这个块设备上创建通常的文件系统。而对于MTD块设备，MTD设备层是不提供ioctl的实现方法的，也就不会有对应的MEMGETINFO命令之类，因此不能使mtd erase等工具去对/dev/mtdblockN去进行操作

# 总结

mtdN和mtdblockN实际上描述的是同一个MTD分区，对应同一个硬件分区，两者的大小是一样的，只不过是MTD设备层提供给上层的视图不一样，给上层提供了字符和块设备两种操作视图——为了上层使用的便利和需要，比如mount命令的需求，你只能挂载块设备(有文件系统)，而不能对字符设备进行挂载
这里对于mtd和mtdblock设备的使用场景进行简单总结：
mtd-utils工具只能应用与/dev/mtdN的MTD字符设备
mount、umount命令只对/dev/mtdblockN的MTD块设备有效
/dev/mtdN和/dev/mtdblockN是同一个MTD设备的同一个分区（N一样）
