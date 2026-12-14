---
title: "推荐 10 个不错的网络监视工具"
author: "民工哥技术之路"
date: 2019-05-23
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489262&idx=2&sn=2792b80e0cafd6d1472c9d79c581d13b&chksm=e91b73f2de6cfae49a6e1f028c36cb52fa15b1492fdb6232fabeee983bf2521f72bbca5b7868#rd
tags: [wechat]
---
每天**10点**为你分享不一样的干货

有几个网络监视工具可以用于不同的操作系统。在这篇文章中，我们将讨论从 Linux 终端中运行的 10 个网络监视工具。

它对不使用 GUI 而希望通过 SSH 来保持对网络管理的用户来说是非常理想的。

**1、iftop**

iftop network monitoring tool

Linux 用户通常都熟悉 top —— 这是一个系统监视工具，它允许我们知道在我们的系统中实时运行的进程，并可以很容易地管理它们。

iftop 与 top 应用程序类似，但它是专门监视网络的，通过它可以知道更多的关于网络的详细情况和使用网络的所有进程。

vnstat network monitoring tool

vnstat 是一个缺省包含在大多数 Linux 发行版中的网络监视工具。它允许我们对一个用户选择的时间周期内发送和接收的流量进行实时控制。

**3、IPTraf**

iptraf monitoring tool for linux

IPTraf 是一个基于控制台的 Linux 实时网络监视程序。它会收集经过这个网络的各种各样的信息作为一个 IP 流量监视器，包括 TCP 标志信息、ICMP 详细情况、TCP / UDP 流量故障、TCP 连接包和字节计数。它也收集接口上全部的 TCP、UDP、…… IP 协议和非 IP 协议 ICMP 的校验和错误、接口活动等等的详细情况。

**4、Monitorix – 系统和网络监视**

![](assets/img_005.png)

monitorix system monitoring tool for linux

Monitorix 是一个轻量级的免费应用程序，它设计用于去监视尽可能多的 Linux / Unix 服务器的系统和网络资源。

它里面添加了一个 HTTP web 服务器，可以定期去收集系统和网络信息，并且在一个图表中显示它们。它跟踪平均系统负载、内存分配、磁盘健康状态、系统服务、网络端口、邮件统计信息（Sendmail、Postfix、Dovecot 等等）、MySQL 统计信息以及其它的更多内容。它设计用于去管理系统的整体性能，以及帮助检测故障、瓶颈、异常活动等等。

**5、dstat**

![](assets/img_006.png)

dstat network monitoring tool

这个监视器相比前面的几个知名度低一些，但是，在一些发行版中已经缺省包含了。

**6、bwm-ng**

![](assets/img_007.png)

bwm-ng monitoring tool

这是最简化的工具之一。它允许你去从连接中交互式取得数据，并且，为了便于其它设备使用，在取得数据的同时，能以某些格式导出它们。

**7、ibmonitor**

![](assets/img_008.png)

ibmonitor tool for linux

与上面的类似，它显示连接接口上过滤后的网络流量，并且，明确地将接收流量和发送流量区分开。

**8、Htop – Linux 进程跟踪**

![](assets/img_009.png)

htop linux processes monitoring tool

Htop 是一个更先进的、交互式的、实时的 Linux 进程跟踪工具。它类似于 Linux 的 top 命令，但是有一些更高级的特性，比如，一个更易于使用的进程管理界面、快捷键、水平和垂直的进程视图等更多特性。

Htop 是一个第三方工具，它不包含在 Linux 系统中，你必须使用 YUM 或者 APT-GET 或者其它的包管理工具去安装它。

**9、arpwatch – 以太网活动监视器**

![](assets/img_010.png)

arpwatch ethernet monitoring tool

arpwatch 是一个设计用于在 Linux 网络中去管理以太网通讯的地址解析程序。它持续监视以太网通讯并记录一个网络中的 IP 地址和 MAC 地址的变化，该变化同时也会记录一个时间戳。

