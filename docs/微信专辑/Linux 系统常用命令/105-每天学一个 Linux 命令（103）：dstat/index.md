---
title: "每天学一个 Linux 命令（103）：dstat"
author: "民工哥技术之路"
date: 2021-04-08
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=3&sn=0c04d1dda26d472bd64efecef8a3340c&chksm=e918c87ade6f416c3bf96e75555e3d81a209b6261c4fcde612ff516a57d259e359694077f8b0#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

dstat 命令是一个用来替换 vmstat、iostat、netstat、nfsstat 和 ifstat 这些命令的工具，通用的系统资源统计工具，是一个全能系统信息统计工具。

```
[root@centos7 ~]# dstat
-bash: dstat: command not found
[root@centos7 ~]# yum install dstat -y
```

dstat特点

- 结合了vmstat，iostat，ifstat，netstat以及更多的信息
- 实时显示统计情况
- 在分析和排障时可以通过启用监控项并排序
- 模块化设计
- 使用python编写的，更方便扩展现有的工作任务
- 容易扩展和添加你的计数器（请为此做出贡献）
- 包含的许多扩展插件充分说明了增加新的监控项目是很方便的
- 可以分组统计块设备/网络设备，并给出总数
- 可以显示每台设备的当前状态
- 极准确的时间精度，即便是系统负荷较高也不会延迟显示
- 显示准确地单位和和限制转换误差范围
- 用不同的颜色显示不同的单位
- 显示中间结果延时小于1秒
- 支持输出CSV格式报表，并能导入到Gnumeric和Excel以生成图形

## 语法格式

```
dstat [-afv] [options..] [delay [count]]
```

## 选项说明

```
-c  #显示CPU系统占用，用户占用，空闲，等待，中断，软件中断等信息
-C  #可按需分别显示cpu状态
-d  #显示磁盘读写数据大小
-n  #显示网络状态
-N  #指定要显示的网卡
-l  #显示系统负载情况
-m  #显示内存使用情况
-g  #显示页面使用情况
-p  #显示进程状态
-s  #显示交换分区使用情况
-S  #类似D/N
-r  #I/O请求情况
-y  #系统状态
--ipc     #显示ipc消息队列，信号等信息
--socket  #用来显示tcp udp端口状态
--output 文件  #把状态信息以csv的格式重定向到指定的文件中
```

## 应用举例

```
[root@centos7 ~]# dstat
You did not select any stats, using -cdngy by default.
----total-cpu-usage---- -dsk/total- -net/total- ---paging-- ---system--
usr sys idl wai hiq siq| read  writ| recv  send|  in   out | int   csw 
  1   0  98   0   0   0|6268B 1784B|   0     0 |   0     0 |  44    39 
  0   0 100   0   0   0|   0     0 | 120B  842B|   0     0 |  50    68 
  0   0  99   1   0   0|   0     0 | 244B  362B|   0     0 |  53    61 
  1   1  98   0   0   0|   0    20k| 152B  362B|   0     0 |  54    55 
  1   0  99   0   0   0|   0     0 |  60B  362B|   0     0 |  42    54 
```

输出显示的信息，默认情况下分五个区域：

```
--total-cpu-usage --CPU使用率
usr  #用户空间的程序所占百分比
sys  #系统空间程序所占百分比
ide  #空闲百分比
wai  #等待磁盘I/O所消耗的百分比
hiq  #硬中断次数
siq  #软中断次数

--dsk/total--磁盘统计
read  #读总数
writ  #写总数

--net/total-- 网络统计
recv  #网络收包总数
send  #网络发包总数

--paging-内存分页统计
in  #pagein（换入）
out #page out（换出）

--system--系统信息
int  #中断次数
csw  #上下文切换
```

![](assets/img_001.gif)

监控 swap，process，sockets，filesystem 并显示监控的时间

```
[root@centos7 ~]# dstat -tsp --socket --fs
```

![](assets/img_002.png)查看全部内存占用情况

```
[root@centos7 ~]# dstat -g -l -m -s --top-mem
```

![](assets/img_003.png)查看 dstat 能使用的所有参数

