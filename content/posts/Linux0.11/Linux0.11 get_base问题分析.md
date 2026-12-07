---
title: "Linux0.11 get_base问题分析"
date: 2022-09-02T17:44:00+08:00
lastmod: 2023-02-13T10:57:00+08:00
draft: false
categories: ["Linux0.11"]
cnblogsId: 16650773
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/16650773.html"
cnblogsMarkdown: true
---

在进行Linux0.11实验的时候发现一个问题，记录一下。

## 原函数实现

```c
static inline unsigned long _get_base(char * addr)
{
        unsigned long __base;
        __asm__("movb %3,%%dh\n\t"
                "movb %2,%%dl\n\t"
                "shll $16,%%edx\n\t"
                "movw %1,%%dx"
                 :"=d" (__base)
                 :"m" (*((addr)+2)),
                  "m" (*((addr)+4)),
                  "m" (*((addr)+7)));
         return __base;
}
```

对应反汇编如下（中间夹着约束表达式，便于对照）：

```asm
static inline unsigned long _get_base(char * addr)
{
   0:    83 ec 10                 sub    $0x10,%esp
        __asm__("movb %3,%%dh\n\t"
                "movb %2,%%dl\n\t"
                "shll $16,%%edx\n\t"
                "movw %1,%%dx"
                 :"=d" (__base)
                 :"m" (*((addr)+2)),
   3:    8b 44 24 14              mov    0x14(%esp),%eax
   7:    83 c0 02                 add    $0x2,%eax
                  // 以上准备 *((addr)+2)，结果在 eax
                  "m" (*((addr)+4)),
   a:    8b 54 24 14              mov    0x14(%esp),%edx
   e:    83 c2 04                 add    $0x4,%edx
                  // 以上准备 *((addr)+4)，结果在 edx
                  "m" (*((addr)+7)));
  11:    8b 4c 24 14              mov    0x14(%esp),%ecx
  15:    83 c1 07                 add    $0x7,%ecx
                  // 以上准备 *((addr)+7)，结果在 ecx
        __asm__("movb %3,%%dh\n\t"
  18:    8a 31                    mov    (%ecx),%dh
                                          // edx 保存 *(addr+4)
  1a:    8a 12                    mov    (%edx),%dl
                                          // 问题：上面已破坏 edx
  1c:    c1 e2 10                 shl    $0x10,%edx
  1f:    66 8b 10                 mov    (%eax),%dx
  22:    89 d0                    mov    %edx,%eax
  24:    89 44 24 0c              mov    %eax,0xc(%esp)
                "movw %1,%%dx"
                 :"=d" (__base)
                 :"m" (*((addr)+2)),
                  "m" (*((addr)+4)),
                  "m" (*((addr)+7)));
         return __base;
  28:    8b 44 24 0c              mov    0xc(%esp),%eax
}
  2c:    83 c4 10                 add    $0x10,%esp
  2f:    c3                       ret
```

## 问题分析

原函数编译出来有问题。原因在上面标出的几处：第一条相关指令已经把第二条指令要用的操作数改掉了，导致 `edx` 结果错误。这可能和 gcc 版本有关，总之是可能出问题的。

## 修改方法

把输出约束从 `"=d"` 改成 `"=&d"`，保证输出寄存器 `edx` 独占，从而得到正确结果。从下面可以看到 `*((addr)+4)` 的参数改放到了 `ebx`。

不知道有没有办法从 gcc 编译参数上规避这类问题——它太隐蔽，几乎很难发现。

```c
static inline unsigned long _get_base(char * addr)
{
        unsigned long __base;
        __asm__("movb %3,%%dh\n\t"
                "movb %2,%%dl\n\t"
                "shll $16,%%edx\n\t"
                "movw %1,%%dx"
                 :"=&d" (__base)
                 :"m" (*((addr)+2)),
                  "m" (*((addr)+4)),
                  "m" (*((addr)+7)));
         return __base;
}
```

对应反汇编：

```asm
static inline unsigned long _get_base(char * addr)
{
   0:    53                       push   %ebx
   1:    83 ec 10                 sub    $0x10,%esp
        __asm__("movb %3,%%dh\n\t"
                "movb %2,%%dl\n\t"
                "shll $16,%%edx\n\t"
                "movw %1,%%dx"
                 :"=&d" (__base)
                 :"m" (*((addr)+2)),
   4:    8b 44 24 18              mov    0x18(%esp),%eax
   8:    83 c0 02                 add    $0x2,%eax
                  "m" (*((addr)+4)),
   b:    8b 54 24 18              mov    0x18(%esp),%edx
   f:    8d 5a 04                 lea    0x4(%edx),%ebx
                  // 以上准备 *((addr)+4)，结果在 ebx
                  "m" (*((addr)+7)));
  12:    8b 4c 24 18              mov    0x18(%esp),%ecx
  16:    83 c1 07                 add    $0x7,%ecx
        __asm__("movb %3,%%dh\n\t"
  19:    8a 31                    mov    (%ecx),%dh
  1b:    8a 1b                    mov    (%ebx),%dl
  1d:    c1 e2 10                 shl    $0x10,%edx
  20:    66 8b 10                 mov    (%eax),%dx
  23:    89 d0                    mov    %edx,%eax
  25:    89 44 24 0c              mov    %eax,0xc(%esp)
                "movw %1,%%dx"
                 :"=&d" (__base)
                 :"m" (*((addr)+2)),
                  "m" (*((addr)+4)),
                  "m" (*((addr)+7)));
         return __base;
  29:    8b 44 24 0c              mov    0xc(%esp),%eax
}
  2d:    83 c4 10                 add    $0x10,%esp
  30:    5b                       pop    %ebx
  31:    c3                       ret
```
