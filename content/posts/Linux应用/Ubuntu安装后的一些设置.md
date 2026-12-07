---
title: "Ubuntu安装后的一些设置"
date: 2020-12-09T15:06:00+08:00
lastmod: 2024-11-18T14:10:00+08:00
draft: false
categories: ["Linux应用"]
cnblogsId: 14108689
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/14108689.html"
cnblogsMarkdown: true
---

# **1 设置共享文件**

apt-get install open-vm-tools-dkms

apt-get install open-vm-tools

虚拟机设置共享文件夹

vmhgfs-fuse .host:/shared /mnt/hgfs/shared/

自动挂载如下：

```c
   # /etc/fstab: static file system information.
#
   # Use 'blkid' to print the universally unique identifier for a
   # device; this may be used with UUID= as a more robust way to name devices
   # that works even if disks are added and removed. See fstab(5).
#
   # <file system> <mount point>   <type>  <options>       <dump>  <pass>
bash
# / was on /dev/sda1 during installation
   UUID=ec1fc3f5-923e-48f5-976a-d749bd1e2e00 /               ext4    errors=remount-ro 0
  # /home was on /dev/sda6 during installation
  UUID=6fb1764b-0da6-4dcb-870f-7eba79b95bdc /home           ext4    defaults        0
  # swap was on /dev/sda5 during installation
  UUID=0224755f-c499-4265-b87c-71c9a8c0620f none            swap    sw              0
```
.host:/shared   /mnt/hgfs/shared    fuse.vmhgfs-fuse allow_other    0 0
```bash
  # /etc/fstab: static file system information.
   #
  # Use 'blkid' to print the universally unique identifier for a
  # device; this may be used with UUID= as a more robust way to name devices
  # that works even if disks are added and removed. See fstab().
   #
  # <file system> <mount point>   <type>  <options>       <dump>  <pass>
  # / was on /dev/sda1 during installation
  UUID=ec1fc3f5-923e-48f5-976a-d749bd1e2e00 /               ext4    errors=remount-ro # /home was on /dev/sda6 during installation
 UUID=6fb1764b-0da6-4dcb-870f-7eba79b95bdc /home           ext4    defaults        # swap was on /dev/sda5 during installation
 UUID=0224755f-c499--b87c-71c9a8c0620f none            swap    sw               14 .host:/shared   /mnt/hgfs/shared    fuse.vmhgfs-fuse allow_other    0 0
```
# 2 ubuntu make普通用户不补全

在编译OpenWRT单个模块时不易用：

/usr/share/bash-completion/completions 将make重命名为make.bak，或者将其上一级目录的bash_completion里的make删除

vim /usr/share/bash-completion/bash_completion
Line: 1810, add make command
search keywords: complete -F

# 3 一些常用的软件

apt-get install vim

apt-get install libc6:i386 libstdc++6:i386、

apt-get install build-essential

apt-get install subversion git

apt-get install python lua haserl

apt-get install openssh-server

apt-get install gcc g++ binutils patch bzip2 flex make gettext 

apt-get install pkg-config unzip zlib1g-dev libc6-dev subversion libncurses5-dev gawk

apt-get install sharutils curl libxml-parser-perl ocaml-nox ocaml-nox ocaml ocaml-findlib

apt-get install libpcre3-dev binutils-gold python-yaml 

apt-get install libssl-dev libfdt-dev

apt-get install device-tree-compiler u-boot-tools 

apt-get install virtualbox-guest-dkms
