---
title: "每天学一个 Linux 命令（87）：history"
author: "民工哥技术之路"
date: 2021-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=6&sn=b0c913c7173d0f28291d0e188c4c6427&chksm=e918cfbcde6f46aa0ca807254bc930ed56e096d3895aa8ed58a3f0b76e60961ac830db1573bd#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

history 命令用于查看系统中用户执行命令的历史纪录。读取历史命令文件中的目录到历史命令缓冲区和将历史命令缓冲区中的目录写入命令文件。

历史命令是被保存在内存中的，当退出或者登录 shell 时，会自动保存或读取。在内存中，历史命令仅能够存储 1000 条历史命令，该数量是由环境变量 HISTSIZE 进行控制。

## 语法格式

```
history [OPTIONS ]
```

## 选项说明

```
-c  #清空当前历史命令
-d offset #删除偏移量 OFFSET 处的历史记录条目
-a  #将历史命令缓冲区中命令写入历史命令文件中
-r  #将历史命令文件中的命令读入当前历史命令缓冲区
-w  #将当前历史命令缓冲区命令写入历史命令文件中
```

## 应用举例

打印20条历史命令（最近使用，从最后一条往前数）

```
[root@centos7 ~]# history 20
  876  /usr/sbin/time
  877  which time
  878  find / -type f -name "time"
  879  find /  -name "time"
  880  /sys/module/printk/parameters/time
  881  find /  -name "time*"
  882  time --help
  883  time -V
  884  man time
  885  yum install time -y
  886  time -V
  887  time --help
  888  /usr/bin/time 
  889  /usr/bin/time -f "time: %U" ls
  890  /usr/bin/time -f "time: %U" cat download/mingongge
  891  /usr/bin/time -f "time: %S" cat download/mingongge
  892  /usr/bin/time -f "time: %E" cat download/mingongge
  893  /usr/bin/time  cat download/mingongge
  894  time  cat download/mingongge
  895  history 20
```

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
