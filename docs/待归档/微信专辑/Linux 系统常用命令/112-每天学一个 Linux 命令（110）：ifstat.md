---
title: "每天学一个 Linux 命令（110）：ifstat"
author: "民工哥技术之路"
date: 2021-04-12
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511686&idx=3&sn=c69cc72d725dfa32b39e234aa82a46bb&chksm=e918cb9ade6f428cc3356cd4c4e2c9f501f264ba6464c251e60fa62017a350bc88f6a3a915f0#rd
tags: [wechat]
---
## 命令简介

ifstat 命令用于统计网络接口流量状态，能比较简单看网络流量。ifstat 可以整齐地打印出网络接口统计信息，还可以用来禁用指定的网络接口。

## 语法格式

```
ifstat [OPTIONS]
```

## 选项说明

```
-a  #监测能检测到的所有网络接口的状态信息
-z  #隐藏流量是无的接口
-h  #显示帮助信息
-j  #用JSON格式输出信息
-n  #关闭显示周期性出现的头部信息
-t  #在每一行的开头加一个时间戳
-T  #报告所有监测接口的全部带宽
-w  #用指定的列宽
-W  #如果内容比终端窗口的宽度还要宽就自动换行
-S  #在同一行保持状态更新（不滚动不换行）
-q  #安静模式
-v  #显示版本信息
-d  #指定一个驱动来收集状态信息
```

## 应用举例

常见应用

```
[root@centos7 ~]# ifstat
#kernel
Interface        RX Pkts/Rate    TX Pkts/Rate    RX Data/Rate    TX Data/Rate  
                 RX Errs/Drop    TX Errs/Drop    RX Over/Rate    TX Coll/Rate  
lo                 40261 0         40261 0         2014K 0         2014K 0      
                       0 0             0 0             0 0             0 0      
ens33             385230 0        283301 0        44144K 0        77585K 0      
                       0 14            0 0             0 0             0 0    
```

监控指定接口

```
[root@centos7 ~]# ifstat   ens33
#kernel
Interface        RX Pkts/Rate    TX Pkts/Rate    RX Data/Rate    TX Data/Rate  
                 RX Errs/Drop    TX Errs/Drop    RX Over/Rate    TX Coll/Rate  
ens33                118 0            44 0          8712 0          5414 0      
                       0 0             0 0             0 0             0 0   
```

[每天学一个 Linux 命令（106）：openssl](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511545&idx=2&sn=2ef9c5690b3b525de478bf358f3d2419&chksm=e918c8e5de6f41f30ee081093517b6d3b0e01e91a2961df6f5ec890497e3d3e8ea7d86ce9693&scene=21#wechat_redirect)

[每天学一个 Linux 命令（107）：sar](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511545&idx=3&sn=55b53dc61bf2f96d2746518d99214c05&chksm=e918c8e5de6f41f3b42dee48490eadadeff5c5ac25bcc9c7bf493240dbdfb33e51d0405d9d2d&scene=21#wechat_redirect)

[每天学一个 Linux 命令（108）：iptraf](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=3&sn=612f84df7a5016bc10014741fed0c005&chksm=e918cb16de6f4200e958b4801ff8dcc50540838419765ca9ee3e1fccc85b543a690d97345cc0&scene=21#wechat_redirect)

![](112-每天学一个 Linux 命令（110）：ifstat/img_001.jpeg)

![](112-每天学一个 Linux 命令（110）：ifstat/img_002.jpeg)

![](112-每天学一个 Linux 命令（110）：ifstat/img_003.jpeg)

[新版 Win10 来了！网友：要被丑哭了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=1&sn=0f935bdba7bbe6cd6c2f8f81fef76c05&chksm=e918cb16de6f42009ef27a0bb0fcff1680e095035a5b6978cf0050f4b4ebdd7c682cbcfeb177&scene=21#wechat_redirect)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

# [超实用！送你 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)
