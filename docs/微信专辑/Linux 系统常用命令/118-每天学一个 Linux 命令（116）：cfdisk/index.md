---
title: "每天学一个 Linux 命令（116）：cfdisk"
author: "民工哥技术之路"
date: 2021-04-16
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512104&idx=2&sn=6e3b3dd0681bd2c1415ba4dfc23aa394&chksm=e918d534de6f5c226396b6e635db451a37716fad51caf8f0738d19450cf6ed22bb6507a0b32e#rd
tags: [wechat]
---
**点击下方公众号「关注」和「星标」**

回复“1024”获取独家整理的学习资料！

## 命令简介

cfdisk 命令可用于显示有关磁盘分区表的信息。它的功能与 [fdisk](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=6&sn=4f08021e7678cdf302fa16852118721a&chksm=e918cf10de6f460691ae5f470a666485db6414948710dddfc65ac26844741fc227d6233acb24&scene=21#wechat_redirect)相同，但它具有基于文本的“图形”界面，在操作与可视化方面更加的直观，易于使用，也非常的便捷。

![](assets/img_001.png)

## 语法格式

```
cfdisk [-agvz] [-c cylinders] [-h heads] [-s sectors-per-track]  [-P opt] [device]
```

## 选项说明

```
-a #使用箭头光标突出显示当前分区
-g #不要使用磁盘驱动程序给出的几何图形
-v #打印版本号和版权
-z #从零位分区表开始
-s sectors-per-track   #覆盖从BIOS读取的每个磁道的柱面数，磁头数和扇区数。
```

## 应用举例

直接输入cfdisk命令进入图形界面![](assets/img_002.png)

按上下箭头键选择磁盘名字![](assets/img_003.png)

查看帮助信息![](assets/img_004.png)

基本的使用与fdisk一样，磁盘新建分区![](assets/img_005.png)

选择分区类型![](assets/img_006.png)

选择分区大小![](assets/img_007.png)

操作写入磁盘![](assets/img_008.png)

基本的操作就是这样，非常简单。

![](assets/img_009.jpeg)

![](assets/img_010.jpeg)

![](assets/img_011.jpeg)

[火了！这款免费、开源的终端资源监控器是真的牛逼](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512031&idx=1&sn=a27adb968fa1aabc0b99a67dcc721a66&chksm=e918cac3de6f43d517dd2e94d7fa86b71a5a9751d7f69bcf4dbd54e26d14f9d6c73e66f4dde5&scene=21#wechat_redirect)

[学会这 11 条，你离 Git 大神就不远了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)

[堕落了！经典软件下载网站被查](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=1&sn=12441f64e36dbbcc62bd17ae10b75c88&chksm=e918cbf6de6f42e05a68fac87f8f44e8e58124f0135d732af83346001cef1920d1d98440e18f&scene=21#wechat_redirect)

[新版 Win10 来了！网友：要被丑哭了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=1&sn=0f935bdba7bbe6cd6c2f8f81fef76c05&chksm=e918cb16de6f42009ef27a0bb0fcff1680e095035a5b6978cf0050f4b4ebdd7c682cbcfeb177&scene=21#wechat_redirect)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

[Kubernetes 之 kubectl 使用指南](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512031&idx=2&sn=bdf5928d387e22d023663add710c8abe&chksm=e918cac3de6f43d5ce403f1032034b81439740ab7c6a2421b3f18c3b56ec6676dd53f1398881&scene=21#wechat_redirect)

[Kubernetes 之 YAML 语法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=2&sn=a7d8593664ca65dd59753d9b5468696e&chksm=e918cbf6de6f42e0670d0d9531c2a4d98788dab74af28217d4bfa0762efaa6f11d3bf785a405&scene=21#wechat_redirect)

[Kubernetes 之 Pod 实现原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=2&sn=cc8aa9ddbf373a41af579186cd889574&chksm=e918cb16de6f42003fe7d8fdc623c246daf2beff249166e225e6fb5c045c88bd82d24f7673d7&scene=21#wechat_redirect)

[每天学一个 Linux 命令（113）：dnf](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512025&idx=2&sn=abc45d3250584982cc582e7b0a0c8a33&chksm=e918cac5de6f43d3e2414770b606e65b47d46a9ae1d0b74543757a799e6f786fc01a8119c16e&scene=21#wechat_redirect)

![](assets/img_012.gif)
