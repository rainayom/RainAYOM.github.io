---
title: "最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell"
author: "民工哥技术之路"
date: 2024-04-25
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247553285&idx=1&sn=7510e8d190609afd7d336882cfaf43ad&chksm=e9187419de6ffd0fc252b6f10219e602a1d00c5f9aa6776a99c1697ccd13a5d48561fff69808#rd
tags: [wechat]
---
做为程序员的我们，经常与服务器打交道，不可避免的要通过SSH去登录服务器进行一系列的操作，比如：登录服务器部署应用、调试API、检查代码运行情况等。

好工具是提高工作效率的必备神器！民工哥在此之前也介绍过不少的常用工具，以及它的使用与配置，大家可以点击文章上方的**Tools**专栏查阅。

提到SSH工具，大家首先肯定想到的就是 Xshell，这个工具绝对是多数程序员的首选工具，功能比较强大，操作也比较简单。但 Xshell 免费版本不能在商业环境下使用（企业使用可能会有版权问题），还有就是不支持 Mac，如果想用 FTP 传输文件，需要单独下载 Xftp。

**直到遇上她们我终于狠心的卸载了 XShell！**

## WindTerm

WindTerm 是一款使用使用C语言开发的跨平台SSH客户端WindTerm，**完全免费用于商业和非商业用途，没有限制**。所有发布的源代码（第三方目录除外）均在 Apache-2.0 许可条款下提供。性能方面也比FinalShell和Electerm好很多。

#### 主要功能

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

功能实在太多，我就不一一粘贴了。

#### 安装WindTerm

WindTerm 支持三大平台（Windows、Linux、macos），前往Github：https://github.com/kingToolbox/WindTerm/releases下载最新版本。

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_001.png)

Windows用户直接解压WindTerm_2.x.x_Windows_Portable.zip并双击WindTerm.exe即可使用。

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_002.png)

自动补全

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_003.png)

多终端同步执行命令

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_004.png)

更多详细的介绍请参考：[跟 Xshell 说再见！推荐这款免费的终端工具](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529947&idx=1&sn=0455406133f4cb33c59af8bf238cf79e&chksm=e91810c7de6f99d18759832e5a7f184550ae8058436608f23013b2c2b2592ec1b701a62ad54e&token=112257497&lang=zh_CN&scene=21#wechat_redirect)

## Warp

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_005.png)

Warp是一个基于Rust开发的现代化终端应用，它集成了许多创新的功能，为用户提供了更加高效和智能的终端体验。

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_006.png)

Warp内置了AI功能，这意味着它具备了一些智能化特性，能够根据用户的行为和习惯来优化操作，甚至可能包括自动补全命令、预测输入或提供个性化的提示等。

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_007.gif)

- Githubh地址：ttps://github.com/warpdotdev/Warp
- Warp 官网：

#### 强大的功能

- 使用 IDE 样式的编辑器编写
- 轻松浏览输出
- 保存命令以供以后重复使用
- 请 Warp AI 解释或调试
- 自定义键绑定和启动配置
- 从预加载的主题中进行选择或设计自己的主题

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_008.gif)

#### 优点

- 使用体验非常自然，解决了很多传统终端的痛点。
- Warp AI 使用非常方便。
- 输入输出用Block的形式，方便修改输入内容，方便复制和对结果进行交互。
- 自动补全功能很强，会根据输入过的内容自动建议。
- 个人用户免费。

#### 安装部署

很早之前，Warp 只能运行MAC 系统上，目前也支持Linux系统了（使用 windows 的小伙伴还需要再等等）。

用户可在大多数主流 Linux 发行版上安装 Warp，包括 Ubuntu、Fedora、Arch Linux 或 Red Hat，目前 Linux 版 Warp 提供的安装包格式包括：

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_009.png)

```
#RHEL-, Fedora-, and CentOS
dnf install ./<file>.rpm

#Debian- and Ubuntu
apt install ./<file>.deb

#Mac
brew install --cask warp
```

Linux 系统上的运行界面截图

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_010.png)

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_011.png)

MAC 系统上界面

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_012.png)

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_013.png)

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_014.png)

## Tabby

Tabby（以前称为Terminus）是一个高度可配置的终端模拟器、SSH 和串行客户端，适用于 Windows、macOS 和 Linux。

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_015.png)

#### 特点

- 集成的 SSH 和 Telnet 客户端和连接管理器
- 集成串口终端
- 可配置主题和配色方案
- 支持PowerShell（和 PS Core）、WSL、Git-Bash、Cygwin、MSYS2、Cmder 和 CMD
- 通过 Zmodem 与 SSH 会话的直接进行文件传输（上传/下载）
- 非常的流畅的界面输出
- 用于 SSH 机密和配置的集成加密容器
- SSH、SFTP 和 Telnet 客户端可用作Web 应用程序

#### 安装

Tabby 的安装非常简单，完全是傻瓜式操作，下载完成后解压，压缩包文件内容如下：

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_016.png)

- 下载地址：https://github.com/Eugeny/tabby/releases/

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_017.png)

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_018.png)

![](243-最强终端工具！直到遇上她们我终于狠心的卸载了 Xshell/img_019.png)

更多更详细的介绍请参考：[这款开源终端工具逼格更高！比 Xshell 好用](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247525761&idx=1&sn=ddbf920f85cb4e6cfc9a8f0010cf09d4&chksm=e918009dde6f898b0efb7b38f64f5d7e7fe661147245fcde79a2947cdc2f810d0aa78809c474&token=112257497&lang=zh_CN&scene=21#wechat_redirect)
