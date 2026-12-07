---
title: "Linux bridge理解"
date: 2022-03-26T20:37:00+08:00
lastmod: 2022-07-19T16:08:00+08:00
draft: false
categories: ["Linux网络"]
cnblogsId: 16060757
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16060757.html"
cnblogsMarkdown: true
---

原文地址：<http://linux.chinaitlab.com/kernel/836035.html>

linux内核通过一个虚拟的网桥设备（net_device）实现桥接，这个设备可以绑定若干个以太网接口设备，从而将它们桥接起来。

![](/images/cnblogs/625882-20220326203710198-800848554-f843e2b5b8.png)

网桥设备br0绑定了eth0和eth1，对于网络协议栈的上层来说，只看得到br0，因为桥接是在数据链路层实现的，上层不需要关心桥接的细节，对于协议栈上层需要发送的报文就被送到br0，网桥设备的处理代码判断该报文被转发到eth0或eth1,或两者皆是，反过来，从eth0或eth1接收到的报文被提交给网桥的处理代码，在这里会判断该报文的转发，丢弃或者提交到上层网络，当然eth0，eth1也可以作为报文的源地址或目的地址，直接参与报文的发送与接收，从而绕过网桥。

相关的数据结构

![](/images/cnblogs/625882-20220326203710303-186584811-3e22608c61.png)
最左边的net_device是代表一个网桥的虚拟设备结构，它关联了一个net_bridge结构，这是网桥设备所特有的数据结构，在net_bridge中，port_list成员下挂
