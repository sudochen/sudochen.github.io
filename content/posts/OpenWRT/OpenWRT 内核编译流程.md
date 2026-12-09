---
title: "OpenWRT 内核编译流程"
date: 2019-12-09T09:38:00+08:00
lastmod: 2019-12-09T10:00:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 12009169
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/12009169.html"
cnblogsMarkdown: true
---

```text
92 kernel_files=$(foreach fdir,$(GENERIC_FILES_DIR) $(FILES_DIR),$(fdir)/.)

93 define Kernel/Patch/Default
94     $(if $(QUILT),rm -rf $(PKG_BUILD_DIR)/patches; mkdir -p $(PKG_BUILD_DIR)/patches)
95     $(if $(kernel_files),$(CP) $(kernel_files) $(LINUX_DIR)/)
96     find $(LINUX_DIR)/ -name \*.rej -or -name \*.orig | $(XARGS) rm -f
97     $(call PatchDir,$(PKG_BUILD_DIR),$(GENERIC_PATCH_DIR),generic/)
98     $(call PatchDir,$(PKG_BUILD_DIR),$(PATCH_DIR),platform/)
99 endef
```
由以上可以知道OpenWRT在准备内核时进行一下操作
1，将generic拷贝
2，将平台下的files拷贝
3，打generic下的补丁
4，打平台下的补丁
