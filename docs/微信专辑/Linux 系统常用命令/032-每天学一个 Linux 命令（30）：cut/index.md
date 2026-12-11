---
title: "每天学一个 Linux 命令（30）：cut"
author: "民工哥技术之路"
date: 2021-01-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=3&sn=7105e1449e543ce40a977a16be153ffa&chksm=e918b8a2de6f31b4b20bd3b3a99114df1cd01c439f1141b27985af55f30c2a25cfe99253c3c5#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（29）：tail](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=3&sn=e57cb89d8d5b03dc6e7c5d6a1a44e52c&chksm=e918b872de6f3164fff81dd8526843e39bbacdc7a7dd7387af80bcfa8cb2b22881d5faeedada&scene=21#wechat_redirect)

## 命令简介

cut 将文件中行中内容按指定分隔符分割并输出。

cut命令还可以用于删除文件中指定行或段，然后打印输出更改后的内容。还可能用以拼接文件内容到一个新的文件中，功能和cat类似。

## 命令格式

```
cut [选项] [链接文件名]
cut [OPTION] [LINKNAME]
```

## 选项说明

```
-b #只显示行中指定（字节数）的内容
-c #只显示行中指定（字符数）的内容
-d #指定字段的分隔符，默认为“TAB”
-f #打印指定字段（列）的内容
-n #与“-b”选项连用，不分割多字节字符
-s #不打印不包含定界符的行的内容
--help     #打印帮助信息
--version  #打印版本信息
```

cut命令中指定字节或字符范围的说明如下：

```
N    #从1字节、字符或字段开始到第N个字节、字符或字段
N-  #从第N个字节、字符或字段到行的结尾
N-M  #从第N个字节、字符或字段到第M个字节，字符或字段
-M  #从第1个字节、字符或字段到第M个字节、字符或字段
注意：所有的范围取值需为整数，如：10,10-,10-20,-20。
```

## 应用举例

```
#打印指定字节数的内容
[root@centos7 testdir]# cat mingongge1.txt 
1111 11 111111 1 111 1 1 11
22222222222 222 2222 22 2 2 2
33333333333 333333 3333 333 33
444444444444 444 444444444
[root@centos7 testdir]# cut -b 3 mingongge1.txt
1
2
3
4

#截取指定字段内容
[root@centos7 testdir]# cat cuttest.txt 
1 2 3 4 5 6 8
9 8 7 6 5 4 3
2 1 9 8 7 6 5
#以空格为分隔，打印每一行的第一列
[root@centos7 testdir]# cut -f1 -d " " cuttest.txt 
1
9
2
#以空格为分隔，打印每一行的第一列和第三列
[root@centos7 testdir]# cut -f1,3 -d " " cuttest.txt 
1 3
9 7
2 9
#以空格为分隔，打印每一行的第三列到结尾
[root@centos7 testdir]# cut -f3- -d " " cuttest.txt 
3 4 5 6 8
7 6 5 4 3
9 8 7 6 5

#截取每一行第2-5个字符
[root@centos7 testdir]# cut -c 2-5 cuttest.txt 
 2 3
 8 7
 1 9
#截取每一行第一个到第五个字符
[root@centos7 testdir]# cut -c -5 cuttest.txt 
1 2 3
9 8 7
2 1 9
#截取每一行第五个到最后一个字符
[root@centos7 testdir]# cut -c 5- cuttest.txt 
3 4 5 6 8
7 6 5 4 3
9 8 7 6 5
```

指定分隔符截取内容的用法非常实用，工作中也经常使用。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[CentOS搭建VPN服务，一次性成功，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=1&sn=f68b7e4b6c5af64694639749c5543bfb&chksm=e918b872de6f31648be2a6c7e3c9692f548e6f2d678cc881fc04595a501ee2214f507ee3960b&scene=21#wechat_redirect)

[再见 CentOS! Rocky Linux 要来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=1&sn=489347be0754aef49eae8fb1a5c2c56c&chksm=e918b82fde6f31394fe86ac3240285fe0b4813e8db899c9e664daf0c5833aba57871c149126f&scene=21#wechat_redirect)

[马云消失后首次露面！神态似有疲惫](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=1&sn=57d4782f7cb5db85028dac0fdff21746&chksm=e918b9e6de6f30f0bdfc8ae24ae18c9144c39631176063c6c9fed2b2df418d6d0a5e272789d5&scene=21#wechat_redirect)

[大更新！微信 8.0 来啦](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=1&sn=f69a0c7c812b64e6f26b2aaa7ac90713&chksm=e918b9b6de6f30a0c793b6da2e039260ce5c213ba75c0a5915102ed6fd0afa317f890afdd1f4&scene=21#wechat_redirect)

[Flash 已死？莫慌！中国特供版来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=1&sn=5fe3c50a333f53ed560db9b1c0d8c38a&chksm=e918b925de6f303307ef37b660b1c4fbe9492526fd441a8684c83f849b69a71bee98965dc471&scene=21#wechat_redirect)

[小米经营十年的软件倒了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=1&sn=5b3f0fd865cc8bb62787d02b632d50f3&chksm=e918b900de6f3016fcf0c1f34a7d0176f4a8c835285f4dd33ba2744ec576966c53349958b4e9&scene=21#wechat_redirect)

[6 个JVM性能监控、调优工具使用详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=2&sn=d2cd1b6c6185408454dc26a82538036b&chksm=e918b872de6f31648907c8a88c2fb97f948ffbd425a1dcd40af09b8fee300352af4d3f5cd2f4&scene=21#wechat_redirect)

[配置 Linux 的时钟同步](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=2&sn=dcad7b3d72169b5f9ae8730acff854e3&chksm=e918b84ade6f315c299437c3baba4fc9e25294e7b4586432ace56e4c71487ceac273be9098d2&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
