---
title: "每天学一个 Linux 命令（47）：df"
author: "民工哥技术之路"
date: 2021-02-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=3&sn=c44ff4d5d97546adfd0aadd2e33a3939&chksm=e918c65ade6f4f4c04c6e649572b4c3548f01facd5cc2310fc38a9dbce443fa00ddb549436d9#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（46）：du](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508774&idx=3&sn=54843e2fcc2592025a0450569ea511e7&chksm=e918c63ade6f4f2c051b7ef35342077b06bc310a05cf40a949180913762edf961e1dbff08f6d&scene=21#wechat_redirect)

## 命令简介

df 命令用于显示磁盘的相关信息。df（Disk Free）的首字母组合，用来显示文件系统磁盘空间的使用情况。

默认显示单位为KB。可以使用 df 命令来查看硬盘被占用了多少空间，目前还剩下多少空间。

## 命令语法

```
df [OPTION]... [FILE]...
```

## 选项说明

```
-a  #包括所有的文件系统
--block-size=<区块大小>  #以指定的区块大小来显示区块数目
-h  #以可读的方式显示信息
-i  #查看inode的信息
-k  #指定区块大小为1024字节
-l  #仅显示本地端的文件系统
-m  #指定区块大小为1048576字节
--no-sync  #在获取磁盘使用信息前，不要执行sync指令
-P  #使用POSIX的输出格式
--sync  #在获取磁盘使用信息前，先执行sync指令
-t<文件系统类型>或--type=<文件系统类型>  #仅显示指定文件系统类型的磁盘信息
-T  #查看文件系统的类型
--help  #打印帮助信息
--version  #打印版本信息
```

## 应用举例

查看整个文件系统磁盘空间使用情况

```
[root@centos7 ~]# df
Filesystem              1K-blocks    Used Available Use% Mounted on
devtmpfs                   486068       0    486068   0% /dev
tmpfs                      497840       0    497840   0% /dev/shm
tmpfs                      497840    7784    490056   2% /run
tmpfs                      497840       0    497840   0% /sys/fs/cgroup
/dev/mapper/centos-root  17811456 1875036  15936420  11% /
/dev/sda1                 1038336  170064    868272  17% /boot
tmpfs                       99572       0     99572   0% /run/user/0

Filesystem  #Linux 系统中的文件系统
1K-blocks   #文件系统的大小，用 1K 大小的块来表示
Used        #以1K大小的块所表示的已使用数量
Available   #以1K大小的块所表示的可用空间的数量
Use%        #文件系统中已使用的百分比
Mounted on  #文件系统的挂载点
```

以更可读的方式查看文件系统磁盘空间使用情况

```
[root@centos7 ~]# df -h
Filesystem               Size  Used Avail Use% Mounted on
devtmpfs                 475M     0  475M   0% /dev
tmpfs                    487M     0  487M   0% /dev/shm
tmpfs                    487M  7.7M  479M   2% /run
tmpfs                    487M     0  487M   0% /sys/fs/cgroup
/dev/mapper/centos-root   17G  1.8G   16G  11% /
/dev/sda1               1014M  167M  848M  17% /boot
tmpfs                     98M     0   98M   0% /run/user/0
```

以MB为单位显示

```
[root@centos7 ~]# df -m
Filesystem              1M-blocks  Used Available Use% Mounted on
devtmpfs                      475     0       475   0% /dev
tmpfs                         487     0       487   0% /dev/shm
tmpfs                         487     8       479   2% /run
tmpfs                         487     0       487   0% /sys/fs/cgroup
/dev/mapper/centos-root     17394  1832     15563  11% /
/dev/sda1                    1014   167       848  17% /boot
tmpfs                          98     0        98   0% /run/user/0
```

显示inode的信息

```
[root@centos7 ~]# df -i
Filesystem               Inodes IUsed   IFree IUse% Mounted on
devtmpfs                 121517   385  121132    1% /dev
tmpfs                    124460     1  124459    1% /dev/shm
tmpfs                    124460   726  123734    1% /run
tmpfs                    124460    16  124444    1% /sys/fs/cgroup
/dev/mapper/centos-root 8910848 50320 8860528    1% /
/dev/sda1                524288   332  523956    1% /boot
tmpfs                    124460     1  124459    1% /run/user/0
```

显示文件系统类型

