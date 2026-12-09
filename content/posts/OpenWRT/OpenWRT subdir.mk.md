---
title: "OpenWRT subdir.mk"
date: 2022-03-04T15:07:00+08:00
lastmod: 2022-03-08T14:49:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 15963575
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15963575.html"
cnblogsMarkdown: true
---

## 回顾

之前讲述了 OpenWRT 的 Makefile 有一个遗留问题如下：

```makefile
prepare: .config $(tools/stamp-install) $(toolchain/stamp-install)
world: prepare $(target/stamp-compile) $(package/stamp-compile) $(package/stamp-install) $(target/stamp-install) FORCE
```

对于 `world` 终极目标，`$(tools/stamp-install)` 这类依赖是怎么来的？在分析过程中，由于 `toolchain` 和 `tools` 通过 Makefile 手动写了依赖，`package` 的 Makefile 无关信息较多，因此我们选用 `target/Makefile` 进行分析。那么 `$(target/stamp-install)` 到底是怎么展开的，我们来一探究竟。

在主 Makefile 里有如下：

```makefile
ifneq ($(OPENWRT_BUILD),1)
  _SINGLE=export MAKEFLAGS=$(space);

  override OPENWRT_BUILD=1
  export OPENWRT_BUILD
  GREP_OPTIONS=
  export GREP_OPTIONS
  include $(TOPDIR)/include/debug.mk
  include $(TOPDIR)/include/depends.mk
  include $(TOPDIR)/include/toplevel.mk
else
  include rules.mk
  include $(INCLUDE_DIR)/depends.mk
  include $(INCLUDE_DIR)/subdir.mk
  include target/Makefile
  include package/Makefile
  include tools/Makefile
  include toolchain/Makefile

$(toolchain/stamp-install): $(tools/stamp-install)
$(target/stamp-compile): $(toolchain/stamp-install) $(tools/stamp-install) $(BUILD_DIR)/.prepared
$(package/stamp-compile): $(target/stamp-compile) $(package/stamp-cleanup)
$(package/stamp-install): $(package/stamp-compile)
$(target/stamp-install): $(package/stamp-compile) $(package/stamp-install)
```

## target/Makefile

在主 Makefile 里通过 `include target/Makefile` 进行展开，`target/Makefile` 如下：

```makefile
#
# Copyright (C) 2007 OpenWrt.org
#
# This is free software, licensed under the GNU General Public License v2.
# See /LICENSE for more information.
#
curdir:=target

$(curdir)/builddirs:=linux sdk imagebuilder toolchain
$(curdir)/builddirs-default:=linux
$(curdir)/builddirs-install:=linux $(if $(CONFIG_SDK),sdk) $(if $(CONFIG_IB),imagebuilder) $(if $(CONFIG_MAKE_TOOLCHAIN),toolchain)

$(curdir)/imagebuilder/install:=$(curdir)/linux/install

# stampfile 在 subdir.mk 中定义，其参数如下
# Parameters: <subdir> <name> <target> <depends> <config options> <stampfile location>
# 通过调用 $(info ...) 打印出展开式
$(eval $(call stampfile,$(curdir),target,prereq,.config))
$(info $(call stampfile,$(curdir),target,prereq,.config))
$(eval $(call stampfile,$(curdir),target,compile,$(TMP_DIR)/.build))
$(eval $(call stampfile,$(curdir),target,install,$(TMP_DIR)/.build))

$($(curdir)/stamp-install): $($(curdir)/stamp-compile)

$(eval $(call subdir,$(curdir)))
```

## stampfile

在讲解 `stampfile` 之前，我们先回顾上层是如何调用 `stampfile` 的：

```makefile
$(eval $(call stampfile,$(curdir),target,prereq,.config))
```

根据上面的参数展开：

```makefile
# stampfile subdir name target depends config-options stampfile location
$(eval $(call stampfile,target,target,prereq,.config))
```

在 `subdir.mk` 里定义的 `stampfile` 如下。参数为：`$(1)=target` `$(2)=target` `$(3)=prereq` `$(4)=.config` `$(5)=null` `$(6)=null`。`STAGING_DIR` 在 TOPDIR 下的 `rules.mk` 中定义。通过 call 展开后大致如下：

