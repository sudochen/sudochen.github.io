---
title: "U-Boot 环境变量保存与恢复"
date: 2024-03-12T14:20:00+08:00
draft: false
categories: ["bootloader"]
tags: ["U-Boot", "嵌入式"]
---

测试文章：用于验证左侧 **bootloader** 分类展开后能看到多篇文章。

## 常用命令

```bash
printenv
saveenv
env default -a
```

修改环境变量后记得 `saveenv`，断电才不会丢失。
