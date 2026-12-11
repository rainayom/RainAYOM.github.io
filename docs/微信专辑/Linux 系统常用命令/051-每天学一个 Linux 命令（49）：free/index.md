---
title: "每天学一个 Linux 命令（49）：free"
author: "民工哥技术之路"
date: 2021-03-01
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=3&sn=855e5925882fc4137ea590f645a68f47&chksm=e918c6d5de6f4fc36587250265dcbc5901c25145483021c28ebf3bc980a24188387b8d0452e3#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（48）：top](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=3&sn=acf8055d38b85b5a11f55b30e676da8a&chksm=e918c647de6f4f51b07c9f5e4f9c78e01abf8e58e2b09cb7dd10ec04c96d646050851cd6db65&scene=21#wechat_redirect)

## 命令简介

free 命令用于显示内存的使用情况，显示可用和已用物理内存和交换内存的总数，以及内核使用的缓冲区。

## 语法格式

```
free [options]
```

## 选项说明

```
-b #以Byte为单位显示内存使用情况
-k #以KB为单位显示内存使用情况
-m #以MB为单位显示内存使用情况
-g #以GB为单位显示内存使用情况
-o #不显示缓冲区调节列
-s<间隔秒数> #持续观察内存使用状况
-t #显示内存总和列
-V #显示版本信息
```

## 应用举例

查看内存使用的总和

```
[root@centos7 ~]# free -t
              total        used        free      shared  buff/cache   available
Mem:         995684      124784      473344        7784      397556      698328
Swap:       2097148           0     2097148
Total:      3092832      124784     2570492
```

周期性打印出内存使用信息

```
[root@centos7 ~]# free -s 10
              total        used        free      shared  buff/cache   available
Mem:         995684      124780      473344        7784      397560      698332
Swap:       2097148           0     2097148

              total        used        free      shared  buff/cache   available
Mem:         995684      124780      473344        7784      397560      698332
Swap:       2097148           0     2097148

              total        used        free      shared  buff/cache   available
Mem:         995684      124780      473344        7784      397560      698332
Swap:       2097148           0     2097148

              total        used        free      shared  buff/cache   available
Mem:         995684      124780      473344        7784      397560      698332
Swap:       2097148           0     2097148
```

显示内存使用情况

```
[root@centos7 ~]# free -m
              total        used        free      shared  buff/cache   available
Mem:            972         121         462           7         388         682
Swap:          2047           0        2047

结果信息详细说明如下：
total #内存总和
used  #已经使用的内存
free  #空闲的内存
shared  #当前已经废弃不用
Buffer/cache  #缓存内存数
available     #实际可用内存数
```

Linux 在内存管理方面做的非常的好，系统在运行一段时间后，会将暂时用不到的内存转为 buff/cache，这样在程序使用到这一部分数据时，能够很快的取出，从而提高系统的运行效率。如果你看到服务器内存剩余的非常少，不必担心，真正剩余的内存是 free+buff/cache的和才是实际可用的内存。如果应用程序需要内存空间时，Linux 会将缓存让出给程序使用，从而使内存达到最大化的利用率。

当大量的缓存占用内存空间时，应用程序就会使用到sawp交换分区，这样会使得系统的运行变慢，从而影响整体运行效率。

所以，这个时候我们需要手动去释放内存，释放内存的时候，首先执行命令 sync 将所有正在内存中的缓冲区写到磁盘中，其中包括已经修改的文件 inode、已延迟的块 I/O 以及读写映射文件，从而确保文件系统的完整性。

```
sync
 
echo 1 > /proc/sys/vm/drop_caches
 
echo 0 > /proc/sys/vm/drop_caches
```

Swap 是指交换分区，当可用内存少于额定值的时候，就会开会进行交换。额定值信息如下