它也有一个功能是当一对 IP 和 MAC 地址被添加或者发生变化时，发送一封邮件给系统管理员。在一个网络中发生 ARP 攻击时，这个功能非常有用。

**10、Wireshark – 网络监视工具**

![](assets/img_011.png)

wireshark network monitoring tool

Wireshark 是一个自由的应用程序，它允许你去捕获和查看前往你的系统和从你的系统中返回的信息，它可以去深入到数据包中并查看每个包的内容 —— 以分别满足你的不同需求。它一般用于去研究协议问题和去创建和测试程序的特别情况。这个开源分析器是一个被公认的分析器商业标准，它的流行要归功于其久负盛名。

最初它被叫做 Ethereal，Wireshark 有轻量化的、易于理解的界面，它能分类显示来自不同的真实系统上的协议信息。

**结论**

在这篇文章中，我们看了几个开源的网络监视工具。虽然我们从这些工具中挑选出来的认为是“最佳的”，并不意味着它们都是最适合你的需要的。

例如，现在有很多的开源监视工具，比如，OpenNMS、Cacti、和 Zennos，并且，你需要去从你的个体情况考虑它们的每个工具的优势。

另外，还有不同的、更适合你的需要的不开源的工具。

你知道的或者使用的在 Linux 终端中的更多网络监视工具还有哪些？如果对你有帮助，可以分享给更多的人，让大家都能受用！

英文：Linuxandubuntu，翻译：LCTT，原文：linux.cn/article-9153-1.html

**运维工程师进阶之路![](assets/img_012.png)**

[![](assets/img_013.png)](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489174&idx=1&sn=48de6de3d9f2814c5fdd6910ad311ae3&chksm=e91b738ade6cfa9c8f381ab16539cec178e3d21af3ac1a078f1a5745888c12f9634f9406f0a0&scene=21#wechat_redirect)

**- MORE | 往期精彩文章 -**

- [Linux运维常见故障及处理的 32 个锦囊妙计](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489247&idx=1&sn=bdb3a0f96593421fc974135a95879965&chksm=e91b73c3de6cfad5d1bb75e1d5fd25b7d8569af153411c1e1ac3da90a8224c7fc633259caf98&scene=21#wechat_redirect)
- [高逼格企业级MySQL数据库备份方案](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489241&idx=1&sn=a2584937badf3977a8da064509f2b8a9&chksm=e91b73c5de6cfad32f3a86535e069e420e98a712d9e2199e007177c3535986d03cb098b07e45&scene=21#wechat_redirect)
- [138 条 Vim 命令、操作、快捷键全集](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489238&idx=1&sn=15b2e2c46116f8ef754dd93d8e4ced07&chksm=e91b73cade6cfadc1ebc534a8616c81da55dec850b778216537cc3b7e7dc1530069b4d7eca34&scene=21#wechat_redirect)
- [大流量、高负载场景 Nginx+Linux 性能调优](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489233&idx=1&sn=b437bfe717df82a5dc62bb97bbb72a4f&chksm=e91b73cdde6cfadb6908dd52c5f87deee908b800f0992b61a53bc38cf8d54405a14b4747b486&scene=21#wechat_redirect)
- [高可用数据库主从复制延时的解决方案](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489228&idx=1&sn=a4c1ffa87dd7a7f39db799ab8370f8fc&chksm=e91b73d0de6cfac6c862121b4f8266b6245b9acc0ddfe695f09da59c297fa7eb62167b10c6d1&scene=21#wechat_redirect)
- [服务器遭受攻击后，这样排查处理不背锅！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489198&idx=1&sn=fad6a755263f6fdd5372b0df6e4e8bb6&chksm=e91b73b2de6cfaa465d360a5c20ebc65f86ffe8f46803012f35f7ef400a4456bf66cbdf4ac24&scene=21#wechat_redirect)

**如果你喜欢本文**
