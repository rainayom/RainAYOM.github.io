---
title: "牛逼！力挺一款实用的 Linux 资源监视工具"
author: "民工哥技术之路"
date: 2020-08-13
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247497795&idx=1&sn=5fbcf69bfd1c7293f8253eda249f298d&chksm=e9189d5fde6f1449981e7b0094f0ef12fd87a6afa3a3a9106143566fa6c8f19e2793ad95bdc1#rd
tags: [wechat]
---
它带有游戏风格的响应式终端UI和可自定义的菜单。各种显示部分的整齐排列使监视各种系统指标变得容易。Bashtop是Linux中基于终端的资源监控实用程序。它是一个漂亮的命令行工具，可以直观地显示CPU、内存、正在运行的进程和带宽的统计数据。

使用Bashtop，您还可以对进程进行排序，以及轻松地在各种排序选项之间切换。此外，您可以将**SIGKILL**，**SIGTERM**和**SIGINT**发送到所需的进程。

Bashtop可以安装在Linux，macOS甚至FreeBSD上。在本指南中，您将学习如何在各种Linux发行版上安装Bashtop。

### 先决条件

要成功安装Bashtop，请确保系统中已准备好以下依赖项。

•Bash 4.4或更高版本•Git•GNU Coreutils•GNU sed，awk，grep和ps命令行工具•Lm传感器–可选（用于收集CPU温度统计信息）

首先，我们将开始手动安装Bashtop。这应该适用于所有发行版。

### 手动安装

要手动安装Bashtop，请如下所示克隆git仓库，并使用以下命令从源代码编译：

```
$ git clone https://github.com/aristocratos/bashtop.git
$ cd bashtop
$ sudo make install
```

要卸载Bashtop，请运行：

```
$ sudo make uninstall
```

### 在Ubuntu中安装Bashtop

在Ubuntu上安装Bashtop的方法有两种：使用snap或使用APT软件包管理器。

要使用snap安装，执行：

```
$ snap install bashtop
```

要使用APT软件包管理器进行安装，请首先添加如下所示的Bashtop PPA：

```
$ sudo add-apt-repository ppa:bashtop-monitor/bashtop
```

接下来，更新软件包列表，然后如图所示安装Bashtop。

```
$ sudo apt update
$ sudo apt install bashtop
```

### 在Debian中安装Bashtop

Bashtop在Debian的官方存储库中可用。要安装它，只需运行以下命令：

```
$ sudo apt install bashtop

#另外，您可以运行显示的命令。
$ git clone https://github.com/aristocratos/bashtop.git
$ cd bashtop/
$ cd DEB
$ sudo ./build
```

### 在Fedora中安装Bashtop

要将Bashtop放入Fedora中，只需运行以下命令：

```
$ sudo dnf install bashtop
```

### 在CentOS / RHEL 8中安装Bashtop

对于CentOS 8 / RHEL 8系统，您需要首先启用EPEL存储库，然后再运行以下命令：

```
$ sudo yum install epel-release
$ sudo dnf install bashtop
```

### 在Arch Linux上安装Bashtop

Bashtop在AUR以bashtop-git的形式提供。要安装Bashtop，只需运行：

```
$ sudo pacman -S bashtop
```

### 如何在Linux上使用Bashtop资源监视器

要启动Bashtop，只需在终端上运行以下命令:

```
$ bashtop
```

![](046-牛逼！力挺一款实用的 Linux 资源监视工具/img_002.png)

### Bashtop配置

Bashtop的配置文件位于`~/.config/bashtop/bashtop.cfg`位置。您可以根据需要更改参数，以自定义终端上指标的外观和输出。

以下是默认配置的示例：

![](046-牛逼！力挺一款实用的 Linux 资源监视工具/img_003.png)

若要查看命令和快捷键，请按`Esc`键，然后使用向下箭头键选择`Help`选项。

![](046-牛逼！力挺一款实用的 Linux 资源监视工具/img_004.png)

这将打印出下面的菜单和所有命令选项，如图所示。

![](046-牛逼！力挺一款实用的 Linux 资源监视工具/img_005.png)

### 结论

通常，Bashtop提供了一种监视Linux系统资源的绝佳方式。但是，它比top和HTOP慢得多，而且有点占用资源。尽管如此，它仍然是一个相当令人印象深刻的工具，它提供了关于各种系统指标的重要信息。

> *作者：James Kiarie 译者：Yue Yong

> 原文：https://www.tecmint.com/bashtop-linux-resource-monitoring-tool/*

[![](046-牛逼！力挺一款实用的 Linux 资源监视工具/img_006.jpeg)](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247497624&idx=3&sn=0bbd3e61f4743b8296248216607316dd&chksm=e9189284de6f1b927455d99c9460befee210bc2dfc3110d5b3c8c937eb4e2509a2b3bffbfd01&scene=21#wechat_redirect)

最新整理的 **2TB** 干货资源，包括但不限于：**Linux****运维**、**架构师、大数据、Docker、数据库、redis、MongoDB、电子书、Java、机器学习、BAT面试精讲视频**等。在公众号对话框回复「**1024****」**即可免费获取！！
