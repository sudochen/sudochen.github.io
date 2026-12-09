---
title: "OpenWRT Shell"
date: 2022-02-24T09:38:00+08:00
lastmod: 2022-07-19T16:32:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 15930284
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15930284.html"
cnblogsMarkdown: true
---

- `". /etc/diag.sh"` 就是将 `/etc/diag.sh` 脚本包含到本脚本中，等同于 `"source /etc/diag.sh"`，可以认为是 C 语言的 `#include`
- `"export -n xxxx=yyyy"` 删除指定的变量。变量实际上并未删除，只是不会输出到后续指令的执行环境中。
- `shift [n]` 将变量的位置向左移 n 位
- `$@` 变量表示为 shell 脚本所有的输入参数，`$1` `$2` 为脚本输入的第一个和第二个参数
- 在 shell 脚本的头部出现 `"#!/bin/sh /etc/rc.common"`，如果该脚本为 `x.sh`，如果执行命令为 `./x.sh parameters`，即为运行 `/etc/rc.common x.sh parameters`
