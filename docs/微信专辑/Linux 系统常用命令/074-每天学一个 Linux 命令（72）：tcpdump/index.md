---
title: "每天学一个 Linux 命令（72）：tcpdump"
author: "民工哥技术之路"
date: 2021-03-23
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510418&idx=2&sn=fea17a63f12102aa0b685f03fcc232b9&chksm=e918cc8ede6f459863bd6c826ea0ecddb89a83a8e9f5d6f67d597b4c00a9c14abb257b312825#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

tcpdump 命令是一款类 Unix/Linux 环境下的抓包工具。

tcpdump采用命令行方式对接口的数据包进行筛选抓取，如果不带任何选项的tcpdump，默认会抓取第一个网络接口，且只有将tcpdump进程终止才会停止抓包。

```
[root@CentOS7-1 ~]# tcpdump
-bash: tcpdump: command not found
[root@CentOS7-1 ~]# yum install tcpdump -y
```

## 语法格式

```
[root@CentOS7-1 ~]# tcpdump --help
tcpdump version 4.9.2
libpcap version 1.5.3
OpenSSL 1.0.2k-fips  26 Jan 2017
Usage: tcpdump [-aAbdDefhHIJKlLnNOpqStuUvxX#] [ -B size ] [ -c count ]
  [ -C file_size ] [ -E algo:secret ] [ -F file ] [ -G seconds ]
  [ -i interface ] [ -j tstamptype ] [ -M secret ] [ --number ]
  [ -Q|-P in|out|inout ]
  [ -r file ] [ -s snaplen ] [ --time-stamp-precision precision ]
  [ --immediate-mode ] [ -T type ] [ --version ] [ -V file ]
  [ -w file ] [ -W filecount ] [ -y datalinktype ] [ -z postrotate-command ]
  [ -Z user ] [ expression ]
```

## 选项说明

抓包选项

```
-c            #指定要抓取的包数量
-i interface  #指定要监听的接口
-n   #对地址以数字方式显式
-n   #端口显示为数值
-N   #不打印出host的域名部分
-P   #指定要抓取的包是流入还是流出的包
-s len   #设置数据包抓取长度为len，默认将会是65535字节
```

输出选项

```
-e   #输出的每行中都将包括数据链路层头部信息
-q   #快速打印输出
-X   #输出包的头部数据
-XX  #输出包的头部数据
-v   #详细的输出
-vv  #比-v更详细的输出
-vvv #比-vv更详细的输出
```

其他选项

```
-D  #查询可以抓包的接口
-F  #从文件中读取抓包的表达式
-w  #将抓包的数据输出到文件
-r  #从指定的数据包文件中读取数据
```

