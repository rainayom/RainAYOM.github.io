---
title: "每天学一个 Linux 命令（84）：rpm"
author: "民工哥技术之路"
date: 2021-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=3&sn=ad1cc82c3f2e67e6156e4ad1b3736857&chksm=e918cfbcde6f46aaf5e02309adb9e5373a1a7518871e881d00e8825a36700f8615328af893fb#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

rpm（RPM Package Manager）是一个强大的命令行驱动的软件包管理工具，用来安装、卸载、校验、查询和更新 Linux 系统上的软件包。

## 语法格式

```
rpm [OPTION...]
```

## 选项说明

```
-a, - -all     #查询所有已经安装过的程序包
-i, --install  #安装
-U, --update   #更新升级
-F, --freshen  #刷新，仅更新已安装的软件
-e, --erase    #卸载
-q, --query    #查询
-V, --verify   #校验
-l, --list     #程序安装生成的所有文件列表
-f file   #查询指定的文件由哪个程序包安装生成
-p,- -package package_file  #对未安装的程序包进行查询操作
-v   #显示详细信息
-h   #显示输出进度条，每个#表示2%的进度
-vv  #显示更详细的信息
- -replacepkgs #重新安装
- -nodeps      #安装时，忽略依赖关系
- -test        #测试安装，检查并报告依赖关系及冲突消息等，但并不是真的安装
```

校验结果

```
S file Size differs：文件大小是否发生改变
M Mode differs (includes permissions and file type)：文件类型或文件属性是否发生改变
5 digest (formerly MD5 sum) differs：数据指纹信息的内容已经改变
D Device major/minor number mismatch：设备的主，次代码发生改变
L readLink(2) path mismatch：Link路径已经发生改变
U User ownership differs：文件所属人发生改变
G Group ownership differs：文件所属组发生改变
T mTime differs：文件的创建时间发生改变
P caPabilities differ：功能发生改变
```

## 应用举例

安装

```
[root@centos7 ~]# rpm -ivh httpd-2.4.6-95.el7.centos.x86_64.rpm
```

查询

```
[root@centos7 ~]# rpm -qa|grep httpd
httpd-tools-2.4.6-97.el7.centos.x86_64
httpd-2.4.6-97.el7.centos.x86_64
```

列出程序包相关的信息，版本号、大小、所属的包组等等

```
[root@centos7 ~]# rpm -qi httpd
Name        : httpd
Version     : 2.4.6
Release     : 97.el7.centos
Architecture: x86_64
Install Date: Wed 10 Mar 2021 12:02:10 PM EST
Group       : System Environment/Daemons
Size        : 9821064
License     : ASL 2.0
Signature   : RSA/SHA256, Wed 18 Nov 2020 09:17:43 AM EST, Key ID 24c6a8a7f4a80eb5
Source RPM  : httpd-2.4.6-97.el7.centos.src.rpm
Build Date  : Mon 16 Nov 2020 11:21:17 AM EST
Build Host  : x86-02.bsys.centos.org
Relocations : (not relocatable)
Packager    : CentOS BuildSystem <http://bugs.centos.org>
Vendor      : CentOS
URL         : http://httpd.apache.org/
Summary     : Apache HTTP Server
Description :
The Apache HTTP Server is a powerful, efficient, and extensible
web server.
```

安装后所产生的所有文件列表

```
[root@centos7 ~]# rpm -ql httpd
/etc/httpd
/etc/httpd/conf
/etc/httpd/conf.d
/etc/httpd/conf.d/README
/etc/httpd/conf.d/autoindex.conf
/etc/httpd/conf.d/userdir.conf
/etc/httpd/conf.d/welcome.conf
/etc/httpd/conf.modules.d
/etc/httpd/conf.modules.d/00-base.conf
/etc/httpd/conf.modules.d/00-dav.conf
/etc/httpd/conf.modules.d/00-lua.conf
/etc/httpd/conf.modules.d/00-mpm.conf
/etc/httpd/conf.modules.d/00-proxy.conf
/etc/httpd/conf.modules.d/00-systemd.conf
/etc/httpd/conf.modules.d/01-cgi.conf
/etc/httpd/conf/httpd.conf
/etc/httpd/conf/magic
/etc/httpd/logs
/etc/httpd/modules
/etc/httpd/run
/etc/logrotate.d/httpd
/etc/sysconfig/htcacheclean
.........................省略
```

[每天学一个 Linux 命令（74）：host](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=2&sn=b052597f5f277ee1bdd4615d1a6522ee&chksm=e918cf10de6f46066a697a76f234d63cc28a84df1182fc99daeb2486b75ab9fe1d8137f23ef1&scene=21#wechat_redirect)

[每天学一个 Linux 命令（75）：mount/umount](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=3&sn=b5adbfd66005108535d961623f0708c0&chksm=e918cf10de6f4606780b4b87d0e5c5517bdc183c89062195647c44eafdc1829d9cda39f9f8cb&scene=21#wechat_redirect)

[每天学一个 Linux 命令（76）：fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=4&sn=0aaa6d577695f58beb7e6f7e740bb2a8&chksm=e918cf10de6f4606d5863e74aee919d426e9655021153c6e944b3c442c2abf652cc6be3061dc&scene=21#wechat_redirect)

[每天学一个 Linux 命令（77）：dd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=5&sn=76fec87e3bc0d05cfaf0e4b9d4c09332&chksm=e918cf10de6f4606fe9f7a3d58747cfa70f705ac76a03a82bb2a3e08b69771a199ac32a3d1ca&scene=21#wechat_redirect)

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
