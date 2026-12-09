---
title: "OpenWRT Makefile分析"
date: 2022-03-04T15:06:00+08:00
lastmod: 2022-03-08T10:17:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 15964416
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15964416.html"
cnblogsMarkdown: true
---

## 目录介绍

### 原始目录

- **config**：存放用于生成 menuconfig 的配置文件
- **include**：顾名思义，存放了许多 OpenWRT 的 Makefile 文件，以 `.mk` 结尾
- **scripts**：一些 shell、perl 脚本
- **package**：target 包，这些软件会根据选择安装在目标板上
- **toolchain**：用于生成交叉编译工具
- **tools**：编译本机工具如 patch 等

### 生成目录

- **bin**：存放生成的二进制文件
- **build_dir**：构建目录，用于存放软件包和 host 以及交叉编译器的编译目录
- **dl**：软件包的下载位置，这个位置可根据配置进行修改
- **tmp**：存放临时文件
- **staging_dir**：存放编译好的 host 工具、交叉编译工具，以及开发过程用到的头文件

## Makefile 分析

因为原始的 Makefile 太繁琐，下面我们贴上一个裁剪过的 Makefile 文件。

整个 Makefile 有两个分支，简化如下：

```makefile
ifneq ($(OPENWRT_BUILD), 1)
override OPENWRT_BUILD=1
...第一个分支
else
...第二个分支
endif
```

由于第一次没有定义 `OPENWRT_BUILD` 变量，因此走到第一个分支；当从第一个分支再次执行 Make 时，由于 `OPENWRT_BUILD` 已经定义，因此会走到第二个分支。

### 主 Makefile（裁剪注释版）

```makefile
# Makefile for OpenWrt
#
# Copyright (C) 2007 OpenWrt.org
#
# This is free software, licensed under the GNU General Public License v2.
# See /LICENSE for more information.
#

TOPDIR:=${CURDIR}
LC_ALL:=C
LANG:=C
export TOPDIR LC_ALL LANG
# 定义变量，并且向外导出，也就是通过 make -C 切进去的子目录也能看到这些变量

empty:=
space:= $(empty) $(empty)
$(if $(findstring $(space),$(TOPDIR)),$(error ERROR: The path to the OpenWrt directory must not include any spaces))
# 如果 TOPDIR 里面包含了空格则报错

world:
# world 目标是终极目标

include $(TOPDIR)/include/host.mk
# 包含 include 的 host.mk，host.mk 主要目标是 $(TMP_DIR)/.host.mk
# 在 host.mk 中会包含 $(TMP_DIR)/.host.mk，如下：
# -include $(TMP_DIR)/.host.mk
# Makefile 中使用 include 指示符将这个文件包含进来，在执行时 make 会重建此文件，在 host.mk 可以看到：
# .PRECIOUS: $(TMP_DIR)/.host.mk
# $(TMP_DIR)/.host.mk: $(TOPDIR)/include/host.mk
# 最终生成 $(TMP_DIR)/.host.mk 并被包含在主 Makefile 中
# $(TMP_DIR)/.host.mk 的主要内容如下：
# HOST_OS:=Linux
# HOST_ARCH:=x86_64
# GNU_HOST_NAME:=x86_64-linux-gnu
# FIND_L=find -L $(1)
# 定义了一些变量

# 如果没有定义 OPENWRT_BUILD 则进入第一个逻辑
# 也就是我们经常编译时 make V=s 时的正常逻辑
ifneq ($(OPENWRT_BUILD),1)
  _SINGLE=export MAKEFLAGS=$(space);

  # override 为了防止 OPENWRT_BUILD 通过命令行传递
  override OPENWRT_BUILD=1
  export OPENWRT_BUILD
  GREP_OPTIONS=
  export GREP_OPTIONS

  # debug.mk 主要定义一些调试的变量，如 debug、warn、debug_eval、warn_eval
  # 在非调试模式下都为空
  # 我们可以使用 make DEBUG=all 来分析 Makefile 的所有信息，DEBUG=all 如下：
  # debug flags
  # d: show subdirectory tree
  # t: show added targets
  # l: show legacy targets
  # r: show autorebuild messages
  # v: verbose (no .SILENCE for common targets)
  # include/debug.mk
  # ifeq ($(DEBUG), all)
  #    build_debug = dltvr
  # else
  #    build_debug = $(DEBUG)
  # endif
  include $(TOPDIR)/include/debug.mk

  # depends.mk 主要定义了 rdep 这个变量，后续分析
  include $(TOPDIR)/include/depends.mk

  # 这个是最重要的。在 toplevel.mk 定义了双冒号目标，双冒号目标根据 GNU Make 手册 4.13：
  # 当双冒号规则没有依赖时，规则的命令会被无条件执行，命令如下：
  # %::
  #    @+$(PREP_MK) $(NO_TRACE_MAKE) -r -s prereq
  #    @+$(SUBMAKE) -r $@
  #
  # PREP_MK 定义在 toplevel.mk 中：PREP_MK= OPENWRT_BUILD= QUIET=0
  # NO_TRACE_MAKE 定义在 verbose.mk 中：NO_TRACE_MAKE := $(MAKE) V=s$(OPENWRT_VERBOSE)
  # SUBMAKE 定义在 verbose.mk 中为：SUBMAKE=$(MAKE) -w
  # 因此上面的规则翻译为：
  # %::
  #    @+OPENWRT_BUILD= QUIET=0 make V=s -r -s prereq
  #    @+make -w world
  # 重新执行 world 目标，由于 OPENWRT_BUILD 已经定义，因此进入第二个逻辑，进行真正的编译
  #
  # 详见 toplevel.mk 分析
  include $(TOPDIR)/include/toplevel.mk

# 下面是第二个逻辑
else
  include rules.mk
  include $(INCLUDE_DIR)/depends.mk
  include $(INCLUDE_DIR)/subdir.mk
  include target/Makefile
  include package/Makefile
  include tools/Makefile
  include toolchain/Makefile

  # $(toolchain/stamp-install) 这些变量在 target/Makefile、toolchain/Makefile 通过调用 subdir.mk 生成
  $(toolchain/stamp-install): $(tools/stamp-install)
  $(target/stamp-compile): $(toolchain/stamp-install) $(tools/stamp-install) $(BUILD_DIR)/.prepared
  $(package/stamp-compile): $(target/stamp-compile) $(package/stamp-cleanup)
  $(package/stamp-install): $(package/stamp-compile)
  $(target/stamp-install): $(package/stamp-compile) $(package/stamp-install)

  prepare: .config $(tools/stamp-install) $(toolchain/stamp-install)

  # 终极目标：执行 prepare 对应的依赖和命令，以此类推
  # $(target/stamp-compile) 是通过 subdir.mk 里面的函数自动生成，详见 subdir.mk 的分析
  world: prepare $(target/stamp-compile) $(package/stamp-compile) $(package/stamp-install) $(target/stamp-install) FORCE
	$(_SINGLE)$(SUBMAKE) -r package/index

  # PHONY 是为了防止当前目录下有同名文件导致 Make 不执行具体的规则，而只更新文件的时间戳
  .PHONY: clean dirclean prereq prepare world package/symlinks package/symlinks-install package/symlinks-clean

endif
```

**本文原创，转载请注明出处！**
