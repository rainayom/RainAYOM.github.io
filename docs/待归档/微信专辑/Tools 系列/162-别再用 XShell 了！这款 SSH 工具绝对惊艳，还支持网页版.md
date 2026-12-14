---
title: "别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版"
author: "民工哥技术之路"
date: 2022-10-10
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533605&idx=1&sn=86b157b5becb7896b9a102cf8a4fae26&chksm=e9182139de6fa82fd84bfdfe0140200902bde21104784af28e17719327244fdc3c9d1d97c3f0#rd
tags: [wechat]
---
对于程序员，SSH 工具几乎是每天都会用到的工具，之前给大家推荐过多款好用的ssh工具；其中有一款工具叫 Tabby，因为其支持网页版的，使得年初春节期间，和他还发生了一段小小的故事。

程序员平常虽说放假，但也都是24小时随时待命，电脑常年不离身，过年放假也一样，走亲访友，都带在身边，一旦有任何风吹草动，以便随时顶上；在一天走亲戚的时候，突然要紧急处理点事情；而今年过年，天气异常的冷，好巧不巧的是，带在身边电脑SSD不工作了（当时以为坏了），导致开不了机！由于没电脑，但又必须得处理，没办法只能通过手机，使用网页版的Tabby（https://app.tabby.sh/）远程服务器，处理问题，虽然说操作起来有些不太方便，处理起来耗时长了些，但还是完美的解决了问题。

今天再次推荐一下这款神器...

## Tabby 介绍

[Tabby](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532173&idx=1&sn=b3fbdb7da9619a29eeb02f6cc4cc2958&chksm=e9181b91de6f9287f98c17d2c041726a95e56888d77f916718b9ebfe60eaf8a64478218cfe8f&scene=21#wechat_redirect) 是一名老外在 Github 开源的终端连接的工具，至今已经累积 36K+ star。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_002.png)

###### 功能特性

- **支持多平台**，Windows、MacOS（Intel 芯片/M1 芯片）、Linux 都有对应的安装包的；
- **自带 SFTP 功能**，能够与 Linux 系统传输文件；
- **炫酷的终端页面**，简单易用，以及各种插件支持等

###### 安装包

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_003.png)

github地址：https://github.com/Eugeny/tabby/releases，找到适合自己电脑的安装版本。

[安装之后是这个页面](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247528776&idx=1&sn=1875f5049a26188bdc6df95e761d1403&chksm=e9181454de6f9d42a90240987c95c5b7aaf4bbd219e0b90e90926a8689c6d1886c9eea52413f&scene=21#wechat_redirect)

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_004.png)

## [SSH 连接](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247527287&idx=1&sn=8ed1ff37b6a8a1ef25077c03c705f5ee&chksm=e9180e6bde6f877df2b0f0f2706eb5a179788e6ab8de8d8776612a1d159c3efea912950e17b7&scene=21#wechat_redirect)

一开始我以为点击「New terminal」是弹出填写连接服务器的信息。

结果不是，它默认是新建一个针对本地电脑的终端窗口，比如如果你的电脑是windows 系统就会新建一个 cmd 控制窗口，如果是 macOS 系统就会新建一个 terminal。

所以，要想新建一个连接服务器的终端，要点击`Settings`，进入到配置页面。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_005.png)进入到设置页面后，选择 `profiles&connections` 这个选项，然后点击`New profile`新建一个终端配置![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_006.png)然后选择 `ssh connection`。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_007.png)随后就会弹出配置 ssh 连接的信息，填上`终端名称`、`IP 地址`、`端口号`、`账号密码`就可以了。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_008.png)保存完后，就会出现刚新增的终端配置，然后点击运行的图标就可以了。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_009.png)也可以通过图中的`小方块`， 选择连接的服务器。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_010.png)选择后，就会进入到终端页面了，也就可以对服务器进行操作了。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_011.jpeg)

## [SFTP 传输工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247524647&idx=1&sn=6e0b385233d8351c7ecdf05ca2233972&chksm=e918043bde6f8d2db6dfe39feebd59cfa28860a4254df45da9a3692da927ea85c730a000fd77&scene=21#wechat_redirect)

前面也介绍过，这款终端工具是自带 SFTP 功能的。要使用的话，直接点击下图中的 SFTP 图标就行。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_012.png)然后就会弹出服务器上的目录![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_013.png)如果你想把服务器上的文件传输到本地电脑，你只需要找到服务器的文件，然后点击，就会弹出保存文件的提示。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_014.png)如果你想把本地电脑的文件放到服务器上，只需要把文件拖拽到对应的目录就行。或者点击右上角`上传文件`。![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_015.png)

## 设置

Tabby 提供很多终端页面风格，都挺好看的。

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_016.png)

###### 字体的大小设置

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_017.png)

###### 常用的快捷键

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_018.png)

## 网页版

Tabby 网页版的入口：https://app.tabby.sh/

使用方式和PC工具没有大的差异，因为有网页工具，只要有网络的地方，就能随时随地处理问题。

详细细节，可参考github官方仓库：https://github.com/Eugeny/tabby

> *参考来源：blog.csdn.net/weixin_45417821/**article/details/122579794*

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_019.png)

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_020.png)

[不会这 9 种常用的软件工具！你敢说你会网络安全？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533576&idx=1&sn=9172b806e84188b39f053760d1e3dd93&chksm=e9182114de6fa80278542671fdd245e57abfe4cf3ed10d7ca9dea70ac9075b25a17886b29db3&scene=21#wechat_redirect)

[5年工作经验，Docker几种网络模式都说不清，你敢信？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533557&idx=1&sn=d17a4c8e65d5ac2fe3b8d9c6c2fd149c&chksm=e91826e9de6fafffafa5f03fcb58806f654dd4c3a3f30b5ff115ea091063931a9d2bd0e05b1f&scene=21#wechat_redirect)

[这是要起飞？打破网盘下载限制！110Mb/s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533541&idx=1&sn=9c3da109596e1ca796d269477f0f3c9d&chksm=e91826f9de6fafef3ad45555fb1bfcf570cef44b09b578be310d9aa9b3f18af0fbaa64bcc5f2&scene=21#wechat_redirect)

[2022 年最佳 15 款监控工具！你不可错过](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533521&idx=1&sn=a445d07935703a2584d8ee6d661ab2c6&chksm=e91826cdde6fafdbaea1124ac27985c3d0d35e974064dcd7b9e55feacacaa1802561f007957e&scene=21#wechat_redirect)

[面试被问了几百遍的QPS、TPS、RT ！你还不清楚？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533474&idx=1&sn=5d714dcfab64f941343898adb311eb54&chksm=e91826bede6fafa81b75aaa9642b132f5be30f67a118ff773f97fd9849ccb83bceb1ff268b43&scene=21#wechat_redirect)

[不会 find 命令这 7 种用法！你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533470&idx=1&sn=50ed612bfbed6d88812526539a38a1d9&chksm=e9182682de6faf94fdfde05ee56a401301bf05fc23d116bbc638d97c17ba7ca73330121f4f47&scene=21#wechat_redirect)

[一款功能强大的 IP 查询工具！开源，放心用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533467&idx=1&sn=915865da4df5bb7ccb35eadcb058cfcb&chksm=e9182687de6faf91751ccad849919b205a920fd6238763585284166f6508ba82930e1d08ea37&scene=21#wechat_redirect)

![](162-别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版/img_021.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
