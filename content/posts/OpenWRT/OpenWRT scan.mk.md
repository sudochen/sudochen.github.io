---
title: "OpenWRT scan.mk"
date: 2022-03-04T15:07:00+08:00
lastmod: 2022-03-08T10:27:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 15963545
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15963545.html"
cnblogsMarkdown: true
---

## 简述

单纯分析 `scan.mk` 太死板，本文以 make 命令的执行过程重点说明 `scan.mk` 的工作机制。总体来说，`scan.mk` 用于扫描 `package` 和 `target` 目录，生成用于 menuconfig 的 Config.in 文件和其他临时信息。

## Makefile

根据 Makefile 分析我们知道，Make 最终的目标如下（SDK 相关我们忽略）：

```makefile
ifeq ($(SDK),1)
%::
	@+$(PREP_MK) $(NO_TRACE_MAKE) -r -s prereq
	@./scripts/config/conf --defconfig=.config Config.in
	@+$(ULIMIT_FIX) $(SUBMAKE) -r $@
else
%::
	# 通过这一行我们知道需要先执行 prereq 目标对应的依赖和命令，prereq 定义在 toplevel.mk 中
	@+$(PREP_MK) $(NO_TRACE_MAKE) -r -s prereq
	@( \
		cp .config tmp/.config; \
		./scripts/config/conf --defconfig=tmp/.config -w tmp/.config Config.in > /dev/null 2>&1; \
		if ./scripts/kconfig.pl '>' .config tmp/.config | grep -q CONFIG; then \
			printf "$(_R)WARNING: your configuration is out of sync. Please run make menuconfig, oldconfig or defconfig!$(_N)\n" >&2; \
		fi \
	)
	@+$(ULIMIT_FIX) $(SUBMAKE) -r $@ $(if $(WARN_PARALLEL_ERROR), || { \
		printf "$(_R)Build failed - please re-run with -j1 to see the real error message$(_N)\n" >&2; \
		false; \
	} )
endif
```

### Make prereq

我们依赖于 `prepare-tmpinfo` 和 `.config` 文件。`.config` 依赖 `scripts/config/conf` 程序，通过 `defconfig` 或者 `menuconfig` 生成 TOPDIR 下的 `.config`。我们重点分析 `prepare-tmpinfo` 命令：

```makefile
prereq:: prepare-tmpinfo .config
	@+$(NO_TRACE_MAKE) -r -s $@
```

### Make prepare-tmpinfo

```makefile
prepare-tmpinfo: FORCE
	@+$(MAKE) -r -s staging_dir/host/.prereq-build $(PREP_MK)
	mkdir -p tmp/info
	make -j1 -r -s -f include/scan.mk SCAN_TARGET="packageinfo" SCAN_DIR="package" SCAN_NAME="package" SCAN_DEPS="$(TOPDIR)/include/package*.mk $(TOPDIR)/overlay/*/*.mk" SCAN_DEPTH=5 SCAN_EXTRA=""
	make -j1 -r -s -f include/scan.mk SCAN_TARGET="targetinfo" SCAN_DIR="target/linux" SCAN_NAME="target" SCAN_DEPS="profiles/*.mk $(TOPDIR)/include/kernel*.mk $(TOPDIR)/include/target.mk" SCAN_DEPTH=2 SCAN_EXTRA="" SCAN_MAKEOPTS="TARGET_BUILD=1"
	# 生成 tmp/.config-package.in 和 tmp/.config-target.in 用于 menuconfig 图形化配置
	for type in package target; do \
		f=tmp/.$${type}info; t=tmp/.config-$${type}.in; \
		[ "$$t" -nt "$$f" ] || ./scripts/metadata.pl $${type}_config "$$f" > "$$t" || { rm -f "$$t"; echo "Failed to build $$t"; false; break; }; \
	done
	[ tmp/.config-feeds.in -nt tmp/.packagefeeds ] || ./scripts/feeds feed_config > tmp/.config-feeds.in
	./scripts/metadata.pl package_mk tmp/.packageinfo > tmp/.packagedeps || { rm -f tmp/.packagedeps; false; }
	./scripts/metadata.pl package_feeds tmp/.packageinfo > tmp/.packagefeeds || { rm -f tmp/.packagefeeds; false; }
	touch $(TOPDIR)/tmp/.build
```

### scan.mk

终于看到 `scan.mk` 被调用的地方。在分析之前我们可以知道，通过调用 `scan.mk` 传递的变量如下：

