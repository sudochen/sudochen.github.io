---
title: "SFP光模块定义"
date: 2024-05-22T16:00:00+08:00
lastmod: 2024-06-17T14:36:00+08:00
draft: false
categories: ["硬件"]
cnblogsId: 18206464
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/18206464.html"
cnblogsMarkdown: true
---

无论是 SFP 光模块还是 SFP 电模块，其接口定义是完全相同的，有统一的标准规范。如下图所示。

![](/images/hardware-sfp-optical-module-wu-lun-shi-sfp-optical-modulehai-shi-sfp-dian-mo-kuai-qi-jie-koudefinitionshi-wan-quan-xiang-tong-de-you-tong-yi-de-biao-zhun-01.png)

![](/images/hardware-sfp-optical-module-wu-lun-shi-sfp-optical-modulehai-shi-sfp-dian-mo-kuai-qi-jie-koudefinitionshi-wan-quan-xiang-tong-de-you-tong-yi-de-biao-zhun-02.png)

![](/images/hardware-sfp-optical-module-wu-lun-shi-sfp-optical-modulehai-shi-sfp-dian-mo-kuai-qi-jie-koudefinitionshi-wan-quan-xiang-tong-de-you-tong-yi-de-biao-zhun-03.png)

引脚定义

![](/images/hardware-sfp-optical-module-yin-jiaodefinition-04.png)

![](/images/hardware-sfp-optical-module-yin-jiaodefinition-05.png)

**电源：**

VCCT和VCCR分别是发射和接受部分电源，要求3.3V±5%，最大供电电流300mA以上。电感的直流阻抗应该小于1欧姆，确保SFP的供电电压稳定在3.3V。推荐的滤波网络，可以保证插拔模块时的浪涌小于30mA。

VCCT和VCCR可以在模块内相连。发射和接收的地可以在模块内相连。

**差分输入/输出：**

TD-/+是发射部分差分信号输入,采用交流耦合,差分线具有100欧姆输入阻抗。

差分输入信号摆幅范围500mV~2400mV。

RD-/+接受部分差分信号输出,采用交流耦合,差分线具有100欧姆输入阻抗。

差分输出信号摆幅范围370~2000mV。

**I2C总线：**

Rate_Select：接收部分速率选择。

Mod_Def(0)：接地

Mod_Def(1)：I2C的时钟线.应该在主板上由4.7K~10K电阻上拉至VCC

Mod_Def(2)：I2C的数据线.应该在主板上由4.7K~10K电阻上拉至VCC。

**状态控制信号：**

TX_Fault：开集/漏极输出,需要在主板上由4.7K~10K电阻上拉至2~VCC+0.3V。激光器失效时为高电平，正常工作时为低电平(<0.8V )。

TX_Disable：关断使能输入.需要在模块内由4.7K~10K电阻上拉至2~VCC+0.3V。

低电平(0~0.8) 正常工作

高电平(2~3.465)关断

悬空：关断

LOS：开集/漏极输出,需要4.7K~10K电阻上拉至2~VCC+0.3V。当输入光功率低于最差接受光功率时，高电平告警。
