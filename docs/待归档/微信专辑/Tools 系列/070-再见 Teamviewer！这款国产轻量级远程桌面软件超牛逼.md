---
title: "再见 Teamviewer！这款国产轻量级远程桌面软件超牛逼"
author: "民工哥技术之路"
date: 2021-06-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247517295&idx=1&sn=60686422ac8ef3e688ff253ed53b3a06&chksm=e918e173de6f6865ccbcca8a166f6d613adb15d137d97321028ae2a0feba901e377e299526c2#rd
tags: [wechat]
---
对很多 Mac 用户来说，想用远程控制请教下大佬，太难了。

在 Windows 上一个 QQ 就能搞定的事，而 Mac 用户几乎只能依赖 Teamviewer。

Teamviewer 还遭到不少吐槽：占用高、打开慢，有时还因为被识别为商用而收费……

现在，你不必再和它较劲了（准备和它说：再见 Teamviewer ！）。

这款名叫 RustDesk 的远程桌面软件火了！已经在 Github 上获得了6.1k 颗星。

这个名字已经 “暴露” 了它，没错，这款软件的开发语言正是Rust。

RustDesk 支持多个平台，并且 “安装包” 只有 8~9MB，相当轻量了。

而且，这款软件属于半便携式，无需安装和配置，开箱即用。用户界面也是非常直观、简单：

图片RustDesk 采用的是加密直连，先尝试打洞直连，帮助两者建立连接，如果失败再通过服务器转发。

它支持跨平台传输文件。比如，Mac 和 Windows 电脑之间进行文件传输时，界面长这样：

RustDesk 开发者还是一位中国程序员，当然软件也支持中文版。

苦远程久矣的我，上手试了一下，下载安装一气呵成。

打开后，界面的确非常清爽，大概是这样：

注意：公共服务器目前是不支持修改 ID 的。

接下来，如果想通过手机访问电脑，需要输入对应的ID和密码。

接通之后，手机上会显示电脑端的操作界面，并且双指可以调节画面大小：

点击下方的工具栏，分别会显示常用的电脑按键，以及一些设置项：

此外，如果电脑客户端处于在线状态，在旁边无人的情况下，也可以在手机端输入密码直接访问。

有点遗憾的是，RustDesk目前还无法实现对Android设备的控制。

从去年开始，作者已经开始不断更新软件版本。有不少网友表示：软件体积小、界面简洁，比 Teamviewer 香～

不过也有人基于安全性提出质疑。

作者在 V2EX 上表示，已经在 GitHub 上开源了 90% 的代码（算上总代码量），但是保留了服务器代码以及移动端。

此外，由于存在内网穿透失败而连接很慢的情况，RustDesk 还支持自建中继服务器，并且提供了教程。

想要了解更多详情，可戳下方链接～

传送门：

> https://rustdesk.com/zh/ https://github.com/rustdesk/rustdesk https://gitee.com/rustdesk https://gitee.com/rustdesk/rustdesk-server/blob/master/id-relay-set.md

> *转自：量子位*

> *https://www.qbitai.com/2021/06/25313.html*

我的新书：[《 Linux系统运维指南 》已出版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247492869&idx=1&sn=d67ca32ea64135145d748217730924ac&chksm=e9188019de6f090fab0a479e67dcf03fa82b7069e71e2ca5600b5b99d805356dcea52ff2ee50&scene=21#wechat_redirect)
