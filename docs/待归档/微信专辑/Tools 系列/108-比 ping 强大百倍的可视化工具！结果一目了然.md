---
title: "比 ping 强大百倍的可视化工具！结果一目了然"
author: "民工哥技术之路"
date: 2021-12-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526031&idx=1&sn=8697d4098faf71a25ecbd405d12c8d20&chksm=e9180393de6f8a8588574de6123f2915bd72af0737a7e51a02d31cef3d7d56533a6eb78dd0bb#rd
tags: [wechat]
---
谈到检测网络联通性工具，ping命令必须首当其充。

但是，今天，民工哥给大家推荐一个强大的命令行工具：gping。

gping 是基于 Rust 编写可视化工具，具有动态图形化界面显示。

## 安装

下载系统所对应的安装包

![](108-比 ping 强大百倍的可视化工具！结果一目了然/img_003.png)

本文以CentOS7系统为例，其它系统请参考官方文档。

```
[root@centos7 ~]# wget https://github.com/orf/gping/releases/download/gping-v1.2.6/gping-Linux-x86_64.tar.gz
[root@centos7 ~]# ll gping-Linux-x86_64.tar.gz 
-rw-r--r-- 1 root root 889865 Dec  7 22:20 gping-Linux-x86_64.tar.gz
[root@centos7 ~]# mkdir /usr/local/gping
[root@centos7 ~]# tar zxf gping-Linux-x86_64.tar.gz -C /usr/local/gping
```

如果安装完后，运行命令出现下述错误：

```
./gping: /lib64/libc.so.6: version `GLIBC_2.18' not found (required by ./gping)
```

解决方案如下：

```
curl -O http://ftp.gnu.org/gnu/glibc/glibc-2.18.tar.gz
tar zxf glibc-2.18.tar.gz 
cd glibc-2.18/
mkdir build
cd build/
../configure --prefix=/usr
make -j2
make install
```

## 使用

```
[root@centos7 gping]# ./gping --help
gping 1.2.6
Ping, but with a graph.

USAGE:
    gping [FLAGS] [OPTIONS] <hosts-or-commands>...

FLAGS:
        --cmd                Graph the execution time for a list of commands rather than pinging hosts
    -h, --help               Prints help information
    -4                       Resolve ping targets to IPv4 address
    -6                       Resolve ping targets to IPv6 address
    -s, --simple-graphics    Uses dot characters instead of braille
    -V, --version            Prints version information

OPTIONS:
    -b, --buffer <buffer>                    Determines the number of seconds to display in the graph. [default: 30]
    -n, --watch-interval <watch-interval>    Watch interval seconds (provide partial seconds like '0.5'). Default for
                                             ping is 0.2, default for cmd is 0.5.

ARGS:
    <hosts-or-commands>...    Hosts or IPs to ping, or commands to run if --cmd is provided.
```

![](108-比 ping 强大百倍的可视化工具！结果一目了然/img_004.png)

它还可以同时对多个目标地址进行操作。
