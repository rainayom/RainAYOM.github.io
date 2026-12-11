---
title: "每天学一个 Linux 命令（52）：whereis"
author: "民工哥技术之路"
date: 2021-03-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=3&sn=fde531c9916a6d54f79bf5384cb7f828&chksm=e918c19cde6f488a8236cc465d8d1518d4f0ef86e848e8d4660c45e3a35fdf3cc04955cd29be#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（51）：which](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=4&sn=3cd884e1fc8e9c9942f4439bfe1f73c1&chksm=e918c104de6f48129c780cdd825bf8db43af3b47c08c1d3c5eb6f810332baec3e50a2e3ef656&scene=21#wechat_redirect)

## 命令简介

whereis 命令查找二进制程序、代码等相关文件路径。

但是，和 find 相比，whereis 查找的速度非常快，因为，Linux 会将系统里的所有文件统一记录在一个数据库文件中，当用户使用 whereis 命令时，它就会直接从这个数据库文件中去查找。而find命令则是遍历硬盘来进行查找，故而效率比不上 whereis 命令。

## 语法格式

```
whereis [ OPTIONS ] file name...
```

## 选项说明

```
-b  #只查找二进制文件
-B<目录>  #只在指定的目录下查找二进制文件
-f  #不显示文件名前的路径名称
-m  #只查找说明文件
-M<目录>  #只在指定的目录下查找说明文件
-s  #只查找原始代码文件
-S<目录>  #只在指定的目录下查找原始代码文件
-u  #查找不包含指定类型的文件
```

## 应用举例

```
#将相关的所有文件都查找出来
[root@centos7 ~]# whereis ifconfig
ifconfig: /usr/sbin/ifconfig /usr/share/man/man8/ifconfig.8.gz
[root@centos7 ~]# whereis top
top: /usr/bin/top /usr/share/man/man1/top.1.gz

#只将二进制文件查找出来
[root@centos7 ~]# whereis -b ifconfig
ifconfig: /usr/sbin/ifconfig
[root@centos7 ~]# whereis -b top
top: /usr/bin/top
```

相关的查找命令find请参考：[每天学一个 Linux 命令（20）：find](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=3&sn=c08337c2474c7878f00e478cda4d0224&chksm=e918be77de6f37613ba2f94e7fe248d73b9cb0a7b6ea09002f976b1eec06ddc7cda41c7156fd&scene=21#wechat_redirect)

[每天学一个 Linux 命令（49）：free](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=3&sn=855e5925882fc4137ea590f645a68f47&chksm=e918c6d5de6f4fc36587250265dcbc5901c25145483021c28ebf3bc980a24188387b8d0452e3&scene=21#wechat_redirect)

[每天学一个 Linux 命令（50）：date](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508950&idx=3&sn=9a8591bec9aaee94680b00aa8797d7ff&chksm=e918c6cade6f4fdc2c87267ae79cea42e7c020b7cb667168e6567da7a119ab3ed1268ba6af67&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)

[退了一笔钱！！！赚了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=1&sn=aa9b82c6db00ed8885637db3cf628205&chksm=e918c6d5de6f4fc3b4d1ddf7f1c0badba84696460fe688b4e0198acf7565ac6e9c1b3d0144b6&scene=21#wechat_redirect)

[一款好用到爆的工具！网友们直呼 666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=1&sn=e653bf939e05f19ef1e11318fed81f9e&chksm=e918c647de6f4f51609a5e03033c77b1312f971d0598dab99bcd99bddf56447d57fe85f17ed4&scene=21#wechat_redirect)

[记住！看小电影前一定要检查一下域名是不是 HTTPS 的，不然....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=1&sn=5c159fbde47dba6e6b117523ce9402f2&chksm=e918c65ade6f4f4cdde0992c71bdb0e03d933956fd1727b00617397e96a696cf91f970191ba9&scene=21#wechat_redirect)

[再见了，MySQL！性能被 MariaDB 吊打..](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=1&sn=a831ad8a8d676fddd11cbb8f1779da03&chksm=e918c7f3de6f4ee5b1bb3dee36a72932e688c2099c2899b17eb28a2e28a1ea26cd76f5a92aa2&scene=21#wechat_redirect)

[谁动了我的主机？之活用history命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=2&sn=3ad1e7174d633b6082c6357961b98f9d&chksm=e918c104de6f48128066a8ef54d2e2a276d349396d7c48ec1f86c330ab3e592bde2ab6ea1429&scene=21#wechat_redirect)

[超详细！Codis 入门与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508950&idx=2&sn=3175ace2d9f6d934129a864dd885a40c&chksm=e918c6cade6f4fdcb5aa896e3a80e96e817ea8c1f4be8a8187174733e6f271d0053716ab13ea&scene=21#wechat_redirect)

[速度快，性能好！压缩神器 zstd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=2&sn=5793e1cbf0cbe106e497e3dd358e3d99&chksm=e918c647de6f4f5109a2140531a948afed5881ba523563a13ec1293738eb4e9cc3e98709a334&scene=21#wechat_redirect)

[Redis 性能测试工具介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=2&sn=82eef6b17ab3f10f1da48be91807534b&chksm=e918c65ade6f4f4c75a1a4a14d8f2b10e901b8e641c1b543e24c902b8a874beca8fb832149e5&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
