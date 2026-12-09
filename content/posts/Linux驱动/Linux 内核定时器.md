---
title: "Linux 内核定时器"
date: 2022-03-01T13:39:00+08:00
lastmod: 2026-12-04T14:18:00+08:00
draft: false
categories: ["Linux驱动"]
cnblogsId: 15949798
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/15949798.html"
cnblogsMarkdown: true
---

## 概述

Linux 的内核定时器依赖于内核软中断，当系统硬件中断退出时便会使能软件中断的使能位并执行其关联的回调函数。

内核定时器初始化会打开内核 `TIMER_SOFTIRQ` 软中断，执行时会执行到 `run_timer_softirq` 函数：

```c
void __init init_timers(void)
{
	open_softirq(TIMER_SOFTIRQ, run_timer_softirq);
}
```

`run_timer_softirq` 函数分析：

```c
void run_timer_softirq(struct softirq_action *h)
{
	struct tvec_base *base = this_cpu_ptr(&tvec_bases);
	/* struct tvec_base 是个 Per-CPU 变量，只在本地 CPU 有效 */
	return __run_timers(base);
}

void __run_timers(struct tvec_base *base)
{
	spin_lock_irq(&base->lock);
	/* 找到超时的 timer，并将其赋值给 base->running_timer，
	 * 这个值会在多处理器删除时使用 */
	base->running_timer = timer;
	/* 将 timer 从 base 链表中删除；
	 * 可以看到一个定时器如果没有在链表中，不能说明它已经执行完毕 */
	detach_expired_timer(timer, base);

	spin_unlock_irq(&base->lock);
	call_timer_fn(timer, fn, timer->data);
	spin_lock_irq(&base->lock);

	base->running_timer = NULL;
	spin_unlock_irq(&base->lock);
}
```

## 定义定时器

方法 1：

```c
DEFINE_TIMER(timer, cb, expires, data);
```

方法 2：

```c
struct timer_list timer;
setup_timer(&timer, (*cb)(data), data);
timer.expires = jiffies + 5 * HZ;
```

方法 3：

```c
struct timer_list timer;
init_timer(&timer);
timer.expires = jiffies + 5 * HZ;
timer.data = data;
timer.function = cb;
```

## 添加定时器

添加定时器是将一个定时器挂到所在链表中。可以看到，其最终还是调用了 `__mod_timer` 函数。`__mod_timer` 是 `mod_timer` 的底层调用，我们在后面分析。

```c
void add_timer(struct timer_list *timer)
{
	__mod_timer(timer, timer->expires);
}
```

## 删除定时器

通过 `del_timer` 注销一个定时器，如果定时器存在返回 1，否则返回 0。

`del_timer_sync` 用在 SMP 系统中，在单核系统中和 `del_timer` 一样；它会判断当前定时器是否在其他 CPU 上运行，如果在运行则等待其运行完成后删除此定时器。

```c
int del_timer(struct timer_list *timer);
int del_timer_sync(struct timer_list *timer);
```

## 定时器挂起判断

用于判断一个定时器是否存在于链表中，但是此定时器有可能正在运行：

```c
int timer_pending(struct timer_list *timer);
```

## 函数分析

### `__mod_timer`

```c
int __mod_timer(struct timer_list *timer)
{
	/* 获取 tvec_base 变量；base 为 PerCPU 变量，这个函数也顺便给 base 加锁 */
	base = lock_timer_base(timer);

	/* 如果 timer 已经存在，则删除；此处操作在加锁状态下，因此和 softirq 里面不会重入 */
	if (timer_pending(timer)) {
		detach_timer(timer, 0);
		ret = 1;
	}

	new_base = __get_cpu_var(tvec_base);
	if (base != new_base) {
		/* 我们不能修改一个正在运行的 timer 的 base，否则 del_timer_sync 会出问题。
		 * 如果 timer 的 base 和当前的 new_base 不一样，并且 base 上运行的 timer
		 * 不是当前的 timer，此时可以转移 timer 的 base，也就是换 CPU。
		 * 如果当前 base 和 new_base 一样或者当前的 timer 正在运行，则不可转移，
		 * 只能将当前的 timer 安装到 base 上。 */
		if (base->running_timer != timer) {
			timer->base = NULL;
			/* 由于本地中断已经在前面关闭，因此不开本地中断 */
			spin_unlock(&base->lock);
			base = new_base;
			/* 由于前面已经禁用了本地中断，因此这只需加锁 */
			spin_lock(&base->lock);
			timer->base = base;
		}
	}
	/* 如上：如果当前 timer base 不是 timer->base 则更新 timer->base */
	internal_add_timer(base, timer); /* 将 timer 加入本地 base 中 */
	spin_unlock_irqrestore(&base->lock, flag);
	/* 1. 释放锁
	 * 2. 恢复中断
	 * 3. 启用内核抢占 */
}
```

由以上代码我们可以知道，同一个 timer 只能被提交一次。**且同一个timer不会并发。**~~但是同一个 timer 是有可能在不同的 CPU 上同时运行的，~~
我们可以试想这样一个场景：

- CPU0 注册一个 timer，并已经在 CPU0 上运行了
- CPU1 也注册了这个 timer；因为运行的 timer 已经在链表上删除了且没有获取 `base->lock`，因此 `lock_timer_base` 和 `timer_pending` 都可以向下执行并注册成功（只能在当前 base 上，看上面的注释）
- ~~假设此 timer 的时间非常短，CPU1 的 timer 在注册完成后由于系统的一次中断立刻执行，此时同一个 timer 在 CPU0 和 CPU1 并发~~
- 如果正在注册的 timer 就是正在运行的 timer，则 base 不变，因此同一个 timer 不可能同时在两个 CPU 上执行

以上是个人的一个理解，如果错误，还请指出。

由以上可以知道：在哪个 CPU 运行增加 timer 的代码，则 timer 的回调函数在哪个 CPU 上运行。

### `del_timer`

```c
del_timer(struct timer_list *timer)
{
	if (timer_pending(timer)) {
		base = lock_timer_base(timer, &flag);
		ret = detach_if_pending(timer, base, true);
		spin_unlock_irqrestore(&base->lock, flag);
	}
	return ret;
}
```

由此函数我们可以知道，此函数只判断 timer 是否在链表中，然后就直接删除，但是删除时此函数的回调有可能正在运行。在判断 `timer_pending(timer)` 时，理论上来说应该加锁保护，但是此处没有加锁保护，是因为在 `detach_if_pending` 中会再次判断是否 pending；如果不 pending 则函数直接退出。

### `del_timer_sync`

```c
del_timer_sync(struct timer_list *timer)
{
	for (;;) {
		int try_to_del_timer_sync(timer)
		{
			base = lock_timer_base(timer, &flag);
			/* 判断当前 timer 是否在运行，如果在运行则等待 */
			if (base->running_timer != timer) {
				/* detach_if_pending：如果 timer pending 返回 0；
				 * 如果 timer 删除成功返回 1 */
				ret = detach_if_pending(timer, base, true);
			}
			spin_unlock_irqrestore(&base->lock, flags);
			return ret;
		}
		/* 如果 timer 删除成功返回 0 或者 1，否则等待删除 */
		int ret = try_to_del_timer_sync(timer);
		if (ret >= 0)
			return ret;
		cpu_relax();
	}
}
```
