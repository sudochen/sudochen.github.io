---
title: "Redboot命令"
date: 2022-03-26T20:25:00+08:00
lastmod: 2024-06-18T08:54:00+08:00
draft: false
categories: ["bootloader"]
cnblogsId: 16060676
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16060676.html"
cnblogsMarkdown: true
---

Redboot启动完成后，就进入命令行状态（CLI），接受命令并执行，如果你用Redboot作为boot-loader就一定需要熟悉相关的命令，命令的相关解释在帮助文档上面都解释的很详细，今天突然看到这里有一个中文的版本，作为一个速查手册感觉不错，就转载过来。

## Redboot 常用命令说明

### 1 cache

使用格式：

```text
cache [on | off]
```

功能描述：cache命令用于管理微处理器的cache。在传输大容量的文件时，最好是把cache打开。

```text
Redboot>cache //显示系统当前cache状态
Redboot>cache on //打开cache
Redboot>cache off //关闭cache
```

### 2 channel

使用格式：

```text
channel [-l | channel number]
```

功能描述：如果不带任何参数，channel命令会显示当前的控制台通道号；如果参数为-1，则将控制台通道切换到默认的控制台通道；若参数为硬件平台所支持的其他控制台号，则channel命令就对控制台作相应的切换。

### 3 dump

使用格式：

```text
dump [-b location] [-l length] [-s] [-1 | -2 | -4]
```

功能描述：显示参数指定区域的数据，显示方式由参数指定。

```text
-b 存储器的起始位置
-l 显示的长度
-s 使用Motorala S-reconds格式显示数据
-1 按单字节显示数据
-2 按双字节显示数据
-4 按四字节显示数据
```

### 4 exec

使用格式：

```text
exec [-w timeout] [-r ramdisk_address] [-s ramdisk_length] [-b load_address] [-l load_length] [-c kernel_command_line] [entry_point]
```

功能描述：执行一个映象文件，如引导Linux内核

```text
-w 执行映象文件之前的等待时间
-r 传递给内核的ramdisk_address起始地址
-s 传递给内核的ramdisk_address长度
-b 内核映象文件地址
-l 内核映象文件长度
-c 传递给内核的命令行
```

### 5 fis creat

使用格式：

```text
fis creat [-b data_address] [-l length] [-f flash_address] [-e entry] [-r relocation_address] [-s data_length] [-n] [name]
```

功能描述：在FIS（Flash Image System）目录中创建一个映象，将当前RAM中的数据写入FLASH存储器中。因此，在使用该命令之前，映象文件数据必须已经保存在RAM中。

```text
-b 待写入flash数据的存放地址
-f flash地址
-e 可执行映象地址
-r 执行fis load命令时，可执行映象的重定位地址
-s 写入flash中的可执行映象的实际长度
-n 用于更新FIS目录
name 创建映象的名称
```

### 6 fis init

使用格式：

```text
fis init [-f]
```

功能描述：初始化FIS目录，-f表示将所有的flash空间初始化

### 7 fis list

使用格式：

```text
fis list [-c] [-d]
```

功能描述：显示FIS中当前的所有映象文件

```text
-c 显示映象的校验和
-d 显示映象的长度
```

### 8 fis free

使用格式：

```text
fis free
```

功能描述：显示flash当前的空闲空间

### 9 fis delete

使用格式：

```text
fis delete [name]
```

功能描述：删除FIS目录中的映象。name为需要删除映象的名称。

举例：

```text
Redboot>fis delete ramdisk.gz
```

### 10 fis lock

使用格式：

```text
fis lock [-f flash_address] [-l length]
```

功能描述：锁定flash空间

```text
-f 锁定flash空间的起始地址
```

### 11 fis unlock

使用格式：

```text
fis unlock [-f flash_address] [-l length]
```

功能描述：解除flash空间的锁定

### 12 fis erase

使用格式：

```text
fis erase [-f flash_address] [-l length]
```

功能描述：擦除指定的flash空间

### 13 fis write

使用格式：

```text
fis write [-b mem_address] [-l length] [-f flash_address]
```

功能描述：将数据由RAM写入FLASH中

```text
-b 待写数据在RAM中的起始地址
-f 写入Flash的起始地址
```

### 14 fconfig

使用格式：

```text
fconfig
```

功能描述：对已保存在flash中的配置选项进行管理和重配置。

### 15 go

使用格式：

```text
go [-w timeout] [start_address]
```

功能描述：执行放在某一位置的可执行代码

```text
-w 执行代码前的等待时间
start_address 可执行代码的起始地址
```

### 16 ip_address

使用格式：

```text
ip_address [-l local_ip_address] [-h server_ip_address] [-d DNS_server_ip_address]
```

功能描述：设置或改变系统使用的IP地址

### 17 load

使用格式：

```text
load [-r] [-v] [-h host] [-m varies] [-c channel_number] [-b base_address] [file_name]
```

功能描述：下载数据到目标系统RAM中

```text
-r 下载未处理的数据到RAM
-v 下载过程显示进度
-b 数据下载到RAM的地址
file_name 下载的文件名
```

### 18 mcmp

使用格式：

```text
mcmp [-s location] [-d location] [-l length] [-1 | -2 | -4]
```

功能描述：比较两个存储区域的内容

```text
-s 源区域起始地址
-d 目的区域起始地址
-l 需要比较数据的长度
-1 单字节读取
-2 双字节读取
-4 四字节读取
```

### 19 mcopy

使用格式同mcmp，功能就是将数据从一个存储区域复制到另一个存储区域

### 20 mfill

使用格式：

```text
mfill [-b location] [-l length] [-p value] [-1 | -2 | -4]
```

功能描述：将给定的数值填充到指定的存储区域

### 21 reset

功能描述：复位系统

### 22 ping

使用格式：

```text
ping [-v] [-n count] [-l length] [-t timeout] [-r rate] [-i IP_addr] [-h IP_addr]
```

功能描述：向指定主机发送ICMP报文，用于检查网络是否正常。

```text
-v 显示数据包信息
-n 发送数据包的数目
-l 发送报文的长度
-t 设置超时时间
-r 发送数据包的间隔时间
-i 本机IP地址
-h 远端主机IP地址
```
