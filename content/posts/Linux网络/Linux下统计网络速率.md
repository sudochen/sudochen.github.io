---
title: "Linux下统计网络速率"
date: 2020-11-26T09:22:00+08:00
lastmod: 2022-07-19T16:08:00+08:00
draft: false
categories: ["Linux网络"]
cnblogsId: 14040558
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/14040558.html"
cnblogsMarkdown: true
---

本文是我在网络发现当时记录在本地，但已不知处处，如有侵权，请联系删除

实现思路：

读取arp文件，列出所有客户的MAC，然后把用户增加到UPLOAD和DOWNLOAD的target中，隔一秒后读取target中流量信息。

```bash
#!/bin/sh
echo "Collecting data..."
echo ""
cat /proc/net/arp | grep : | grep ^192 | grep -v 00:00:00:00:00:00 | awk '{print $1}' > mac-ip
iptables -N UPLOAD
iptables -N DOWNLOAD
while read line;do iptables -I FORWARD 1 -s $line -j UPLOAD;done < mac-ip
while read line;do iptables -I FORWARD 1 -d $line -j DOWNLOAD;done < mac-ip
sleep
echo "Download speed:"
echo ""
iptables -nvx -L FORWARD | grep DOWNLOAD | awk '{print $2/1024/1" KB/s ",$1/10" packets/s", $9}' | sort -n -r
echo ""
echo "Upload speed:"
echo ""
iptables -nvx -L FORWARD | grep UPLOAD | awk '{print $2/1024/1" KB/s ",$1/10" packets/s", $8}' | sort -n -r
while read line;do iptables -D FORWARD -s $line -j UPLOAD;done < mac-ip
while read line;do iptables -D FORWARD -d $line -j DOWNLOAD;done < mac-ip
iptables -X UPLOAD
iptables -X DOWNLOAD
```
