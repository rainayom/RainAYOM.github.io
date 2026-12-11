---
title: "每天学一个 Linux 命令（64）：ifconfig"
author: "民工哥技术之路"
date: 2021-03-15
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509844&idx=3&sn=1323316782368cc049739075b97d2446&chksm=e918c248de6f4b5e1232bd0171232cbac7863b80e34461f6741c196fdaf39a86e7e58d6b7097#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

**昨日推荐：**[每天学一个 Linux 命令（63）：route](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=3&sn=1a05c7413a52ac0d00a851844f5b8d7d&chksm=e918c222de6f4b34d88fde228f108f00f59c7a337117f69bfefea6ee3c070e6889398927e9ce&scene=21#wechat_redirect)

## 命令简介

ifconfig 命令用于查看、配置、启用或禁用网络接口和显示 Linux 系统网卡的网络参数。

## 语法格式

```
ifconfig [-v] [-a] [-s] [interface]
ifconfig [-v] interface [aftype] options | address ...
```

## 选项说明

```
add<地址>  #配置网络设备IPv6的ip地址
del<地址>  #删除网络设备IPv6的IP地址
up    #启动指定的网络设备
down  #关闭指定的网络设备
<hw<网络设备类型><硬件地址>  #配置网络设备的类型与硬件地址
io_addr<I/O地址>    #配置网络设备的I/O地址
irq<IRQ地址>        #配置网络设备的IRQ
media<网络媒介类型>   #配置网络设备的媒介类型
mem_start<内存地址>  #配置网络设备在主内存所占用的起始地址
metric<数目>   #指定在计算数据包的转送次数时，所要加上的数目
mtu<字节>      #配置网络设备的MTU
netmask<子网掩码>    #配置网络设备的子网掩码
tunnel<地址>        #建立IPv4与IPv6之间的隧道通信地址
-broadcast<地址>    #将要送往指定地址的数据包当成广播数据包来处理
-pointopoint<地址>  #与指定地址的网络设备建立直接连线，此模式具有保密功能
-promisc  #关闭或启动指定网络设备的promiscuous模式
IP地址     #配置网络设备的IP地址
网络设备    #配置网络设备的名称
```

## 应用举例

显示网络设备信息（激活状态的）

```
[root@CentOS7-1 ~]# ifconfig
ens33: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.100  netmask 255.255.255.0  broadcast 192.168.1.255
        inet6 2409:8a31:918:be20:1a76:7add:7b4e:26b0  prefixlen 64  scopeid 0x0<global>
        inet6 fe80::c8e8:4d2:1b01:b5bb  prefixlen 64  scopeid 0x20<link>
        ether 00:0c:29:25:62:6f  txqueuelen 1000  (Ethernet)
        RX packets 835899  bytes 1208840751 (1.1 GiB)
        RX errors 0  dropped 2  overruns 0  frame 0
        TX packets 317633  bytes 81085908 (77.3 MiB)
        TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0

lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
        inet6 ::1  prefixlen 128  scopeid 0x10<host>
        loop  txqueuelen 1000  (Local Loopback)
        RX packets 1730  bytes 89964 (87.8 KiB)
        RX errors 0  dropped 0  overruns 0  frame 0
        TX packets 1730  bytes 89964 (87.8 KiB)
        TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0
#enss33 表示第一块网卡, inet addr这块网卡的IP地址，在centOS 7系统以前的版本中，eth0表示第一块网卡。
#lo（loopback） 是表示主机的回坏地址
```

启动关闭指定网卡：

```
ifconfig ens33 up    #启动网卡
ifconfig ens33 down  #关闭网卡
#使用ssh登陆linux服务器操作要小心，关闭了就不能开启了，除非你有多网卡，否则你将无法通过ssh远程登录到此主机。
```

为网卡配置和删除IPv6地址

```
ifconfig ens33 add 75eg:2650:800:35cv::2/64    #配置IPv6地址
ifconfig ens33 del 75eg:2650:800:35cv::2/64    #删除IPv6地址
```

用 ifconfig 修改 MAC 地址：

```
ifconfig ens33 hw ether 35:78:9E:AF:YH:JK
```

配置 IP 地址：

```
[root@CentOS7-1 ~]# ifconfig ens33:1 192.168.1.200
[root@CentOS7-1 ~]# ifconfig ens33:1
ens33:1: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.200  netmask 255.255.255.0  broadcast 192.168.1.255
        ether 00:0c:29:25:62:6f  txqueuelen 1000  (Ethernet)
[root@CentOS7-1 ~]# ifconfig ens33:1 192.168.1.200 netmask 255.255.255.0
[root@CentOS7-1 ~]# ifconfig ens33:1 192.168.1.200 netmask 255.255.255.0 broadcast 192.168.1.255
[root@CentOS7-1 ~]# ifconfig ens33:1
ens33:1: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.200  netmask 255.255.255.0  broadcast 192.168.1.255
        ether 00:0c:29:25:62:6f  txqueuelen 1000  (Ethernet)
```

启用和关闭 arp 协议

```
[root@CentOS7-1 ~]# ifconfig ens33 arp    #开启网卡ens33的arp协议
[root@CentOS7-1 ~]# ifconfig ens33 -arp   #关闭网卡ens33的arp协议
```

停用网络接口 wlan0。

```
[root@CentOS7-1 ~]# ifconfig wlan0 down
```

将网络接口 wlan1 配置为使用静态 IP 地址 172.16.1.99

```
[root@CentOS7-1 ~]# ifconfig wlan1 172.16.1.99 netmask 255.255.255.0
```

设置最大传输单元：

```
[root@CentOS7-1 ~]# ifconfig ens33 mtu 1000   #设置能通过的最大数据包大小为 1000 bytes
```

[每天学一个 Linux 命令（60）：scp](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509649&idx=2&sn=2266791f1e5ae714ccbeb468ddefbe77&chksm=e918c38dde6f4a9b22b2ad556367cb6731dcd7898fae00c8b3dda70a85ac38bedc7c299df033&scene=21#wechat_redirect)

[每天学一个 Linux 命令（61）：wget](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509649&idx=3&sn=94df026d2b2477d5dd16777072bf2c9c&chksm=e918c38dde6f4a9bef98d19c508c82dd683318ba8debad7b07209f634aa97ecb1abdd724aa9c&scene=21#wechat_redirect)

[每天学一个 Linux 命令（62）：ping](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=3&sn=8bea2e527f794ddd414d7cd16ae7c886&chksm=e918c219de6f4b0f36e8e28f5b0a3c47b00d3eb5723efbfe7dbcdf880914a47f5ec3ea9366d5&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[蚂蚁金服 CEO 突然辞职！去向很意外。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=1&sn=d8354f065f446d3968238b26b040cfc3&chksm=e918c222de6f4b34a1ff3cf8ee02ea670c527aadcc55cd9b8dbb42b9d6c5008aa93c1a7c7a81&scene=21#wechat_redirect)

[再见 FTP/SFTP！下一代文件传输利器 Croc 来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=1&sn=32e67afb406550e1ef6a6d9c75ac7689&chksm=e918c366de6f4a704487565617218264b15cd4b51a46fe7bc68766cc51505d35fc627ae41d7e&scene=21#wechat_redirect)

[比 ELK 更轻量的企业级日志平台后起之秀 Graylog！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=1&sn=3efb5f41a49765596919e4f74d39fca7&chksm=e918c32fde6f4a39e9f252ae80628e58490bdb9995f43ac51cf97d10863e579649d4d2447a60&scene=21#wechat_redirect)

[请务必收藏！Nginx 五大常见应用场景](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=1&sn=31082f7c17d04ff42002d988a30885e0&chksm=e918c0d7de6f49c107db26408a6199e7606e2ce746f5b949149b7f689eb2b086d318d99915b9&scene=21#wechat_redirect)

[手把手教你搭建 RocketMQ 高可用集群！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509442&idx=2&sn=4a430116b70f9eb63eed7e5495a011f5&chksm=e918c0dede6f49c88a74265dce45006a95aaf079720a885e285a182a8f98003b7cde3b2ffa76&scene=21#wechat_redirect)

[搞懂日志采集利器 Filebeat 并不难！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=2&sn=aa8c6f0dab0f7798193d844e7cc47965&chksm=e918c222de6f4b34f7c6c23feb31d8c5c1e3fc7e33a51e41851e00a987b58e98a2cc687c2f58&scene=21#wechat_redirect)

[这 5 种常用运维监控工具都不会？你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=2&sn=f787338f71d7a43bd49159cd6ce00aa6&chksm=e918c219de6f4b0faea8357e166ac712621cc4abbb9264b087bcaa659a349cf3cbaaa05020b8&scene=21#wechat_redirect)

[Docker 数据管理介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=2&sn=a1612d83aec08936950cc5bed3dc96af&chksm=e918c366de6f4a706cb9502afcb7f1e73911f053f4e4dadd17ccea1abd0e616e115e51024590&scene=21#wechat_redirect)

[k8s 日志收集的那些套路](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=2&sn=f0b3649bf14efc4f85ca3914578caff8&chksm=e918c32fde6f4a39636f074405cd32c67cbb8d00c09940402d37c0eb14557c378bd679461b83&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
