---
title: "终身免费！微软数据恢复工具，界面版体验"
author: "民工哥技术之路"
date: 2022-05-13
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530063&idx=1&sn=394290d65774eeb61752b5deb5b3cfac&chksm=e9181353de6f9a45c47af6703bcc35bd5deb15d2f83d4cd445cb94a390ff324b397b8c561abf#rd
tags: [wechat]
---
2020年，微软上架了一款数据恢复工具Windows File Recovery，除了能够免费恢复误删除文件以外，它还可以从被格式化或者已经损坏的硬盘中恢复文件。

只可惜的是，这款工具`只有命令行模式`，从用户的角度来说，实用性的确不怎么样，对新手小白也不是很友好。

2022年1月，国内著名软件公司傲梅（没听过？傲梅分区助手总用过吧～）以Windows File Recovery（以下简称WinFR）为基础，开发了一套图形版WinFR。

除了继续保留WinFR的强大数据恢复功能外，其最大看点就是加入了更加令人喜闻乐见的`图形界面`。

同时界面版WinFR依旧保留了Windows File Recovery的全免费特性，这在鱼龙混杂的数据恢复领域，也算是一股清流了！

## 下载安装

打开傲梅官网（https://www.disktool.cn/recovery/winfr.html），在顶部Banner处找到“数据恢复”链接，即可看到WinFR界面版的下载链接。

目前最新版为1.0.0版，体积3.67MB。双击安装包后，一路点击“下一步”即可完成整个软件安装。

![](assets/img_005.png)

## 开始恢复

WinRE的主界面由一组硬盘图标组成，很像是Windows里的资源管理器。选择好要恢复的分区图标后，点击“开始恢复”即可启动恢复过程。

![](assets/img_006.png)

和其他软件一样，WinRE也要将恢复回来的文件先保存到其他分区（即C盘文件在恢复时需要先保存到除C盘以外的其他分区上）。

因此备份分区（图中绿色箭头处）最好选择一个空闲空间比较大的。此外在备份分区旁还有一个“扫描方式”按钮，这里一般保持默认的“快速扫描”即可。

## 文件恢复

整个恢复都是全自动进行的，WinRE会按照原有文件夹结构，将恢复好的文件直接放到备份分区。

根据分区尺寸不同，恢复时间也有很大差异。但总体来说，这个过程都是极为耗时的。等到恢复结束，打开备份分区，就能看到已经恢复好的文件了。

![](assets/img_007.png)

![](assets/img_008.png)

![](assets/img_009.png)

如果恢复结果中没有丢失的文件，可以退回主界面，再次使用“深度扫描”进行恢复。

![](assets/img_010.png)

和快速扫描不同，深度扫描是以扇区模式进行搜索，因此可以找到更多已丢失的目录结构或文件。此外一些特殊文件格式也必须要使用“深度扫描”。当然，它的代价就是会消耗更多的恢复时间。

## 自定义恢复

如果不想费时费力地扫描整个分区，也可以点击主界面下方的“高级设置”按钮。在这个模式下，WinRE界面版将以文件夹或文件类型的形式进行扫描。由于扫描范围大大缩小，因此用时也会明显小于前者。

![](assets/img_011.png)

## 总结

在兼容性方面，WinFR界面版的表现同样出色，比如支持Win10、Win11等主流系统，支持NTFS、FAT、exFAT、ReFS等文件系统，对于SSD、HDD、U盘、存储卡等不同存储介质，也都有着不错的恢复成功率。

![](assets/img_012.png)

当然和其他数据恢复软件一样，要想获得更高的恢复成功率，除了选择合适的数据恢复软件外，同样也要在恢复前尽量减少无关数据写入，多使用系统内置的数据备份功能，也能更好地防患于未然！

> *出处：pcedu.pconline.com.cn/1496/**14964364.html*

![](assets/img_013.png)

![](assets/img_014.png)

[MySQL 暴跌。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529994&idx=1&sn=ece8f3885a8ea9376d7c2542fcc72bb1&chksm=e9181316de6f9a0063f48496cb9699ab01b45cf497a48338e0550d106554f4f7c416f1519cb5&scene=21#wechat_redirect)

[再复杂的架构图，也能轻松搞定！附教程+工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529950&idx=1&sn=b2d650d0b24cf0f19e91475d72c66f41&chksm=e91810c2de6f99d4895ec663edc7cb2255ed0f690bdcbd59835d5e1d900291455b193d355d50&scene=21#wechat_redirect)

[跟 Xshell 说再见！推荐这款免费的终端工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529947&idx=1&sn=0455406133f4cb33c59af8bf238cf79e&chksm=e91810c7de6f99d18759832e5a7f184550ae8058436608f23013b2c2b2592ec1b701a62ad54e&scene=21#wechat_redirect)

[Linux 远程桌面管理工具！功能真心强大](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529907&idx=1&sn=1ffca2337356ebba668a1c05f8cd53ee&chksm=e91810afde6f99b920a6d1cf6df3ca339d46ba63d44940fe3706b0a904b3a8fa524512a56e9a&scene=21#wechat_redirect)

[100%国产芯+操作系统！国产 PC 批量上市](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529902&idx=1&sn=f6dd714b210de274a5150a517cd1ef1d&chksm=e91810b2de6f99a4c9f87c28dfc46f83153aefbce8bc6d9c28700b9881f44002b456f44e648b&scene=21#wechat_redirect)

[再也不用记密码！无密码认证时代将要到来](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529889&idx=1&sn=05f8b985a355a495622b1d6e2b0a839b&chksm=e91810bdde6f99ab264bc19613b2fb7d2e0ebc34de6be7d4673478ff6f8b0deb3dfad4cae536&scene=21#wechat_redirect)

[腾讯可视化, 低代码生成器，正式开源！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529835&idx=1&sn=f55e799d7cbda96a4a4d131f0e5638cd&chksm=e9181077de6f99612ea58a4d124965549dcd828739576d0c531dbd03692798fbd582be752320&scene=21#wechat_redirect)

![](assets/img_015.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