1. `SCAN_TARGET = "packageinfo"`
2. `SCAN_DIR = "package"`
3. `SCAN_NAME = "package"`
4. `SCAN_DEPS = "$(TOPDIR)/include/package*.mk $(TOPDIR)/overlay/*/*.mk"`
5. `SCAN_DEPTH = 5`
6. `SCAN_EXTRA = ""`

```makefile
include $(TOPDIR)/include/verbose.mk
TMP_DIR:=$(TOPDIR)/tmp

# 替换一下; all: tmp/.packageinfo
all: $(TMP_DIR)/.$(SCAN_TARGET)
include $(TOPDIR)/include/host.mk

SCAN_TARGET ?= packageinfo
SCAN_NAME ?= package
SCAN_DIR ?= package

# TARGET_STAMP = tmp/info/.files-packageinfo.stamp
# SCAN_COOKIE?=$(shell echo $$$$) 表示当前 make 的进程号
# FILELIST = tmp/info/.files-packageinfo-xxxx
# OVERRIDELIST = tmp/info/.overrides-packageinfo-xxxx

TARGET_STAMP:=$(TMP_DIR)/info/.files-$(SCAN_TARGET).stamp
FILELIST:=$(TMP_DIR)/info/.files-$(SCAN_TARGET)-$(SCAN_COOKIE)
OVERRIDELIST:=$(TMP_DIR)/info/.overrides-$(SCAN_TARGET)-$(SCAN_COOKIE)

ifeq ($(IS_TTY),1)
  define progress
	printf "\033[M\r$(1)" >&2;
  endef
else
  define progress
	:;
  endef
endif

define feedname
$(if $(patsubst feeds/%,,$(1)),,$(word 2,$(subst /, ,$(1))))
endef
```

以 `$(eval $(call PackageDir,base-files,base-files,))` 为例展开如下：

- `tmp/.packageinfo` 依赖 `tmp/info/.packageinfo-base-files`
- `tmp/info/.packageinfo-base-files` 依赖 `package/base-files/Makefile` …
- 执行时收集 package info，并 `make -r DUMP=1 FEED= -C package/base-files … > tmp/info/.packageinfo-base-files`
- 如果发生错误则记录到 `logs/package/base-files/dump.txt`

生成的 `tmp/info/.packageinfo-base-files` 内容如下：

```text
Source-Makefile: package/base-files/Makefile
Package: base-files
Version: 157.2-unknown
Depends: +libc +SSP_SUPPORT:libssp +USE_GLIBC:librt +USE_GLIBC:libpthread +netifd +procd +jsonfilter +SIGNED_PACKAGES:usign
Conflicts:
Menu-Depends:
Provides:
Build-Depends: opkg/host usign/host
Section: base
Category: Base system
Title: Base filesystem for OpenWrt
Maintainer:
Source:
License: GPL-2.0
Type: ipkg
Description:  This package contains a base filesystem and system scripts for OpenWrt.
http://openwrt.org/

@@
```

```makefile
define PackageDir
  $(TMP_DIR)/.$(SCAN_TARGET): $(TMP_DIR)/info/.$(SCAN_TARGET)-$(1)
  $(TMP_DIR)/info/.$(SCAN_TARGET)-$(1): $(SCAN_DIR)/$(2)/Makefile $(SCAN_STAMP) $(foreach DEP,$(DEPS_$(SCAN_DIR)/$(2)/Makefile) $(SCAN_DEPS),$(wildcard $(if $(filter /%,$(DEP)),$(DEP),$(SCAN_DIR)/$(2)/$(DEP))))
	{ \
		$$(call progress,Collecting $(SCAN_NAME) info: $(SCAN_DIR)/$(2)) \
		echo Source-Makefile: $(SCAN_DIR)/$(2)/Makefile; \
		$(if $(3),echo Override: $(3),true); \
		$(NO_TRACE_MAKE) --no-print-dir -r DUMP=1 FEED="$(call feedname,$(2))" -C $(SCAN_DIR)/$(2) $(SCAN_MAKEOPTS) 2>/dev/null || { \
			mkdir -p "$(TOPDIR)/logs/$(SCAN_DIR)/$(2)"; \
			$(NO_TRACE_MAKE) --no-print-dir -r DUMP=1 FEED="$(call feedname,$(2))" -C $(SCAN_DIR)/$(2) $(SCAN_MAKEOPTS) > $(TOPDIR)/logs/$(SCAN_DIR)/$(2)/dump.txt 2>&1; \
			$$(call progress,ERROR: please fix $(SCAN_DIR)/$(2)/Makefile - see logs/$(SCAN_DIR)/$(2)/dump.txt for details\n) \
			rm -f $$@; \
		}; \
		echo; \
	} > $$@ || true
endef

$(OVERRIDELIST):
	rm -f $(TMP_DIR)/info/.overrides-$(SCAN_TARGET)-*
	touch $@

ifeq ($(SCAN_NAME),target)
  GREP_STRING=BuildTarget
else
  GREP_STRING=(Build/DefaultTargets|BuildPackage|.+Package)
endif
```

