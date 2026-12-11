---
title: "每天学一个 Linux 命令（90）：kill/killall"
author: "民工哥技术之路"
date: 2021-03-29
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510814&idx=2&sn=b0aebfe296b400ab5bf6615c99f0c36c&chksm=e918ce02de6f4714c068f10eca942958277e6458d2ee4e2e647bcc0a0f1061b4dee6f9b968b2#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

kill 命令用于删除执行中的程序或工作。kill 命令向进程发送信号。如果您未指定要发送的信号，则默认情况下会发送 TERM 信号，从而终止该过程。

killall 命令使用进程的名称来杀死一组进程，killall 命令需要安装。

## 语法格式

```
kill pid ... 
kill {-signal | -s signal} pid ...
```

```
killall [OPTIONS]
```

## 选项说明

kill 命令选项

```
-a  #当处理当前进程时，不限制命令名和进程号的对应关系
-l <信息编号>  #若不加<信息编号>选项，则-l参数会列出全部的信息名称
-s <信息名称或编号>  #指定要送出的信息
-p  #只打印相关进程的进程号
-u  #指定用户
```

killall 命令选项：

```
-e  #对长名称进行精确匹配
-l  #忽略大小写的不同
-p  #杀死进程所属的进程组
-i  #交互式模式，杀死进程前需要进行确认
-l  #打印所有已知信号列表
-q  #不输出任何信息
-r  #使用正规表达式匹配要杀死的进程名称
-s  #用指定的进程号代替默认信号“SIGTERM”
-u  #杀死指定用户的进程
```

## 应用举例

显示所有信息

```
[root@centos7 ~]# kill -l
 1) SIGHUP  2) SIGINT  3) SIGQUIT  4) SIGILL  5) SIGTRAP
 6) SIGABRT  7) SIGBUS  8) SIGFPE  9) SIGKILL 10) SIGUSR1
11) SIGSEGV 12) SIGUSR2 13) SIGPIPE 14) SIGALRM 15) SIGTERM
16) SIGSTKFLT 17) SIGCHLD 18) SIGCONT 19) SIGSTOP 20) SIGTSTP
21) SIGTTIN 22) SIGTTOU 23) SIGURG 24) SIGXCPU 25) SIGXFSZ
26) SIGVTALRM 27) SIGPROF 28) SIGWINCH 29) SIGIO 30) SIGPWR
31) SIGSYS 34) SIGRTMIN 35) SIGRTMIN+1 36) SIGRTMIN+2 37) SIGRTMIN+3
38) SIGRTMIN+4 39) SIGRTMIN+5 40) SIGRTMIN+6 41) SIGRTMIN+7 42) SIGRTMIN+8
43) SIGRTMIN+9 44) SIGRTMIN+10 45) SIGRTMIN+11 46) SIGRTMIN+12 47) SIGRTMIN+13
48) SIGRTMIN+14 49) SIGRTMIN+15 50) SIGRTMAX-14 51) SIGRTMAX-13 52) SIGRTMAX-12
53) SIGRTMAX-11 54) SIGRTMAX-10 55) SIGRTMAX-9 56) SIGRTMAX-8 57) SIGRTMAX-7
58) SIGRTMAX-6 59) SIGRTMAX-5 60) SIGRTMAX-4 61) SIGRTMAX-3 62) SIGRTMAX-2
63) SIGRTMAX-1 64) SIGRTMAX 
```

常用的信号(9信号是无条件终止)

```
HUP     1    终端断线
INT     2    中断（同 Ctrl + C）
QUIT    3    退出（同 Ctrl + \）
TERM   15    终止
KILL    9    强制终止
CONT   18    继续（与STOP相反， fg/bg命令）
STOP   19    暂停（同 Ctrl + Z）
```

查找指定的进程后，再通过进程ID杀死进程

```
[root@centos7 ~]# ps -ef|grep ssh
root        868      1  0 Mar27 ?        00:00:00 /usr/sbin/sshd -D
root       4878    868  0 02:10 ?        00:00:00 sshd: root@pts/0
root       4909   4880  0 02:35 pts/0    00:00:00 grep --color=auto ssh
[root@centos7 ~]# kill 4878
```

批量操作

```
[root@centos7 ~]# ps -ef |grep ssh
root        868      1  0 Mar27 ?        00:00:00 /usr/sbin/sshd -D
root       4878    868  0 02:10 ?        00:00:00 sshd: root@pts/0
root       4911   4880  0 02:37 pts/0    00:00:00 grep --color=auto ssh
[root@centos7 ~]# ps -ef |grep ssh |awk '{print $2}'
868
4878
4913
[root@centos7 ~]# ps -ef |grep ssh |awk '{print $2}' -exec kill -9
[root@centos7 ~]# ps -ef |grep ssh |awk '{print $2}' |xargs kill -9
```

杀死所有同名的进程

```
[root@centos7 ~]#killall vim
```

[每天学一个 Linux 命令（87）：history](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=6&sn=b0c913c7173d0f28291d0e188c4c6427&chksm=e918cfbcde6f46aa0ca807254bc930ed56e096d3895aa8ed58a3f0b76e60961ac830db1573bd&scene=21#wechat_redirect)

[每天学一个 Linux 命令（88）：umask](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=7&sn=a2cca8cca921cbc1594fe8d68d46405c&chksm=e918cfbcde6f46aa83909f58944f9eae9dfcab15ba8a59b09d5a28afad06e0a8f524ec7cc645&scene=21#wechat_redirect)

[每天学一个 Linux 命令（89）：alias/unalias](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=8&sn=7a6ef856e67f8a1877855823ce21cb5b&chksm=e918cfbcde6f46aa46c054bf5a3b6897199ef56540672a04785d5b71919d01d4ff954f0a93a5&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[再见 RPM/DEB/TAR！下一代全平台安装程序来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=1&sn=6fb606c8eeeb1ef96f74f9a10e05709e&chksm=e918cfbcde6f46aadc21ce1cd6a2033cda3e39106ce842a1e7145e8e4695a701ad7f9c918e5b&scene=21#wechat_redirect)

[2020 国内互联网公司薪酬、加班排名出炉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=1&sn=8bbe3be7e87ce5999deb1ff8f7be325f&chksm=e918cc02de6f4514da91ccd76c382b7a067d8c0e67c2d07809b5bf7bc0d43b4c9aa5ec8c1d9d&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[每天学一个 Linux 命令（81）：e2fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510586&idx=2&sn=23cc226808800e19df1d3769c764563e&chksm=e918cf26de6f4630483c4f06190dfcce04a4ea98f9020b26437d21e182f0c6ff08b0d2083121&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
