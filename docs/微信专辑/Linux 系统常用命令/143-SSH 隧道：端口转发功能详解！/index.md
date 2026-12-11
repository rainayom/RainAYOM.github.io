---
title: "SSH 隧道：端口转发功能详解！"
author: "民工哥技术之路"
date: 2024-06-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556552&idx=2&sn=f18c3543a68db70dd90cce71bcd34cdf&chksm=e91878d4de6ff1c224f48ee7760996778ad3db97ee8d7a19286bf1fd7ea83c0bf1a8099b927e#rd
tags: [wechat]
---
**戳下方名片，关注并****星标****！**

**回复“****1024****”获取****2TB****学习资源！**

👉**体系化学习：**[**运维工程师打怪升级进阶之路 4.0**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247549854&idx=1&sn=3708d573b5ee2b2e775a29e452b3305f&chksm=e9186682de6fef9479e1fe1af0f4cb2ec1e7821dcbd9ff774fd5074f91713f0cd6500fff7e61&scene=21#wechat_redirect)

[MySQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2796093473857929216#wechat_redirect) / [PostgreSQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect) / [MongoDB](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2893529094972538880#wechat_redirect)

[ElasticSearch /](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2931171682919415809#wechat_redirect)[Hadoop /](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2957050176765198340#wechat_redirect)[Redis](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2859886684946333701#wechat_redirect)

[Kubernetes](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790241575034290179#wechat_redirect) / [Docker](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1479950328543444997#wechat_redirect) / [DevOps](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110611013500174336#wechat_redirect)

[Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect) / [RabbitMQ](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3091862520287756292#wechat_redirect) / [Zookeeper](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475#wechat_redirect)

[监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect) / [应用与服务](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3191844532553023488#wechat_redirect) / [集群管理](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3218136782744354820#wechat_redirect)

[Nginx](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1463291332122017795#wechat_redirect) / [Git](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790418411420778499#wechat_redirect) / [Tools](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790352360813232129#wechat_redirect)[/](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475#wechat_redirect)[OpenStack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)

大家好，我是民工哥！

![](assets/img_001.jpeg)

## 简介

SSH 隧道是一种安全的数据传输方法，它允许我们在不安全的网络上建立一个安全的连接。SSH 隧道提供两大功能：

- 加密 SSH 客户端至 SSH 服务端之间的数据通讯。
- 突破防火墙的限制去完成一些之前无法建立的 TCP 连接。

SSH 隧道的主要功能之一是端口转发，它是一种通过 SSH 协议在本地和远程主机之间建立安全通道，实现端口之间的数据转发的方法。它允许用户在不直接访问目标主机的情况下，通过安全的 SSH 连接来访问该主机上的服务。

我们正在使用的一些 SSH 远程终端工具如：，也可以通过它的可视化界面来配置端口转发功能。

![](assets/img_002.png)

## 用途或应用场景

SSH端口转发具有广泛的用途，包括但不限于：

- **安全远程访问**：通过 SSH 端口转发，可以安全地访问位于防火墙后面的服务。
- **绕过网络限制**：当本地网络限制了某些服务的访问时，可以使用 SSH 端口转发来绕过这些限制。
- **代理服务器**：动态端口转发可以创建一个 SOCKS 代理服务器，用于通过中间节点访问特定网络资源。
- **加密通信**：SSH 端口转发提供了加密的通信通道，确保数据在传输过程中的安全性。这对于保护敏感信息非常重要，尤其是在不安全的网络环境中。
- **访问内部网络资源**：对于公司或组织的内部网络资源，通过 SSH 端口转发可以实现安全的远程访问，而无需VPN或其他复杂的网络配置。
- **远程管理和调试**：系统管理员或开发人员可以利用 SSH 端口转发来远程管理和调试服务器上的服务，而无需在服务器上直接暴露这些服务。

## 端口转发类型

#### 本地端口转发

**本地端口转发**：数据从本地机器流向远程机器，然后从远程机器流回本地机器。

适用于需要访问位于防火墙后面或者只能在远程主机上访问的服务的情况。

#### 远程端口转发

**远程端口转发**：数据从远程机器流向本地机器，然后从本地机器流回远程机器。

适用于需要将远程主机上的某个服务映射到本地主机上，或者需要远程主机上的其他计算机访问本地主机上的服务的情况。

**注意**：远程端口转发通常需要在远程主机上进行配置。

## 命令语法格式

SSH 关于端口转发会使用到的一些参数说明如下：

```
-C #压缩传输，增加传输的效率
-f #将 SSH 传输放在后台执行
-N #建立静默连接
-g #复用访问时作为网关，支持多主机访问本地监听端口
-L #本地端口转发
-R #远程端口转发
-D #动态转发
-P #指定 SSH 的端口
```

本地端口转发的命令格式是：

```
ssh -L local_port:remote_host:remote_port username@ssh_server
```

其中，`local_port`本地机器上监听的端口，`remote_host`是远程服务器的地址，`remote_port`是远程服务器上服务的端口，`username`是远程服务器的登录用户名，`ssh_server`是用来建立SSH隧道的服务器地址。

远程端口转发的命令格式是：

```
ssh -R remote_port:local_host:local_port username@ssh_server
```

其中，`remote_port`是远程服务器上监听的端口，`local_host`是本地机器的地址，`local_port`是本地机器上服务的端口。

#### 实例说明

例1：要将本地的8080端口转发到远程服务器的80端口，可以使用以下命令：

```
ssh -L 8080:localhost:80 username@sshserver
```

例2：要将远程服务器的8080端口转发到本地的80端口，可以使用以下命令：

```
ssh -R 8080:localhost:80 username@sshserver
```

在这些命令中，`username@sshserver`是用来建立SSH隧道的初始登录信息。一旦建立了 SSH 隧道，就可以通过本地的8080端口访问远程服务器上的80端口，或者通过远程服务器的8080端口访问本地的80端口。

## 扩展知识点

#### 跨机器转发

环境说明：我们想要在 A 与 B 服务器之间创建隧道，最终通过隧道访问到ServerC 中的 http 服务。

- ServerA_IP：192.168.10.1
- ServerB_IP：192.168.10.2
- ServerC_IP：192.168.10.3

ServerA 与 ServerB 上没有开启任何 http 服务，ServerC 中开启了 http 服务并监听 8080 端口。

这里如果 ServerA 想要访问 ServerC 上运行的 http 服务，但由于网络限制，ServerA 无法直接访问 ServerC。因此，我们计划通过ServerB 作为跳板机，利用 SSH 端口转发来实现 ServerA 对 ServerC 的访问。

###### 配置如下

我们在 ServerA 上开启 ssh 隧道，命令如下：

```
ssh -N -L 8080:192.168.10.3:8080 root@192.168.10.2
```

现在 serverA 上已经开始监听 8080 端口了，默认是在本地回环地址上，需要其他机器访问的话可以指定 ip 或者增加 -g 参数开启网关模式。

```
[root@ServerA ~]# netstat -tunlp|grep 8888                                             
tcp        0      0 127.0.0.1:8080         0.0.0.0:*               LISTEN      32464/ssh
tcp6       0      0 ::1:8080               :::*                    LISTEN      32464/ssh 
```

注：此模式下会存在数据安全问题，因为 ServerB 与 ServerC 之间的数据传输还是明文的，ServerA 与 ServerB 之间的数据传输是受 SSH 隧道保护的，所以，这里我们首先需要考虑的 ServerB 与 ServerC 之间的网络可靠性。

## 总结

总之，SSH端口转发是一种强大的工具，可以通过SSH连接实现本地和远程主机之间的安全通信和数据转发。通过合理配置和使用SSH端口转发功能，可以方便地访问受限服务、绕过网络限制以及创建代理服务器等。

****👍 如果你喜欢这篇文章，请点赞并分享给你的朋友！****

**公众号读者专属技术群**

构建高质量的技术交流社群，欢迎从事后端开发、运维技术进群（**备注岗位，已在技术交流群的请勿重复添加微信好友**）。主要以技术交流、内推、行业探讨为主，请文明发言。广告人士勿入，切勿轻信私聊，防止被骗。

**扫码加我好友，拉你进群**

![](assets/img_003.jpeg)

**![](assets/img_004.gif)**

[小米通报：辞退！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556519&idx=1&sn=53bd0d3f12c232f824a21057a073f38c&chksm=e91878bbde6ff1ad36d29a42a78acd85e2ff8c58b4048aa1889d73728420e2e1b3309d686dc9&scene=21#wechat_redirect)

[太难了！2024  年大学生就业率崩盘了？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556342&idx=1&sn=d93026df9870291f17c998d43ab15c68&chksm=e91879eade6ff0fced8fe5ae3aa759d30638248d54cfb5dd3bcb992f2770dd3c4e3ab1aba8a8&scene=21#wechat_redirect)

[小米汽车员工实发工资曝光！网友：太猛了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556422&idx=1&sn=aa79b70f33c9aef3fcd15b5411e9e9ec&chksm=e918785ade6ff14c7ab24926c434c4d0c711ad3ddfa1c7f0939b825b6a9e2a2065a4944e11d5&scene=21#wechat_redirect)

[一款比 ping 更强大、更牛逼的命令行工具！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556212&idx=1&sn=aab95e6a72ff6575f9e13c4c8387d462&chksm=e9187968de6ff07efc881ebfa3c650dcc9f3d8bfcc8cd80362f20cb857aae1fb2deeb9ba6521&scene=21#wechat_redirect)

[微软上演“鸿门宴”！邀请员工参观总部，落地就裁掉](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556121&idx=1&sn=b1f1e07f574026020f7a796ef12bdcc9&chksm=e9187905de6ff01316f451721f5f24d68548f277cab92a974fafbf2a319616601c06bb2f9cdc&scene=21#wechat_redirect)

[太突然！知名“独角兽”进入破产清算](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247555996&idx=1&sn=da505eada4b8859dccea2fb2ecf407cc&chksm=e9187e80de6ff796a39cd88bd2cd868ede86a12477c0203ad43bc51722f924308baf200a2028&scene=21#wechat_redirect)

[支付宝史诗级更新，但能用的人不多！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247555982&idx=1&sn=e4f78e0fd7d5cc8780a479dd06e72f96&chksm=e9187e92de6ff78411e9d2e9496f65dc03528240ec57aa2b76740c1f8304305a6cd4b3eb82f6&scene=21#wechat_redirect)

[字节跳动 4 人移送公安机关，开除 61 人！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247555860&idx=1&sn=7c82125679bc19d844482090bb48cd4c&chksm=e9187e08de6ff71e35b7527c904c8bb2782ee6e91fc93d5951f95d722b518c442503e76c9dd3&scene=21#wechat_redirect)

![](assets/img_005.png)

PS：因为公众号平台更改了推送规则，如果不想错过内容，记得读完点一下**“****在看****”**，加个**“****星标****”**，这样每次新文章推送才会第一时间出现在你的订阅列表里。点**“****在看****”**支持我们吧!
