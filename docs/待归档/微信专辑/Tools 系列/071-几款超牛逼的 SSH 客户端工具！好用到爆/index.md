---
title: "几款超牛逼的 SSH 客户端工具！好用到爆"
author: "民工哥技术之路"
date: 2021-06-30
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247517399&idx=1&sn=f913f0ed1ff0ad2b6ae2a6b89a271402&chksm=e918e1cbde6f68dd201d2cf463ebfc3be4204cfa1d44a8ee569f110488b04e696ed91b50e293#rd
tags: [wechat]
---
## 一、Windows

想来占有量最大的操作系统，得非莫属了吧，相信 Windows 系统肯定是陪伴了很多小伙伴学习工作很长时间的系统了，不过笔者之所以会写这篇文章，也是由于 xshell这个软件破解的有限以及收费限制，类似还有 winscp 等等，应该都是咱们再各种场景下能用到的，甚至了解到的软件了，在此不再科普，有兴趣的同学可以自行查询。

###### 1、cmder

网站：https://cmder.net/

![](assets/img_001.png)

说到这个软件，大概就是我找 xshell 代替的，在百度上最多的回答之一了，看过之后也确实很有感觉，直接输入 ssh 命令就可以直接访问远程主机，还能自定义保存我们的主机配置，方便连接多个主机使用，官方的文档和教程也科普了很多的快捷键和配置说明，使用非常简单，还能随时跳转Windows自带的cmd和powershell，非常值得使用。

###### 2、electerm

网站：https://electerm.html5beta.com/

![](assets/img_002.png)

这个软件，是笔者在捣鼓深度的deepinOS偶然间发现的，在深度操作系统上使用感觉还颇为不错，后来百度了一下，发现也是开源的并且制霸全平台的一个基于UI的软件，于是乎笔者在mac，Windows上都下载了一下，发现确实也都有很不错的体验，UI里面自带的标签功能也真的是很实用，只不过这个软件在macos上的表现还有待改进，因为他自带的UI 应该是以windows为标准写的，所以对于窗口的操作是在右上角，和mac系统统一的使用习惯（左上角）有些不同，所以可能会让有些人用的不爽。

## 二、MacOS

说到macos，就不得不说，mac类似于Linux内核的操作的那些事情了，事实上mac自带的terminal也是可以直接执行ssh命令进行ssh链接到远程主机的，没有特殊记录用户名和密码的情况就很是尴尬，所以还需要专门设计过的软件来进行辅助。

除了上面提到的能在macos中能使用的electerm之外，再推荐一个人人使用mac必装的：

###### 1、item2

网站：https://www.iterm2.com/

![](assets/img_003.png)

这个绝对是使用macos系统的福利软件，因为只有mac系统是可以用这个软件的，并且也是软件的设计初衷也是冲着代替terminal的方向去的，因此我从开始使用mac系统的时候便抛弃了自带的terminal，把这个软件固定在了下边栏，只是因为他在管理ssh主机上有很方便的功能（我只了解这些），在这个软件配置一下你要连接主机为profile中的一个，就可以直接在下边栏右键，看到你的主机list：

![](assets/img_004.png)

是不是有被惊艳到呢？虽然没有其他软件那些豪华的UI窗口界面，但是单纯的命令窗口，一样有简约的便利。

###### 2、Commander One

网站：https://mac.eltima.com/file-manager.html

![](assets/img_005.png)

这个软件虽然不是ssh的软件，但是可以连接远程的ftp，类似于xftp软件，也是两个窗口栏显示的，比较惊喜的是，困扰我很久的mac系统不能识别Android手机存储的问题这个软件可以解决，插上安卓手机之后，打开这个软件，选择开启mtp媒体支持就ok了。（估计用mac的大佬，用安卓手机的人也比较少吧）

> 以上内容出处：https://blog.csdn.net/tr1912

## Linux

###### 1、FinalShell

网站：http://www.hostbuf.com/

![](assets/img_006.png)

这个软件是一款国人研发的，UI界面和功能比较好的工具，类似于xshell和xftp的合体，但是又不仅限于此，还包括了主机的网络方面的监控等类似功能，看着截图挺好的，不过需要付费，我就先打扰了。

详细的安装与使用操作指南请参阅：[良心国产工具，比Xshell好用还免费！](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247492323&idx=2&sn=6446db83a9e5312125c2376ff1a65bad&chksm=e91887ffde6f0ee9d0955c3485d6e59a28ca661c6a4a6293d7c14d7d8c59eae289abafcf8728&token=882648026&lang=zh_CN&scene=21#wechat_redirect)

###### 2、webssh

这个工具是使用Python开发，可以从下面地址了解详情。

官网：https://pypi.org/project/webssh/

![](assets/img_007.png)

webssh这个工具可以干啥？？

在linux机器上安装python环境，并且使用命令pip3 install webssh,装上这个模块

我们就可以在浏览器web页面登录我们的linux机器，是不是很强大！

详细的安装与使用指南请参阅：[这款 Web SSH 客户端工具超牛逼！爱了](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&token=882648026&lang=zh_CN&scene=21#wechat_redirect)

关于WebSSH工具，之前还介绍过一款，是用  SpringBoot+Websocket+jsch+xterm.js开发出来的，也还比较好用、实用。详细的安装与操作指南请参阅：[这款国产SSH客户端很牛逼！网友直呼：666](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=2&sn=d402aa5009f17a34196322e76fe007f4&chksm=e918bfcbde6f36dd2d88c9a049f063472fa8a4bb4c41968f72a96603c82f6de6355f979cd157&token=882648026&lang=zh_CN&scene=21#wechat_redirect)

好的工具，不仅使用起来比较得心顺手，也在一定程度上极大的提高了我们的工作效率，所以，好工具是我们IT老司机们日常工作中不可缺少的好帮手。

更多、更好用、更实用的工具推荐，请查阅民工哥专门给大家建立的专栏文章：[Tools 系列专栏](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790352360813232129#wechat_redirect) 直接**点击红字**即可进入，你也可以点击右上角的访问按钮访问它，只要它一更新就会通知你，也能更快、更及时的知道一些比较好用的工具推荐。

**也欢迎大家留言，分享你工作遇到的好用的SSH客户端工具**，我们一同学习共同提高工作效率。

我的新书：[《 Linux系统运维指南 》已出版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247492869&idx=1&sn=d67ca32ea64135145d748217730924ac&chksm=e9188019de6f090fab0a479e67dcf03fa82b7069e71e2ca5600b5b99d805356dcea52ff2ee50&scene=21#wechat_redirect)