推荐给你：[值得收藏！Linux系统常用命令速查手册](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247500085&idx=2&sn=5455a50a3ec0fc0a69a7cc910a316ebe&chksm=e918a429de6f2d3f4ba700653b387459cb16dd4bf34cd42b4b0ef53c2dd91a53ce40abf0f2a2&scene=21#wechat_redirect)

所以常用的选项也就这几个：

```
tcpdump -D
tcpdump -c num -i int -nn -XX -vvv
```

## 应用举例

实例

```
[root@CentOS7-1 ~]# tcpdump -i ens33
tcpdump: verbose output suppressed, use -v or -vv for full protocol decode
listening on ens33, link-type EN10MB (Ethernet), capture size 262144 bytes
08:43:32.649405 IP CentOS7-1.ssh > 192.168.1.93.62148: Flags [P.], seq 1603116601:1603116813, ack 87129926, win 273, length 212
08:43:32.650284 IP CentOS7-1.54879 > public1.alidns.com.domain: 63951+ PTR? 93.1.168.192.in-addr.arpa. (43)
08:43:32.679205 IP public1.alidns.com.domain > CentOS7-1.54879: 63951 NXDomain 0/1/0 (120)
08:43:32.680996 IP CentOS7-1.50467 > public1.alidns.com.domain: 7677+ PTR? 100.1.168.192.in-addr.arpa. (44)
08:43:32.693832 IP 192.168.1.93.62148 > CentOS7-1.ssh: Flags [.], ack 212, win 4101, length 0
08:43:32.708977 IP public1.alidns.com.domain > CentOS7-1.50467: 7677 NXDomain 0/1/0 (121)
08:43:32.709897 IP CentOS7-1.54341 > public1.alidns.com.domain: 22823+ PTR? 5.5.5.223.in-addr.arpa. (40)
08:43:32.710391 IP CentOS7-1.ssh > 192.168.1.93.62148: Flags [P.], seq 212:392, ack 1, win 273, length 180
08:43:32.731500 IP public1.alidns.com.domain > CentOS7-1.54341: 22823 1/0/0 PTR public1.alidns.com. (72)
08:43:32.733069 IP CentOS7-1.ssh > 192.168.1.93.62148: Flags [P.], seq 392:1260, ack 1, win 273, length 868
08:43:32.733632 IP 192.168.1.93.62148 > CentOS7-1.ssh: Flags [.], ack 1260, win 4106, length 0
08:43:32.733936 IP CentOS7-1.ssh > 192.168.1.93.62148: Flags [P.], seq 1260:1520, ack 1, win 273, length 260
08:43:32.734278 IP CentOS7-1.ssh > 192.168.1.93.62148: Flags [P.], seq 1520:1684, ack 1, win 273, length 164
08:43:32.734619 IP 192.168.1.93.62148 > CentOS7-1.ssh: Flags [.], ack 1684, win 4104, length 0
```

抓取Ping数据包

```
[root@CentOS7-1 ~]# tcpdump -c 5 -nn -i ens33 icmp
tcpdump: verbose output suppressed, use -v or -vv for full protocol decode
listening on ens33, link-type EN10MB (Ethernet), capture size 262144 bytes
08:53:52.652906 IP 192.168.1.199 > 192.168.1.100: ICMP echo request, id 1368, seq 1, length 64
08:53:52.654987 IP 192.168.1.100 > 192.168.1.199: ICMP echo reply, id 1368, seq 1, length 64
08:53:53.659034 IP 192.168.1.199 > 192.168.1.100: ICMP echo request, id 1368, seq 2, length 64
08:53:53.659095 IP 192.168.1.100 > 192.168.1.199: ICMP echo reply, id 1368, seq 2, length 64
08:53:54.667539 IP 192.168.1.199 > 192.168.1.100: ICMP echo request, id 1368, seq 3, length 64
5 packets captured
7 packets received by filter
0 packets dropped by kernel
```

分析数据包

```
[root@CentOS7-1 ~]# tcpdump -c 2 -q -XX -vvv -nn -i ens33 tcp dst port 22
tcpdump: listening on ens33, link-type EN10MB (Ethernet), capture size 262144 bytes
08:55:43.606727 IP (tos 0x0, ttl 64, id 27235, offset 0, flags [DF], proto TCP (6), length 40)
    192.168.1.93.62148 > 192.168.1.100.22: tcp 0
 0x0000:  000c 2925 626f f875 a47d f4ec 0800 4500  ..)%bo.u.}....E.
 0x0010:  0028 6a63 4000 4006 4c5b c0a8 015d c0a8  .(jc@.@.L[...]..
 0x0020:  0164 f2c4 0016 0531 cb7e 5f9f 9479 5010  .d.....1.~_..yP.
 0x0030:  1005 641a 0000 0000 0000 0000            ..d.........
08:55:43.651422 IP (tos 0x0, ttl 64, id 27236, offset 0, flags [DF], proto TCP (6), length 40)
    192.168.1.93.62148 > 192.168.1.100.22: tcp 0
 0x0000:  000c 2925 626f f875 a47d f4ec 0800 4500  ..)%bo.u.}....E.
 0x0010:  0028 6a64 4000 4006 4c5a c0a8 015d c0a8  .(jd@.@.LZ...]..
 0x0020:  0164 f2c4 0016 0531 cb7e 5f9f 964d 5010  .d.....1.~_..MP.
 0x0030:  100a 6241 0000 0000 0000 0000            ..bA........
2 packets captured
3 packets received by filter
0 packets dropped by kernel
```

[每天学一个 Linux 命令（70）：dig](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=3&sn=0aeca994c0c995c7372fccd78b1a799e&chksm=e918cc02de6f45146ed734a56c3d999dc3021c7c7c54dc717de658813a63c18336233565a041&scene=21#wechat_redirect)

[每天学一个 Linux 命令（71）：traceroute](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510344&idx=2&sn=5e160968cac5e504cd858de1396b01ca&chksm=e918cc54de6f4542080756783030918c2a44fc47d04d8e63abe4f83ce96a3de10cdfdfac87c1&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[彻夜怒肝！Docker 常见疑难杂症解决方案已撸完](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=1&sn=c78499a0684f7d7ef82bfdcedd4b4150&chksm=e918c28fde6f4b993d5a3ea0600b3a06b6cca768037425dae7142833c8f4cadfbae5dd9d0fc3&scene=21#wechat_redirect)

[蚂蚁金服 CEO 突然辞职！去向很意外](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=1&sn=d8354f065f446d3968238b26b040cfc3&chksm=e918c222de6f4b34a1ff3cf8ee02ea670c527aadcc55cd9b8dbb42b9d6c5008aa93c1a7c7a81&scene=21#wechat_redirect)

[再见 FTP/SFTP！下一代文件传输利器 Croc 来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=1&sn=32e67afb406550e1ef6a6d9c75ac7689&chksm=e918c366de6f4a704487565617218264b15cd4b51a46fe7bc68766cc51505d35fc627ae41d7e&scene=21#wechat_redirect)

[这 5 种常用运维监控工具都不会？你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=2&sn=f787338f71d7a43bd49159cd6ce00aa6&chksm=e918c219de6f4b0faea8357e166ac712621cc4abbb9264b087bcaa659a349cf3cbaaa05020b8&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

[搞懂这 9 步，DNS 访问原理就明明白白了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=2&sn=c84e80c45a4750f2c419d3f5efc2c570&chksm=e918c28fde6f4b9998414d055bb66e41cf6428dfbfe164b52af7b333011c91d7ba7a873e8595&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
