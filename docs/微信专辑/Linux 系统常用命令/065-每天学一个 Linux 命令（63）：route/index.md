---
title: "每天学一个 Linux 命令（63）：route"
author: "民工哥技术之路"
date: 2021-03-14
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=3&sn=1a05c7413a52ac0d00a851844f5b8d7d&chksm=e918c222de6f4b34d88fde228f108f00f59c7a337117f69bfefea6ee3c070e6889398927e9ce#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

**推荐阅读：**[每天学一个 Linux 命令（62）：ping](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=3&sn=8bea2e527f794ddd414d7cd16ae7c886&chksm=e918c219de6f4b0f36e8e28f5b0a3c47b00d3eb5723efbfe7dbcdf880914a47f5ec3ea9366d5&scene=21#wechat_redirect)

## 命令简介

route 命令用于显示和设置linux系统的路由表（静态路由表）。

route 命令用来显示并设置 Linux 内核中的网络路由表，route 命令设置的路由主要是静态路由。在 Linux、BSD 和其他类似 Unix 的系统上，route 命令用于查看和更改内核路由表。在不同的系统上，命令语法不同。

## 语法格式

```
route [-CFvnee]
route [-v] [-A family] add [-net|-host] target [netmask Nm] [gw Gw] 
      [metric N] i [mss M] [window W] [irtt m] [reject] [mod] [dyn] 
      [reinstate] [[dev] If]
route [-v] [-A family] del [-net|-host] target [gw Gw] [netmask Nm] 
      [metric N] [[dev] If]
route [-V] [--version] [-h] [--help]
```

## 选项说明

```
-A  #指定地址类型
-C  #打印将Linux核心的路由缓存
-v  #输出详细信息
-n  #不执行DNS反向查找，直接显示数字形式的IP地址
-e  #netstat格式显示路由表
-net  #到一个网络的路由表
-host  #到一个主机的路由表

Add  #增加指定的路由记录
Del  #删除指定的路由记录
Target  #目的网络或目的主机
gw  #设置默认网关
mss  #设置TCP的最大区块长度（MSS），单位MB
window  #指定通过路由表的TCP连接的TCP窗口大小
dev  #路由记录所表示的网络接口
```

## 应用举例

显示当前系统的路由表

```
[root@CentOS7-1 ~]# route
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
default         gateway         0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
[root@CentOS7-1 ~]# route -n
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
```

其中 Flags 为路由标志，标记当前网络节点的状态，Flags 标志说明如下：

```
U  #Up 表示此路由当前为启动状态
H  #Host 表示此网关为一主机
G  #Gateway 表示此网关为一路由器
R  #Reinstate Route 使用动态路由重新初始化的路由
D  #Dynamically 此路由是动态性地写入
M  #Modified 此路由是由路由守护程序或导向器动态修改
!  #表示此路由当前为关闭状态
```

添加网关/设置网关

```
[root@CentOS7-1 ~]# route add -net 192.168.2.0 netmask 255.255.255.0 dev ens33
[root@CentOS7-1 ~]# route -n
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
192.168.2.0     0.0.0.0         255.255.255.0   U     0      0        0 ens33
#增加一条到达192.168.2.0子网的路由。
```

屏蔽一条路由

```
[root@CentOS7-1 ~]# route add -net 192.168.3.0 netmask 255.255.255.0 reject
[root@CentOS7-1 ~]# route -n
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
192.168.2.0     0.0.0.0         255.255.255.0   U     0      0        0 ens33
192.168.3.0     -               255.255.255.0   !     0      -        0 -   
#增加一条屏蔽的路由，目的地址为192.168.3.0子网将被拒绝。
```

删除路由记录

```
[root@CentOS7-1 ~]# route del -net 192.168.2.0 netmask 255.255.255.0
[root@CentOS7-1 ~]# route -n
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
192.168.3.0     -               255.255.255.0   !     0      -        0 -
[root@CentOS7-1 ~]# route del -net 192.168.3.0 netmask 255.255.255.0 reject
[root@CentOS7-1 ~]# route -n
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
```

删除和添加设置默认网关

```
[root@CentOS7-1 ~]# route add default gw 192.168.1.1
[root@CentOS7-1 ~]# route -n
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    0      0        0 ens33
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
[root@CentOS7-1 ~]# route del default gw 192.168.1.1
[root@CentOS7-1 ~]# route -n
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 ens33
192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 ens33
```

[每天学一个 Linux 命令（60）：scp](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509649&idx=2&sn=2266791f1e5ae714ccbeb468ddefbe77&chksm=e918c38dde6f4a9b22b2ad556367cb6731dcd7898fae00c8b3dda70a85ac38bedc7c299df033&scene=21#wechat_redirect)

[每天学一个 Linux 命令（61）：wget](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509649&idx=3&sn=94df026d2b2477d5dd16777072bf2c9c&chksm=e918c38dde6f4a9bef98d19c508c82dd683318ba8debad7b07209f634aa97ecb1abdd724aa9c&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[再见 FTP/SFTP！下一代文件传输利器 Croc 来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=1&sn=32e67afb406550e1ef6a6d9c75ac7689&chksm=e918c366de6f4a704487565617218264b15cd4b51a46fe7bc68766cc51505d35fc627ae41d7e&scene=21#wechat_redirect)

[比 ELK 更轻量的企业级日志平台后起之秀 Graylog！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=1&sn=3efb5f41a49765596919e4f74d39fca7&chksm=e918c32fde6f4a39e9f252ae80628e58490bdb9995f43ac51cf97d10863e579649d4d2447a60&scene=21#wechat_redirect)

[运维请务必收藏！Nginx 五大常见应用场景](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=1&sn=31082f7c17d04ff42002d988a30885e0&chksm=e918c0d7de6f49c107db26408a6199e7606e2ce746f5b949149b7f689eb2b086d318d99915b9&scene=21#wechat_redirect)

[CentOS 搭建 Vsftpd 服务，一次性成功，收藏了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=1&sn=74972358142775c0fee4c18b2692ad9e&chksm=e918c19cde6f488af62da32d41840a085df58647c4caf7feb46c5338c6c133613eca4ac391ea&scene=21#wechat_redirect)

[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)

[这 5 种常用运维监控工具都不会？你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=2&sn=f787338f71d7a43bd49159cd6ce00aa6&chksm=e918c219de6f4b0faea8357e166ac712621cc4abbb9264b087bcaa659a349cf3cbaaa05020b8&scene=21#wechat_redirect)

[Docker 数据管理介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=2&sn=a1612d83aec08936950cc5bed3dc96af&chksm=e918c366de6f4a706cb9502afcb7f1e73911f053f4e4dadd17ccea1abd0e616e115e51024590&scene=21#wechat_redirect)

[k8s 日志收集的那些套路](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=2&sn=f0b3649bf14efc4f85ca3914578caff8&chksm=e918c32fde6f4a39636f074405cd32c67cbb8d00c09940402d37c0eb14557c378bd679461b83&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
