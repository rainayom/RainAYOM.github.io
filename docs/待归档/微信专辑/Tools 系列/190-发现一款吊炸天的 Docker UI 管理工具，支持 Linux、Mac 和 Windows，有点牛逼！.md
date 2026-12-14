---
title: "发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！"
author: "民工哥技术之路"
date: 2023-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537438&idx=1&sn=933ddb183845400a4edc80fbd3fc4e37&chksm=e9183602de6fbf142a7a3165c6d00744f23a964c7554ae9544bb46652aa323369555f54f71fd#rd
tags: [wechat]
---
今天，民工哥再给大家推荐一款非常实用、好用的管理工具。工具其实没有好坏，只有适合不适合，所以，只有自己的需求才是最懂工具的。

## Kitematic 简介

没错，Kitematic 也是一个 Docker GUI 工具，它可以更快速、更简单的运行 Docker 容器，同时支持 Mac /Windows/Linux 这三大主流操作系统 。![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_003.png)Kitematic 于 2015年被Docker收购，并且现在也是开源的，Github项目地址：https://github.com/docker/kitematic![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_004.png)

Kitematic 它可以完全自动化 Docker 的安装与配置过程，然后提供一个可视化的（GUI）窗口来运行 Docker。不需你要使用一行命令，就可以通过 GUI 去创建、运行和管理你的容器。同时，对于一些修改环境变量、查看日志以及数据卷管理等配置都非常的方便操作。

## Kitematic 下载安装

下载地址：https://github.com/docker/kitematic/releases/![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_005.png)选择自己的操作系统版本下载即可。

此文安装的是Windows版本，解压缩双击Kitematic.exe。![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_006.png)![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_007.png)输入 Docker 用户名、密码登录或者点击右下角的 Skip For Now 忽略登录即可：

![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_008.png)

自主搜索所需要镜像下载![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_009.png)这里给大家分享一份资料，[280页的Docker实战手册](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504153&idx=1&sn=208009779ddb18d84fd198770d67656c&chksm=e918b405de6f3d1321f11b4a1be539f01a7bd79f7a37560caec825bb3055844910d2576b371e&token=1381530665&lang=zh_CN&scene=21#wechat_redirect)，相信这套资料看完后会让你对Docker有更深入的了解。

## 实例操作

用Kitematic安装mongodb

搜索mongo![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_010.png)点击create。然后它自动会把这个容器启动起来。![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_011.png)查看setting设置， 因为docker本质上是存放在你windows上的某一个虚拟机之中的，这个虚拟机就是docker的宿主主机。![](190-发现一款吊炸天的 Docker UI 管理工具，支持 Linux、Mac 和 Windows，有点牛逼！/img_012.png)操作也非常的简单、方便。
