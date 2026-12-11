---
title: "每天学一个 Linux 命令（114）：ldd"
author: "民工哥技术之路"
date: 2021-04-14
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512025&idx=3&sn=81be2f6ba8d200c3c5a1502afb8ae0d3&chksm=e918cac5de6f43d3d74a48bb40f98eb815fe7a6ffb4474ac9b0f952e3c89f82aede55f8ac28b#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

ldd 命令打印程序和库的共享库依赖项。注意：ldd 不是一个可执行程序，而只是一个 Shell 脚本。

## 语法格式

```
ldd [OPTION]... FILE...
```

## 选项说明

```
--version  #打印指令版本号
-v  #打印所有相关信息
-u  #打印未使用的直接依赖
-d  #执行重定位和报告任何丢失的对象
-r  #执行数据对象和函数的重定位，并且报告任何丢失的对象和函数
--help  #显示帮助信息
```

## 应用举例

打印版本信息

```
[root@centos7 ~]# ldd --version
ldd (GNU libc) 2.17
Copyright (C) 2012 Free Software Foundation, Inc.
This is free software; see the source for copying conditions.  There is NO
warranty; not even for MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
Written by Roland McGrath and Ulrich Drepper.
```

打印 /bin/bash 的共享库依赖项

```
[root@centos7 ~]# ldd /bin/bash
 linux-vdso.so.1 =>  (0x00007ffd15ca8000)
 libtinfo.so.5 => /lib64/libtinfo.so.5 (0x00007f7343eab000)
 libdl.so.2 => /lib64/libdl.so.2 (0x00007f7343ca7000)
 libc.so.6 => /lib64/libc.so.6 (0x00007f73438d9000)
 /lib64/ld-linux-x86-64.so.2 (0x00007f73440d5000)
```

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[堕落了！经典软件下载网站被查](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=1&sn=12441f64e36dbbcc62bd17ae10b75c88&chksm=e918cbf6de6f42e05a68fac87f8f44e8e58124f0135d732af83346001cef1920d1d98440e18f&scene=21#wechat_redirect)

[新版 Win10 来了！网友：要被丑哭了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=1&sn=0f935bdba7bbe6cd6c2f8f81fef76c05&chksm=e918cb16de6f42009ef27a0bb0fcff1680e095035a5b6978cf0050f4b4ebdd7c682cbcfeb177&scene=21#wechat_redirect)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

[学会这 11 条，你离 Git 大神就不远了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)

[Kubernetes 之 YAML 语法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=2&sn=a7d8593664ca65dd59753d9b5468696e&chksm=e918cbf6de6f42e0670d0d9531c2a4d98788dab74af28217d4bfa0762efaa6f11d3bf785a405&scene=21#wechat_redirect)

[Kubernetes 之 Pod 实现原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=2&sn=cc8aa9ddbf373a41af579186cd889574&chksm=e918cb16de6f42003fe7d8fdc623c246daf2beff249166e225e6fb5c045c88bd82d24f7673d7&scene=21#wechat_redirect)

[Kubernetes 前世今生（ 附学习导图 ）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=2&sn=1447c3a9026dc8c364e38f3fa4ccdfbc&chksm=e918c87ade6f416c105add3e3669747898c7af09ee93cadc724e3916ede832b1d364949e9dd6&scene=21#wechat_redirect)

[牛批！简单几步，无坑部署最小化 K8S 集群](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
