---
title: "每天学一个 Linux 命令（86）：time"
author: "民工哥技术之路"
date: 2021-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=5&sn=0ddb6a7d9f597ddb63e4a70e8be6f68c&chksm=e918cfbcde6f46aa49ae123033b9ddfb4f0b8190e28043a8a640f554cbb5d28540613a2cf9df#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

time 命令用于计算命令执行时间（相当于统计总时间）。

time 命令使用指定参数运行指定的程序命令， 命令完成后，时间将消息写入标准错误，提供有关此程序运行的计时统计信息。这些统计信息包括：

- 调用和终止之间经过的实时时间
- 用户CPU时间
- 系统CPU时间

## 语法格式

```
time [-p] command [arguments...]
```

## 选项说明

```
-f   #使用指定格式输出
-p   #使用兼容 POSIX 的格式输出
-o   #将结果输出到指定文件
-a   #使用追加模式将输出写入指定文件
-v   #输出详细信息
--help   #显示帮助信息
-V       #显示版本信息
```

扩展参数说明（-f参数后的参数）：

```
%E #real时间，显示格式为[小时:]分钟:秒
%U #user时间
%S #sys时间
%C #进行计时的命令名称和命令行参数
%D #进程非共享数据区域，以KB为单位
%x #命令退出状态
%k #进程接收到的信号数量
%w #进程被交换出主存的次数
%Z #系统的页面大小，这是一个系统常量，不用系统中常量值也不同。
%P #进程所获取的CPU时间百分百，这个值等于 user+system 时间除以总共的运行时间
%K #进程的平均总内存使用量（data+stack+text），单位是 KB
%w #进程主动进行上下文切换的次数，例如等待I/O操作完成
%c #进程被迫进行上下文切换的次数（由于时间片到期）
```

## 应用举例

显示执行ls命令的时间

```
[root@centos7 ~]# time ls
123              goInception-linux-amd64-v1.2.3.tar.gz  mingongge.z02
234              httpd                                  mingongge.zip
456              httpd-2.4.46                           mysql_backup.tar.gz
anaconda-ks.cfg  httpd-2.4.46.tar.gz                    mysql_bakcup
dos_test.txt     httpd-2.4.6-95.el7.centos.x86_64.rpm   testdir
download         mingongge.file                         test.txt
goinception      mingongge.z01

real 0m0.013s
user 0m0.007s
sys 0m0.003s
```

输出的信息real 时间、user 时间和 sys 时间详解：

- real 时间是指挂钟时间，也就是命令开始执行到结束的时间。这个短时间包括其他进程所占用的时间片，和进程被阻塞时所花费的时间。
- user 时间是指进程花费在用户模式中的 CPU 时间，这是唯一真正用于执行进程所花费的时间，其他进程和花费阻塞状态中的时间没有计算在内。
- sys 时间是指花费在内核模式中的 CPU 时间，代表在内核中执系统调用所花费的时间，这也是真正由进程使用的 CPU 时间。

一般常用time比较两个命令执行的效率。

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[2020 国内互联网公司薪酬、加班排名出炉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=1&sn=8bbe3be7e87ce5999deb1ff8f7be325f&chksm=e918cc02de6f4514da91ccd76c382b7a067d8c0e67c2d07809b5bf7bc0d43b4c9aa5ec8c1d9d&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[每天学一个 Linux 命令（81）：e2fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510586&idx=2&sn=23cc226808800e19df1d3769c764563e&chksm=e918cf26de6f4630483c4f06190dfcce04a4ea98f9020b26437d21e182f0c6ff08b0d2083121&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
