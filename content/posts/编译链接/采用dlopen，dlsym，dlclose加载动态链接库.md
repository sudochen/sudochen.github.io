---
title: "采用dlopen，dlsym，dlclose加载动态链接库"
date: 2022-02-24T09:25:00+08:00
lastmod: 2022-07-19T16:09:00+08:00
draft: false
categories: ["编译链接"]
cnblogsId: 15930225
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15930225.html"
cnblogsMarkdown: true
---

本文为网上转载，出处已经找不到了，如果侵权，请联系删除。

## 1、前言

为了使程序方便扩展，具备通用性，可以采用插件形式。采用异步事件驱动模型，保证主程序逻辑不变，将各个业务已动态链接库的形式加载进来，这就是所谓的插件。linux 提供了加载和处理动态链接库的系统调用，非常方便。本文先从使用上进行总结，涉及到基本的操作方法，关于动态链接库的本质及如何加载进来，需要进一步学习，后续继续补充。如何将程序设计为插件形式，挖掘出主题和业务之间的关系，需要进一步去学习。

## 2、生产动态链接库

编译参数：`gcc -fPIC -shared`

例如将如下程序编译为动态链接库 `libcaculate.so`，程序如下：

```c
int add(int a,int b)
{
    return (a + b);
}

int sub(int a, int b)
{
    return (a - b);
}

int mul(int a, int b)
{
    return (a * b);
}

int div(int a, int b)
{
    return (a / b);
}
```

编译如下：

```bash
gcc -fPIC -shared caculate.c -o libcaculate.so
```

![](/images/linking-dlopen-dlsym-dlclose-buildru-xia-gcc-fpic-shared-caculate-c-o-libcac-01.png)

## 3、dlopen、dlsym 函数介绍

在 linux 上 `man dlopen` 可以看到使用说明，函数声明如下：

```c
#include <dlfcn.h>
void *dlopen(const char *filename, int flag);
char *dlerror(void);
void *dlsym(void *handle, const char *symbol);
int dlclose(void *handle);
```

`dlopen` 以指定模式打开指定的动态连接库文件，并返回一个句柄给调用进程，`dlerror` 返回出现的错误，`dlsym` 通过句柄和连接符名称获取函数名或者变量名，`dlclose` 来卸载打开的库。`dlopen` 打开模式如下：

- `RTLD_LAZY`：暂缓决定，等有需要时再解出符号
- `RTLD_NOW`：立即决定，返回前解除所有未决定的符号

采用上面生成的 `libcaculate.so`，写个测试程序如下：

```c
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>

//动态链接库路径
#define LIB_CACULATE_PATH "./libcaculate.so"

//函数指针
typedef int (*CAC_FUNC)(int, int);

int main()
{
    void *handle;
    char *error;
    CAC_FUNC cac_func = NULL;

    //打开动态链接库
    handle = dlopen(LIB_CACULATE_PATH, RTLD_LAZY);
    if (!handle) {
        fprintf(stderr, "%s\n", dlerror());
        exit(EXIT_FAILURE);
    }

    //清除之前存在的错误
    dlerror();

    //获取一个函数
    *(void **) (&cac_func) = dlsym(handle, "add");
    if ((error = dlerror()) != NULL)  {
        fprintf(stderr, "%s\n", error);
        exit(EXIT_FAILURE);
    }
    printf("add: %d\n", (*cac_func)(2,7));

    cac_func = (CAC_FUNC)dlsym(handle, "sub");
    printf("sub: %d\n", cac_func(9,2));

    cac_func = (CAC_FUNC)dlsym(handle, "mul");
    printf("mul: %d\n", cac_func(3,2));

    cac_func = (CAC_FUNC)dlsym(handle, "div");
    printf("div: %d\n", cac_func(8,2));

    //关闭动态链接库
    dlclose(handle);
    exit(EXIT_SUCCESS);
}
```

编译选项如下：

```bash
gcc -rdynamic -o main main.c -ldl
```

测试结果如下所示：

![](/images/linking-dlopen-dlsym-dlclose-ce-shi-jie-guo-ru-xia-suo-shi-02.png)

## 参考资料

- <http://blog.chinaunix.net/uid-26285146-id-3262288.html>
- <http://www.360doc.com/content/10/1213/22/4947005_77867631.shtml>
