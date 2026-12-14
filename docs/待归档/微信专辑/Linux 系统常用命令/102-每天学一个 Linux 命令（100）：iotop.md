---
title: "每天学一个 Linux 命令（100）：iotop"
author: "民工哥技术之路"
date: 2021-04-06
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=3&sn=24939d9a3f73b48f49f3af1353b3f0b7&chksm=e918c9acde6f40badfeb2654c42cfc5d6af59f5e20a14d78984b4209b783b28b5fdb076aed81#rd
tags: [wechat]
---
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

![](102-每天学一个 Linux 命令（100）：iotop/img_001.png)

更多参数使用有兴趣的读者可以自已操作查看。
