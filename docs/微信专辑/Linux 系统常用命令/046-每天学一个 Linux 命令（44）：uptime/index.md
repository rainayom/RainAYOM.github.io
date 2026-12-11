---
title: "每天学一个 Linux 命令（44）：uptime"
author: "民工哥技术之路"
date: 2021-02-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=3&sn=aa63ec3aaf8bf38c778a3daa52ab0d4b&chksm=e918c742de6f4e5491248378c8c7e7c122f2133d506f2c95175b8d7ff508f44f6f64ac238b0b#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（43）：dmesg](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=3&sn=78bab0f942a6fb0c5697bee6a33794f1&chksm=e918c4b5de6f4da3ac087b1c5cb9ca3885fed6811d9b6b79fefc32160bb19dce00b61ff1d828&scene=21#wechat_redirect)

## 命令简介

uptime命令用于显示系统运行时间及负载。

uptime 命令可以打印出系统总共运行了多长时间和系统的平均负载。uptime 命令显示的信息显示依次为：现在时间、系统已经运行了多长时间、目前有多少登陆用户、系统在过去的 1 分钟、5 分钟和 15 分钟内的平均负载。

```
[root@centos7 ~]# uptime
 19:48:14 up 21:02,  1 user,  load average: 0.00, 0.01, 0.05
```

## 命令语法

```
uptime [options]
```

## 选项说明

```
-p #以好看的格式显示正常运行时间
-s #自系统启动来的时间
-h #打印帮助信息
-V #打印版本信息。
```

## 应用举例

```
[root@centos7 ~]# uptime -V
uptime from procps-ng 3.3.10

[root@centos7 ~]# uptime 
 19:50:29 up 21:04,  1 user,  load average: 0.03, 0.03, 0.05
 
[root@centos7 ~]# uptime -p
up 21 hours, 4 minutes

[root@centos7 ~]# uptime -s
2021-01-15 22:46:06

[root@centos7 ~]# uptime -h

Usage:
 uptime [options]

Options:
 -p, --pretty   show uptime in pretty format
 -h, --help     display this help and exit
 -s, --since    system up since
 -V, --version  output version information and exit

For more details see uptime(1).
```

文件存放目录

```
/var/run/utmp #当前登录者的信息
[root@centos7 ~]# cat /var/run/utmp
~~~reboot3.10.0-1127.18.2.el7.x86_64󞞗/vtty1tty1LOGINv `S3~~~runlevel3.10.0-1127.18.2.el7.x86_64 `pts/0ts/0root192.168.1.93󂠻(]
```

[每天学一个 Linux 命令（40）：gzip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=2&sn=a76e5216155c9d43b26073f1ae5acc6b&chksm=e918bacbde6f33dde93462e2d0db0d2d2be9df8308cbc5f7cf978d85205652bd2dc6f620308a&scene=21#wechat_redirect)

[每天学一个 Linux 命令（41）：zip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=3&sn=7db862ea6cc6bb84560c31588ea2bc1a&chksm=e918c56ade6f4c7c689300dcd039f67c2274a12e2c7dd9d230a35cbb85136e0f321e841ed014&scene=21#wechat_redirect)

[每天学一个 Linux 命令（42）：unzip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=3&sn=1c48f0711d935072a31a55bd22ad0fee&chksm=e918c5a8de6f4cbe59709c5987d515d3a10f3ababe7ab35429e63f79ac78be61f68a2fa2322b&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见了，收费的 Navicat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=1&sn=19020fa5c68494383a14b2f08cd5f273&chksm=e918c56ade6f4c7c5781b0725ae8be8fecb2fed82ece41e17b679f0f304fd27275b17f08e0ed&scene=21#wechat_redirect)

[入职腾讯第九年，我辞职了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=1&sn=8a8f23ee362263c2125486b9a5ff9f77&chksm=e918bacbde6f33ddd8cd8a2fad15509acf1b05370561b03bad9d1cebad10cbd07816cd7873b1&scene=21#wechat_redirect)

[8000 亿元！你贡献了多少？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507889&idx=1&sn=e9fdb7b4c440b24315a3f818ecd1b533&chksm=e918baadde6f33bbc0df4cb78ec6241bf52b3efa0b123df0a59347f26b5cb89d3b80e8f1970a&scene=21#wechat_redirect)

[图文详解 Git 工作原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=2&sn=36bcbd46a1539d2939ca4dce9a0828da&chksm=e918c4b5de6f4da378ad358fdb7c3e812b94aa508457cf837ab6247b45fd1718fc90b389abfa&scene=21#wechat_redirect)

[采用 jenkins pipeline 实现自动构建并部署至 k8s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=2&sn=2ac39b210daa1a5c348cefc82aaddecc&chksm=e918c5a8de6f4cbe312a64cfa171d1f0ebbb3d7fde9c0ea8b52f2933ec66b92bc7d853b3808c&scene=21#wechat_redirect)

[搞懂 ELK 并不是一件特别难的事](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=2&sn=ece0982f917d9c1c066bd9cd561a049f&chksm=e918c56ade6f4c7c957ce5e3791b8ec7107fefeaff554c6c1168fb2c1fbefdd2f8d683546bf3&scene=21#wechat_redirect)

[墙裂推荐！一款 VM 大规模集群管理工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507820&idx=1&sn=a55c236395733255f663fe636d35fde4&chksm=e918ba70de6f33664d92bffb6e64befaf3f5c5ab1f5f4558e3af270f0cdf500e89776976f239&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