```
[root@centos7 ~]# cat /proc/meminfo
MemTotal:         995684 kB
MemFree:          473460 kB
MemAvailable:     698452 kB
Buffers:            2108 kB
Cached:           321280 kB
SwapCached:            0 kB
Active:           229996 kB
Inactive:         132264 kB
Active(anon):      39304 kB
Inactive(anon):     7352 kB
Active(file):     190692 kB
Inactive(file):   124912 kB
Unevictable:           0 kB
Mlocked:               0 kB
SwapTotal:       2097148 kB
SwapFree:        2097148 kB
Dirty:                 0 kB
Writeback:             0 kB
AnonPages:         38904 kB
Mapped:            20988 kB
Shmem:              7784 kB
Slab:              99432 kB
SReclaimable:      74176 kB
SUnreclaim:        25256 kB
KernelStack:        3728 kB
PageTables:         3280 kB
NFS_Unstable:          0 kB
Bounce:                0 kB
WritebackTmp:          0 kB
CommitLimit:     2594988 kB
Committed_AS:     230116 kB
VmallocTotal:   34359738367 kB
VmallocUsed:      177420 kB
VmallocChunk:   34359310332 kB
Percpu:            22528 kB
HardwareCorrupted:     0 kB
AnonHugePages:      8192 kB
CmaTotal:              0 kB
CmaFree:               0 kB
HugePages_Total:       0
HugePages_Free:        0
HugePages_Rsvd:        0
HugePages_Surp:        0
Hugepagesize:       2048 kB
DirectMap4k:       69504 kB
DirectMap2M:      978944 kB
DirectMap1G:           0 kB
```

[每天学一个 Linux 命令（46）：du](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508774&idx=3&sn=54843e2fcc2592025a0450569ea511e7&chksm=e918c63ade6f4f2c051b7ef35342077b06bc310a05cf40a949180913762edf961e1dbff08f6d&scene=21#wechat_redirect)

[每天学一个 Linux 命令（47）：df](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=3&sn=c44ff4d5d97546adfd0aadd2e33a3939&chksm=e918c65ade6f4f4c04c6e649572b4c3548f01facd5cc2310fc38a9dbce443fa00ddb549436d9&scene=21#wechat_redirect)

在本公众号后台回复  **学命令** 可以查看往期文章去系统学习Linux系统命令。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[一款好用到爆的工具！网友们直呼 666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=1&sn=e653bf939e05f19ef1e11318fed81f9e&chksm=e918c647de6f4f51609a5e03033c77b1312f971d0598dab99bcd99bddf56447d57fe85f17ed4&scene=21#wechat_redirect)

[记住！看小电影前一定要检查一下域名是不是 HTTPS 的，不然....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=1&sn=5c159fbde47dba6e6b117523ce9402f2&chksm=e918c65ade6f4f4cdde0992c71bdb0e03d933956fd1727b00617397e96a696cf91f970191ba9&scene=21#wechat_redirect)

[再见了，MySQL！性能被 MariaDB 吊打..](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=1&sn=a831ad8a8d676fddd11cbb8f1779da03&chksm=e918c7f3de6f4ee5b1bb3dee36a72932e688c2099c2899b17eb28a2e28a1ea26cd76f5a92aa2&scene=21#wechat_redirect)

[再见了，收费的 Navicat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=1&sn=19020fa5c68494383a14b2f08cd5f273&chksm=e918c56ade6f4c7c5781b0725ae8be8fecb2fed82ece41e17b679f0f304fd27275b17f08e0ed&scene=21#wechat_redirect)

[速度快，性能好！压缩神器 zstd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=2&sn=5793e1cbf0cbe106e497e3dd358e3d99&chksm=e918c647de6f4f5109a2140531a948afed5881ba523563a13ec1293738eb4e9cc3e98709a334&scene=21#wechat_redirect)

[Redis 性能测试工具介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=2&sn=82eef6b17ab3f10f1da48be91807534b&chksm=e918c65ade6f4f4c75a1a4a14d8f2b10e901b8e641c1b543e24c902b8a874beca8fb832149e5&scene=21#wechat_redirect)

[Docker 图形化管理工具使用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508774&idx=2&sn=8802a06a3f2cc1617ff5e32353b11c2d&chksm=e918c63ade6f4f2c6aeaddfad813000b9f0a3a5ae5b535f39976e47bdc1df2bbec05c337d5ca&scene=21#wechat_redirect)

[Linux 网卡 bond 的七种模式详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=2&sn=f2a5ba2d0c6a21a9c5f45fd6e24e8ea9&chksm=e918c7f3de6f4ee57a661660316d8fba13a4bf67e1a135ced74886d5d6337e95511110db903a&scene=21#wechat_redirect)

[Ceph 架构及性能优化](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=2&sn=dcf3d9ba077cb0add5fe01e65507d3fa&chksm=e918c742de6f4e54625383972b6b3de2c69f95918586aa78f1dcac15b1d153a3137ab921d8a3&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
