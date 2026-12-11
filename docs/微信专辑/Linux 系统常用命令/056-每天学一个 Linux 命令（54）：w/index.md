---
title: "每天学一个 Linux 命令（54）：w"
author: "民工哥技术之路"
date: 2021-03-06
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=3&sn=c856c696fb93766338746cde65e5e241&chksm=e918c07cde6f496a4b5658b40b54608001c1e1079c41ef0c53e6338df0d40a1f8ae80bbf4149#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（53）：who](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509225&idx=3&sn=47f683895936860348d2dd54c81436d8&chksm=e918c1f5de6f48e3ee3e3602e7c5d6b50cfe285b7e2c5598573c30ad8c82d21ddc1d7381cc87&scene=21#wechat_redirect)

## 命令简介

w 命令是一个非常常用的命令，用来查看登录者的信息及他们的行为动作、系统负载等信息。

## 语法格式

```
w [OPTIONS][用户名称]
```

## 选项说明

```
-f  #开启或关闭显示用户从何处登录到系统
-h  #不显示各栏位的标题信息列
-l  #使用详细格式列表（默认）
-s  #使用简洁格式列表
-u  #忽略执行程序的名称，以及该程序耗费CPU时间的信息
-V  #打印版本信息
```

## 应用举例

```
#显示当前用户及系统负载信息
[root@centos7 ~]# w
 08:48:55 up 1 day, 10:02,  2 users,  load average: 0.09, 0.04, 0.05
USER     TTY      FROM             LOGIN@   IDLE   JCPU   PCPU WHAT
root     pts/0    192.168.1.93     08:26   20:15   0.04s  0.04s -bash
root     pts/1    192.168.1.93     08:32    7.00s  0.25s  0.18s w

#不显示用户登录位置信息
[root@centos7 ~]# w -f
 08:48:58 up 1 day, 10:02,  2 users,  load average: 0.08, 0.04, 0.05
USER     TTY        LOGIN@   IDLE   JCPU   PCPU WHAT
root     pts/0     08:26   20:18   0.04s  0.04s -bash
root     pts/1     08:32    2.00s  0.08s  0.01s w -f

#以精简格式显示
[root@centos7 ~]# w -s
 08:49:12 up 1 day, 10:03,  2 users,  load average: 0.06, 0.04, 0.05
USER     TTY      FROM              IDLE WHAT
root     pts/0    192.168.1.93     20:32  -bash
root     pts/1    192.168.1.93      0.00s w -s

#不显示列的标题信息
[root@centos7 ~]# w -h
root     pts/0    192.168.1.93     08:26   20:36   0.04s  0.04s -bash
root     pts/1    192.168.1.93     08:32    4.00s  0.07s  0.00s w -h
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[CentOS 搭建 Vsftpd 服务，一次性成功，收藏了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=1&sn=74972358142775c0fee4c18b2692ad9e&chksm=e918c19cde6f488af62da32d41840a085df58647c4caf7feb46c5338c6c133613eca4ac391ea&scene=21#wechat_redirect)

[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)

[退了一笔钱！！！赚了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=1&sn=aa9b82c6db00ed8885637db3cf628205&chksm=e918c6d5de6f4fc3b4d1ddf7f1c0badba84696460fe688b4e0198acf7565ac6e9c1b3d0144b6&scene=21#wechat_redirect)

[一款好用到爆的工具！网友们直呼 666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=1&sn=e653bf939e05f19ef1e11318fed81f9e&chksm=e918c647de6f4f51609a5e03033c77b1312f971d0598dab99bcd99bddf56447d57fe85f17ed4&scene=21#wechat_redirect)

[记住看小电影前一定要检查一下域名是不是 HTTPS 的，不然....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=1&sn=5c159fbde47dba6e6b117523ce9402f2&chksm=e918c65ade6f4f4cdde0992c71bdb0e03d933956fd1727b00617397e96a696cf91f970191ba9&scene=21#wechat_redirect)

[Docker 服务终端 UI 管理工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509225&idx=2&sn=df58e5a088f56e0db6c09720317da9e3&chksm=e918c1f5de6f48e3d72df38b1f1972b99e8acf2bc860bc4f06fc7946faf8c65559e3837231d1&scene=21#wechat_redirect)

[超详细！k8s 面试题总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=2&sn=7a1541742111f5faee1716aac58bbf28&chksm=e918c19cde6f488a1e67f9a83ced62449027412e90ab349027e458c9a68c15dfdadb2843db63&scene=21#wechat_redirect)

[谁动了我的主机？之活用history命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=2&sn=3ad1e7174d633b6082c6357961b98f9d&chksm=e918c104de6f48128066a8ef54d2e2a276d349396d7c48ec1f86c330ab3e592bde2ab6ea1429&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
