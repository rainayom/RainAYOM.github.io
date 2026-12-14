---
title: "每天学习一个 Linux 命令（111）：mpstat"
author: "民工哥技术之路"
date: 2021-04-13
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=3&sn=32e8e359e216e3dbadec05e4f2c7aa1c&chksm=e918cbf6de6f42e03f286a7c29c394773e8d1ca61cbd39eb3ac9f73d7fd9d6f65c9bb7c3f04f#rd
tags: [wechat]
---
## 命令简介

mpstat（Multi-Processor Statistics） 命令用于显示各个可用CPU的状态统计。是一个实时监控工具，与vmstat类似，但只能监控CPU的整体性能状态。

```
[root@centos7 ~]# mpstat
-bash: mpstat: command not found
[root@centos7 ~]# yum install sysstat -y
```

## 语法格式

```
mpstat [ options ]
```

## 选项说明

```
-P  #指定CPU编号
```

## 应用举例

列出端口

```
[root@centos7 ~]# mpstat
Linux 3.10.0-1127.18.2.el7.x86_64 (centos7)  03/28/2021  _x86_64_ (1 CPU)

11:14:29 AM  CPU    %usr   %nice    %sys %iowait    %irq   %soft  %steal  %guest  %gnice   %idle
11:14:29 AM  all    1.61    0.00    0.48    0.05    0.00    0.07    0.00    0.00    0.00   97.79
```

字段说明

```
%user      
#在internal时间段里，用户态的CPU时间(%)，不包含nice值为负进程  (usr/total)*100
%nice      
#在internal时间段里，nice值为负进程的CPU时间(%)(nice/total)*100
%sys       
#在internal时间段里，内核时间(%)(system/total)*100
%iowait    
#在internal时间段里，硬盘IO等待时间(%) (iowait/total)*100
%irq         
#在internal时间段里，硬中断时间(%)(irq/total)*100
%soft       
#在internal时间段里，软中断时间(%)(softirq/total)*100
%idle       
#在internal时间段里，CPU除去等待磁盘IO操作外的因为任何原因而空闲的时间闲置时间(%) (idle/total)*100
```

[每天学一个 Linux 命令（108）：iptraf](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=3&sn=612f84df7a5016bc10014741fed0c005&chksm=e918cb16de6f4200e958b4801ff8dcc50540838419765ca9ee3e1fccc85b543a690d97345cc0&scene=21#wechat_redirect)

[每天学一个 Linux 命令（109）：iostat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511686&idx=2&sn=5737fcb01ef3014e05b787bc790e28f7&chksm=e918cb9ade6f428cc8b39c51d538b92fe5aeb8f61ec8c9133f79163405a2004daa5aad7c87dd&scene=21#wechat_redirect)

[每天学一个 Linux 命令（110）：ifstat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511686&idx=3&sn=c69cc72d725dfa32b39e234aa82a46bb&chksm=e918cb9ade6f428cc3356cd4c4e2c9f501f264ba6464c251e60fa62017a350bc88f6a3a915f0&scene=21#wechat_redirect)

![](113-每天学习一个 Linux 命令（111）：mpstat/img_001.jpeg)

![](113-每天学习一个 Linux 命令（111）：mpstat/img_002.jpeg)

![](113-每天学习一个 Linux 命令（111）：mpstat/img_003.jpeg)

[新版 Win10 来了！网友：要被丑哭了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=1&sn=0f935bdba7bbe6cd6c2f8f81fef76c05&chksm=e918cb16de6f42009ef27a0bb0fcff1680e095035a5b6978cf0050f4b4ebdd7c682cbcfeb177&scene=21#wechat_redirect)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

# [超实用！送你 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)
