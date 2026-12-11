---
title: "每天学一个 Linux 命令（91）：nc"
author: "民工哥技术之路"
date: 2021-03-30
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=3&sn=3fafcfa47ed69fba7579da3441a1a9f8&chksm=e918ce5ede6f474866d6ff6a24f36b68d8406cf466c3be0d93e108ec3cf142b4755b1cd04b2b#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

nc 命令是一款功能强大的网络工具。它是一个端口扫描工具，也是一款安全工具，还能是一款监测工具，甚至可以做为一个简单的 TCP 代理。

## 语法格式

```
nc [-hlnruz][-g<网关...>][-G<指向器数目>][-i<延迟秒数>][-o<输出文件>][-p<通信端口>]
[-s<来源位址>][-v...][-w<超时秒数>][主机名称][通信端口...]
```

## 选项说明

```
-g<网关>      #设置路由器跃程通信网关，最大可设置8个。
-G<指向器数目> #设置来源路由指向器，其数值为4的倍数
-i<延迟秒数>  #设置时间间隔，以便传送信息及扫描通信端口
-o<输出文件>  #指定输出保存到文件中
-p<通信端口>  #设置本地主机使用的通信端口
-s<来源位址>  #设置本地主机送出数据包的IP地址
-w<超时秒数>  #设置等待连线的时间
-l  #使用监听模式
-n  #使用IP地址
-r  #乱数指定本地与远端主机的通信端口
-u  #使用UDP传输协议
-v  #显示指令执行过程中的详细信息
-z  #使用0输入/输出模式
-h  #打印帮助信息
```

## 应用举例

扫描端口

```
[root@centos7 ~]# nc -c -z -w4 192.168.1.199 1-65535
Ncat: Connection refused.
```

这里有一个坑，在CentOS7.X 中使用yum install -y nc安装的nc实际安装的是nmap-ncat（ncat命令）,但ncat这个命令没有端口扫描功能，但为何在系统中又可以使用nc命令呢，如下：

```
[root@centos7 ~]# which nc
/usr/bin/nc
[root@centos7 ~]# ls -l /usr/bin/nc
lrwxrwxrwx 1 root root 22 Aug 20  2020 /usr/bin/nc -> /etc/alternatives/nmap
[root@centos7 ~]# ll /etc/alternatives/nmap 
lrwxrwxrwx 1 root root 13 Aug 20  2020 /etc/alternatives/nmap -> /usr/bin/ncat
[root@centos7 ~]# ll /usr/bin/ncat 
-rwxr-xr-x 1 root root 380184 Aug  8  2019 /usr/bin/ncat
```

所以，当你在系统中执行nc命令时，实际执行的是ncat命令，解决文案如下：下载 nc软件包（https://sourceforge.net/projects/netcat/files/netcat/0.7.1/），上传解压并编译安装（你会发现网上好多的教程全是没有验证这个坑的）

```
[root@centos7 ~]# tar zxf netcat-0.7.1.tar.gz
[root@centos7 ~]# cd netcat-0.7.1
[root@centos7 ~]# ./configure
[root@centos7 ~]# make && make install
[root@centos7 ~]# echo $?
[root@centos7 ~]# 0
[root@centos7 ~]# which netcat
/usr/local/bin/netcat
[root@centos7 ~]# ln -s /usr/local/bin/netcat /usr/bin/nc

[root@centos7 ~]# nc --help
GNU netcat 0.7.1, a rewrite of the famous networking tool.
Basic usages:
connect to somewhere:  nc [options] hostname port [port] ...
listen for inbound:    nc -l -p port [options] [hostname] [port] ...
tunnel to somewhere:   nc -L hostname:port -p port [options]

Mandatory arguments to long options are mandatory for short options too.
Options:
  -c, --close                close connection on EOF from stdin
  -e, --exec=PROGRAM         program to exec after connect
  -g, --gateway=LIST         source -routing hop point[s], up to 8
  -G, --pointer=NUM          source -routing pointer: 4, 8, 12, ...
  -h, --help                 display this help and exit
  -i, --interval=SECS        delay interval for lines sent, ports scanned
  -l, --listen               listen mode, for inbound connects
  -L, --tunnel=ADDRESS:PORT  forward local port to remote address
  -n, --dont-resolve         numeric-only IP addresses, no DNS
  -o, --output=FILE          output hexdump traffic to FILE (implies -x)
  -p, --local-port=NUM       local port number
  -r, --randomize            randomize local and remote ports
  -s, --source=ADDRESS       local source address (ip or hostname)
  -t, --tcp                  TCP mode (default)
  -T, --telnet               answer using TELNET negotiation
  -u, --udp                  UDP mode
  -v, --verbose              verbose (use twice to be more verbose)
  -V, --version              output version information and exit
  -x, --hexdump              hexdump incoming and outgoing traffic
  -w, --wait=SECS            timeout for connects and final net reads
  -z, --zero                 zero-I/O mode (used for scanning)

Remote port number can also be specified as range.  Example: '1-1024'
```

扫描端口（指定范围）

```
[root@centos7 ~]# nc -v -z -w2 192.168.1.100 1-65535
192.168.1.100 22 (ssh) open
192.168.1.100 19999 (dnp-sec) open
```

指定端口扫描

```
[root@centos7 ~]# nc -nvv 192.168.1.100 22
192.168.1.100 22 (ssh) open
SSH-2.0-OpenSSH_7.4

Protocol mismatch.
Total received bytes: 40
Total sent bytes: 1
```

查看从服务器到目标地址的出站端口是否被防火墙阻断

```
[root@centos7 ~]# nc -vz www.baidu.com 443 -w2
www.baidu.com [36.152.44.96] 443 (https) open
[root@centos7 ~]# 
[root@centos7 ~]# nc -vz www.baidu.com 80 -w2
www.baidu.com [36.152.44.96] 80 (http) open
```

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
