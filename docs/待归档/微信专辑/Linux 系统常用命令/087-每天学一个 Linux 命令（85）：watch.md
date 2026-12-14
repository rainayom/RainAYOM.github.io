---
title: "每天学一个 Linux 命令（85）：watch"
author: "民工哥技术之路"
date: 2021-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=4&sn=5a3af9bf602abcb50dfc1163c7a83ed1&chksm=e918cfbcde6f46aa0a62702bb9fea33bb0da181dd28da2b64b6b8c09820bbe03d830af4445de#rd
tags: [wechat]
---
## 命令简介

watch 命令用于周期性的执行给定的命令，并将命令的输出以全屏方式显示。

watch 是一个非常实用的命令，基本所有的 Linux 发行版都带有这个小工具，watch 可以帮你监测一个命令的运行结果，无需你手动去重复运行某一个命令。

## 语法格式

```
watch [options] command
```

## 选项说明

```
-c, --color        #解释 ANSI 颜色和样式序列
-n 或--interval    #指定间隔的时间
-d 或--differences #会高亮显示变化的区域
-t 或-no-title     #关闭watch命令在顶部的时间间隔
-h, --help         #查看帮助文档
 -v, --version     #查看版本信息并退出
```

## 应用举例

间隔一秒高亮显示网络链接数的变化情况

```
[root@centos7 ~]# watch -n 1 -d netstat -ant
```

![](087-每天学一个 Linux 命令（85）：watch/img_001.png)重复执行Uptime命令（默认是间隔2s）

```
[root@centos7 ~]# watch uptime
```

![](087-每天学一个 Linux 命令（85）：watch/img_002.gif)

间隔10s打印一次系统平均负载信息

```
[root@centos7 ~]# watch -n 10 'cat /proc/loadavg'
```

![](087-每天学一个 Linux 命令（85）：watch/img_003.png)

监控文件的变化

```
[root@centos7 download]# watch -d 'ls -l|grep mingongge'

[root@centos7 ~]# echo "122222333333333333333333333333323" > ./download/mingongge
[root@centos7 ~]# echo "333333333323" > ./download/mingongge
[root@centos7 ~]# echo "33399999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999923" > ./download/mingongge
```

![](087-每天学一个 Linux 命令（85）：watch/img_004.png)![](087-每天学一个 Linux 命令（85）：watch/img_005.png)![](087-每天学一个 Linux 命令（85）：watch/img_006.png)监测磁盘inode和block数目变化情况

```
[root@centos7 ~]# watch -n 1 "df -i;df"