`FILELIST` 为 `tmp/info/.files-packageinfo-xxx`。它依赖 `OVERRIDELIST`：删除旧的 `/tmp/info/.overrides-packageinfo-*`，重建新的 `tmp/info/.overrides-packageinfo-xxxx`。依赖处理完成后，删除 `tmp/info/.files-packageinfo-*` 的所有文件。

```makefile
$(FILELIST): $(OVERRIDELIST)
	rm -f $(TMP_DIR)/info/.files-$(SCAN_TARGET)-*
```

下面语句翻译一下：

```text
find -L package -mindepth 1 -maxdepth 5 -name Makefile | xargs grep -aHE "(Build/DefaultTargets|BuildPackage|.+Package)" | \
sed -e 's#^package/##' -e 's#/Makefile:.*##' | uniq | awk -v of=/tmp/gg -f include/scan.awk > tmp/info/.files-packageinfo-xxxx
```

生成的文件如下：

```text
utils/px5g-standalone
utils/robocfg
utils/spidev_test
utils/ubi-utils
utils/ugps
utils/usbmode
utils/usbreset
utils/usbutils
utils/util-linux
utils/xfsprogs
feeds/alljoyn/alljoyn
feeds/alljoyn/alljoyn-config
feeds/alljoyn/alljoyn-controlpanel
feeds/alljoyn/alljoyn-notification
feeds/alljoyn/alljoyn-onboarding
feeds/alljoyn/alljoyn-sample_apps
feeds/alljoyn/alljoyn-services_common
feeds/bluetopia/bluetopia
```

```makefile
	$(call FIND_L, $(SCAN_DIR)) $(SCAN_EXTRA) -mindepth 1 $(if $(SCAN_DEPTH),-maxdepth $(SCAN_DEPTH)) -name Makefile | \
		xargs grep -aHE 'call $(GREP_STRING)' | sed -e 's#^$(SCAN_DIR)/##' -e 's#/Makefile:.*##' | uniq | awk -v of=$(OVERRIDELIST) -f include/scan.awk > $@
```

`tmp/info/.files-packageinfo.mk` 依赖 `tmp/info/.files-packageinfo-xxxx`，通过脚本生成，内容如下：

```makefile
DEPS_package/firmware/linux-firmware/Makefile=*.mk
DEPS_package/kernel/linux/Makefile=modules/*.mk $(TOPDIR)/target/linux/*/modules.mk $(TOPDIR)/include/netfilter.mk
$(eval $(call PackageDir,base-files,base-files,))
$(eval $(call PackageDir,boot_apex,boot/apex,))
```

```makefile
$(TMP_DIR)/info/.files-$(SCAN_TARGET).mk: $(FILELIST)
	( \
		cat $< | awk '{print "$(SCAN_DIR)/" $$0 "/Makefile" }' | xargs grep -HE '^ *SCAN_DEPS *= *' | awk -F: '{ gsub(/^.*DEPS *= */, "", $$2); print "DEPS_" $$1 "=" $$2 }'; \
		awk -F/ -v deps="$$DEPS" -v of="$(OVERRIDELIST)" ' \
		BEGIN { \
			while (getline < (of)) \
				override[$$NF]=$$0; \
			close(of) \
		} \
		{ \
			info=$$0; \
			gsub(/\//, "_", info); \
			dir=$$0; \
			pkg=""; \
			if($$NF in override) \
				pkg=override[$$NF]; \
			print "$$(eval $$(call PackageDir," info "," dir "," pkg "))"; \
		} ' < $<; \
		true; \
	) > $@

-include $(TMP_DIR)/info/.files-$(SCAN_TARGET).mk
```

