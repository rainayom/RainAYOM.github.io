---
title: "看完这篇还不了解Nginx，那我就哭了！"
author: "民工哥技术之路"
date: 2019-11-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490805&idx=2&sn=885f3a29dcbbcd8bd1a32ef13bd480be&chksm=e91b79e9de6cf0ff2eb2f567f446a8fdbdfb5f76d4c818074e7b036aba5bcc02b46472b26852#rd
tags: [wechat]
---
每天**10点**为你分享不一样的干货

![](assets/img_002.png) [**读者福利！多达 2048G 各种资源免费赠送**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490223&idx=5&sn=ae26450d2006d7f086c729495b406b6a&chksm=e91b7fb3de6cf6a5b22940c673e0b5f57ae9c8c8aa7f3d753802fa278ecb07d218c0ac4d4bf4&scene=21#wechat_redirect)![](assets/img_003.png)

**想必大家一定听说过 Nginx，若没听说过它，那么一定听过它的"同行"Apache 吧！**

**Nginx 的产生**

Nginx 同 Apache 一样都是一种 Web 服务器。基于 REST 架构风格，以统一资源描述符（Uniform Resources Identifier）URI 或者统一资源定位符（Uniform Resources Locator）URL 作为沟通依据，通过 HTTP 协议提供各种网络服务。

然而，这些服务器在设计之初受到当时环境的局限，例如当时的用户规模，网络带宽，产品特点等局限并且各自的定位和发展都不尽相同。这也使得各个 Web 服务器有着各自鲜明的特点。

Apache 的发展时期很长，而且是毫无争议的世界第一大服务器。它有着很多优点：稳定、开源、跨平台等等。

它出现的时间太长了，它兴起的年代，互联网产业远远比不上现在。所以它被设计为一个重量级的。

它不支持高并发的服务器。在 Apache 上运行数以万计的并发访问，会导致服务器消耗大量内存。

操作系统对其进行进程或线程间的切换也消耗了大量的 CPU 资源，导致 HTTP 请求的平均响应速度降低。

这些都决定了 Apache 不可能成为高性能 Web 服务器，轻量级高并发服务器 Nginx 就应运而生了。

俄罗斯的工程师 Igor Sysoev，他在为 Rambler Media 工作期间，使用 C 语言开发了 Nginx。

Nginx 作为 Web 服务器一直为 Rambler Media 提供出色而又稳定的服务。然后呢，Igor Sysoev 将 Nginx 代码开源，并且赋予自由软件许可证。

由于以下这几点，所以，Nginx 火了：

- Nginx 使用基于事件驱动架构，使得其可以支持数以百万级别的 TCP 连接。
- 高度的模块化和自由软件许可证使得第三方模块层出不穷（这是个开源的时代啊）。
- Nginx 是一个跨平台服务器，可以运行在 Linux、Windows、FreeBSD、Solaris、AIX、Mac OS 等操作系统上。
- 这些优秀的设计带来的极大的稳定性。

**Nginx 的用武之地**

**关于代理**

**正向代理**

来看个示意图（我把客户端和正向代理框在一块，同属于一个环境，后面我有介绍）：

![](assets/img_004.png)

如下图：

![](assets/img_005.png)

- 访问原来无法访问的资源，如 Google。
- 可以做缓存，加速访问资源。
- 对客户端访问授权，上网进行认证。
- 代理可以记录用户访问记录（上网行为管理），对外隐藏用户信息。

**反向代理**

有兴趣的童鞋可以访问 Tengine 的官网查看具体的信息：

```
http://tengine.taobao.org/
```

那么反向代理具体是通过什么样的方式实现的分布式的集群操作呢，我们先看一个示意图（我把服务器和反向代理框在一块，同属于一个环境，后面我有介绍）：

![](assets/img_006.png)

- 保证内网的安全，通常将反向代理作为公网访问地址，Web 服务器是内网。
- 负载均衡，通过反向代理服务器来优化网站的负载。

**项目场景**

具体的拓扑图如下：

![](assets/img_007.png)

截了一张图来说明正向代理和反向代理二者之间的区别，如下图：

![](assets/img_008.png)

- 在正向代理中，Proxy 和 Client 同属于一个 LAN（图中方框内），隐藏了客户端信息。
- 在反向代理中，Proxy 和 Server 同属于一个 LAN（图中方框内），隐藏了服务端信息。

**负载均衡**

更多的公司考虑到成本原因，会选择使用软件负载均衡，软件负载均衡是利用现有的技术结合主机硬件实现的一种消息队列分发机制。

![](assets/img_009.png)

**Web 服务器对比**

![](assets/img_010.png)

*作者：*蔷薇Nina**

*出处：www.cnblogs.com/wcwnina/p/8728391.html*

关注 **民工哥技术之路**微信公众号对话框回复关键字：**1024**可以获取一份最新整理的技术干货：包括系统运维、数据库、redis、MogoDB、电子书、Java基础课程、Java实战项目、架构师综合教程、架构师实战项目、大数据、Docker容器、ELK Stack、机器学习、BAT面试精讲视频等。

![](assets/img_011.gif)

[熬夜变傻有科学依据，人类睡觉时会被“洗脑”，科学家首次拍下全程 |](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490797&idx=1&sn=ee927fbbdbe8e9d362b38a8f9f24ed64&chksm=e91b79f1de6cf0e7bbe372152ace46c4917eb5542e288e912eb71d1f94094b4f0a5f86255176&scene=21#wechat_redirect)

```
10000 亿估值，3次大难不死，中国这家金融独角兽再登世界第一！
揭露！华为HR实名控诉：不要相信HR，他们不诚信！
日均7亿交易量，如何设计高可用的MySQL架构？
最近频频被点名的“区块链”，到底是个啥？
5个小众Chrome插件，第一个美到爆
