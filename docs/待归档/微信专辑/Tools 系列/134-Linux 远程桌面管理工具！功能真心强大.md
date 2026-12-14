---
title: "Linux 远程桌面管理工具！功能真心强大"
author: "民工哥技术之路"
date: 2022-05-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529907&idx=1&sn=1ffca2337356ebba668a1c05f8cd53ee&chksm=e91810afde6f99b920a6d1cf6df3ca339d46ba63d44940fe3706b0a904b3a8fa524512a56e9a#rd
tags: [wechat]
---
## 概述

我们知道，我们日常通过vnc来远程管理linux图形界面，今天分享一工具Xrdp，它是一个开源工具，允许用户通过Windows RDP访问Linux远程桌面。除了Windows RDP之外，xrdp工具还接受来自其他RDP客户端的连接，如FreeRDP，rdesktop和NeutrinoRDP。

##### 实验环境说明：

- Linux操作系统：centos7.9
- Windows客户端操作系统：win10
- xrdp软件版本：xrdp-0.9.19-1.el7.x86_64

## 安装过程

1、安装GNOME默认桌面环境

```
yum groupinstall "X Window System" -y
yum group install "GNOME" -y
```

2、安装Xrdp

```
yum install xrdp -y
```

启动Xrdp服务，并设置开机启动

```
systemctl enable xrdp --now
```

查看Xrdp的启动状态

```
systemctl status xrdp
```

输出如下显示成功

![](134-Linux 远程桌面管理工具！功能真心强大/img_002.png)

![](134-Linux 远程桌面管理工具！功能真心强大/img_003.png)

3、配置Xrdp

设置Xrdp使用GNONE，编辑配置文件，添加如下行

```
sudo vim /etc/xrdp/xrdp.ini
exec gnome-session
```

![](134-Linux 远程桌面管理工具！功能真心强大/img_004.png)

重启Xrdp服务

```
sudo systemctl restart xrdp
```

4、配置防火墙（如果启用了防火墙的话），放行3389端口

默认情况下，Xrdp监听3389端口，如果使用的是云服务器（如阿里云、华为云），可以通过安全组规则放行3389端口。

## 测试验证

1、使用windows自带的远程桌面客户端进行连接

![](134-Linux 远程桌面管理工具！功能真心强大/img_005.png)

2、输入用户名和密码等信息

![](134-Linux 远程桌面管理工具！功能真心强大/img_006.png)

3、登录成功

![](134-Linux 远程桌面管理工具！功能真心强大/img_007.png)

> *来源：toutiao.com/article/7086361473961804327/*

![](134-Linux 远程桌面管理工具！功能真心强大/img_008.png)

![](134-Linux 远程桌面管理工具！功能真心强大/img_009.png)

[100%国产芯+操作系统！国产 PC 批量上市](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529902&idx=1&sn=f6dd714b210de274a5150a517cd1ef1d&chksm=e91810b2de6f99a4c9f87c28dfc46f83153aefbce8bc6d9c28700b9881f44002b456f44e648b&scene=21#wechat_redirect)

[再也不用记密码！无密码认证时代将要到来](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529889&idx=1&sn=05f8b985a355a495622b1d6e2b0a839b&chksm=e91810bdde6f99ab264bc19613b2fb7d2e0ebc34de6be7d4673478ff6f8b0deb3dfad4cae536&scene=21#wechat_redirect)

[腾讯可视化, 低代码生成器，正式开源！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529835&idx=1&sn=f55e799d7cbda96a4a4d131f0e5638cd&chksm=e9181077de6f99612ea58a4d124965549dcd828739576d0c531dbd03692798fbd582be752320&scene=21#wechat_redirect)

[Linux 新系统正式发布，易用性开始向 Windows 看齐！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529821&idx=1&sn=ee51a368ab1404f31ec9186e2847c24a&chksm=e9181041de6f995721bdaf0c714c118c64e58e0b89e8e62e8ce41f281832d0d83f51b2dcc86d&scene=21#wechat_redirect)

[彻底取代网盘！一个 APP 管理所有文件](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529809&idx=1&sn=8abce375e7235776622aa82c484124de&chksm=e918104dde6f995bac9ba858efc5649961aeb0d89e137f61be92fd47f07b3bd260279ef1df0e&scene=21#wechat_redirect)

[微信聊天内容可以被监听吗？？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529788&idx=1&sn=da0ce15ca0624ea379d8997766e7d186&chksm=e9181020de6f9936cc3924ad47f4e24f7337afa4a9b2dcb4b10cdeb15f9203a7a7e6601297f6&scene=21#wechat_redirect)

[这份日志格式规范，拿走不谢（Java版）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529889&idx=2&sn=a3fabe7267ccd14f7e50ef425a5b7660&chksm=e91810bdde6f99ab287fa3f0f5fcda6468b617fcf266b96d8addd8c0e2a7a3c871b6a6d93542&scene=21#wechat_redirect)

![](134-Linux 远程桌面管理工具！功能真心强大/img_010.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
