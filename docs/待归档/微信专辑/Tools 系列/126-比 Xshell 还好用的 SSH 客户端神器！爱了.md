---
title: "比 Xshell 还好用的 SSH 客户端神器！爱了"
author: "民工哥技术之路"
date: 2022-03-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247528776&idx=1&sn=1875f5049a26188bdc6df95e761d1403&chksm=e9181454de6f9d42a90240987c95c5b7aaf4bbd219e0b90e90926a8689c6d1886c9eea52413f#rd
tags: [wechat]
---
作为一个常常与 Linux 系统打交道的程序员，使用 SSH 终端工具进行远程管理我们的服务器是必不可少的日常工作之一。好工具是提高工作效率的必备神器！民工哥在此之前也介绍过不少的常用工具，以及它的使用与配置，大家可以点击文章上方的 Tools 专栏查阅。

很多人一看到就这，就会想到 Xshell 这个工具。但是 Xshell 免费版本不能在商业环境下使用（企业使用可能会有版权问题），还有就是不支持 Mac，如果想用 FTP 传输文件，需要单独下载 Xftp。

今天给大家介绍的这个开源终端工具，它集成了 SFTP 功能，界面也很酷炫。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_001.gif)

## electerm 简介

electerm 是一款基于 electron 开发的 SSH/SFTP 客户端，同时支持 Linux、MAC、Windows 操作系统，免费开源。

## 功能特点

- 作为终端/文件管理器或ssh / sftp客户端（类似于xshell）
- 全局热键可切换窗口可见性（类似于guake，默认值为ctrl + 2）
- 多平台（Linux，Mac，Win）
- 🇺🇸 🇨🇳 🇧🇷 🇷🇺 🇪🇸 🇫🇷 🇹🇷 🇭🇰支持多国语言（electerm-locales，欢迎提供/修复问题）
- 双击直接编辑远程文件（小的）。
- 使用内置编辑器（小的）编辑本地文件。
- 使用公钥+密码进行身份验证。
- Zmodem（rz，sz）。
- 透明窗口（Mac，Win）。
- 终端背景图像。
- 全局/会话代理。
- 快速命令
- 将书签/主题/快速命令同步到github / gitee secret gist
- 快速输入

## 下载安装

electerm支持Linux、MAC、Windows操作系统，直接前往项目地址：https://github.com/electerm/electerm/releases 根据操作系统下载最新版本。

如果是Windows系统，可下载作者编译好的压缩包，比如eleterm-1.11.6-win-x64.tar.gz，解压后双击electerm.exe即可使用。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_002.png)

## 设置

###### 设置中文语言

electerm默认是英文界面，可打开设置将语言设置为中文，大概在如下图的位置。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_003.png)

###### 设置字体

electerm默认使用的字体个人感觉不好看，可在设置中对字体进行修改，推荐Consolas和微软雅黑字体。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_004.png)

###### 设置同步

electerm可以将书签（服务器连接信息）同步到Github或Gitee，这篇文章以Gitee为例来进行说明。

首先在Gitee后台生成一个新令牌：https://gitee.com/profile/personal_access_tokens，根据提示进行生成，生成后令牌只会出现一次，注意保存。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_005.png)

打开electerm的同步功能，切换到gitee，填写刚刚获取的Gitee令牌，并勾选“加密”同步，否则服务器密码等信息是明文同步的（非常危险），接着保存并上传设置即可。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_006.png)

如果更换了电脑也是按照这样设置，然后点下载设置即可将书签同步到本地。

如果不想使用同步功能的也可以在书签设置中进行导出、导入。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_007.png)

## 一些不错的功能

自从用了FinalShell的快捷命令后爱不释手，electerm也支持快捷命令（快速命令），可将常用且复杂的Linux命令添加为快速命令，从而提高效率。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_008.png)

不足的是electerm快捷命令不支持分组，也不支持同步和导出，换了设备又得重新录入命令。如果需求比较强烈的，可以到作者Github进行反馈。

点右下角的Terminal info可查看服务器CPU、内存、网络等信息。

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_009.png)

electerm每次启动会默认新建一个Powershell窗口，个人并不习惯使用Powershell，如果您安装了WSL子系统，可以将默认 execWindows设置为System32/wsl.exe

![](126-比 Xshell 还好用的 SSH 客户端神器！爱了/img_010.png)

这样您每次打开启动的将是WSL子系统，不再是Powershell

## 总结

electerm整体来说还是不错的，并且开源免费、多平台支持，自带中文界面。electerm算不上非常成熟，使用中可能会遇到一些BUG，但完全满足日常的服务器管理和使用，而且作者更新非常勤快，遇到BUG也可以在Github进行反馈。

**之前介绍过的同类型工具还有：**

[这款开源终端工具逼格更高！比 Xshell 好用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247525761&idx=1&sn=ddbf920f85cb4e6cfc9a8f0010cf09d4&chksm=e918009dde6f898b0efb7b38f64f5d7e7fe661147245fcde79a2947cdc2f810d0aa78809c474&scene=21#wechat_redirect)

[还在付费使用 XShell？我选择这款超牛逼的 SSH 客户端](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247524647&idx=1&sn=6e0b385233d8351c7ecdf05ca2233972&chksm=e918043bde6f8d2db6dfe39feebd59cfa28860a4254df45da9a3692da927ea85c730a000fd77&scene=21#wechat_redirect)

[比 Xshell 还好用的 SSH 客户端神器！MobaXterm 爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247527287&idx=1&sn=8ed1ff37b6a8a1ef25077c03c705f5ee&chksm=e9180e6bde6f877df2b0f0f2706eb5a179788e6ab8de8d8776612a1d159c3efea912950e17b7&scene=21#wechat_redirect)

## electerm项目地址如下

- Github项目地址:https://github.com/electerm/electerm
- Electerm主页：https://electerm.github.io/electerm/

> *来源：https://www.xiaoz.me/archives/15692*
