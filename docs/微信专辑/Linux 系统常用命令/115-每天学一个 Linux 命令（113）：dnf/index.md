---
title: "每天学一个 Linux 命令（113）：dnf"
author: "民工哥技术之路"
date: 2021-04-14
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512025&idx=2&sn=abc45d3250584982cc582e7b0a0c8a33&chksm=e918cac5de6f43d3e2414770b606e65b47d46a9ae1d0b74543757a799e6f786fc01a8119c16e#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

DNF (Dandified Yum) 是新一代的RPM软件包管理器。

DNF 包管理器克服了 YUM 包管理器的一些瓶颈，提升了包括用户体验，内存占用，依赖分析，运行速度等多方面的内容。DNF 使用 RPM, libsolv 和 hawkey 库进行包管理操作，Fedora22 已经默认使用 DNF。

```
[root@centos7 ~]# dnf
-bash: dnf: command not found
#CentOS 安装
#安装 epel-release 依赖：
[root@centos7 ~]# yum install epel-release
 
#安装 DNF 包：
[root@centos7 ~]# yum install dnf
```

配置文件所在目录 ：/etc/dnf/dnf.conf

## 为什么要舍弃 Yum 而用 DNF?

有三个主要原因：

- Yum 没有 API 文档。这意味着开发者需要做更多的工作。Yum 开发者写一个调用函数都需要查看 Yum 的代码库，使开发变得缓慢。
- Fedora 将会过渡到 Python3，但 Yum 却没有这个能力，而 DNF 既可以使用 Python2，也可以在 Python3 环境下运行。
- 依赖解决能力长期是 Fedora 软件包管理的阿喀硫斯之踵。DNF 使用基于 SAT 的依赖问题解决方法，与 SUSE 和 OpenSUSE 的 Zypper 类似。

## 语法格式

```
dnf [options] [command] [package ...]
```

## 选项说明

```
#与YUM 基本保持一致，少数用法有区别
--version  #查看DNF包管理器版本
help       #查看所有的DNF命令及其用途
help <command>  #获取命令的使用帮助
history         #查看 DNF 命令的执行历史
repolist        #查看系统中可用的DNF软件库
search <package>     #搜索软件库中的RPM包
list installed       #列出所有安装的RPM包
list available       #列出所有可安装的RPM包
info <package>       #查看软件包详情
provides <file>      #查找某一文件的提供者
install <package>    #安装软件包及其所需的所有依赖
update <package>     #升级软件包
remove <package>     #删除软件包
reinstall <package>  #重新安装特定软件包
distro-sync   #更新软件包到最新的稳定发行版
check-update  #检查系统所有软件包的更新
update        #升级所有系统软件包
clean all     #删除缓存的无用软件包
```

## 应用举例

DNF 安装、卸载

```
[root@centos7 ~]# dnf install package
[root@centos7 ~]# dnf remove  package

#升级软件
[root@centos7 ~]# dnf update
 
#升级系统
[root@centos7 ~]# dnf upgrade
 
#清除 RPM 包缓存
[root@centos7 ~]# dnf clean packages
```

查看 dnf 版本：

```
[root@centos7 ~]# dnf --version
4.0.9
  Installed: dnf-0:4.0.9.2-2.el7_9.noarch at Mon 29 Mar 2021 09:58:48 AM EST
  Built    : CentOS BuildSystem <http://bugs.centos.org> at Wed 07 Apr 2021 03:52:38 PM EST

  Installed: rpm-0:4.11.3-43.el7.x86_64 at Thu 20 Aug 2020 02:49:31 PM EST
  Built    : CentOS BuildSystem <http://bugs.centos.org> at Wed 01 Apr 2020 04:21:52 AM EST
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
