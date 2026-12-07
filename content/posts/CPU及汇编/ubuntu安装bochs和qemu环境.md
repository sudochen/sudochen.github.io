---
title: "ubuntu安装bochs和qemu环境"
date: 2022-03-11T16:51:00+08:00
lastmod: 2022-07-19T16:01:00+08:00
draft: false
categories: ["CPU及汇编"]
cnblogsId: 15994418
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15994418.html"
cnblogsMarkdown: true
---

# bochs

我使用的是ubuntu16.04

```bash
apt-get install xorg-dev
apt-get install bochs-x
apt-get install vgabios
```

如下是一个可以用的bochs配置文件，我主要用于学习linux0.11的源码

``` c
###############################################################
```

# Configuration file for Bochs
###############################################################

# how much memory the emulated machine will have
megs: 32

# filename of ROM images
romimage: file=/usr/share/bochs/BIOS-bochs-latest
vgaromimage: file=/usr/share/bochs/VGABIOS-lgpl-latest
#romimage: file=/usr/local/share/bochs/BIOS-bochs-latest
#vgaromimage: file=/usr/local/share/bochs/VGABIOS-lgpl-latest

# what disk images will be used
floppya: 1_44=Image, status=inserted
floppyb: 1_44=rootfs/rootimage-0.11-20040305, status=inserted
ata0-master: type=disk, path="rootfs/hdc-0.11.img", mode=flat, cylinders=121, heads=16, spt=63
# choose the boot disk.
boot: a

# where do we send log messages?
# log: bochsout.txt
# disable the mouse
mouse: enabled=0

# enable key mapping, using US layout as default.
keyboard_mapping: enabled=1, map=/usr/share/bochs/keymaps/x11-pc-us.map
```

配置完成后执行 bochs -f bochsrc即可

```

# qemu

apt安装qemu后，使用软盘启动盘 Image，外加一个硬盘. rootfs/hdc-0.11.img

``` c
qemu-system-i386 -m 64M -boot a -fda Image -hda ./rootfs/hdc-0.11.img
```
