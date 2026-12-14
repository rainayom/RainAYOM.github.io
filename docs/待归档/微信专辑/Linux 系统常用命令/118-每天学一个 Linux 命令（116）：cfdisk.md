---
title: "每天学一个 Linux 命令（116）：cfdisk"
author: "民工哥技术之路"
date: 2021-04-16
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512104&idx=2&sn=6e3b3dd0681bd2c1415ba4dfc23aa394&chksm=e918d534de6f5c226396b6e635db451a37716fad51caf8f0738d19450cf6ed22bb6507a0b32e#rd
tags: [wechat]
---
## 命令简介

cfdisk 命令可用于显示有关磁盘分区表的信息。它的功能与 [fdisk](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=6&sn=4f08021e7678cdf302fa16852118721a&chksm=e918cf10de6f460691ae5f470a666485db6414948710dddfc65ac26844741fc227d6233acb24&scene=21#wechat_redirect)相同，但它具有基于文本的“图形”界面，在操作与可视化方面更加的直观，易于使用，也非常的便捷。

![](118-每天学一个 Linux 命令（116）：cfdisk/img_001.png)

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

直接输入cfdisk命令进入图形界面![](118-每天学一个 Linux 命令（116）：cfdisk/img_002.png)

按上下箭头键选择磁盘名字![](118-每天学一个 Linux 命令（116）：cfdisk/img_003.png)

查看帮助信息![](118-每天学一个 Linux 命令（116）：cfdisk/img_004.png)

基本的使用与fdisk一样，磁盘新建分区![](118-每天学一个 Linux 命令（116）：cfdisk/img_005.png)

选择分区类型![](118-每天学一个 Linux 命令（116）：cfdisk/img_006.png)

选择分区大小![](118-每天学一个 Linux 命令（116）：cfdisk/img_007.png)

操作写入磁盘![](118-每天学一个 Linux 命令（116）：cfdisk/img_008.png)

基本的操作就是这样，非常简单。
