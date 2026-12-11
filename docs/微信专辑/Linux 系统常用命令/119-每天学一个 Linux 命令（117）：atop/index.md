---
title: "每天学一个 Linux 命令（117）：atop"
author: "民工哥技术之路"
date: 2021-04-16
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512104&idx=3&sn=83b4ee0a5c2e0a0d5610908550572c2a&chksm=e918d534de6f5c227332477be731deda53554ac65e2420867b3142fcb8ee9720ac588939f573#rd
tags: [wechat]
---
**点击下方公众号「关注」和「星标」**

回复“1024”获取独家整理的学习资料！

## 命令简介

atop 命令是一款监控 Linux 系统资源与进程的工具，非内部命令，需要安装。

```
[root@centos7 ~]# atop
-bash: atop: command not found
[root@centos7 ~]# yum install atop -y

#Debian && Ubuntu
apt-get install atop

#Fedora
dnf install atop
```

atop 是以一定的频率记录系统的运行状态，所采集的数据包含系统资源(CPU、内存、磁盘和网络)使用情况和进程运行情况，并能以日志文件的方式保存在磁盘中，服务器出现问题后，我们可获取相应的atop日志文件进行分析，atop是一款开源软件。

## 语法格式

```
atop -w  file  [-S] [-a] [interval [samples]]
atop -r [file] [-b [YYYYMMDD]hhmm] [-e [YYYYMMDD]hhmm] [-flags]
```

## 选项说明

进程图的快捷键

```
g  #默认输出
m  #内存相关输出
d  #磁盘相关输出
n  #网络相关输出
c  #命令行输出
u  #查看对应的用户资源使用情况
p  #显示所有每个进程的所有信息占用情况（disk、mem、io）
P（大写） #正则匹配，显示所有匹配到的进程
q  #退出
```

## 应用举例

![](assets/img_001.png)

```
[root@centos7 ~]# atop
ATOP - centos7              2021/03/29  08:33:28              ----------------              10s elapsed
PRC |  sys    0.18s |  user   0.35s  | #proc     95  |  #tslpu     0 |  #zombie    0  | #exit    0  |
CPU |  sys  1% |  user  3%  | irq  0%  |  idle     96% |  wait   0%  | ipc notavail  |
CPL |  avg1    0.27 |  avg5    0.13  | avg15   0.13  |  csw     1088 |  intr     954  | numcpu     1  |
MEM |  tot   972.3M |  free  203.3M  | cache 563.1M  |  buff    2.1M |  slab   83.8M  | hptot   0.0M  |
SWP |  tot     2.0G |  free    2.0G  | swcac   0.0M  |               |  vmcom 266.0M  | vmlim   2.5G  |
NET |  transport    |  tcpi   1  | tcpo       1  |  udpi       1 |  udpo       1  | tcpao      0  |
NET |  network      |  ipi   17  | ipo    3  |  ipfrw    0 |  deliv     17  | icmpo      1  |
NET |  ens33   ---- |  pcki  20  | pcko       5  |  sp    0 Mbps |  si    6 Kbps  | so    1 Kbps  |

   PID SYSCPU  USRCPU RDELAY   VGROW  RGROW   RDDSK  WRDSK  ST  EXC  THR  S CPUNR   CPU CMD         1/1
 18378  0.08s   0.33s  0.11s      0K     0K      0K     0K  --    -    3  S     0    4% python3
 27620  0.04s   0.02s  0.00s   0K     0K  0K     0K  --    -    1  R     0    1% atop
 27664  0.04s   0.00s  0.02s   0K     0K  0K     0K  --    -    1  S     0    0% kworker/0:1
   404  0.02s   0.00s  0.05s      0K     0K      0K     0K  --    -    1  R     0    0% xfsaild/dm-0
   872  0.00s   0.00s  0.00s      0K     0K      0K     0K  --    -    5  S     0    0% tuned
 19670  0.00s   0.00s  0.00s      0K     0K      0K     0K  --    -    1  S     0    0% sshd
   870  0.00s   0.00s  0.00s      0K     0K      0K     0K  --    -    3  S     0    0% rsyslogd
     1  0.00s   0.00s  0.00s      0K     0K  0K     0K  --    -    1  S     0    0% systemd
     6  0.00s   0.00s  0.09s   0K     0K  0K     0K  --    -    1  S     0    0% ksoftirqd/0
     9  0.00s   0.00s  0.29s   0K     0K  0K     0K  --    -    1  R     0    0% rcu_sched
 26820  0.00s   0.00s  0.00s   0K     0K  0K     0K  --    -    1  S     0    0% kworker/0:2
```

