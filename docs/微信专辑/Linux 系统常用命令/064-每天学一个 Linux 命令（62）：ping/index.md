---
title: "每天学一个 Linux 命令（62）：ping"
author: "民工哥技术之路"
date: 2021-03-13
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=3&sn=8bea2e527f794ddd414d7cd16ae7c886&chksm=e918c219de6f4b0f36e8e28f5b0a3c47b00d3eb5723efbfe7dbcdf880914a47f5ec3ea9366d5#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（61）：wget](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509649&idx=3&sn=94df026d2b2477d5dd16777072bf2c9c&chksm=e918c38dde6f4a9bef98d19c508c82dd683318ba8debad7b07209f634aa97ecb1abdd724aa9c&scene=21#wechat_redirect)

## 命令简介

ping 命令用于测试主机之间网络的连通性。

ping 是一种向网络上的另一台计算机发送网络数据并从其接收网络数据的简单方法。它通常用于测试与另一个系统是否可以通过网络访问，如果可以，则需要花费多少时间来交换该数据。

## 语法格式

```
ping [options] destination
ping -6 [options] destination
```

## 选项说明

```
-c<完成次数>  #指定要求回应的次数
-f  #最大极限检测
-i<间隔秒数>  #指定收发信息的间隔时间
-n  #只输出数值
-p<范本样式>  #设置填满数据包的范本样式
-q  #不输出执行过程信息，开头和结尾的相关信息除外
-r  #忽略普通的 Routing Table，直接将数据包送到远端主机上
-R  #记录路由过程
-s<数据包大小>  #设置数据包的大小
-t<存活数值>   #设置存活数值TTL的大小
-v   #详细输出执行过程信息
```

## 应用举例

常见举例

```
[root@centos7 ~]# ping www.baidu.com
PING www.a.shifen.com (36.152.44.95) 56(84) bytes of data.
64 bytes from 36.152.44.95 (36.152.44.95): icmp_seq=1 ttl=56 time=10.5 ms
64 bytes from 36.152.44.95 (36.152.44.95): icmp_seq=2 ttl=56 time=11.8 ms
64 bytes from 36.152.44.95 (36.152.44.95): icmp_seq=3 ttl=56 time=10.7 ms
^C
--- www.a.shifen.com ping statistics ---
7 packets transmitted, 7 received, 0% packet loss, time 6095ms
rtt min/avg/max/mdev = 10.588/11.512/12.007/0.546 ms

[root@centos7 ~]# ping -n www.baidu.com
PING www.a.shifen.com (36.152.44.96) 56(84) bytes of data.
64 bytes from 36.152.44.96: icmp_seq=1 ttl=56 time=13.6 ms
64 bytes from 36.152.44.96: icmp_seq=2 ttl=56 time=14.0 ms
^C
--- www.a.shifen.com ping statistics ---
6 packets transmitted, 6 received, 0% packet loss, time 5032ms
rtt min/avg/max/mdev = 13.616/14.373/14.933/0.442 ms
```

只进行2次Ping操作

```
[root@centos7 ~]# ping -c 2 www.baidu.com
PING www.a.shifen.com (36.152.44.96) 56(84) bytes of data.
64 bytes from 36.152.44.96 (36.152.44.96): icmp_seq=1 ttl=56 time=14.0 ms
64 bytes from 36.152.44.96 (36.152.44.96): icmp_seq=2 ttl=56 time=14.4 ms

--- www.a.shifen.com ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1013ms
rtt min/avg/max/mdev = 14.086/14.257/14.428/0.171 ms
```

极限 PING 测试

```
[root@centos7 ~]# ping -c 10 -f www.baidu.com
PING www.a.shifen.com (36.152.44.96) 56(84) bytes of data.
  
--- www.a.shifen.com ping statistics ---
10 packets transmitted, 10 received, 0% packet loss, time 110ms
rtt min/avg/max/mdev = 13.368/13.587/13.871/0.142 ms, pipe 2, ipg/ewma 12.279/13.609 ms
```

[每天学一个 Linux 命令（58）：telnet](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=3&sn=c0512e0c6fb4112b9808f6409611d67b&chksm=e918c32fde6f4a398a87e4dbc5705e219690b7680ee60d50139e782d76731d4aabc276fd8d76&scene=21#wechat_redirect)

[每天学一个 Linux 命令（59）：ssh](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=3&sn=27d1721b4a22a6c2e47b5f8c3a818a4f&chksm=e918c366de6f4a7066a6493f7ffa8d5b23eda002df16a222ebda4bac35c574501eaaea45d3d3&scene=21#wechat_redirect)

[每天学一个 Linux 命令（60）：scp](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509649&idx=2&sn=2266791f1e5ae714ccbeb468ddefbe77&chksm=e918c38dde6f4a9b22b2ad556367cb6731dcd7898fae00c8b3dda70a85ac38bedc7c299df033&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

[每天学一个 Linux 命令（60）：scp](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509649&idx=2&sn=2266791f1e5ae714ccbeb468ddefbe77&chksm=e918c38dde6f4a9b22b2ad556367cb6731dcd7898fae00c8b3dda70a85ac38bedc7c299df033&scene=21#wechat_redirect)

[再见 FTP/SFTP！下一代文件传输利器 Croc 来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=1&sn=32e67afb406550e1ef6a6d9c75ac7689&chksm=e918c366de6f4a704487565617218264b15cd4b51a46fe7bc68766cc51505d35fc627ae41d7e&scene=21#wechat_redirect)

[比 ELK 更轻量的企业级日志平台后起之秀 Graylog！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=1&sn=3efb5f41a49765596919e4f74d39fca7&chksm=e918c32fde6f4a39e9f252ae80628e58490bdb9995f43ac51cf97d10863e579649d4d2447a60&scene=21#wechat_redirect)

[运维请务必收藏！Nginx 五大常见应用场景](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=1&sn=31082f7c17d04ff42002d988a30885e0&chksm=e918c0d7de6f49c107db26408a6199e7606e2ce746f5b949149b7f689eb2b086d318d99915b9&scene=21#wechat_redirect)

[华为：鸿蒙绝不是安卓换皮！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=1&sn=481e462aee375c0322ca073a5d497b44&chksm=e918c07cde6f496ab2f46abdd84307d82f277671b32c8314d17ac5b34189a992eed76c0e1360&scene=21#wechat_redirect)

[CentOS 搭建 Vsftpd 服务，一次性成功，收藏了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=1&sn=74972358142775c0fee4c18b2692ad9e&chksm=e918c19cde6f488af62da32d41840a085df58647c4caf7feb46c5338c6c133613eca4ac391ea&scene=21#wechat_redirect)

[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)

[k8s 日志收集的那些套路](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=2&sn=f0b3649bf14efc4f85ca3914578caff8&chksm=e918c32fde6f4a39636f074405cd32c67cbb8d00c09940402d37c0eb14557c378bd679461b83&scene=21#wechat_redirect)

[Systemd 进程管理工具实战教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=2&sn=865a3d6098eb8b1a0bf8866c2aa6b79f&chksm=e918c0d7de6f49c1459fbfcef5599d3f27681fe9d61b52786b885aced0f160d1afad9cb15b9d&scene=21#wechat_redirect)

![](assets/img_005.png)

![](assets/img_006.gif)
