---
title: "每天学一个 Linux 命令（108）：iptraf"
author: "民工哥技术之路"
date: 2021-04-11
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=3&sn=612f84df7a5016bc10014741fed0c005&chksm=e918cb16de6f4200e958b4801ff8dcc50540838419765ca9ee3e1fccc85b543a690d97345cc0#rd
tags: [wechat]
---
## 命令简介

iptraf 命令是基于 ncurses 的 IP LAN 监视器，它生成各种网络统计信息，包括 TCP 信息、UDP 计数、ICMP 和 OSPF 信息，以太网负载信息，节点统计信息，IP 校验和错误等。

```
[root@centos7 ~]# iptraf
-bash: iptraf: command not found
[root@centos7 ~]# yum install iptraf -y
```

iptraf 命令是一款交互式、色彩鲜艳的 IP 局域网监控工具。它可以显示每个连接以及主机之间传输的数据量。

若在 CentOS Linux 中，其采用的版本是 IPTraf 的衍生版本 iptraf-ng(没有iptrsf这个命令)。

![](110-每天学一个 Linux 命令（108）：iptraf/img_001.png)

## 语法格式

```
iptraf { [ -f ] [ -q ] [ { -i iface | -g | -d iface | -s iface | -z iface | -l iface } [ -t timeout ] [ -B [ -L logfile ] ] ] | [ -h ] }
```

## 选项说明

```
-d  #允许您立即启动指定接口上的详细信息（iface）
-z  #显示指定接口上的数据包计数大小
-i  #立即在指定接口启动IP流量监视器
-u  #允许使用不受支持的接口作为以太网设备
-g  #立即启动常规接口统计
```

## 应用举例

先看一个动图展示

![](110-每天学一个 Linux 命令（108）：iptraf/img_002.gif)

![](110-每天学一个 Linux 命令（108）：iptraf/img_003.gif)

立即启动指定接口上的详细信息

```
[root@centos7 ~]# iptraf-ng -d ens33
```

![](110-每天学一个 Linux 命令（108）：iptraf/img_004.png)查看数据包大小

```
[root@centos7 ~]# iptraf-ng -z ens33
```

![](110-每天学一个 Linux 命令（108）：iptraf/img_005.png)以上都是用的截图方式展示，其实实际使用过程中都是动态更新的。

[每天学一个 Linux 命令（104）：zcat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511496&idx=2&sn=7ceeaacf7271da0a06240da306b89c47&chksm=e918c8d4de6f41c26149292d3c877eca9a8fefa3f4827e20871b29efcbedb08215b17a56387c&scene=21#wechat_redirect)

[每天学一个 Linux 命令（105）：tee](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511496&idx=3&sn=5943241f17f7d17af937fbc6df514a11&chksm=e918c8d4de6f41c2e7d3832ecd3c417c21c247c626821bd3843bf8bfcff9059785270d727ab4&scene=21#wechat_redirect)

[每天学一个 Linux 命令（106）：openssl](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511545&idx=2&sn=2ef9c5690b3b525de478bf358f3d2419&chksm=e918c8e5de6f41f30ee081093517b6d3b0e01e91a2961df6f5ec890497e3d3e8ea7d86ce9693&scene=21#wechat_redirect)

[每天学一个 Linux 命令（107）：sar](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511545&idx=3&sn=55b53dc61bf2f96d2746518d99214c05&chksm=e918c8e5de6f41f3b42dee48490eadadeff5c5ac25bcc9c7bf493240dbdfb33e51d0405d9d2d&scene=21#wechat_redirect)

![](110-每天学一个 Linux 命令（108）：iptraf/img_006.jpeg)

![](110-每天学一个 Linux 命令（108）：iptraf/img_007.jpeg)

![](110-每天学一个 Linux 命令（108）：iptraf/img_008.jpeg)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

# [超实用！送你 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)