```makefile
target/stamp-prereq:=staging_dir/target-arm_cortex-a7_uClibc-1.0.14_eabi/stamp/.target_prereq
$(target/stamp-prereq): tmp/.build .config
	scripts/timestamp.pl -n $(target/stamp-prereq) target .config || make $(target/flags-prereq) target/prereq
	mkdir -p $$(dirname $(target/stamp-prereq))
	touch $(target/stamp-prereq)
.PRECIOUS: $(target/stamp-prereq) # 防止 Makefile 只更新文件的时间戳
target/clean := target/stamp-prereq/clean
target/stamp-prereq/clean: FORCE
	rm -rf $(target/stamp-prereq)
```

`$(target/stamp-prereq)` 在主 Makefile 中有定义如下：

```makefile
prereq: $(target/stamp-prereq) tmp/.prereq_packages
```

许多目标依赖 `prereq`，因此 `prereq` 会被先执行。再通过 `eval` 展开如下（`$(target/flags-prereq)` 没有定义则为空）：

```makefile
target/stamp-prereq:=staging_dir/target-arm_cortex-a7_uClibc-1.0.14_eabi/stamp/.target_prereq
staging_dir/target-arm_cortex-a7_uClibc-1.0.14_eabi/stamp/.target_prereq: tmp/.build .config
	scripts/timestamp.pl -n $(target/stamp-prereq) target .config || make target/prereq
	mkdir -p $(dirname staging_dir/target-arm_cortex-a7_uClibc-1.0.14_eabi/stamp/.target_prereq)
	touch staging_dir/target-arm_cortex-a7_uClibc-1.0.14_eabi/stamp/.target_prereq
.PRECIOUS: staging_dir/target-arm_cortex-a7_uClibc-1.0.14_eabi/stamp/.target_prereq
target/clean := target/stamp-prereq/clean
target/stamp-prereq/clean: FORCE
	rm -rf staging_dir/target-arm_cortex-a7_uClibc-1.0.14_eabi/stamp/.target_prereq
```

`stampfile` 宏定义：

```makefile
# Parameters: <subdir> <name> <target> <depends> <config options> <stampfile location>
define stampfile
  $(1)/stamp-$(3):=$(if $(6),$(6),$(STAGING_DIR))/stamp/.$(2)_$(3)$(5)
  $$($(1)/stamp-$(3)): $(TMP_DIR)/.build $(4)
	@+$(SCRIPT_DIR)/timestamp.pl -n $$($(1)/stamp-$(3)) $(1) $(4) || \
		$(MAKE) $(if $(QUIET),--no-print-directory) $$($(1)/flags-$(3)) $(1)/$(3)
	@mkdir -p $$$$(dirname $$($(1)/stamp-$(3)))
	@touch $$($(1)/stamp-$(3))

  $$(if $(call debug,$(1),v),,.SILENT: $$($(1)/stamp-$(3)))

  .PRECIOUS: $$($(1)/stamp-$(3)) # work around a make bug

  $(1)//clean:=$(1)/stamp-$(3)/clean
  $(1)/stamp-$(3)/clean: FORCE
	@rm -f $$($(1)/stamp-$(3))
endef
```

通过以上分析我们知道 `stampfile` 产生了这样一个规则：

```makefile
$(target/stamp-prereq): tmp/.build .config
	make $(target/flags-prereq) target/prereq
```

那么 `make target/prereq` 是怎么来的？这个就是我们要讲的另外一个函数 `subdir`。

## subdir

`subdir` 这个函数比较复杂，我们只需把握总结框架，有时候太过深入细节反而让自己迷失。

```makefile
curdir:=target

$(curdir)/builddirs:=linux sdk imagebuilder toolchain
$(curdir)/builddirs-default:=linux
$(curdir)/builddirs-install:=linux $(if $(CONFIG_SDK),sdk) $(if $(CONFIG_IB),imagebuilder) $(if $(CONFIG_MAKE_TOOLCHAIN),toolchain)

$(curdir)/imagebuilder/install:=$(curdir)/linux/install

$(eval $(call stampfile,$(curdir),target,prereq,.config))
$(eval $(call stampfile,$(curdir),target,compile,$(TMP_DIR)/.build))
$(eval $(call stampfile,$(curdir),target,install,$(TMP_DIR)/.build))

$($(curdir)/stamp-install): $($(curdir)/stamp-compile)

$(info $(call subdir,$(curdir))) # 在此处加入 info 函数，看看 subdir 到底做了什么
$(eval $(call subdir,$(curdir)))
```

