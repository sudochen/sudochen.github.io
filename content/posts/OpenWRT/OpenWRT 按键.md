---
title: "OpenWRT 按键"
date: 2022-02-24T14:05:00+08:00
lastmod: 2022-02-24T14:05:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 15931480
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15931480.html"
cnblogsMarkdown: true
---

当按键时，则触发 `button_hotplug_event` 函数（`gpio-button-hotplug.c`）：调用 `button_hotplug_create_event` 产生 uevent 事件，调用 `button_hotplug_fill_even` 填充事件（JSON 格式），并最终调用 `button_hotplug_work` 发出 uevent 广播。

上述广播，被 procd 进程中的 `hotplug_handler`（`procd/plug/hotplug.c`）收到，并根据 `etc/hotplug.json` 中预先定义的 JSON 内容匹配条件，定位到对应的执行函数，具体为：

```json
[ "if",
  [ "and",
    [ "has", "BUTTON" ],
    [ "eq", "SUBSYSTEM", "button" ],
  ],
  [ "exec", "/etc/rc.button/%BUTTON%" ]
],
```

和

```json
[ "if",
  [ "eq", "SUBSYSTEM",
    [ "net", "input", "usb", "ieee1394", "block", "atm", "zaptel", "tty", "button" ]
  ],
  [ "exec", "/sbin/hotplug-call", "%SUBSYSTEM%" ]
],
```
