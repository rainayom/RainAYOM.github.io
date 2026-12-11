---
title: "每天学一个 Linux 命令（35）：dos2unix"
author: "民工哥技术之路"
date: 2021-02-02
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=2&sn=fbb12b740d151d57aa46973162a0a288&chksm=e918bb47de6f32515bbbd56436c32d46f21807fc5a07964fedce5a89c71db50e91faec6fc37c#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（34）：wc](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=2&sn=88daf5a5ad4512bec90a1cbaff8f0e28&chksm=e918bb4bde6f325dc796ea3b371c0d42716bc868bed551a3e57b2c2d52b769719782f759a1be&scene=21#wechat_redirect)

## 命令简介

dos2unix 命令用于将纯文本文件从 DOS 或 Mac 格式转换为 Unix。DOS 下的文本文件是以 \r\n 作为换行符，而 Unix 下的文本文件是以 \n 作为换行符。

默认系统是没有安装这个命令，需要用户自行安装：

```
[root@centos7 ~]# dos2unix test.txt 
-bash: dos2unix: command not found
 
#CentOS/RHEL 安装
[root@centos7 ~]# yum install -y dos2unix

#Debian/Ubuntu 安装
[root@centos7 ~]# apt-get install dos2unix
```

## 语法格式

```
dos2unix [选项] [文件]
dos2unix [OPTION] [FILE]
```

## 选项说明

```
-k  #输出文件的日期不变
-q  #安静模式
-V  #查看版本
-c  #转换模式，模式有：ASCII, 7bit, ISO, Mac, 默认是：ASCII。
-o  #写入到源文件
-n  #写入到新文件
```

## 应用举例

最简单的用法

```
[root@centos7 ~]# dos2unix test.txt 
dos2unix: converting file test.txt to Unix format ...
```

一次转换多个文件（注：也可以加上 -o 参数，也可以不加，效果一样）

```
[root@centos7 ~]# dos2unix test.txt mingongge.file 
dos2unix: converting file test.txt to Unix format ...
dos2unix: converting file mingongge.file to Unix format ...
[root@centos7 ~]# dos2unix -o test.txt mingongge.file 
dos2unix: converting file test.txt to Unix format ...
dos2unix: converting file mingongge.file to Unix format ...
```

转换时保持源文件不变（默认是直接修改源文件），可以使用 -n 参数

```
[root@centos7 ~]# ll test.txt 
-rw-r--r-- 1 root root 140 Jan 16 11:32 test.txt
[root@centos7 ~]# dos2unix -n test.txt dos_test.txt
dos2unix: converting file test.txt to file dos_test.txt in Unix format ...
[root@centos7 ~]# ll test.txt 
-rw-r--r-- 1 root root 140 Jan 16 11:32 test.txt
[root@centos7 ~]# ll dos_test.txt 
-rw-r--r-- 1 root root 140 Jan 16 11:34 dos_test.txt
```

如果要保持文件时间戳不变，加上 -k 参数

```
[root@centos7 ~]# ll
total 21892
-rw-r--r--   1 root root      140 Jan 16 11:34 dos_test.txt
-rw-r--r--   1 root root        0 Jan 16 11:32 mingongge.file
drwxr-xr-x   3 root root      210 Jan 16 10:19 testdir
-rw-r--r--   1 root root      140 Jan 16 11:32 test.txt
[root@centos7 ~]# dos2unix dos_test.txt
dos2unix: converting file dos_test.txt to Unix format ...
[root@centos7 ~]# ll
total 21892
-rw-r--r--   1 root root      140 Jan 16 11:36 dos_test.txt
-rw-r--r--   1 root root        0 Jan 16 11:32 mingongge.file
drwxr-xr-x   3 root root      210 Jan 16 10:19 testdir
-rw-r--r--   1 root root      140 Jan 16 11:32 test.txt
#可以看出默认是改变了文件的时间戳信息

[root@centos7 ~]# dos2unix -k test.txt
dos2unix: converting file test.txt to Unix format ...
[root@centos7 ~]# dos2unix -k dos_test.txt mingongge.file
dos2unix: converting file dos_test.txt to Unix format ...
dos2unix: converting file mingongge.file to Unix format ...
[root@centos7 ~]# ll
total 21892
-rw-r--r--   1 root root      140 Jan 16 11:36 dos_test.txt
-rw-r--r--   1 root root        0 Jan 16 11:32 mingongge.file
drwxr-xr-x   3 root root      210 Jan 16 10:19 testdir
-rw-r--r--   1 root root      140 Jan 16 11:32 test.txt
```

[每天学一个 Linux 命令（32）：sort](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507510&idx=3&sn=3b39274ba3343222cc49279438dcb626&chksm=e918bb2ade6f323cf54e4f9f2c2abdfed89a8c7087a1c26b9cb6ba9d8d4330fb073b7a0c8467&scene=21#wechat_redirect)

[每天学一个 Linux 命令（33）：uniq](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507539&idx=2&sn=0de13605f89dcd8d8c647a85b0fc20f0&chksm=e918bb4fde6f325909cd676fd69e7665f3abae105269c78a53b6162be998086cbecd4475eb52&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[Bash 脚本进阶，经典用法及其案例](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=1&sn=f3bfe38e4b4bc67c241c403b1570bfc2&chksm=e918bb4bde6f325de74b34262fc1053ab2dc637fa71ea6e4e79a3925c6cd6a4a5e561b5504e4&scene=21#wechat_redirect)

[全球当下最厉害的 14 位程序员，说没听过简直离谱~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507529&idx=1&sn=37c31eaf1334e7d2698b6fd439ae342a&chksm=e918bb55de6f32437eed5c9ac9485de4849f635a893c3d8cb57fd42524302d8c52241d4269c9&scene=21#wechat_redirect)

[别瞎学了，这几门语言要被淘汰了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=1&sn=1aed3a84a4ea97ba1a478178dac2008c&chksm=e918b8e1de6f31f75c5c660e4dba9d9d4865b6a57005b4f38ee7ad830cbcbc668b8ed35d56b5&scene=21#wechat_redirect)

[CentOS搭建VPN服务，一次性成功，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=1&sn=f68b7e4b6c5af64694639749c5543bfb&chksm=e918b872de6f31648be2a6c7e3c9692f548e6f2d678cc881fc04595a501ee2214f507ee3960b&scene=21#wechat_redirect)

[每天学一个 Linux 命令（34）：wc](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=2&sn=88daf5a5ad4512bec90a1cbaff8f0e28&chksm=e918bb4bde6f325dc796ea3b371c0d42716bc868bed551a3e57b2c2d52b769719782f759a1be&scene=21#wechat_redirect)

[只知道HDFS和GFS？你其实并不懂分布式文件系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=2&sn=a44f747927adf54f88834b25340c688b&chksm=e918b8e1de6f31f70b8373c4d2ceaaf300c20416b50d869f80adf8f28af770b54df7e9439fb4&scene=21#wechat_redirect)

[Kubernetes生产环境最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=2&sn=5887ec3021ce80e44a4c62e2253560a8&chksm=e918b8a2de6f31b45a71be736919c2a99f4ed2f77b48c10c7482bada97198f9a35682962e683&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
