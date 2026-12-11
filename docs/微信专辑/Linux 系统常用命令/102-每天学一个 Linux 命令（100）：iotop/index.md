---
title: "每天学一个 Linux 命令（100）：iotop"
author: "民工哥技术之路"
date: 2021-04-06
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=3&sn=24939d9a3f73b48f49f3af1353b3f0b7&chksm=e918c9acde6f40badfeb2654c42cfc5d6af59f5e20a14d78984b4209b783b28b5fdb076aed81#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

iotop 命令用来查看磁盘 I/O 使用状况的工具。iotop 具有与 top 相似的 UI界面，其展示的包括 PID、用户、I/O、进程等相关信息。

```
[root@centos7 ~]# iotop
-bash: iotop: command not found
[root@centos7 ~]# yum install iotop -y
```

## 语法格式

```
iotop [OPTIONS]
```

## 选项说明

```
-o  #只显示有io操作的进程
-b  #批量显示，无交互，主要用作记录到文件
-n NUM   #显示NUM次，主要用于非交互式模式
-d SEC   #间隔SEC秒显示一次
-p PID   #监控的进程pid
-u USER  #监控的进程用户
```

iotop 快捷键

```
左右箭头  #改变排序方式，默认是按IO排序
r  #改变排序顺序
o  #只显示有IO输出的进程
p  #进程/线程的显示方式的切换
a  #显示累积使用量
q  #退出
```

## 应用举例

```
[root@centos7 ~]# iotop
```

![](assets/img_001.png)

更多参数使用有兴趣的读者可以自已操作查看。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

[武汉最最最牛逼的 IT 公司全在这了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=1&sn=8d90fa979f92f2f4f641863d4779f170&chksm=e918c9bade6f40acddff99aad278f1e54ba544276cb6355c43dd757f728e79fb771a0ce382a8&scene=21#wechat_redirect)

[牛逼！一款可实现安全、自动化跨网络访问的神器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=1&sn=69bce32b01208be7edd49ec6926d7660&chksm=e918ce9dde6f478b7532a49d110eab526746198c78ddbae9527a06c35fa727af536688cfec5f&scene=21#wechat_redirect)

[全网最新、最详细的无坑部署最小化 K8S 集群教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[技术公司与非技术公司的区别，太真实了…](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511070&idx=1&sn=44f42ef70fa3cc3535c5173f4423588d&chksm=e918c902de6f401467329a87d6ac615cdbe8167b236d78ef5f4e5d4d7516c3b5c67d2e2e6bf8&scene=21#wechat_redirect)

[重磅！华为突发巨变](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=1&sn=837ac4d6d94de567e674e9e2f6524272&chksm=e918c942de6f40541e6d59797530f1ea8f33723e256cbc26887b70c23c25f138dcd91d25f245&scene=21#wechat_redirect)

[CTO说了，再发现谁用kill -9关闭程序就开除](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=1&sn=363e5f956b959f4899f4ea358e8f424f&chksm=e918ce5ede6f4748d2d8159205a5261b995871c121aeb8220553c50364fcc49dc19745bb480e&scene=21#wechat_redirect)

[每天学一个 Linux 命令（98）：crontab](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=2&sn=a1011bb3c9b37c2785de7d09e181d103&chksm=e918c9bade6f40ac2394e0f462155e09c1e1579c63cd45803282105de2a6814737e006908892&scene=21#wechat_redirect)

[精心整理！面试必问的 kafka 知识点](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511053&idx=2&sn=94e494c5bedf0da4ba422420cacb3ed7&chksm=e918c911de6f400737153e871fef36244dea9c2d7ee423ba89e27b659750b158a7b99aee7213&scene=21#wechat_redirect)

![](assets/img_005.png)

![](assets/img_006.gif)