第一条命令重建 `FILELIST`（`tmp/info/.files-packageinfo-xxxx`），然后对该文件进行 md5sum 计算，删除旧的 `tmp/info/.files-packageinfo.stamp*`，重建 `tmp/info/.files-packageinfo.stamp` 和 `tmp/info/.files-packageinfo.stamp.$(md5sums FILELIST)`。

```makefile
$(TARGET_STAMP)::
	+( \
		$(NO_TRACE_MAKE) $(FILELIST); \
		MD5SUM=$$(cat $(FILELIST) $(OVERRIDELIST) | (md5sum || md5) 2>/dev/null | awk '{print $$1}'); \
		[ -f "$@.$$MD5SUM" ] || { \
			rm -f $@.*; \
			touch $@.$$MD5SUM; \
			touch $@; \
		} \
	)
```

`tmp/.packageinfo` 是最终目标，依赖 `$(TARGET_STAMP)`（即 `tmp/info/.files-packageinfo.stamp`），`$(SCAN_STAMP)` 为空。它合并 `tmp/info/.packageinfo-base-files` 等所有软件包信息到 `/tmp/.packageinfo`，内容示例如下：

```text
Source-Makefile: package/base-files/Makefile
Package: base-files
Version: 157.2-unknown
Depends: +libc +SSP_SUPPORT:libssp +USE_GLIBC:librt +USE_GLIBC:libpthread +netifd +procd +jsonfilter +SIGNED_PACKAGES:usign
Conflicts:
Menu-Depends:
Provides:
Build-Depends: opkg/host usign/host
Section: base
Category: Base system
Title: Base filesystem for OpenWrt
Maintainer:
Source:
License: GPL-2.0
Type: ipkg
Description:  This package contains a base filesystem and system scripts for OpenWrt.
http://openwrt.org/

@@

Source-Makefile: package/boot/apex/Makefile
Package: apex
Default: y
Version: 1.6.9-1
Depends: +libc +SSP_SUPPORT:libssp +USE_GLIBC:librt +USE_GLIBC:libpthread @TARGET_ixp4xx
Conflicts:
Menu-Depends:
Provides:
Section: boot
Category: Boot Loaders
Title: Boot loader for NSLU2, FSG3, NAS100D and others
Maintainer:
Source: apex-1.6.9.tar.gz
Type: bin
Description: Boot loader for NSLU2, FSG3, NAS100D and others
http://wiki.buici.com/wiki/Apex_Bootloader

@@
```

```makefile
# SCAN_TARGET = packageinfo
# TARGET_STAMP = tmp/info/.files-packageinfo.stamp
# SCAN_STAMP 为空
$(TMP_DIR)/.$(SCAN_TARGET): $(TARGET_STAMP) $(SCAN_STAMP)
	$(call progress,Collecting $(SCAN_NAME) info: merging...)
	-cat $(FILELIST) | awk '{gsub(/\//, "_", $$0);print "$(TMP_DIR)/info/.$(SCAN_TARGET)-" $$0}' | xargs cat > $@ 2>/dev/null
	$(call progress,Collecting $(SCAN_NAME) info: done)
	echo

FORCE:
.PHONY: FORCE
.NOTPARALLEL:
```

## 总结

1. 当我们输入 make 命令时，Makefile 进入第一个分支并执行 `make -r -s prereq` 进行准备。
2. `make -r -s prereq` 会进行 `prepare-tmpinfo` 目标执行和 `.config` 文件的准备。
3. `prepare-tmpinfo` 会传递参数并调用 `scan.mk` 进行工作（后面以 package 目录为例）。
4. `prepare-tmpinfo` 的最终目标是 `tmp/.packageinfo`，其依赖 `tmp/info/.files-packageinfo.stamp`（此文件为空文件，仅用于记录更新时间戳）。`tmp/.packageinfo` 的内容包含了所有系统内的软件包信息（包括 feeds），由 `tmp/info/.packageinfo-base-files` 这类文件合成：

```text
Source-Makefile: package/base-files/Makefile
Package: base-files
Version: 157.2-unknown
Depends: +libc +SSP_SUPPORT:libssp +USE_GLIBC:librt +USE_GLIBC:libpthread +netifd +procd +jsonfilter +SIGNED_PACKAGES:usign
Conflicts:
Menu-Depends:
Provides:
Build-Depends: opkg/host usign/host
Section: base
Category: Base system
Title: Base filesystem for OpenWrt
Maintainer:
Source:
License: GPL-2.0
Type: ipkg
Description:  This package contains a base filesystem and system scripts for OpenWrt.
http://openwrt.org/

@@

Source-Makefile: package/boot/apex/Makefile
Package: apex
Default: y
Version: 1.6.9-1
Depends: +libc +SSP_SUPPORT:libssp +USE_GLIBC:librt +USE_GLIBC:libpthread @TARGET_ixp4xx
Conflicts:
```

