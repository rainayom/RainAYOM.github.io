---
title: "每天学一个 Linux 命令（85）：watch"
author: "民工哥技术之路"
date: 2021-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=4&sn=5a3af9bf602abcb50dfc1163c7a83ed1&chksm=e918cfbcde6f46aa0a62702bb9fea33bb0da181dd28da2b64b6b8c09820bbe03d830af4445de#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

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

![](assets/img_001.png)重复执行Uptime命令（默认是间隔2s）

```
[root@centos7 ~]# watch uptime
```

![](assets/img_002.gif)

间隔10s打印一次系统平均负载信息

```
[root@centos7 ~]# watch -n 10 'cat /proc/loadavg'
```

![](assets/img_003.png)

监控文件的变化

```
[root@centos7 download]# watch -d 'ls -l|grep mingongge'

[root@centos7 ~]# echo "122222333333333333333333333333323" > ./download/mingongge
[root@centos7 ~]# echo "333333333323" > ./download/mingongge
[root@centos7 ~]# echo "33399999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999923" > ./download/mingongge
```

![](assets/img_004.png)![](assets/img_005.png)![](assets/img_006.png)监测磁盘inode和block数目变化情况

```
[root@centos7 ~]# watch -n 1 "df -i;df" 
```

![](assets/img_007.png)

![](assets/img_008.jpeg)

![](assets/img_009.jpeg)

![](assets/img_010.jpeg)

[2020 国内互联网公司薪酬、加班排名出炉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=1&sn=8bbe3be7e87ce5999deb1ff8f7be325f&chksm=e918cc02de6f4514da91ccd76c382b7a067d8c0e67c2d07809b5bf7bc0d43b4c9aa5ec8c1d9d&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[每天学一个 Linux 命令（81）：e2fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510586&idx=2&sn=23cc226808800e19df1d3769c764563e&chksm=e918cf26de6f4630483c4f06190dfcce04a4ea98f9020b26437d21e182f0c6ff08b0d2083121&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

![](assets/img_011.png)

![](assets/img_012.gif)
