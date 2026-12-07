---
title: "Ubuntu建立samba共享目录"
date: 2024-11-18T09:07:00+08:00
lastmod: 2026-12-04T11:25:00+08:00
draft: false
categories: ["Linux应用"]
cnblogsId: 18551651
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/18551651.html"
cnblogsMarkdown: true
---

在Ubuntu系统中，Samba是一个开源的软件套件，它允许你在Linux和Unix系统上共享文件和打印机。通过设置Samba，你可以轻松地在[网络](https://cloud.baidu.com/product/et.html)上的其他计算机上访问Ubuntu系统的文件和资源。本文将指导你如何配置Samba，使每个用户都可以使用自己的用户名和密码登录自己的home目录，从而实现用户级别的权限和认证。

**第一步：安装Samba**

首先，你需要在Ubuntu上安装Samba。打开终端，并输入以下命令：

1.  `sudo apt update`
2.  `sudo apt install samba`

这将安装Samba软件包及其依赖项。

**第二步：配置Samba**

Samba的配置文件通常位于`/etc/samba/smb.conf`。使用你喜欢的文本编辑器（如`nano`或`vim`）打开该文件：

1.  `sudo nano ``/``etc``/``samba``/``smb``.``conf`

在配置文件中，你需要添加或修改一些设置，以便每个用户可以使用自己的用户名和密码登录自己的home目录。以下是一个示例配置：

1.  `[``global``]`
2.  ` workgroup ``=`` WORKGROUP`
3.  ` security ``=`` user`
4.  ` map to guest ``=`` bad user`
5.  ` passdb backend ``=`` tdbsam`
6.  ` smb passwd file ``=`` ``/``etc``/``samba``/``smbpasswd`
7.  ` socket options ``=`` TCP_NODELAY IPTOS_LOWDELAY SO_RCVBUF``=``65536`` SO_SNDBUF``=``65536`
8.
9.  `[``homes``]`
10. ` comment ``=`` ``Home`` ``Directories`
11. ` browseable ``=`` yes`
12. ` read only ``=`` no`
13. ` valid users ``=`` ``%``S`
14. ` writable ``=`` yes`

在这个配置中，`[global]`部分定义了全局设置，包括工作组名称、[安全](https://cloud.baidu.com/solution/security/soc.html)设置和密码[数据库](https://cloud.baidu.com/solution/database.html)后端。`[homes]`部分定义了共享目录，这里设置为每个用户的home目录。`valid users = %S`表示只有有效的用户名（即系统用户）才能访问共享目录。

**第三步：创建Samba用户**

在Ubuntu中，Samba用户实际上是系统用户。你可以使用`sudo adduser`命令创建新用户，并使用`sudo smbpasswd -a`命令将用户添加到Samba密码数据库中。例如，要添加名为`john`的用户，你可以执行以下命令：

1.  `sudo adduser john`
2.  `sudo smbpasswd ``-``a john`

然后，系统会提示你输入并确认用户的Samba密码。

**第四步：重启Samba服务**

完成配置后，你需要重启Samba服务以使更改生效。在终端中输入以下命令：

1.  `sudo systemctl restart smbd`
2.  `sudo systemctl restart nmbd`

这将重启Samba的守护进程。

**第五步：访问共享目录**

现在，你可以在网络上的其他计算机上访问Ubuntu系统的共享目录了。打开文件资源管理器，输入Ubuntu系统的IP地址，并使用相应的用户名和密码进行登录。

通过以上步骤，你已经成功配置了Ubuntu下的Samba服务，使每个用户可以使用自己的用户名和密码登录自己的home目录。这种配置方式不仅方便用户共享文件，还提供了用户级别的权限和认证，保证了数据的安全性。

原文地址：https://developer.baidu.com/article/details/3247869
