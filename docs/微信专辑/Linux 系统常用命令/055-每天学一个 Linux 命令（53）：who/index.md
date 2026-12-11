---
title: "每天学一个 Linux 命令（53）：who"
author: "民工哥技术之路"
date: 2021-03-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509225&idx=3&sn=47f683895936860348d2dd54c81436d8&chksm=e918c1f5de6f48e3ee3e3602e7c5d6b50cfe285b7e2c5598573c30ad8c82d21ddc1d7381cc87#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

**昨日推荐：**[每天学一个 Linux 命令（52）：whereis](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=3&sn=fde531c9916a6d54f79bf5384cb7f828&chksm=e918c19cde6f488a8236cc465d8d1518d4f0ef86e848e8d4660c45e3a35fdf3cc04955cd29be&scene=21#wechat_redirect)

## 命令简介

who 命令用于显示目前登录系统的用户信息。

who 命令用于显示当前系统登录的所有用户的信息，可以查看目前有那些用户登录到系统等信息。单独执行 who 命令时可以打印出登录的帐号，用户所使用的终端，登录时间以及从何处登录或正在使用哪些显示器等信息。

## 语法格式

```
who [ OPTION ]... [ FILE ] [ am i ]
```

## 选项说明

```
-a  #与使用选项-b -d --login -p -r -t -T -u相同。
-b  #显示上次系统引导的时间
-d  #显示无效进程
-H  #显示各栏位的标题信息列
-i  #显示闲置时间
-m  #此参数和指定"am i"字符串相同
-q  #只显示登入系统的帐号名称和总人数
-w  #显示用户的信息状态栏
--help  #打印在线帮助
--version  #显示版本信息
```

## 应用举例

```
[root@centos7 ~]# who
root     pts/0        2021-01-17 08:26 (192.168.1.93)
root     pts/1        2021-01-17 08:32 (192.168.1.93)
[root@centos7 ~]# who -b
         system boot  2021-01-14 05:41
[root@centos7 ~]# who -d
[root@centos7 ~]# who -m
root     pts/1        2021-01-17 08:32 (192.168.1.93)
[root@centos7 ~]# who -q
root root
# users=2
[root@centos7 ~]# who -aH
NAME       LINE         TIME             IDLE          PID COMMENT  EXIT
           system boot  2021-01-14 05:41
LOGIN      tty1         2021-01-14 05:42               630 id=tty1
           run-level 3  2021-01-14 05:42
root     + pts/0        2021-01-17 08:26 00:06       28432 (192.168.1.93)
root     + pts/1        2021-01-17 08:32   .         28737 (192.168.1.93)
```

[每天学一个 Linux 命令（50）：date](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508950&idx=3&sn=9a8591bec9aaee94680b00aa8797d7ff&chksm=e918c6cade6f4fdc2c87267ae79cea42e7c020b7cb667168e6567da7a119ab3ed1268ba6af67&scene=21#wechat_redirect)

[每天学一个 Linux 命令（51）：which](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=4&sn=3cd884e1fc8e9c9942f4439bfe1f73c1&chksm=e918c104de6f48129c780cdd825bf8db43af3b47c08c1d3c5eb6f810332baec3e50a2e3ef656&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[CentOS 搭建 Vsftpd 服务，一次性成功，收藏了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=1&sn=74972358142775c0fee4c18b2692ad9e&chksm=e918c19cde6f488af62da32d41840a085df58647c4caf7feb46c5338c6c133613eca4ac391ea&scene=21#wechat_redirect)

[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)

[退了一笔钱！！！赚了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=1&sn=aa9b82c6db00ed8885637db3cf628205&chksm=e918c6d5de6f4fc3b4d1ddf7f1c0badba84696460fe688b4e0198acf7565ac6e9c1b3d0144b6&scene=21#wechat_redirect)

[一款好用到爆的工具！网友们直呼 666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=1&sn=e653bf939e05f19ef1e11318fed81f9e&chksm=e918c647de6f4f51609a5e03033c77b1312f971d0598dab99bcd99bddf56447d57fe85f17ed4&scene=21#wechat_redirect)

[记住看小电影前一定要检查一下域名是不是 HTTPS 的，不然....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=1&sn=5c159fbde47dba6e6b117523ce9402f2&chksm=e918c65ade6f4f4cdde0992c71bdb0e03d933956fd1727b00617397e96a696cf91f970191ba9&scene=21#wechat_redirect)

[再见了，MySQL！性能被 MariaDB 吊打..](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=1&sn=a831ad8a8d676fddd11cbb8f1779da03&chksm=e918c7f3de6f4ee5b1bb3dee36a72932e688c2099c2899b17eb28a2e28a1ea26cd76f5a92aa2&scene=21#wechat_redirect)

[超详细！k8s 面试题总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=2&sn=7a1541742111f5faee1716aac58bbf28&chksm=e918c19cde6f488a1e67f9a83ced62449027412e90ab349027e458c9a68c15dfdadb2843db63&scene=21#wechat_redirect)

[谁动了我的主机？之活用history命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=2&sn=3ad1e7174d633b6082c6357961b98f9d&chksm=e918c104de6f48128066a8ef54d2e2a276d349396d7c48ec1f86c330ab3e592bde2ab6ea1429&scene=21#wechat_redirect)

[超详细！Codis 入门与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508950&idx=2&sn=3175ace2d9f6d934129a864dd885a40c&chksm=e918c6cade6f4fdcb5aa896e3a80e96e817ea8c1f4be8a8187174733e6f271d0053716ab13ea&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
