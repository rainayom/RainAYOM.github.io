---
title: "每天学一个 Linux 命令（31）：md5sum"
author: "民工哥技术之路"
date: 2021-01-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=3&sn=85dcf9cf13296b4b1ab976833f018559&chksm=e918b8e1de6f31f7253ff94508b89022742872b3715b370d55f74cce0fdf3f664cea2d2419b2#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（30）：cut](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=3&sn=7105e1449e543ce40a977a16be153ffa&chksm=e918b8a2de6f31b4b20bd3b3a99114df1cd01c439f1141b27985af55f30c2a25cfe99253c3c5&scene=21#wechat_redirect)

## 命令简介

md5sum 用于计算和校验文件的MD5值。

md5sum 常常被用来验证网络文件传输的完整性，防止文件被人篡改。在日常工作当中，我们可以用来监控系统中的重要文件是否被篡改。

还可以使用使用 md5sum 生成文件或用户的密码。

## 语法格式

```
md5sum [选项] [文件]
```

## 选项说明

```
-b #使用二进制模式对文件进行读取
-t #把输入的文件看作是文本文件
-c #从指定文件中读取MD5校验值，并进行校验
--status  #校验成功时不输出任何信息
-w  #当校验不正确时输出警告信息
```

## 应用举例

生成密码或随机数值

```
[root@centos7 ~]# date | md5sum
1b1f0ba711e7d4931c23fbbd2b328e40  -
```

检查一个文件的 md5 值

```
[root@centos7 testdir]# md5sum mingongge1.txt
c5cab5a45a72380ce456a4370bf40348  mingongge1.txt
```

检查一个文件是否被更改

```
#提取文件原md5值
[root@centos7 testdir]# md5sum mingongge1.txt >./mingongge.txt.md5
[root@centos7 testdir]# cat mingongge.txt.md5
c5cab5a45a72380ce456a4370bf40348  mingongge1.txt

#写入内容
[root@centos7 testdir]# cat >> mingongge1.txt << EOF
> 1
> 2
> 3
> 4
> EOF
[root@centos7 testdir]# md5sum mingongge1.txt -c mingongge.txt.md5
mingongge1.txt: FAILED
md5sum: WARNING: 1 computed checksum did NOT match
```

[每天学一个 Linux 命令（28）：ln](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=3&sn=b678598cf12ead6196b43d29f0a14094&chksm=e918b84ade6f315ccb1f2be94bd90fa06cab84765c5e6ada4f367d7dc630f741253e6751dd86&scene=21#wechat_redirect)

[每天学一个 Linux 命令（29）：tail](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=3&sn=e57cb89d8d5b03dc6e7c5d6a1a44e52c&chksm=e918b872de6f3164fff81dd8526843e39bbacdc7a7dd7387af80bcfa8cb2b22881d5faeedada&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见 CentOS! Rocky Linux 要来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=1&sn=489347be0754aef49eae8fb1a5c2c56c&chksm=e918b82fde6f31394fe86ac3240285fe0b4813e8db899c9e664daf0c5833aba57871c149126f&scene=21#wechat_redirect)

[马云消失后首次露面！神态似有疲惫。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=1&sn=57d4782f7cb5db85028dac0fdff21746&chksm=e918b9e6de6f30f0bdfc8ae24ae18c9144c39631176063c6c9fed2b2df418d6d0a5e272789d5&scene=21#wechat_redirect)

[大更新！微信 8.0 来啦](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=1&sn=f69a0c7c812b64e6f26b2aaa7ac90713&chksm=e918b9b6de6f30a0c793b6da2e039260ce5c213ba75c0a5915102ed6fd0afa317f890afdd1f4&scene=21#wechat_redirect)

[Flash 已死？莫慌！中国特供版来了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=1&sn=5fe3c50a333f53ed560db9b1c0d8c38a&chksm=e918b925de6f303307ef37b660b1c4fbe9492526fd441a8684c83f849b69a71bee98965dc471&scene=21#wechat_redirect)

[Kubernetes生产环境最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=2&sn=5887ec3021ce80e44a4c62e2253560a8&chksm=e918b8a2de6f31b45a71be736919c2a99f4ed2f77b48c10c7482bada97198f9a35682962e683&scene=21#wechat_redirect)

[6 个JVM性能监控、调优工具使用详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=2&sn=d2cd1b6c6185408454dc26a82538036b&chksm=e918b872de6f31648907c8a88c2fb97f948ffbd425a1dcd40af09b8fee300352af4d3f5cd2f4&scene=21#wechat_redirect)

[配置 Linux 的时钟同步](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=2&sn=dcad7b3d72169b5f9ae8730acff854e3&chksm=e918b84ade6f315c299437c3baba4fc9e25294e7b4586432ace56e4c71487ceac273be9098d2&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
