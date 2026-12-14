---
title: "跟 Xshell 说再见！推荐这款免费的终端工具"
author: "民工哥技术之路"
date: 2022-05-10
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529947&idx=1&sn=0455406133f4cb33c59af8bf238cf79e&chksm=e91810c7de6f99d18759832e5a7f184550ae8058436608f23013b2c2b2592ec1b701a62ad54e#rd
tags: [wechat]
---
作为一个常常与 Linux 系统打交道的程序员，使用 SSH 终端工具进行远程管理我们的服务器是必不可少的日常工作之一。好工具是提高工作效率的必备神器！民工哥在此之前也介绍过不少的常用工具，以及它的使用与配置，大家可以点击文章上方的 Tools 专栏查阅。

早期使用过 Putty，SecureCRT，后面主要使用 Xshell。也使用过 FinalShell，但令我不爽的是 tab 数量变多的时候 FinalShell 越来越卡，而且内存占用也比较高。

之前民工哥也给大家推荐过几款SSH客户端：这款超牛逼的 SSH 客户端，完全免费！/这款国产SSH客户端很牛逼！网友直呼：666。

今天呢，再给大家推荐一款免费的跨平台 SSH 客户端工具，工具对于个人来说，只有最合适的，没有最好的，大家按自己的使用习惯及需求来选择。

## WindTerm 介绍

WindTerm 是一款使用使用 C 语言开发的跨平台 SSH/Sftp/Shell/Telnet/Serial 客户端工具，完全免费用于商业和非商业用途，没有限制。所有发布的源代码（第三方目录除外）均在 Apache-2.0 许可条款下提供。性能方面也比FinalShell和Electerm好很多。

## 主要功能

- 支持 SSH v2、Telnet、Raw Tcp、串行、Shell 协议。
- 会话认证时支持 SSH 自动执行。
- 支持 SSH ProxyCommand 或 ProxyJump。
- 支持SSH代理转发。介绍视频
- 支持使用密码、公钥、键盘交互、gssapi-with-mic 的 SSH 自动登录。
- 支持X11转发。介绍视频
- 支持直接/本地端口转发、反向/远程端口转发和动态端口转发。
- 支持 XModem、YModem 和 ZModem。
- 集成sftp、scp客户端，支持下载、上传、删除、重命名、新建文件/目录等。
- 集成本地文件管理器，支持移动到、复制到、复制自、删除、重命名、新建文件/目录等。
- 支持 Windows Cmd、PowerShell 和 Cmd、PowerShell 作为管理员。
- 支持Linux bash、zsh、powershell core等。
- 支持 MacOS bash、zsh、powershell core 等。

## 下载安装

可自行前往Github：https://github.com/kingToolbox/WindTerm/releases下载最新版本。

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_002.png)

Windows版本为绿色免安装便携版本，下载后直接解压即可使用。

## 配置使用

###### 创建会话

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_003.png)

###### 关闭启动时打开上次会话

操作步骤：会话--首选项--设置--应用--启动--无会话

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_004.png)

###### 打开选中自动复制内容功能

操作步骤：会话--首选项--设置--文本

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_005.png)

###### 开启右键点击粘贴文本功能

操作步骤：会话--首选项--设置--终端

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_006.png)

###### 添加快捷命令

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_007.png)

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_008.png)

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_009.png)

###### 设置跳板机

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_010.png)

## 性能

Github 有性能测试数据，WindTerm使用C语言开发，性能自然不弱。我也看了下 WindTerm 内存占用仅 40M 左右，比起 FinalShell 动不动吃掉 2G 内存真是好太多了。

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_011.png)

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_012.png)

## 总结

总体来说，功能还不错，完全可以满足我们的日常工作需求。但是它也不是完美的，所以，没有十全十美的工具，只有最合适我们的工具。而且，每个人对每个工具的需求不同，千人千面。

**也欢迎大家留言分享你在工作中所用过的、好用的工具！！**

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_013.png)

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_014.png)

[Linux 远程桌面管理工具！功能真心强大](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529907&idx=1&sn=1ffca2337356ebba668a1c05f8cd53ee&chksm=e91810afde6f99b920a6d1cf6df3ca339d46ba63d44940fe3706b0a904b3a8fa524512a56e9a&scene=21#wechat_redirect)

[100%国产芯+操作系统！国产 PC 批量上市](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529902&idx=1&sn=f6dd714b210de274a5150a517cd1ef1d&chksm=e91810b2de6f99a4c9f87c28dfc46f83153aefbce8bc6d9c28700b9881f44002b456f44e648b&scene=21#wechat_redirect)

[再也不用记密码！无密码认证时代将要到来](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529889&idx=1&sn=05f8b985a355a495622b1d6e2b0a839b&chksm=e91810bdde6f99ab264bc19613b2fb7d2e0ebc34de6be7d4673478ff6f8b0deb3dfad4cae536&scene=21#wechat_redirect)

[腾讯可视化, 低代码生成器，正式开源！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529835&idx=1&sn=f55e799d7cbda96a4a4d131f0e5638cd&chksm=e9181077de6f99612ea58a4d124965549dcd828739576d0c531dbd03692798fbd582be752320&scene=21#wechat_redirect)

[Linux 新系统正式发布，易用性开始向 Windows 看齐！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529821&idx=1&sn=ee51a368ab1404f31ec9186e2847c24a&chksm=e9181041de6f995721bdaf0c714c118c64e58e0b89e8e62e8ce41f281832d0d83f51b2dcc86d&scene=21#wechat_redirect)

[彻底取代网盘！一个 APP 管理所有文件](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529809&idx=1&sn=8abce375e7235776622aa82c484124de&chksm=e918104dde6f995bac9ba858efc5649961aeb0d89e137f61be92fd47f07b3bd260279ef1df0e&scene=21#wechat_redirect)

[JDK 11 首超 JDK 8，真牛逼了!](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529907&idx=2&sn=0819df156d141245816ae5e343bf338f&chksm=e91810afde6f99b9e5bd2425ed59636e8e9e9b422f0ba00f3ed0e6017fb24ff9e246dede34a0&scene=21#wechat_redirect)

![](135-跟 Xshell 说再见！推荐这款免费的终端工具/img_015.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
