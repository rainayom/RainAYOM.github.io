---
title: "值得收藏！介绍15个Linux下 CPU 监控工具"
author: "民工哥技术之路"
date: 2020-05-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247494142&idx=2&sn=a3f722d351b4c2b5caf55b6289ecbc57&chksm=e9188ce2de6f05f4aa0963865f6f156db77f506a7f0b2d0714748fe111c3dab16e304c20b395#rd
tags: [wechat]
---
## 1. top

### 1.1 /proc/loadavg

```
9.53 9.12 8.37 3/889 28165
```

### 1.2 top使用

```
us：user，统计nice小于等于0的用户空间进程，也即优先级为100~120。
ni：nice，统计nice大于0的用户空间进程，也即优先级为121~139。
sys：system，统计内核态运行时间，不包括中断。
id：idle，几系统处于空闲态。
wa：iowait，统计io等待时间。
hi：hardware interrupt，统计硬件中断时间。
si：software interrupt，统计软中断时间。
st：steal
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_002.jpeg)

## **2. perf**

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_003.png)

## **3. sar和ksar**

```
# 将 ENABLED=“false“ 改为ENABLED=“true“
$ sudo gedit /etc/
default
/sysstat
# 修改sar的周期等配置
$ sudo gedit /etc/cron.d/sysstat
# 重启sar服务
$ sudo /etc/init.d/sysstat restart
# sar log存放目录
$ ls -l /
var
/log/sysstat/
```

```
LC_ALL=C sar -A > sar.txt
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_004.jpeg)

```
sar 1 100-----------------所有cpu合一的统计信息
sar -P ALL 1 100--------包括cpu合一以及单个cpu的统计信息
sar -B 1 100---------------paging统计信息
sar -b 1 100---------------块设备IO统计信息
sar -d 1 100---------------块设备活动统计信息
sar -F 1 100----------------挂载的文件系统统计信息
sar -r ALL------------------ 显示详细的内存使用统计信息
sar -S ------------------------显示swap空间使用情况统计信息
sar -w----------------------- 显示进程创建以及进程切换统计信息
sar -W-----------------------显示swap换入换出统计信息。
```

## 4. mpstat

```
$ mpstat -P ALL 10 20
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_005.png)

## **5. uptime**

```
11:15:41 up 82 days, 20:34, 8 users, load average: 0.28, 0.40, 0.43
```

## **6. vmstat**

```
procs -----------memory---------- ---swap-- -----io---- -system-- ------cpu-----
 r b   swpd free buff cache si so    bi bo   in cs us sy id wa st
1  0 472576 228688 559092 1061756    0    0     9    39    1    0  8  4 87  0  0
1  0 472576 228184 559100 1061756    0    0     0    13 1532 3395 10  6 84  0  0
1  0 472576 229308 559100 1061616    0    0     0     0 1446 3449 10  5 85  0  0
0  0 472576 229592 559108 1061616    0    0     0     6 1419 3474 10  5 85  0  0
1  0 472576 229804 559108 1061616    0    0     0     0 1446 3439 10  5 85  0  0
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_006.jpeg)

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_007.jpeg)

## 7. pidstat

### 7.1 查看CPU使用情况

```
# 显示所有的进程统计信息，包括idle进程。
pidstat -p ALL

# 更加详细的显示了线程统计信息。
pidstat -p ALL -t

# 周期采样和采样次数
pidstat [option] interval [count]
```

### 7.2 查看内存使用情况

```
15时18分21秒 UID    PID  minflt/s  majflt/s  VSZ   RSS   %MEM  Command
15时18分21秒 0     1    0.02    0.00  185316   3028  0.08  systemd
15时18分21秒 0     2    0.00    0.00    0    0   0.00  kthreadd
15时18分21秒 0     4    0.00    0.00    0    0   0.00  kworker/0:0H
15时18分21秒 0     6    0.00    0.00    0    0   0.00  mm_percpu_wq
15时18分21秒 0      7    0.00    0.00    0    0   0.00  ksoftirqd/0
15时18分21秒 0     8    0.00    0.00    0    0   0.00  rcu_sched
```

### 7.3 查看磁盘使用情况

```
15时20分40秒 UID       PID   kB_rd/s   kB_wr/s kB_ccwr/s iodelay  Command
15时20分40秒 0         1     -1.00     -1.00     -1.00 243523129  systemd
15时20分40秒 0         2     -1.00     -1.00     -1.00       0  kthreadd
15时20分40秒 0         4     -1.00     -1.00     -1.00       0  kworker/0:0H
15时20分40秒 0         6     -1.00     -1.00     -1.00       0  mm_percpu_wq
15时20分40秒 0         7     -1.00     -1.00     -1.00 714512328679  ksoftirqd/0
15时20分40秒 0         8     -1.00     -1.00     -1.00 417757303594  rcu_sched
```

- kB_rd/s: 每秒进程从磁盘读取的数据量(以kB为单位)。
- kB_wr/s: 每秒进程向磁盘写的数据量(以kB为单位)。
- kB_ccwr/s：每秒进程被取消向磁盘写的数据量(以kB为单位)。
- Command:：拉起进程对应的命令。

## **8. time**