```
[root@centos7 ~]# df -T
Filesystem              Type     1K-blocks    Used Available Use% Mounted on
devtmpfs                devtmpfs    486068       0    486068   0% /dev
tmpfs                   tmpfs       497840       0    497840   0% /dev/shm
tmpfs                   tmpfs       497840    7784    490056   2% /run
tmpfs                   tmpfs       497840       0    497840   0% /sys/fs/cgroup
/dev/mapper/centos-root xfs       17811456 1875036  15936420  11% /
/dev/sda1               xfs        1038336  170064    868272  17% /boot
tmpfs                   tmpfs        99572       0     99572   0% /run/user/0
```

显示指定文件系统类型的信息

```
[root@centos7 ~]# df -t xfs
Filesystem              1K-blocks    Used Available Use% Mounted on
/dev/mapper/centos-root  17811456 1875036  15936420  11% /
/dev/sda1                 1038336  170064    868272  17% /boot
```

排除指定文件系统，再显示其它文件系统的信息

```
[root@centos7 ~]# df -x xfs
Filesystem     1K-blocks  Used Available Use% Mounted on
devtmpfs          486068     0    486068   0% /dev
tmpfs             497840     0    497840   0% /dev/shm
tmpfs             497840  7784    490056   2% /run
tmpfs             497840     0    497840   0% /sys/fs/cgroup
tmpfs              99572     0     99572   0% /run/user/0
```

[每天学一个 Linux 命令（44）：uptime](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=3&sn=aa63ec3aaf8bf38c778a3daa52ab0d4b&chksm=e918c742de6f4e5491248378c8c7e7c122f2133d506f2c95175b8d7ff508f44f6f64ac238b0b&scene=21#wechat_redirect)

[每天学一个 Linux 命令（45）：stat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=3&sn=1385f0387df3ef9840e0f50c35897ec5&chksm=e918c7f3de6f4ee540888face974bc808da1d35ea7880e0bf9ca9aa6dd7b23f7bfb155a5d3f5&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见了，MySQL！性能被 MariaDB 吊打..](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=1&sn=a831ad8a8d676fddd11cbb8f1779da03&chksm=e918c7f3de6f4ee5b1bb3dee36a72932e688c2099c2899b17eb28a2e28a1ea26cd76f5a92aa2&scene=21#wechat_redirect)

[再见了，收费的 Navicat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=1&sn=19020fa5c68494383a14b2f08cd5f273&chksm=e918c56ade6f4c7c5781b0725ae8be8fecb2fed82ece41e17b679f0f304fd27275b17f08e0ed&scene=21#wechat_redirect)

[入职腾讯第九年，我辞职了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=1&sn=8a8f23ee362263c2125486b9a5ff9f77&chksm=e918bacbde6f33ddd8cd8a2fad15509acf1b05370561b03bad9d1cebad10cbd07816cd7873b1&scene=21#wechat_redirect)

[Linux 网卡 bond 的七种模式详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=2&sn=f2a5ba2d0c6a21a9c5f45fd6e24e8ea9&chksm=e918c7f3de6f4ee57a661660316d8fba13a4bf67e1a135ced74886d5d6337e95511110db903a&scene=21#wechat_redirect)

[Ceph 架构及性能优化](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=2&sn=dcf3d9ba077cb0add5fe01e65507d3fa&chksm=e918c742de6f4e54625383972b6b3de2c69f95918586aa78f1dcac15b1d153a3137ab921d8a3&scene=21#wechat_redirect)

[图文详解 Git 工作原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=2&sn=36bcbd46a1539d2939ca4dce9a0828da&chksm=e918c4b5de6f4da378ad358fdb7c3e812b94aa508457cf837ab6247b45fd1718fc90b389abfa&scene=21#wechat_redirect)

[采用 jenkins pipeline 实现自动构建并部署至 k8s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=2&sn=2ac39b210daa1a5c348cefc82aaddecc&chksm=e918c5a8de6f4cbe312a64cfa171d1f0ebbb3d7fde9c0ea8b52f2933ec66b92bc7d853b3808c&scene=21#wechat_redirect)

[Docker 图形化管理工具使用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508774&idx=2&sn=8802a06a3f2cc1617ff5e32353b11c2d&chksm=e918c63ade6f4f2c6aeaddfad813000b9f0a3a5ae5b535f39976e47bdc1df2bbec05c337d5ca&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
