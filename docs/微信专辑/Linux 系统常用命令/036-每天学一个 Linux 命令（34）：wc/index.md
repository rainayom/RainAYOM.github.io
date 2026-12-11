---
title: "每天学一个 Linux 命令（34）：wc"
author: "民工哥技术之路"
date: 2021-02-01
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=2&sn=88daf5a5ad4512bec90a1cbaff8f0e28&chksm=e918bb4bde6f325dc796ea3b371c0d42716bc868bed551a3e57b2c2d52b769719782f759a1be#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

## 命令简介

wc 命令用来统计文件中的行数、单词数或字节数，然后将结果输出在终端上。我们可以使用 wc 命令来计算文件的Byte数、字数或是列数。

## 语法格式

```
wc [选项] [文件]
wc [OPTION] [FILE]
```

## 选项说明

```
-c #统计字节数
-l #统计行数
-m #统计字符数
-w #统计字数
-L #显示最长行的长度
-help     #显示帮助信息
--version #显示版本信息
```

## 应用举例

查看文件的字节数、字数、行数

```
[root@centos7 ~]# wc test.txt 
  6  34 140 test.txt
[root@centos7 ~]# wc mingongge.file 
0 0 0 mingongge.file
[root@centos7 ~]# wc -L test.txt 
29 test.txt
[root@centos7 ~]# wc -m test.txt 
140 test.txt
[root@centos7 ~]# wc -l test.txt 
6 test.txt
[root@centos7 ~]# wc -c test.txt 
140 test.txt
```

统计当前目录下的所有文件行数及总计行数

```
[root@centos7 ~]# wc -l *
      48 anaconda-ks.cfg
wc: goinception: Is a directory
       0 goinception
   45222 goInception-linux-amd64-v1.2.3.tar.gz
wc: httpd-2.4.46: Is a directory
       0 httpd-2.4.46
   36246 httpd-2.4.46.tar.gz
       0 mingongge.file
wc: testdir: Is a directory
       0 testdir
       6 test.txt
   81522 total
```

配合命令输出结果来统计

```
[root@centos7 ~]# ls -l |wc -l
9
[root@centos7 ~]# ls -l
total 21888
-rw-------.  1 root root     1320 Aug 20 10:39 anaconda-ks.cfg
drwxr-xr-x   3 root root       39 Aug 30 03:48 goinception
-rw-r--r--   1 root root 13034487 Aug 30 03:42 goInception-linux-amd64-v1.2.3.tar.gz
drwxr-sr-x  11 root   40     4096 Dec 24 22:35 httpd-2.4.46
-rw-r--r--   1 root root  9363314 Aug  5 07:32 httpd-2.4.46.tar.gz
-rw-r--r--   1 root root        0 Jan  2 08:43 mingongge.file
drwxr-xr-x   3 root root      210 Jan 16 10:19 testdir
-rw-r--r--   1 root root      140 Jan 16 10:30 test.txt
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[全球当下最厉害的 14 位程序员，说没听过简直离谱~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507529&idx=1&sn=37c31eaf1334e7d2698b6fd439ae342a&chksm=e918bb55de6f32437eed5c9ac9485de4849f635a893c3d8cb57fd42524302d8c52241d4269c9&scene=21#wechat_redirect)

[别瞎学了，这几门语言要被淘汰了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=1&sn=1aed3a84a4ea97ba1a478178dac2008c&chksm=e918b8e1de6f31f75c5c660e4dba9d9d4865b6a57005b4f38ee7ad830cbcbc668b8ed35d56b5&scene=21#wechat_redirect)

[CentOS搭建VPN服务，一次性成功，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=1&sn=f68b7e4b6c5af64694639749c5543bfb&chksm=e918b872de6f31648be2a6c7e3c9692f548e6f2d678cc881fc04595a501ee2214f507ee3960b&scene=21#wechat_redirect)

[配置 Linux 的时钟同步](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=2&sn=dcad7b3d72169b5f9ae8730acff854e3&chksm=e918b84ade6f315c299437c3baba4fc9e25294e7b4586432ace56e4c71487ceac273be9098d2&scene=21#wechat_redirect)

[每天学一个 Linux 命令（33）：uniq](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507539&idx=2&sn=0de13605f89dcd8d8c647a85b0fc20f0&chksm=e918bb4fde6f325909cd676fd69e7665f3abae105269c78a53b6162be998086cbecd4475eb52&scene=21#wechat_redirect)

[收藏！17 张程序员专属壁纸（使用频率很高）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507510&idx=2&sn=d3461ad318a3615512f0c294d09440e6&chksm=e918bb2ade6f323cb4938a93e4af11052bf2211ba5cc057c32e1006533595fa166c9ca28dbf5&scene=21#wechat_redirect)

[只知道HDFS和GFS？你其实并不懂分布式文件系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=2&sn=a44f747927adf54f88834b25340c688b&chksm=e918b8e1de6f31f70b8373c4d2ceaaf300c20416b50d869f80adf8f28af770b54df7e9439fb4&scene=21#wechat_redirect)

[Kubernetes生产环境最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=2&sn=5887ec3021ce80e44a4c62e2253560a8&chksm=e918b8a2de6f31b45a71be736919c2a99f4ed2f77b48c10c7482bada97198f9a35682962e683&scene=21#wechat_redirect)

[6 个JVM性能监控、调优工具使用详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=2&sn=d2cd1b6c6185408454dc26a82538036b&chksm=e918b872de6f31648907c8a88c2fb97f948ffbd425a1dcd40af09b8fee300352af4d3f5cd2f4&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