```
2401940638 32606752 nomachine_6.0.80_1.exe
# 整个操作总耗时,0.263-0.094-0.011=0.158是IO等待耗时。
real    0m0.263s
# 用户态耗时
user 0m0.094s
# 内核态耗时
sys 0m0.011s
2401940638 32606752 nomachine_6.0.80_1.exe
# 第二次执行就可以看出等待IO操作的时间基本上没有了。
real    0m0.098s
user 0m0.097s
sys 0m0.000s
```

## **9. cpustat**

```
# 显示Load Avg信息和平均频率等
Load Avg 0.66 0.54 0.49, Freq Avg. 1.46 GHz, 4 CPUs online
# 进程切换次数、硬中断、软中断等等统计信息。
# CPU占用率、用户空间和内核空间占用率等。
3791.1 Ctxt/s, 1709.9 IRQ/s, 1800.0 softIRQ/s, 0.0 new tasks/s, 1 running, 0 blocked
  %CPU %USR %SYS PID S CPU Time Task
25.74  25.74   0.00 11435 R 3  2.29w /usr/bin/python3
15.84  15.84   0.00  9445 S 0  1.49w /usr/lib/xorg/Xorg
10.89   9.90   0.99  2722 S 1  1.05w compiz
7.92   0.00   7.92 32352 S 2 16.60s [kworker/2:1]
0.99   0.00   0.99 32397 R 1  0.01s cpustat
0.99   0.99   0.00 11046 S 2 16.20h compiz
0.99   0.99   0.00  1317 S 0  8.76h /usr/NX/bin/nxnode.bin
0.99   0.00   0.99 10293 S 1  1.24m [kworker/1:2]
64.36  53.47  10.89 Total
Load Avg 0.66 0.54 0.49, Freq Avg. 1.75 GHz, 4 CPUs online
2834.8 Ctxt/s, 1190.9 IRQ/s, 1183.3 softIRQ/s, 0.0 new tasks/s, 4 running, 0 blocked
  %CPU %USR %SYS PID S CPU Time Task
25.76  25.76   0.00 11435 R 3  2.29w /usr/bin/python3
18.18  18.18   0.00  9445 S 0  1.49w /usr/lib/xorg/Xorg
7.58   7.58   0.00  2722 S 1  1.05w compiz
6.06   0.00   6.06 32352 S 2 16.64s [kworker/2:1]
1.52   0.00   1.52 32397 R 1  0.02s cpustat
1.52   0.00   1.52     8 S 0  3.00h [rcu_sched]
1.52   0.00   1.52 18409 S 0  1.16m update-notifier
62.12  51.52  10.61 Total
Distribution of CPU utilisation (per Task):
% CPU Utilisation Count (%)
0.00 - 1.97       706  98.88
1.97 - 3.94         0   0.00
3.94 - 5.91         0   0.00
5.91 - 7.88         2   0.28
7.88 - 9.85         0   0.00
9.85 - 11.82         0   0.00
11.82 - 13.79         1   0.14
13.79 - 15.76         0   0.00
15.76 - 17.73         1   0.14
17.73 - 19.70         1   0.14
19.70 - 21.67         0   0.00
21.67 - 23.64         0   0.00
23.64 - 25.61         2   0.28
25.61 - 27.57         0   0.00
27.58 - 29.54         0   0.00
29.55 - 31.51         0   0.00
31.52 - 33.48         0   0.00
33.48 - 35.45         0   0.00
35.45 - 37.42         0   0.00
37.42 - 39.39         1   0.14
Distribution of CPU utilisation (per CPU):----------------------------------------------各CPU占用率，分用户空间和内核空间。
 CPU# USR% SYS%
0  17.37   1.20
1   8.98   2.40
2   0.60   7.19
3  25.75   0.00
```

## **10. htop**

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_008.jpeg)

## **11. atop**

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_009.jpeg)

## **12. glances**

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_010.jpeg)

## **13. nmon**

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_011.jpeg)

## **14. pcp-gui**

```
$ sudo apt install pcp pcp-gui
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_012.png)

## **15. collectl和colplot**

### 15.1 collectl使用

```
sudo apt-get install collectl
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_013.png)

```
b – buddy info (内存碎片)
c – 所有CPU的合一统计信息；C - 单个CPU的统计信息。
d – 整个文件系统Disk合一统计信息；C - 单个磁盘的统计信息。
f – NFS V3 Data
i – Inode and File System
j – 显示每个CPU的Interrupts触发情况；J - 显示每个中断详细触发情况。
l – Lustre
m – 显示整个系统Memory使用情况；M - 按node显示内存使用情况。
n – 显示整个系统的Networks使用情况；N - 分网卡显示网络使用情况。
s – Sockets
t – TCP
x – Interconnect
y – 对系统所有Slabs (系统对象缓存)使用统计信息；Y - 每个slab使用的详细信息。
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_014.png)

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_015.png)

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_016.png)

### 15.2 colplot使用

```
$suod systemctl reload apache2
$sudo systemctl restart apache2
```

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_017.png)

![](019-值得收藏！介绍15个Linux下 CPU 监控工具/img_018.png)

> 作者：Arnold Lu

> 链接：https://www.cnblogs.com/arnoldlu/p/9462221.html

end

最新整理的 **2TB** 技术干货：包括**架构师实战教程、大数据、Docker容器、系统运维、数据库、redis、MongoDB、电子书、Java基础课程、Java实战项目、ELK Stack、机器学习、BAT面试精讲视频**等。只需在**「****民工哥技术之路」**微信公众号对话框回复关键字：**1024**即可获取全部资料。
