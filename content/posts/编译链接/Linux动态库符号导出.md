---
title: "Linux动态库符号导出"
date: 2020-11-26T09:42:00+08:00
lastmod: 2022-09-26T09:29:00+08:00
draft: false
categories: ["编译链接"]
cnblogsId: 14040683
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/14040683.html"
cnblogsMarkdown: true
---

Linux如果不设置参数编译动态库，默认所有的非static函数是向外导出的，如果我们只需要部分函数应该如下：

so.cpp如下：

```c
 #include <stdio.h>
 #include "so.h"
 void  test()
  {
 printf("test\n");
  }
 int  test2(int _v)
 {
return _v*_v;
 }
void  foo::a()
 {
printf("foo::a()\n");
 }
int  foo::b(int _v)
 {
return _v*_v;
}
```

```c
  #ifndef __SO_H__
 #define __SO_H__
 #define DLL_PUBLIC __attribute__ ((visibility("default")))
  #ifdef __cplusplus
 extern "C" {
 #endif
 DLL_PUBLIC  void  test();
int   test2(int _v);
class foo
 {
public:
DLL_PUBLIC  void a();
int  b(int _v);
 };
 #ifdef __cplusplus
 }
#endif
#endif
```

$ g++ -shared -o test.so -fPIC -fvisibility=hidden so.cpp

其中，__attribute__ ((visibility("default")))是默认可见标签，还有一个是__attribute__ ((visibility("hidden")))。-fvisibility=hidden，

意思是将动态库中的符号设置为默认不导出。这样一来，只有添加了DLL_PUBLIC，

也就是__attribute__ ((visibility("default")))标签的符号才会被导出

