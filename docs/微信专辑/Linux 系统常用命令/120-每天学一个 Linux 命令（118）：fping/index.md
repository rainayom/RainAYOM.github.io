---
title: "每天学一个 Linux 命令（118）：fping"
author: "民工哥技术之路"
date: 2021-04-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512177&idx=3&sn=9b5eeb5a7c808b2438685ca5862e83ac&chksm=e918d56dde6f5c7ba3c6686b5c0cbe1209db441e98248f854b29a017e8e035c363db4b2f333f#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

fping 命令是 ping 命令的加强版，它可以同时 ping 多台主机（网段）。

系统默认是没有安装，需要用户在使用前手动安装。

```
[root@centos7 ~]# fping
-bash: fping: command not found
[root@centos7 ~]# yum install fping -y
```

## 语法格式

```
 fping [options] [targets...]
```

## 选项说明

```
-a  #显示存活的主机
-b  #ping 数据包的大小（默认为56）
-c  #ping每个目标的次数 (默认为1)
-f  #从文件获取目标列表(不能与-g同时使用)
-l  #循环向指定目标发送 ping
-g  #通过指定开始和结束地址来生成目标列表
-u  #打印不可达的目标主机
```

## 应用举例

同时fping多个指定的地址

```
[root@centos7 ~]# fping 192.168.1.1 192.168.1.79 192.168.1.199
192.168.1.1 is alive
192.168.1.79 is alive
192.168.1.199 is alive
[root@centos7 ~]# fping 192.168.1.1 192.168.1.79 192.168.1.199 192.168.1.100
192.168.1.1 is alive
192.168.1.79 is alive
192.168.1.199 is alive
192.168.1.100 is unreachable
```

fping整个网段地址

```
[root@centos7 ~]# fping -g 192.168.1.0/24 2>/dev/null
192.168.1.1 is alive
192.168.1.10 is alive
192.168.1.79 is alive
192.168.1.81 is alive
192.168.1.93 is alive
192.168.1.199 is alive
192.168.1.2 is unreachable
192.168.1.3 is unreachable
.........
192.168.1.249 is unreachable
192.168.1.250 is unreachable
192.168.1.251 is unreachable
192.168.1.252 is unreachable
192.168.1.253 is unreachable
192.168.1.254 is unreachable

2>/dev/null #减少信息输出，直接显示结果
```

fping网段，但只显示活动主机

```
[root@centos7 ~]# fping -ag 192.168.1.0/24 2>/dev/null
192.168.1.1
192.168.1.10
192.168.1.79
192.168.1.81
192.168.1.93
192.168.1.199
```

fping指定的区间段

```
[root@centos7 ~]# fping -ag 192.168.1.90  192.168.1.100 2>/dev/null
192.168.1.93
```

fping 整体类似于 ping 命令，但比它强大，不需要等待对方主机返回相关的信息，只需将数据包完整的发送给某个主机后，就可以直接将数据发送给下一个主机，从而实时多主机同时ping的功能，使用也非常简单，功能确实强大不少。

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[火了！这款免费、开源的终端资源监控器是真的牛逼](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512031&idx=1&sn=a27adb968fa1aabc0b99a67dcc721a66&chksm=e918cac3de6f43d517dd2e94d7fa86b71a5a9751d7f69bcf4dbd54e26d14f9d6c73e66f4dde5&scene=21#wechat_redirect)

[学会这 11 条，你离 Git 大神就不远了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)

[牛批！简单几步，无坑部署最小化 K8S 集群](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[堕落了！经典软件下载网站被查](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=1&sn=12441f64e36dbbcc62bd17ae10b75c88&chksm=e918cbf6de6f42e05a68fac87f8f44e8e58124f0135d732af83346001cef1920d1d98440e18f&scene=21#wechat_redirect)

[新版 Win10 来了！网友：要被丑哭了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=1&sn=0f935bdba7bbe6cd6c2f8f81fef76c05&chksm=e918cb16de6f42009ef27a0bb0fcff1680e095035a5b6978cf0050f4b4ebdd7c682cbcfeb177&scene=21#wechat_redirect)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

[Kubernetes 之 kubectl 使用指南](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512031&idx=2&sn=bdf5928d387e22d023663add710c8abe&chksm=e918cac3de6f43d5ce403f1032034b81439740ab7c6a2421b3f18c3b56ec6676dd53f1398881&scene=21#wechat_redirect)

[Kubernetes 之 YAML 语法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=2&sn=a7d8593664ca65dd59753d9b5468696e&chksm=e918cbf6de6f42e0670d0d9531c2a4d98788dab74af28217d4bfa0762efaa6f11d3bf785a405&scene=21#wechat_redirect)

[Kubernetes 之 Pod 实现原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=2&sn=cc8aa9ddbf373a41af579186cd889574&chksm=e918cb16de6f42003fe7d8fdc623c246daf2beff249166e225e6fb5c045c88bd82d24f7673d7&scene=21#wechat_redirect)

![](assets/img_004.gif)