我们执行 `make > gg`，将信息存放在当前目录下的 `gg` 文件里（已去掉空行）：

```makefile
target/linux/clean:  target/stamp-install/clean
	@+ $(SUBMAKE) -r -C target/linux clean BUILD_VARIANT=""
# aliases
target/linux/download:
	@+ $(SUBMAKE) -r -C target/linux download BUILD_VARIANT=""
# aliases
target/linux/prepare:
	@+ $(SUBMAKE) -r -C target/linux prepare BUILD_VARIANT=""
# aliases
target/linux/compile:
	@+ $(SUBMAKE) -r -C target/linux compile BUILD_VARIANT=""
# aliases
target/linux/install:
	@+ $(SUBMAKE) -r -C target/linux install BUILD_VARIANT=""
# aliases
target/linux/update:
	@+ $(SUBMAKE) -r -C target/linux update BUILD_VARIANT=""
# aliases
target/linux/refresh:
	@+ $(SUBMAKE) -r -C target/linux refresh BUILD_VARIANT=""
# aliases
target/linux/prereq:
	@+ $(SUBMAKE) -r -C target/linux prereq BUILD_VARIANT=""
# aliases
target/linux/dist:
	@+ $(SUBMAKE) -r -C target/linux dist BUILD_VARIANT=""
# aliases
target/linux/distcheck:
	@+ $(SUBMAKE) -r -C target/linux distcheck BUILD_VARIANT=""
# aliases
target/linux/configure:
	@+ $(SUBMAKE) -r -C target/linux configure BUILD_VARIANT=""
# aliases
target/sdk/clean:  target/stamp-install/clean
	@+ $(SUBMAKE) -r -C target/sdk clean BUILD_VARIANT=""
# aliases
target/sdk/download:
	@+ $(SUBMAKE) -r -C target/sdk download BUILD_VARIANT=""
# aliases
target/sdk/prepare:
	@+ $(SUBMAKE) -r -C target/sdk prepare BUILD_VARIANT=""
# aliases
target/sdk/compile:
	@+ $(SUBMAKE) -r -C target/sdk compile BUILD_VARIANT=""
# aliases
target/sdk/install:
	@+ $(SUBMAKE) -r -C target/sdk install BUILD_VARIANT=""
# aliases
target/sdk/update:
	@+ $(SUBMAKE) -r -C target/sdk update BUILD_VARIANT=""
# aliases
target/sdk/refresh:
	@+ $(SUBMAKE) -r -C target/sdk refresh BUILD_VARIANT=""
# aliases
target/sdk/prereq:
	@+ $(SUBMAKE) -r -C target/sdk prereq BUILD_VARIANT=""
# aliases
target/sdk/dist:
	@+ $(SUBMAKE) -r -C target/sdk dist BUILD_VARIANT=""
# aliases
target/sdk/distcheck:
	@+ $(SUBMAKE) -r -C target/sdk distcheck BUILD_VARIANT=""
# aliases
target/sdk/configure:
	@+ $(SUBMAKE) -r -C target/sdk configure BUILD_VARIANT=""
# aliases
target/imagebuilder/clean:  target/stamp-install/clean
	@+ $(SUBMAKE) -r -C target/imagebuilder clean BUILD_VARIANT=""
# aliases
target/imagebuilder/download:
	@+ $(SUBMAKE) -r -C target/imagebuilder download BUILD_VARIANT=""
# aliases
target/imagebuilder/prepare:
	@+ $(SUBMAKE) -r -C target/imagebuilder prepare BUILD_VARIANT=""
# aliases
target/imagebuilder/compile:
	@+ $(SUBMAKE) -r -C target/imagebuilder compile BUILD_VARIANT=""
# aliases
target/imagebuilder/install: target/linux/install
	@+ $(SUBMAKE) -r -C target/imagebuilder install BUILD_VARIANT=""
# aliases
target/imagebuilder/update:
	@+ $(SUBMAKE) -r -C target/imagebuilder update BUILD_VARIANT=""
# aliases
target/imagebuilder/refresh:
	@+ $(SUBMAKE) -r -C target/imagebuilder refresh BUILD_VARIANT=""
# aliases
target/imagebuilder/prereq:
	@+ $(SUBMAKE) -r -C target/imagebuilder prereq BUILD_VARIANT=""
# aliases
target/imagebuilder/dist:
	@+ $(SUBMAKE) -r -C target/imagebuilder dist BUILD_VARIANT=""
# aliases
target/imagebuilder/distcheck:
	@+ $(SUBMAKE) -r -C target/imagebuilder distcheck BUILD_VARIANT=""
# aliases
target/imagebuilder/configure:
	@+ $(SUBMAKE) -r -C target/imagebuilder configure BUILD_VARIANT=""
# aliases
target/toolchain/clean:  target/stamp-install/clean
	@+ $(SUBMAKE) -r -C target/toolchain clean BUILD_VARIANT=""
# aliases
target/toolchain/download:
	@+ $(SUBMAKE) -r -C target/toolchain download BUILD_VARIANT=""
# aliases
target/toolchain/prepare:
	@+ $(SUBMAKE) -r -C target/toolchain prepare BUILD_VARIANT=""
# aliases
target/toolchain/compile:
	@+ $(SUBMAKE) -r -C target/toolchain compile BUILD_VARIANT=""
# aliases
target/toolchain/install:
	@+ $(SUBMAKE) -r -C target/toolchain install BUILD_VARIANT=""
# aliases
target/toolchain/update:
	@+ $(SUBMAKE) -r -C target/toolchain update BUILD_VARIANT=""
# aliases
target/toolchain/refresh:
	@+ $(SUBMAKE) -r -C target/toolchain refresh BUILD_VARIANT=""
# aliases
target/toolchain/prereq:
	@+ $(SUBMAKE) -r -C target/toolchain prereq BUILD_VARIANT=""
# aliases
target/toolchain/dist:
	@+ $(SUBMAKE) -r -C target/toolchain dist BUILD_VARIANT=""
# aliases
target/toolchain/distcheck:
	@+ $(SUBMAKE) -r -C target/toolchain distcheck BUILD_VARIANT=""
# aliases
target/toolchain/configure:
	@+ $(SUBMAKE) -r -C target/toolchain configure BUILD_VARIANT=""
# aliases
target/clean:  target/linux/clean
target/download:  target/linux/download
target/prepare:  target/linux/prepare
target/compile:  target/linux/compile
target/install:  target/linux/install
target/update:  target/linux/update
target/refresh:  target/linux/refresh
target/prereq:  target/linux/prereq
target/dist:  target/linux/dist
target/distcheck:  target/linux/distcheck
target/configure:  target/linux/configure
```

