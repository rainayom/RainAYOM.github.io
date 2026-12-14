---
title: "每天学一个 Linux 命令（102）：tac"
author: "民工哥技术之路"
date: 2021-04-07
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=3&sn=aed085c1bf6edd4f68ab7c3cf33bf9ec&chksm=e918c9ccde6f40dab747dd00998cd64b95820d505b3a6c23e2f4422d5aa4a0454656bbb023c3#rd
tags: [wechat]
---
## 命令简介

tac 命令用于按相反顺序逐行连接和打印文件内容。

和 cat 命令一样，将每个文件连接到标准输出，但顺序相反，逐行打印，首先打印最后一行。这对于检查按时间顺序排列的日志文件很有用（例如），其中文件的最后一行包含最新的信息。

## 语法格式

```
tac [OPTION] ... [FILE] ... 
```

## 选项说明

```
-b          #在之前而不是之后连接分隔符
-r          #将分隔符作为基础正则表达式（BRE）处理
-s          #使用STRING作为分隔符代替默认的换行符
--help      #显示帮助信息并退出
--version   #显示版本信息并退出
```

## 应用举例

反向输出一个文件，从最后一行开始到第一行（与cat对比显示）

```
[root@centos7 ~]# tac test.txt 
This is also also a test line
This is also a test line
This is also a test line
This is a test line
This is a test line
This is a test line
[root@centos7 ~]# cat test.txt 
This is a test line
This is a test line
This is a test line
This is also a test line
This is also a test line
This is also also a test line
```

[每天学一个 Linux 命令（98）：crontab](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=2&sn=a1011bb3c9b37c2785de7d09e181d103&chksm=e918c9bade6f40ac2394e0f462155e09c1e1579c63cd45803282105de2a6814737e006908892&scene=21#wechat_redirect)

[每天学一个 Linux 命令（99）：nohup](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=3&sn=07e44cd596c8354808f45db9911fd331&chksm=e918c9bade6f40ac42f47a04a30c656801a6eddffff168e1ee54830ef90fa6a5b933efe1d4ca&scene=21#wechat_redirect)

[每天学一个 Linux 命令（100）：iotop](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=3&sn=24939d9a3f73b48f49f3af1353b3f0b7&chksm=e918c9acde6f40badfeb2654c42cfc5d6af59f5e20a14d78984b4209b783b28b5fdb076aed81&scene=21#wechat_redirect)

![](104-每天学一个 Linux 命令（102）：tac/img_001.jpeg)

![](104-每天学一个 Linux 命令（102）：tac/img_002.jpeg)

![](104-每天学一个 Linux 命令（102）：tac/img_003.jpeg)

# [实用！这 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)