###### 输出信息的详细说明如下

```
ATOP列：该列显示了主机名、信息采样日期和时间点

PRC列：该列显示进程整体运行情况
sys、usr字段  #进程在内核态和用户态的运行时间
proc字段      #进程总数
zombie字段    #僵死进程的数量
exit字段      #atop采样周期期间退出的进程数量

CPU列：该列显示CPU整体(即多核CPU作为一个整体CPU资源)的使用情况

sys、usr字段   #CPU被用于处理进程时，进程在内核态、用户态所占CPU的时间比例
irq字段   #CPU被用于处理中断的时间比例
idle字段  #CPU处在完全空闲状态的时间比例
wait字段  #CPU处在“进程等待磁盘IO导致CPU空闲”状态的时间比例

cpu列：该列显示某一核cpu的使用情况

CPL列：该列显示CPU负载情况
avg1、avg5和avg15字段  #过去1分钟、5分钟和15分钟内运行队列中的平均进程数量
csw字段   #上下文交换次数
intr字段  #中断发生次数

MEM列：该列显示内存的使用情况
tot字段    #物理内存总量
free字段   #空闲内存的大小
cache字段  #用于页缓存的内存大小
buff字段   #用于文件缓存的内存大小
slab字段   #系统内核占用的内存大小

SWP列：该列显示交换空间的使用情况
tot字段   #交换区总量
free字段  #空闲交换空间大小

PAG列：该列显示虚拟内存分页情况
swin、swout字段  #换入和换出内存页数

DSK列：该列显示磁盘使用情况
sda字段   #磁盘设备标识
busy字段  #磁盘忙时比例
read、write字段  #读、写请求数量

NET列：显示网络状况，包括传输层(TCP和UDP)、IP层以及各活动的网口信息

XXXi 字段  #各层或活动网口收包数目
XXXo 字段  #各层或活动网口发包数目
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

[火了！这款免费、开源的终端资源监控器是真的牛逼](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512031&idx=1&sn=a27adb968fa1aabc0b99a67dcc721a66&chksm=e918cac3de6f43d517dd2e94d7fa86b71a5a9751d7f69bcf4dbd54e26d14f9d6c73e66f4dde5&scene=21#wechat_redirect)

[学会这 11 条，你离 Git 大神就不远了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)

[堕落了！经典软件下载网站被查](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=1&sn=12441f64e36dbbcc62bd17ae10b75c88&chksm=e918cbf6de6f42e05a68fac87f8f44e8e58124f0135d732af83346001cef1920d1d98440e18f&scene=21#wechat_redirect)

[新版 Win10 来了！网友：要被丑哭了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=1&sn=0f935bdba7bbe6cd6c2f8f81fef76c05&chksm=e918cb16de6f42009ef27a0bb0fcff1680e095035a5b6978cf0050f4b4ebdd7c682cbcfeb177&scene=21#wechat_redirect)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

[Kubernetes 之 kubectl 使用指南](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512031&idx=2&sn=bdf5928d387e22d023663add710c8abe&chksm=e918cac3de6f43d5ce403f1032034b81439740ab7c6a2421b3f18c3b56ec6676dd53f1398881&scene=21#wechat_redirect)

[Kubernetes 之 YAML 语法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=2&sn=a7d8593664ca65dd59753d9b5468696e&chksm=e918cbf6de6f42e0670d0d9531c2a4d98788dab74af28217d4bfa0762efaa6f11d3bf785a405&scene=21#wechat_redirect)

[Kubernetes 之 Pod 实现原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=2&sn=cc8aa9ddbf373a41af579186cd889574&chksm=e918cb16de6f42003fe7d8fdc623c246daf2beff249166e225e6fb5c045c88bd82d24f7673d7&scene=21#wechat_redirect)

[每天学一个 Linux 命令（113）：dnf](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512025&idx=2&sn=abc45d3250584982cc582e7b0a0c8a33&chksm=e918cac5de6f43d3e2414770b606e65b47d46a9ae1d0b74543757a799e6f786fc01a8119c16e&scene=21#wechat_redirect)

![](assets/img_005.gif)
