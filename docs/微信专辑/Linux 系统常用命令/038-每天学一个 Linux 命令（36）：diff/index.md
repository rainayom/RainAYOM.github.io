---
title: "每天学一个 Linux 命令（36）：diff"
author: "民工哥技术之路"
date: 2021-02-03
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507565&idx=2&sn=affa698d4eefe8be466eedd2ef2e0419&chksm=e918bb71de6f3267e7c378f1cef3b195e375e94e57f225f814229a1f265358810e90ed628e02#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（35）：dos2unix](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=2&sn=fbb12b740d151d57aa46973162a0a288&chksm=e918bb47de6f32515bbbd56436c32d46f21807fc5a07964fedce5a89c71db50e91faec6fc37c&scene=21#wechat_redirect)

## 命令简介

diff 命令用于查找、分析两个文件中不同的行，并打印输出在屏幕上。

diff 命令是以逐行的方式，比较文本文件的不同之处。如果是对指定的目录进行比较，就是比较该指定目录下的同名文件，不会对该目录的子目录下的文件进行比较操作。

diff 命令最基础的用途就是用来比较指定的两个文件的不同。

## 语法格式

```
diff [选项] [文件]
diff [OPTION] [FILE]
```

## 选项说明

```
-<行数>  #指定要显示的行数，必须与-c或-u参数一并使用
-a  #逐行比较文件
-b  #不对空格进行比较
-B  #不对空行进行比较
-c  #显示全部内容，并标出不同之处
-C<行数>  #与执行“-c-<行数>”指令相同
-d  #以小的单位来做比较
-H  #加速比较大文件
-n  #将比较结果以RCS的格式显示
-q  #只需显示有无差异，不需要显示其它信息
-r  #对子目录的文件进行比较
-s  #如果两个文件没有差异，也给出相关的信息
-S  #比较两个目录时，从指定的文件开始执行比较动作
-u  #以合并的方式来显示文件内容的不同
-v  #显示版本信息
-w  #忽略所有空格字符
-y  #以并列的方式显示两个文件的差异之处
--help  #显示帮助
```

## 应用举例

比较两个文件的不同之处

```
[root@centos7 testdir]# diff mingongge1.txt mingongge2.txt
1,8c1,4
< 1111 11 111111 1 111 1 1 11
< 22222222222 222 2222 22 2 2 2
< 33333333333 333333 3333 333 33
< 444444444444 444 444444444
< 1
< 2
< 3
< 4
---
> head1
> head2
> head3
> head4

#a表示添加，c表示更改，d表示删除 
#以<开头的行是第一个文件中的行
#以>开头的行是第二个文件中的行
```

```
[root@centos7 testdir]# diff -c mingongge1.txt mingongge2.txt
*** mingongge1.txt 2021-01-16 09:55:49.489792550 -0500
--- mingongge2.txt 2021-01-16 03:36:24.645284332 -0500
***************
*** 1,8 ****
! 1111 11 111111 1 111 1 1 11
! 22222222222 222 2222 22 2 2 2
! 33333333333 333333 3333 333 33
! 444444444444 444 444444444
! 1
! 2
! 3
! 4
--- 1,4 ----
! head1
! head2
! head3
! head4
```

diff 比对字符含义

```
! #表示此行是一个或多个需要更改的行的一部分
+ #表示第二个文件中需要添加到第一个文件中的一行
- #表示第一个文件中需要删除的一行
```

```
[root@centos7 testdir]# diff -c cuttest.txt cest.txt
*** cuttest.txt 2021-01-16 12:12:15.844549487 -0500
--- cest.txt 2021-01-16 12:15:08.775042428 -0500
***************
*** 1,6 ****
--- 1,7 ----
  aaaaabbbbbbbb
  cccccccccccccccccccc
  ddddddddddd
+ 1111111111111111111111111111111111111111 
  fffffffffffffffffff
  ggggggggggggggggg
  wwwwwwwwwwwwwwww
#合并的方式来进行比较
[root@centos7 testdir]# diff -u cuttest.txt cest.txt
--- cuttest.txt 2021-01-16 12:12:15.844549487 -0500
+++ cest.txt 2021-01-16 12:15:08.775042428 -0500
@@ -1,6 +1,7 @@
 aaaaabbbbbbbb
 cccccccccccccccccccc
 ddddddddddd
+1111111111111111111111111111111111111111 
 fffffffffffffffffff
 ggggggggggggggggg
 wwwwwwwwwwwwwwww
```

[每天学一个 Linux 命令（33）：uniq](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507539&idx=2&sn=0de13605f89dcd8d8c647a85b0fc20f0&chksm=e918bb4fde6f325909cd676fd69e7665f3abae105269c78a53b6162be998086cbecd4475eb52&scene=21#wechat_redirect)

[每天学一个 Linux 命令（34）：wc](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=2&sn=88daf5a5ad4512bec90a1cbaff8f0e28&chksm=e918bb4bde6f325dc796ea3b371c0d42716bc868bed551a3e57b2c2d52b769719782f759a1be&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

[Bash 脚本进阶，经典用法及其案例](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=1&sn=f3bfe38e4b4bc67c241c403b1570bfc2&chksm=e918bb4bde6f325de74b34262fc1053ab2dc637fa71ea6e4e79a3925c6cd6a4a5e561b5504e4&scene=21#wechat_redirect)

[全球当下最厉害的 14 位程序员，说没听过简直离谱~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507529&idx=1&sn=37c31eaf1334e7d2698b6fd439ae342a&chksm=e918bb55de6f32437eed5c9ac9485de4849f635a893c3d8cb57fd42524302d8c52241d4269c9&scene=21#wechat_redirect)

[别瞎学了，这几门语言要被淘汰了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=1&sn=1aed3a84a4ea97ba1a478178dac2008c&chksm=e918b8e1de6f31f75c5c660e4dba9d9d4865b6a57005b4f38ee7ad830cbcbc668b8ed35d56b5&scene=21#wechat_redirect)

[Kubernetes生产环境最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=2&sn=5887ec3021ce80e44a4c62e2253560a8&chksm=e918b8a2de6f31b45a71be736919c2a99f4ed2f77b48c10c7482bada97198f9a35682962e683&scene=21#wechat_redirect)

[收藏！17 张程序员专属壁纸（使用频率很高）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507510&idx=2&sn=d3461ad318a3615512f0c294d09440e6&chksm=e918bb2ade6f323cb4938a93e4af11052bf2211ba5cc057c32e1006533595fa166c9ca28dbf5&scene=21#wechat_redirect)

[只知道HDFS和GFS？你其实并不懂分布式文件系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=2&sn=a44f747927adf54f88834b25340c688b&chksm=e918b8e1de6f31f70b8373c4d2ceaaf300c20416b50d869f80adf8f28af770b54df7e9439fb4&scene=21#wechat_redirect)

[CentOS搭建VPN服务，一次性成功，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=1&sn=f68b7e4b6c5af64694639749c5543bfb&chksm=e918b872de6f31648be2a6c7e3c9692f548e6f2d678cc881fc04595a501ee2214f507ee3960b&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