通过 `stampfile` 函数我们分析了 `prereq` 如下：

```makefile
$(target/stamp-prereq): tmp/.build .config
	make $(target/flags-prereq) target/prereq
```

将其中的 `prereq` 替换为 `compile` 如下：

```makefile
$(target/stamp-compile): tmp/.build .config
	make $(target/flags-compile) target/compile
```

结论：当我们 make 时最终调用，假设 `$(target/flags-compile)` 为空，则会执行命令 `make target/compile`，而 `target/compile` 依赖 `target/linux/compile`，继续发现 `target/linux/compile` 执行如下：

```makefile
@+ $(SUBMAKE) -r -C target/linux compile BUILD_VARIANT=""
```

也就是说切入到 `target/linux` 执行 `compile` 目标。

有了以上的结论，我们再反过来分析 `subdir` 就简单了：

```makefile
define subdir
  $(call warn,$(1),d,D $(1))
  $(foreach bd,$($(1)/builddirs),
    $(call warn,$(1),d,BD $(1)/$(bd))
    $(foreach target,$(SUBTARGETS),
      $(foreach btype,$(buildtypes-$(bd)),
        $(call warn_eval,$(1)/$(bd),t,T,$(1)/$(bd)/$(btype)/$(target): $(if $(QUILT),,$($(1)/$(bd)/$(btype)/$(target)) $(call $(1)//$(btype)/$(target),$(1)/$(bd)/$(btype))))
          $(if $(call debug,$(1)/$(bd),v),,@)+$$(SUBMAKE) -r -C $(1)/$(bd) $(btype)-$(target) $(if $(findstring $(bd),$($(1)/builddirs-ignore-$(btype)-$(target))), || $(call ERROR,$(1),   ERROR: $(1)/$(bd) [$(btype)] failed to build.))
		$(if $(call diralias,$(bd)),$(call warn_eval,$(1)/$(bd),l,T,$(1)/$(call diralias,$(bd))/$(btype)/$(target): $(1)/$(bd)/$(btype)/$(target)))
      )
      $(call warn_eval,$(1)/$(bd),t,T,$(1)/$(bd)/$(target): $(if $(QUILT),,$($(1)/$(bd)/$(target)) $(call $(1)//$(target),$(1)/$(bd))))
        $(if $(BUILD_LOG),@mkdir -p $(BUILD_LOG_DIR)/$(1)/$(bd))
        $(foreach variant,$(if $(BUILD_VARIANT),$(BUILD_VARIANT),$(if $(strip $($(1)/$(bd)/variants)),$($(1)/$(bd)/variants),$(if $($(1)/$(bd)/default-variant),$($(1)/$(bd)/default-variant),__default))),
            $(if $(call debug,$(1)/$(bd),v),,@)+$(if $(BUILD_LOG),set -o pipefail;) $$(SUBMAKE) -r -C $(1)/$(bd) $(target) BUILD_VARIANT="$(filter-out __default,$(variant))" $(if $(BUILD_LOG),SILENT= 2>&1 | tee $(BUILD_LOG_DIR)/$(1)/$(bd)/$(target).txt) $(if $(findstring $(bd),$($(1)/builddirs-ignore-$(target))), || $(call ERROR,$(1),   ERROR: $(1)/$(bd) failed to build$(if $(filter-out __default,$(variant)), (build variant: $(variant))).))
        )
      $(if $(PREREQ_ONLY)$(DUMP_TARGET_DB),,
        # aliases
        $(if $(call diralias,$(bd)),$(call warn_eval,$(1)/$(bd),l,T,$(1)/$(call diralias,$(bd))/$(target): $(1)/$(bd)/$(target)))
      )
    )
  )
  $(foreach target,$(SUBTARGETS),$(call subtarget,$(1),$(target)))
endef
```

