---
title: "Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！"
author: "民工哥技术之路"
date: 2024-05-07
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247553552&idx=1&sn=1cb949f427a1a4e5b133c9c0358c752f&chksm=e918770cde6ffe1a82f5fdd5542a477778c2b551dffbae2599dfa7048166c6fa8e8beff1c79b#rd
tags: [wechat]
---
做为程序员的我们，经常与服务器打交道，不可避免的要去登录服务器（远程登录）进行一系列的操作，比如：登录服务器部署应用、调试 API、检查代码运行情况等。

好工具是提高工作效率的必备神器！民工哥在此之前也介绍过不少的常用工具，以及它的使用与配置，大家可以点击文章上方的**Tools**专栏查阅。

我们平时工作中不仅仅只会接触 Linux 服务器，Windows Server也是会有的，比如一些内部的管理软件都是安装在 Windows Server上的。所以，有一款趁手的 Windows 远程工具也是非常有必要的。这些工具通常用于远程办公、技术支持、监控和管理等场景。

Windows 也自带的远程桌面连接功能，这种方式的优点是不需要额外下载第三方软件，但在设置和使用上可能相对复杂。

今天，**给大家介绍一款现代化的个人远程会话管理神器：1Remote！**

## 简介

1Remote（PRemoteM）是一款现代的远程会话管理和启动器，它允许用户从单个入口管理多种远程会话。这款工具具备多项强大的功能特点，使其成为远程管理监控方面的得力助手。目前已支持：微软远程桌面(RDP)、VNC、SSH、Telnet、SFTP, FTP, RemoteApp等协议。

![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_001.png)

1Remote 是目前唯一一个能够在多4k显示器环境下流畅运行RDP的第三方工具。拥有多显示器、拥抱生产力！

官方网站：http://1remote.org/zh-cn/

下载地址：http://1remote.org/download/

Github：https://github.com/1Remote/1Remote

- ⭐ 开源且免费
- ⭐ 支持 RDP, SSH, VNC, Telnet, (S)FTP, RemoteApp 等多种协议
- ⭐ 多屏幕、高分辨率的 RDP 支持
- ⭐ 一键打开你的远程连接 (Alt + M)
- ⭐ 单个服务器配置中允许存储多个地址和账号
- ⭐ 基于选项卡的远程桌面界面、多语言、可自定义颜色主题
- ⭐ 易于部署，仅需解压就能运行

## 功能特点

#### 干活更轻松

1Remote 简化了远程会话管理，你可以在一个入口管理多种远程会话。使用启动器 (Alt + M) 和选项卡界面，你可以轻松地在会话之间切换。

- 📌 快捷启动器，不耽误一秒
- 📌 Tab 界面，优雅舒适
- 📌 密码加密存，安全更放心
- 📌 要想多设备同步，还可数据库存共享盘
- 📌 多语言支持: English, 简体中文, Deutsch, Français, čeština, Portuguese, 日本語...等等等等

#### 访问多种服务器的终极解决方案

![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_002.png)

一个软件，搞定全部:

- ✅ RDP
- ✅ SSH
- ✅ FTP / SFTP
- ✅ VNC
- ✅ RemoteApp learn more
- ✅ Other cli tools learn more

#### 不改变你原有的习惯

不喜欢内置的 FTP 客户端？没关系，你甚至可以改变 1Remote 的客户端!在 1Remote 中你可以轻松集成你原有的 CLI 工具，比如 WinSCP 和 TightVNC，无需改变你的工作流！

![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_003.png)

#### 简化服务器的地址与账号管理

![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_004.png)

- ✨ 多地址切换：内网用 LAN，速度快！外网用 WAN，连的通！两种地址的切换居然还是自动的！
- ✨ 多账号切换：一个服务器可配置多套账号密码，再也不用小本本抄写root密码了！
- ✨ 自动化脚本：这个脚本可以帮你在远程前自动打开VPN耶！

#### 账号团队内部享

![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_005.png)

- 🚀 自建一个 MySQL 你就能把服务器给团队里其他人用啦
- 🚀 还是 MySQL 1个人可写，其他人只读，安全。团队小兵兵甚至都看不到密码
- 🚀 当然你也可以用网盘分享主数据库 SQLite，不过不推荐哦

## 安装

- 微软商店版:https://www.microsoft.com/store/productId/9PNMNF92JNFP
- 下载版:https://github.com/1Remote/1Remote/releases
- Chocolatey:https://chocolatey.org/packages/premotem): `choco install premotem`

#### 系统要求

- Windows10 17763 and above
- .NET 6 Desktop Runtime

#### 快速开始

运行 PRemoteM.exe.。![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_006.other)点击 "+" 按钮新增远程服务器信息。![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_007.other)![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_008.other)![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_009.other)![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_010.other)

默认快捷键 `<kbd>Alt</kbd> + <kbd>M</kbd>` 可打开快速启动器，键入关键字并回车以启动远程会话。

![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_011.jpeg)

目前Microsoft Store上已经有超过 10,000 的用户使用过 1Remote，并且获得了 90% 的好评。

![](244-Windows 远程不要再用 mstsc 了，这款开源神器才是 YYDS！/img_012.png)

总的来说，1Remote是一款功能全面、操作简便且安全可靠的远程登录工具，无论是个人用户还是IT专业人员，无论在家庭环境还是工作场所中，都能发挥出色的作用。
