---
title: "DHCP OFFER广播还是单播"
date: 2022-05-11T09:32:00+08:00
lastmod: 2024-06-18T17:22:00+08:00
draft: false
categories: ["Linux网络"]
cnblogsId: 16256649
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16256649.html"
cnblogsMarkdown: true
---

DHCP OFFER单播还是广播取决于DISCOVER的bootp_flags字段，在windows下bootp_flags=0x8000，OFFER为广播，linux下bootp_flags=0x0000,OFFER为单播，

**如下图是在windows7下的一个DHCP过程抓包**

![](/images/linux-net-dhcp-offer-broadcast-unicast-dhcp-offer-broadcast-unicast-01.png)

从图中可以看到，bootp flags为0x8000，因此OFFER是组播，

**如下图是在Linux的一个DHCP过程**

![](/images/linux-net-dhcp-offer-broadcast-unicast-dhcp-offer-broadcast-unicast-02.png)

从图中可以看到bootp flags为0x0000，此时OFFER是单播

注意如果是用DHCP relayd相关的软件，relayd在进行转发时可能会将单播修改组播