5. `tmp/info/.files-packageinfo.stamp` 是一个双冒号目标，会永远被执行。这个目标主要生成 `FILELIST`（`tmp/info/.files-packageinfo-xxxx`）、`tmp/info/.files-packageinfo.stamp`、`tmp/info/.files-packageinfo.stamp.$(md5sums FILELIST)`。后两者没有实际内容，仅用于记录时间戳。`FILELIST` 是系统所有软件包的列表：

```text
utils/px5g-standalone
utils/robocfg
utils/spidev_test
utils/ubi-utils
utils/ugps
utils/usbmode
utils/usbreset
utils/usbutils
utils/util-linux
utils/xfsprogs
feeds/alljoyn/alljoyn
feeds/alljoyn/alljoyn-config
feeds/alljoyn/alljoyn-controlpanel
feeds/alljoyn/alljoyn-notification
feeds/alljoyn/alljoyn-onboarding
feeds/alljoyn/alljoyn-sample_apps
feeds/alljoyn/alljoyn-services_common
feeds/bluetopia/bluetopia
```

6. 目标 `tmp/info/.files-packageinfo.mk: tmp/info/.files-packageinfo-xxxx` 根据规则生成如下文件：

```makefile
DEPS_package/firmware/linux-firmware/Makefile=*.mk
DEPS_package/kernel/linux/Makefile=modules/*.mk $(TOPDIR)/target/linux/*/modules.mk $(TOPDIR)/include/netfilter.mk
$(eval $(call PackageDir,base-files,base-files,))
$(eval $(call PackageDir,boot_apex,boot/apex,))
```

`PackageDir` 展开如下：

```makefile
tmp/.packageinfo : tmp/info/.packageinfo-base-files
tmp/info/.packageinfo-base-files: package/base-files/Makefile ...产生依赖
	$(call progress, Collecting package info: package/base-files) \
	echo Source-Makefile: package/base-files/Makefile
	make -r DUMP=1 FEED= -C package/base-files $(SCAN_MAKEOPTS) 2>/dev/null > tmp/info/.packageinfo-base-files
```

7. `tmp/info/.packageinfo-base-files` 文件的格式为：

```text
Source-Makefile: package/base-files/Makefile
Package: base-files
Version: 157.2-unknown
Depends: +libc +SSP_SUPPORT:libssp +USE_GLIBC:librt +USE_GLIBC:libpthread +netifd +procd +jsonfilter +SIGNED_PACKAGES:usign
Conflicts:
Menu-Depends:
Provides:
Build-Depends: opkg/host usign/host
Section: base
```

8. 然后 `toplevel.mk` 的 `prepare-tmpinfo` 目标中使用 `scripts/metadata.pl` 生成 `tmp/.config-package.in` 和 `tmp/.config-target.in` 用于 menuconfig，并生成 `tmp/.config-feeds.in`、`tmp/.packagedeps`、`tmp/.packagefeeds`。

关键文件说明：

```text
tmp/.packageinfo                              包含了所有软件信息
tmp/info/.files-packageinfo-xxxx              软件的简单列表文件
tmp/info/.files-packageinfo.stamp             空文件，仅用于记录时间戳
tmp/info/.files-packageinfo.stamp.$(md5sums)  用于记录软件是否发生变化
tmp/info/.packageinfo-base-files              单一软件的详细信息，有多少软件就有多少文件
tmp/info/.files-packageinfo.mk                临时 Makefile，主要用于产生单个 packageinfo 的依赖
```

以 `base-files` 为例，依赖关系为：

```text
world: prepare-tmpinfo

prepare-tmpinfo: FORCE
	make -f include/scan.mk   # scan.mk 的终极目标为 tmp/.packageinfo

tmp/.packageinfo: tmp/info/.files-packageinfo.stamp

tmp/info/.files-packageinfo.stamp::
	tmp/info/.files-packageinfo-xxxx   # 一个简单的软件列表
	touch tmp/info/.files-packageinfo.stamp
	touch tmp/info/.files-packageinfo.stamp.$(md5sum ...)

tmp/info/.files-packageinfo.mk: tmp/info/.files-packageinfo-xxxx
```

**本文原创，转载请注明出处！**