代码里面所有的 `warn` 相关的都可以忽略，但是 `warn_eval` 的不能。根据忽略 `warn` 的原则，上面的展开如下（传递 `$1` 为 `target`，`$(buildtypes-$(bd))` 这个变量也没有值，其所在的 `foreach` 可以忽略）：

```makefile
$(foreach bd, $(target/builddirs),
	$(foreach target, $(SUBTARGETS),
		target/linux/compile: $(target/linux/compile)  # 这句话非常重要，主要用于产生编译依赖
			make -r -C target/linux BUILD_VARIANT= compile
	)
)
```

我们再以 `tools` 为例，编译 bison 包则会产生如下规则：

```makefile
tools/bison/compile: $(tools/bison/compile)
	make -r -C tools/bison compile BUILD_VARIANT=
```

在 `tools` 的 Makefile 有如下定义：

```makefile
$(curdir)/bison/compile := $(curdir)/flex/install
```

这里的 `curdir` 为 `tools`，则扩展为 `tools/bison/compile:=tools/flex/install`。替换规则 `$(tools/bison/compile)` 产生如下规则：

```makefile
tools/bison/compile: tools/flex/install
	make -r -C tools/bison compile BUILD_VARIANT=
```

通过这样的方法就产生了包和包之间编译的先后顺序。

相关变量定义如下：

```makefile
$(curdir):=target
SUBTARGETS:=clean download prepare compile install update refresh prereq dist distcheck configure
$(curdir)/builddirs:=linux sdk imagebuilder toolchain
```

即：

```makefile
SUBTARGETS:=clean download prepare compile install update refresh prereq dist distcheck configure
target/builddirs:=linux sdk imagebuilder toolchain
```

我们选取 `SUBTARGETS` 为 `compile`，`target/builddirs` 为 `linux` 进行分析，替换后如下：

```makefile
target/linux/compile:
	make -r -C target/linux compile
# aliases
target/compile: target/linux/compile
```

到此就基本分析完成。

**本文原创，转载请注明出处！**
