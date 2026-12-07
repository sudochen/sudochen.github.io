---
title: "OpenWRT精简版固件"
date: 2022-05-12T18:46:00+08:00
lastmod: 2022-05-12T18:46:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 16263714
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16263714.html"
cnblogsMarkdown: true
---

花了半年时间丢弃了OpenWRT的LUCI，重新做了一套UI系统，性能非常强，使用tomato框架，模仿OpenWRT的LUCI改写了一部分，如下

射频模板界面

![](/images/cnblogs/625882-20220512182415481-351092375-0f7879525e.png)

射频配置界面

![](/images/cnblogs/625882-20220512182432863-265895567-2234cd48d8.png)

无线SSID列表界面

![](/images/cnblogs/625882-20220512183526815-1228380444-3e56e27801.png)

 SSID配置界面

![](/images/cnblogs/625882-20220512183512820-1175027567-7d8d0065f7.png)

配置 错误提示

 ![](/images/cnblogs/625882-20220512182552443-182143680-56b4771e39.png)

 总览

![](/images/cnblogs/625882-20220512183458770-166671238-ad5b04baaf.png)

 可以看到使用了GL-inet的USB150小系统，系统已同时在小米wifi-mini，高通QCA95xx系列验证
