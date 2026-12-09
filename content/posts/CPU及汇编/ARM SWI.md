---
title: "ARM SWI"
date: 2022-03-26T20:46:00+08:00
lastmod: 2024-06-18T08:58:00+08:00
draft: false
categories: ["CPU及汇编"]
cnblogsId: 16060794
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16060794.html"
cnblogsMarkdown: true
---

target.h 有这样一句函数声明 `__swi(0x00) void SwiHandle1(int Handle);`，他的函数体在哪里？

`__swi(0x00) void SwiHandle1(int Handle);` 其实没有函数体，执行这个语句后就自动把 Handle 的值赋给了 R0，接着执行下面的代码。`__swi(0x00)` 是软件中断，0 为软中断指令中的 24 位立即数，但是通过 R0 寄存器来传递参数。具体的函数体，当然是要在 swi 的中断处理程序中去找了，可以在复位时的异常向量表里面找到 swi 中断服务程序的入口地址。

SWI 执行的流程是，先进入异常中断向量表，然后跳到向量地址处，接着一小段汇编操作，把功能号读入到一个寄存器中，然后 switch 判断这个功能号是多少，接着跳转到对应的中断服务程序；如果函数有参数，则根据 ATPCS 规则进行参数的传递；如只有一个参数，则用 R0 来传递，超过 4 个参数，超出的部分用堆栈来传递。

`__swi` 是 ADS 编译器的关键字（Keil MDK 中是否能用不太确定），用它做前缀可以声明一个软中断调用，格式为：

```text
__swi(功能号) 返回值 函数名称(参数列表)
```

- 功能号：即软中断指令中的 24 位立即数，软中断号
- 名称：即调用软中断时用于描述软中断的函数名称
- 参数：软中断函数的参数，根据 ATPCS 规则，如果软中断函数有不超过 4 个参数时，通过 R0~R3 传递，超过 4 个参数时用堆栈来传递

如下定义了中断相关的函数：

```c
__swi(0x00) void SwiHandle(int Handle);
#define IRQDisable() SwiHandle(0)
#define IRQEnable()  SwiHandle(1)
#define FIQDisable() SwiHandle(2)
#define FIQEnable()  SwiHandle(3)
```

用户程序中调用 `IRQEnable();` 时，处理器会产生软中断。位于启动代码中的那些是软中断处理函数，当发生软中断时，PC 被强制指向 `0x00000008`，这个地址中存放的是软中断异常的处理函数的地址，所以程序会跳转至标号 `SoftwareInterrupt` 处执行。`SoftwareInterrupt` 函数的功能是判断 R0 的值（R0 的值为软中断函数传递过来的参数）是否小于 4，如果小于 4 则跳转至标号 `SwiFunction` 执行，如果不是则函数返回。`SwiFunction` 函数是一个散转函数，它的功能是根据 R0 的值跳转至对应的函数处执行，即如果参数为 1，则函数会跳转至 `IRQEnable` 处执行，将 IRQ 中断使能。

## SWI 异常一旦触发，内核硬件完成

1. 进入 Supervisor 模式
2. 拷贝 CPSR 至 SPSR_svc
3. 拷贝异常返回地址至 LR_svc
4. 将 `0x00000008` 装入 PC

因此，当触发 SWI 软中断前内核处于 Supervisor 模式，SPSR_svc、LR_svc 中的值将被破坏。

## 补充说明

1. SWI 指令编码中自带 24bit 数据作为软中断号（swi_num），因此可通过取 SWI 指令编码获取软中断号；`LDR r0,[lr,#-4]` 就是这样。
2. `SWI_Exception_Function` 函数一般采用 C 编码（也可汇编），采用 C 编码可直接套用 switch 根据 swi_num 软中断号切换，`SWI_Exception_Function` 函数的编制是灵活的，比如可以为带参或不带参函数。
3. 一个 SWI 调用允许带 1~4 个字型参数和 1~4 个字型返回值，触发 SWI 调用时四个参数依次保存在 R0~R3 中，返回值也存于 R0~R3 内，这和 ATPCS 函数调用一致。
4. 在 C 中声明一个典型的无参无返回值的 SWI 调用为：`__swi(0x00) void IRQEnable();` 这样随时都可以使用 `IRQEnable();` 触发一个软中断（中断号 0），其允许 IRQ 中断的功能必须在 `SWI_Exception_Function` 软中断处理函数中实现。
5. 以下为带参数的 SWI 调用，SWI 调用和普通函数调用一样遵循 ATPCS 标准，Handle 参数存放在 R0 中。