```
[root@centos7 ~]# dstat --list
internal:
 aio, cpu, cpu24, disk, disk24, disk24old, epoch, fs, int, int24, io, ipc, load, lock, mem, 
 net, page, page24, proc, raw, socket, swap, swapold, sys, tcp, time, udp, unix, vm
/usr/share/dstat:
 battery, battery-remain, cpufreq, dbus, disk-tps, disk-util, dstat, dstat-cpu, dstat-ctxt, 
 dstat-mem, fan, freespace, gpfs, gpfs-ops, helloworld, innodb-buffer, innodb-io, innodb-ops, 
 lustre, memcache-hits, mysql-io, mysql-keys, mysql5-cmds, mysql5-conn, mysql5-io, 
 mysql5-keys, net-packets, nfs3, nfs3-ops, nfsd3, nfsd3-ops, ntp, postfix, power, proc-count, 
 qmail, rpc, rpcd, sendmail, snooze, squid, test, thermal, top-bio, top-bio-adv, 
 top-childwait, top-cpu, top-cpu-adv, top-cputime, top-cputime-avg, top-int, top-io, 
 top-io-adv, top-latency, top-latency-avg, top-mem, top-oom, utmp, vm-memctl, vmk-hba, 
 vmk-int, vmk-nic, vz-cpu, vz-io, vz-ubc, wifi
```

## dstat插件功能

```
-–disk-util    #显示某一时间磁盘的忙碌状况
-–freespace    #显示当前磁盘空间使用率
-–proc-count   #显示正在运行的程序数量
-–top-bio      #指出块I/O最大的进程
-–top-cpu      #图形化显示CPU占用最大的进程
-–top-io       #显示正常I/O最大的进程
-–top-mem      #显示占用最多内存的进程
```

![](assets/img_004.gif)

[每天学一个 Linux 命令（100）：iotop](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=3&sn=24939d9a3f73b48f49f3af1353b3f0b7&chksm=e918c9acde6f40badfeb2654c42cfc5d6af59f5e20a14d78984b4209b783b28b5fdb076aed81&scene=21#wechat_redirect)

[每天学一个 Linux 命令（101）：pstree](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=2&sn=bc76f7455e4786dbcee2fcd416b9ff56&chksm=e918c9ccde6f40da46a4ca2b4a6ffff8843b5797b01b6af07b88ee2c64b072711e73b14b4a33&scene=21#wechat_redirect)

[每天学一个 Linux 命令（102）：tac](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=3&sn=aed085c1bf6edd4f68ab7c3cf33bf9ec&chksm=e918c9ccde6f40dab747dd00998cd64b95820d505b3a6c23e2f4422d5aa4a0454656bbb023c3&scene=21#wechat_redirect)

![](assets/img_005.jpeg)

![](assets/img_006.jpeg)

![](assets/img_007.jpeg)

# [超实用！这 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)

[武汉最最最牛逼的 IT 公司全在这了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=1&sn=8d90fa979f92f2f4f641863d4779f170&chksm=e918c9bade6f40acddff99aad278f1e54ba544276cb6355c43dd757f728e79fb771a0ce382a8&scene=21#wechat_redirect)

[全网最新、最详细的无坑部署最小化 K8S 集群教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[技术公司与非技术公司的区别，太真实了…](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511070&idx=1&sn=44f42ef70fa3cc3535c5173f4423588d&chksm=e918c902de6f401467329a87d6ac615cdbe8167b236d78ef5f4e5d4d7516c3b5c67d2e2e6bf8&scene=21#wechat_redirect)

[重磅！华为突发巨变](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=1&sn=837ac4d6d94de567e674e9e2f6524272&chksm=e918c942de6f40541e6d59797530f1ea8f33723e256cbc26887b70c23c25f138dcd91d25f245&scene=21#wechat_redirect)

[精心整理！面试必问的 kafka 知识点](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511053&idx=2&sn=94e494c5bedf0da4ba422420cacb3ed7&chksm=e918c911de6f400737153e871fef36244dea9c2d7ee423ba89e27b659750b158a7b99aee7213&scene=21#wechat_redirect)

[MySQL 与 PostgreSQL 比较，哪个更好、用哪个？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=2&sn=9f3a189bb1e9b9215bafbee6b2490079&chksm=e918c9acde6f40ba730d3d7db0870cba987ab92e9ba2947f4974e21001ff0aaa6cfb582da4cf&scene=21#wechat_redirect)

[Kubernetes 集群管理工具 K9S](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=2&sn=202da04302a9c2d1e14d709f3a833b06&chksm=e918ce9dde6f478b9b83c31898277473b747c6719bbbf81ad95350695201e619e4eb4379ead7&scene=21#wechat_redirect)

![](assets/img_008.png)

![](assets/img_009.gif)
