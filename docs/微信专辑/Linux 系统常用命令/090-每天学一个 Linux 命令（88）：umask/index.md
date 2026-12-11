---
title: "每天学一个 Linux 命令（88）：umask"
author: "民工哥技术之路"
date: 2021-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=7&sn=a2cca8cca921cbc1594fe8d68d46405c&chksm=e918cfbcde6f46aa83909f58944f9eae9dfcab15ba8a59b09d5a28afad06e0a8f524ec7cc645#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

umask 命令用于显示或设置权限掩码。系统默认的权限掩码是0022。

```
[root@centos7 ~]# umask
0022
```

所以，系统默认创建目录与文件的权限如下

```
目录权限=0777-0022=0755(rwxr-xr-x)
文件权限=0666-0022=0644(rwr--r--)
```

```
[root@centos7 ~]# touch A
[root@centos7 ~]# mkdir B
[root@centos7 ~]# ls -l A
-rw-r--r-- 1 root root 0 Mar 24 21:13 A
[root@centos7 ~]# ls -ld B
drwxr-xr-x 2 root root 6 Mar 24 21:14 B
```

## 语法格式

```
umask [OPTIONS]
```

## 选项说明

```
-P  #输出的权限掩码可以直接作为指令来执行
-S  #以符号方式来输出权限掩码
[权限掩码]  #设置权限掩码
```

## 应用举例

常用就是设置掩码

```
[root@centos7 ~]# umask 0033
[root@centos7 ~]# umask
0033
```

修改完成后，按照规则，创建文件与目录的默认权限会是以下权限值

- 目录权限=0777-0033=0744
- 文件权限=0666-0033=0633

下面开始验证

```
[root@centos7 ~]# touch C
[root@centos7 ~]# mkdir D
[root@centos7 ~]# ls -l C
-rw-r--r-- 1 root root 0 Mar 24 21:23 C
[root@centos7 ~]# ls -ld D
drwxr--r-- 2 root root 6 Mar 24 21:23 D
#通过验证可以发现，目录的默认权限rwx=7 r=4 r=4 与预期值一样
#不过文件的权限好像与预期值不太一样，rw=6 r=4 r=4 ,所以，这里有一个结论，当umask设置的掩码值为奇数时，文件的默认权限会在得到结果值里有奇数位的值上再加上1（0633-063（3+1）3（3+1）），所以我们看到的文件的权限是0644。
```

继续验证上面的结论

```
[root@centos7 testdir]# umask 0023
[root@centos7 testdir]# umask
0023
#修改后文件与目录的默认权限应该是  
目录权限=0777-0023=0754 
文件权限=0666-0023=0643

#接下来创建用于验证的文件a与目录b
[root@centos7 testdir]# touch a
[root@centos7 testdir]# mkdir b
[root@centos7 testdir]# ls -l a
-rw-r--r-- 1 root root 0 Mar 24 21:33 a  #-rw-r--r-- 0644（3+1）
[root@centos7 testdir]# ls -ld b
drwxr-xr-- 2 root root 6 Mar 24 21:33 b  #rwxr-xr--  0754
#结果表明上述的结论是正确的
```

不过民工哥还是在这给大家提个建议：不建议修改系统默认的umask值（掩码权限），系统的设置肯定是有一定的原则的。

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
