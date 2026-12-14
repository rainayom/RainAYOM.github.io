---
title: "牛逼！无需安装，一行命令搞定内网穿透"
author: "民工哥技术之路"
date: 2022-05-30
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530447&idx=1&sn=6ef0d4d16b56b9138ca6982e4a5a9f5b&chksm=e91812d3de6f9bc583b8c98bb354c7cbb010b8f5031700dfc54297b25cac3666338aa74c4243#rd
tags: [wechat]
---
内网穿透，即NAT穿透，网络连接时术语。外网与内网的计算机节点需要连接通信，映射端口能让外网的电脑找到处于内网的电脑，提高下载速度。

## 内网穿透的应用场景

###### web 应用开发

向外网发布开发的一些web demo，或者远程调试 API 接口 (如：微信公众号，企业号的开发)

###### 内网应用的访问

公司内网部署的应用、数据库等，人员出差、或者临时外出，需要远程访问、连接调试等情况。

###### 远程操控硬件设备

物联网设备开发、调试

今天就给大家介绍一款更牛逼的神器：serveo

牛逼之处就在于它无需下载安装任何的软件，一条命令搞定！，更重要的是它完全免费！

## Serveo概述

Serveo 是一个免费的内网穿透服务，Serveo 可以将本地计算机暴露在互联网上，官方称其为 Ngrok 的绝佳替代品。

serveo 最大优点是：无需安装、无需注册、利用SSH隧道即可直接使用。

![](assets/img_002.png)

## Serveo工作原理

Serveo SSH 服务器只是远程端口转发，当用户连接到 Serveo 时，他们得到一个公共URL，任何人都可以使用连接到 localhost 服务器。

项目地址: https://serveo.net

## 安装说明

无需安装，开箱即用。

###### 服务器前提

需要具备SSH功能，并且能正常链接互联网。

## Serveo 使用实践

###### 将本地应用(HTTP服务)的 3000 端口映射到公网中

将本地应用的3000端口映射到公网中

```
# 如果要转发其它端口，只需替换端口为其它就可以了
$ ssh -R 80:localhost:3000 serveo.net
Hi there
Forwarding HTTP traffic from https://heryum.serveo.net
Press g to start a GUI session and ctrl-c to quit.
```

第一次使用会提示建立SSH会话，请输入yes确定。

建立会话成功后，它会随机生成一个 xx.serveo.net 二级域名。你就可以使用浏览器访问这个随机生成的二级域名 heryum.serveo.net 去访问到本地计算机 3000 端口上的服务了。

也可以不使用这个随机生成的域名，你可以自定义一个自己习惯的二级域名，也是可以的，具体操作步骤如下：

```
$ ssh -R mingongge:80:localhost:3000 serveo.net
Hi there
Forwarding HTTP traffic from https://mingongge.serveo.net
Press g to start a GUI session and ctrl-c to quit.
...

# 这个自定义二级域名可以简写，也可以写完整的，如：
$ ssh -R mingongge.serveo.net:80:localhost:8080 serveo.net
```

###### 2、将本地 22 端口穿透到公网中

远程访问本地的ssh服务其实很简单，只需要使用下面的命令即可。

```
# 名称为自定义的，这里设置为 mingongge
$ ssh -R mingongge:22:localhost:22 serveo.net
Hi there
Forwarding SSH traffic from alias "mingongge"
Press g to start a GUI session and ctrl-c to quit.
...
```

连接成功后，接下来你就可以从公网上对这个内网计算机的 SSH 进行访问了。

```
$ ssh -J serveo.net user_name@mingongge
Hi there
user_name@mingongge's password:
Last login: Sun 29 May 23:08:12 2022 from 127.0.0.1
...
```

-J 选项是用在 OpenSSH 7.3 及以上版本中，如果你的 SSH 客户端版本较低，可以使用 ProxyCommand 来替代。

```
$ ssh -o ProxyCommand="ssh -W mingongge:22 serveo.net" user_name@mingongge
```

注：如果你无法通过 22 端口访问 Serveo 服务，官方还预留了 443 端口，具体更改如下：

```
$ ssh -p 443 -R 80:localhost:3000 serveo.net
```

###### Windows 系统使用

Win10 默认自带 OpenSSH ，其它Window系统的话，需要大家去 OpenSSH 的 Github 上下载安装，具体的安装方式上面都有，这里不介绍了。

如果你的 Win10 系统 cmd 无法识别 ssh 命令，可能是你的系统此功能未启用，需要手工配置启用一下。

###### 启用步骤如下

设置---应用、可选功能---添加可选功能

![](assets/img_003.png)

点击“添加功能”按钮，在可选功能列表中看到“ OpenSSH 服务器”，选中它，点击“安装”

![](assets/img_004.png)

![](assets/img_005.png)

安装成功之后，在cmd命令提示符窗口中即可运行ssh命令。

![](assets/img_006.png)

![](assets/img_007.png)

![](assets/img_008.png)

[这些一夜爆火的国产软件，却被大众误以为是外国佬研发的](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530416&idx=1&sn=b620b164bcdc2132158e359be28462d2&chksm=e91812acde6f9bbabb31fe52a5912a404f2fb94bb18360fe10bf69138b1bcce84b286f0e2276&scene=21#wechat_redirect)

[610 亿美元！巨头也难逃“卖身”的命运。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530377&idx=1&sn=046cce9b274422916cc7351635d1941c&chksm=e9181295de6f9b83068ffce47583adc8a9362811aee6747c16582c9acb703aaa9ccf5973bf5c&scene=21#wechat_redirect)

[Linux 桌面版太“惨”了！连 Linux 之父都忍不住发声吐槽](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530365&idx=1&sn=de091655a9b20d0981c7c97e08db1eab&chksm=e9181261de6f9b770133125f43851d34d1163e9f773b19f2dac91f14e34c33f760f50c7bb80f&scene=21#wechat_redirect)

[弃用 Notepad++，事实证明它更牛逼！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530364&idx=1&sn=923386fe4cf997cd79425055e8e7f155&chksm=e9181260de6f9b76db2c317bdd53084d349c6e8f233f31548a3e988a7c0cab5016d7ba35121b&scene=21#wechat_redirect)

[一个小工具就能帮我清理 30GB 微信文件，也太好用了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530309&idx=1&sn=d79a63709e4df2b5f416f23defc28181&chksm=e9181259de6f9b4fad90747476abc8b16f67829af617de895f4238e14ab5d6a49fb386a0f6c9&scene=21#wechat_redirect)

[重镑！虚拟机巨头 VMware 将被收购](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530293&idx=1&sn=14c9cddea5d0f0dadec64fca4bd554de&chksm=e9181229de6f9b3f481fa1bd17005d68cd54b13afc1c5e68195a2d2631d77fbcf47dac62599b&scene=21#wechat_redirect)

[遭弃用的 Docker Desktop 放大招！宣布支持 Linux](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530244&idx=1&sn=7765452085c68ff4950fbe37f0558305&chksm=e9181218de6f9b0ea021887913d646dd6d0f41d82f3163bcb2df393d84283d668e724111a1f7&scene=21#wechat_redirect)

![](assets/img_009.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
