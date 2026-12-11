---
title: "每天学一个 Linux 命令（37）：paste"
author: "民工哥技术之路"
date: 2021-02-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507573&idx=2&sn=d6a3759e41d39098f8eafe67c3564f54&chksm=e918bb69de6f327f69143c8faa3e00718cfe1d41ec96f1057eb1751a706cce4e1202941fede5#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（36）：diff](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507565&idx=2&sn=affa698d4eefe8be466eedd2ef2e0419&chksm=e918bb71de6f3267e7c378f1cef3b195e375e94e57f225f814229a1f265358810e90ed628e02&scene=21#wechat_redirect)

## 命令简介

paste 命令用于并排显示多个文件的相应行，将多个文件按列合并。

## 语法格式

```
paste [选项] [文件]
paste [OPTION] [FILE]
```

## 选项说明

```
-d  #指定分隔符来取代默认分隔符（TAB分隔符）
-s  #串列进行而非平行处理
--help  #显示帮助信息
--version  #显示版本信息
```

## 应用举例

并排显示两个文件的内容，

```
[root@centos7 testdir]# paste mingongge1.txt mingongge2.txt
1111 11 111111 1 111 1 1 11 head1
22222222222 222 2222 22 2 2 2 head2
33333333333 333333 3333 333 33 head3
444444444444 444 444444444 head4
1 
2 
3 
4 
```

paste 命令其他用法

```
[root@centos7 testdir]# paste mingongge1.txt 
1111 11 111111 1 111 1 1 11
22222222222 222 2222 22 2 2 2
33333333333 333333 3333 333 33
444444444444 444 444444444
1
2
3
4
 
#连接文件中的所有行
[root@centos7 testdir]# paste -s mingongge1.txt 
1111 11 111111 1 111 1 1 11 22222222222 222 2222 22 2 2 2 33333333333 333333 3333 333 33 444444444444 444 444444444 1 2 3 4
 
#使用指定分隔符连接所有行
[root@centos7 testdir]# paste -d, -s mingongge1.txt
1111 11 111111 1 111 1 1 11,22222222222 222 2222 22 2 2 2,33333333333 333333 3333 333 33,444444444444 444 444444444,1,2,3,4
[root@centos7 testdir]# paste -d[] -s mingongge1.txt
1111 11 111111 1 111 1 1 11[22222222222 222 2222 22 2 2 2]33333333333 333333 3333 333 33[444444444444 444 444444444]1[2]3[4
[root@centos7 testdir]# paste -d/ -s mingongge1.txt
1111 11 111111 1 111 1 1 11/22222222222 222 2222 22 2 2 2/33333333333 333333 3333 333 33/444444444444 444 444444444/1/2/3/4
 
#查看 paste 命令版本
[root@centos7 testdir]# paste --version
paste (GNU coreutils) 8.22
Copyright (C) 2013 Free Software Foundation, Inc.
License GPLv3+: GNU GPL version 3 or later <http://gnu.org/licenses/gpl.html>.
This is free software: you are free to change and redistribute it.
There is NO WARRANTY, to the extent permitted by law.

Written by David M. Ihnat and David MacKenzie.
```

paste 合并两个文件，或者添加行

```
[root@centos7 testdir]# cat mingongge1.txt
1111 11 111111 1 111 1 1 11
22222222222 222 2222 22 2 2 2
33333333333 333333 3333 333 33
444444444444 444 444444444
1
2
3
4
[root@centos7 testdir]# cat mingongge2.txt 
head1
head2
head3
head4
[root@centos7 testdir]# paste -d '\n' mingongge1.txt mingongge2.txt
1111 11 111111 1 111 1 1 11
head1
22222222222 222 2222 22 2 2 2
head2
33333333333 333333 3333 333 33
head3
444444444444 444 444444444
head4
1

2

3

4

[root@centos7 testdir]# paste -d '\r' mingongge1.txt mingongge2.txt
head111 111111 1 111 1 1 11
head2222222 222 2222 22 2 2 2
head3333333 333333 3333 333 33
head44444444 444 444444444
1
2
3
4
```

[每天学一个 Linux 命令（34）：wc](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=2&sn=88daf5a5ad4512bec90a1cbaff8f0e28&chksm=e918bb4bde6f325dc796ea3b371c0d42716bc868bed551a3e57b2c2d52b769719782f759a1be&scene=21#wechat_redirect)

[每天学一个 Linux 命令（35）：dos2unix](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=2&sn=fbb12b740d151d57aa46973162a0a288&chksm=e918bb47de6f32515bbbd56436c32d46f21807fc5a07964fedce5a89c71db50e91faec6fc37c&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

[每天学一个 Linux 命令（36）：diff](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507565&idx=2&sn=affa698d4eefe8be466eedd2ef2e0419&chksm=e918bb71de6f3267e7c378f1cef3b195e375e94e57f225f814229a1f265358810e90ed628e02&scene=21#wechat_redirect)

[Bash 脚本进阶，经典用法及其案例](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=1&sn=f3bfe38e4b4bc67c241c403b1570bfc2&chksm=e918bb4bde6f325de74b34262fc1053ab2dc637fa71ea6e4e79a3925c6cd6a4a5e561b5504e4&scene=21#wechat_redirect)

[全球当下最厉害的 14 位程序员，说没听过简直离谱~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507529&idx=1&sn=37c31eaf1334e7d2698b6fd439ae342a&chksm=e918bb55de6f32437eed5c9ac9485de4849f635a893c3d8cb57fd42524302d8c52241d4269c9&scene=21#wechat_redirect)

[收藏！17 张程序员专属壁纸（使用频率很高）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507510&idx=2&sn=d3461ad318a3615512f0c294d09440e6&chksm=e918bb2ade6f323cb4938a93e4af11052bf2211ba5cc057c32e1006533595fa166c9ca28dbf5&scene=21#wechat_redirect)

[别瞎学了，这几门语言要被淘汰了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=1&sn=1aed3a84a4ea97ba1a478178dac2008c&chksm=e918b8e1de6f31f75c5c660e4dba9d9d4865b6a57005b4f38ee7ad830cbcbc668b8ed35d56b5&scene=21#wechat_redirect)

[只知道HDFS和GFS？你其实并不懂分布式文件系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=2&sn=a44f747927adf54f88834b25340c688b&chksm=e918b8e1de6f31f70b8373c4d2ceaaf300c20416b50d869f80adf8f28af770b54df7e9439fb4&scene=21#wechat_redirect)

[Kubernetes生产环境最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=2&sn=5887ec3021ce80e44a4c62e2253560a8&chksm=e918b8a2de6f31b45a71be736919c2a99f4ed2f77b48c10c7482bada97198f9a35682962e683&scene=21#wechat_redirect)

[CentOS搭建VPN服务，一次性成功，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=1&sn=f68b7e4b6c5af64694639749c5543bfb&chksm=e918b872de6f31648be2a6c7e3c9692f548e6f2d678cc881fc04595a501ee2214f507ee3960b&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
