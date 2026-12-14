---
title: "这款开源终端工具逼格更高！比 Xshell 好用"
author: "民工哥技术之路"
date: 2021-12-21
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247525761&idx=1&sn=ddbf920f85cb4e6cfc9a8f0010cf09d4&chksm=e918009dde6f898b0efb7b38f64f5d7e7fe661147245fcde79a2947cdc2f810d0aa78809c474#rd
tags: [wechat]
---
作为一个常常与 Linux 系统打交道的程序员，使用 SSH 终端工具进行远程管理（**之前也分享过：**[还在付费使用 XShell？我选择这款超牛逼的 SSH 客户端，完全免费！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247524647&idx=1&sn=6e0b385233d8351c7ecdf05ca2233972&chksm=e918043bde6f8d2db6dfe39feebd59cfa28860a4254df45da9a3692da927ea85c730a000fd77&scene=21#wechat_redirect)）我们的服务器是必不可少的日常工作之一。**好工具是提高工作效率的必备神器！**民工哥在此之前也介绍过不少的常用工具，以及它的使用与配置，大家可以点击文章上方的 **Tools**专栏查阅。

很多人一看到就这，就会想到 Xshell 这个工具。但是 Xshell 免费版本不能在商业环境下使用（企业使用可能会有版权问题），还有就是**不支持 Mac，如果想用 FTP 传输文件，需要单独下载 Xftp。**

今天给大家介绍的这个开源终端工具 Tabby，它集成了 SFTP 功能，界面也很酷炫。

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_001.png)

## 简介

Tabby（以前称为Terminus）是一个高度可配置的终端模拟器、SSH 和串行客户端，适用于 Windows、macOS 和 Linux

###### 特点

- 集成的 SSH 和 Telnet 客户端和连接管理器
- 集成串口终端
- 可配置主题和配色方案
- 支持PowerShell（和 PS Core）、WSL、Git-Bash、Cygwin、MSYS2、Cmder 和 CMD
- 通过 Zmodem 与 SSH 会话的直接进行文件传输（上传/下载）
- 非常的流畅的界面输出
- 用于 SSH 机密和配置的集成加密容器
- SSH、SFTP 和 Telnet 客户端可用作Web 应用程序

###### 丰富的插件

插件和主题可以直接从 Tabby 中的设置视图安装。

- clickable-links - 使终端中的路径和 URL 可点击
- docker - 连接到 Docker 容器
- title-control - 允许通过提供要删除的前缀、后缀和/或字符串来修改终端选项卡的标题
- quick-cmds - 快速向一个或所有终端选项卡发送命令
- save-output - 将终端输出记录到文件中
- sync-config - 将配置同步到 Gist 或 Gitee
- clippy - 一个一直让你烦恼的示例插件
- 工作区管理器- 允许根据给定的配置创建自定义工作区配置文件
- search-in-browser - 使用从 Tabby 选项卡中选择的文本打开默认系统浏览器

## 安装

Tabby 的安装非常简单，完全是傻瓜式操作，下载完成后解压，压缩包文件内容如下：

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_002.png)

像平时安装其它软件一样，双击Tabby.exe 就可以直接打开了

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_003.png)

下载地址：https://github.com/Eugeny/tabby/releases/tag/v1.0.168

## 使用操作

###### SSH 远程连接

创建一个SSH 的连接配置，点击Settings

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_004.png)

创建一个新的 profile

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_005.png)

选择 SSH connections

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_006.png)

填写相关的信息（连接的名称、主机地址、登录用户、密码）

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_007.png)

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_008.png)

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_009.png)

接下来就可以直接连接到我们需要远程登录的服务器了

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_010.png)

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_011.png)

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_012.png)

###### 文件传输

###### 上传/下载文件

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_013.png)

点击Upload就可以选择上传了

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_014.png)

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_015.png)

当然你也可以直接使用拖拽的方式上传文件，下载也一样，还是非常的方便操作的。

###### 其它配置

字体大小调节，右边可以实时预览

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_016.png)

终端配色方案

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_017.png)

快捷键

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_018.png)

插件

![](104-这款开源终端工具逼格更高！比 Xshell 好用/img_019.png)

更多相关的功能介绍与使用，感兴趣的读者可以自行查阅官方文档。
