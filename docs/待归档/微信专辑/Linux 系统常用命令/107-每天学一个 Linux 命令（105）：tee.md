---
title: "每天学一个 Linux 命令（105）：tee"
author: "民工哥技术之路"
date: 2021-04-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511496&idx=3&sn=5943241f17f7d17af937fbc6df514a11&chksm=e918c8d4de6f41c2e7d3832ecd3c417c21c247c626821bd3843bf8bfcff9059785270d727ab4#rd
tags: [wechat]
---
## 命令简介

tee 命令用于从标准输入读取，然后写入文件或标准输出和文件。一般用于需要同时查看数据内容并输出到文件时使用。

## 语法格式

```
tee [OPTION]... [FILE]...
```

## 选项说明

```
-a   #追加到文件中而不是覆盖
-i   #忽略中断信号（Ctrl+c中断操作无效）
-p   #诊断写入非管道的错误
--output-error[=MODE]    #设置写错误时的行为
--help                   #显示帮助信息并退出
--version                #显示版本信息并退出
```

MODE参数

```
'warn'           #当写入到任何输出报错时诊断
'warn-nopipe'    #当写入到任何输出（而不是管道）报错时诊断
'exit'           #当写入到任何输出报错时退出
'exit-nopipe'    #当写入到任何输出（而不是管道）报错时退出
```

## 应用举例

列出当前目录中所有文件扩展名为.tar.gz的文件，每行一个文件， 然后将内容传输给 wc 对行进行计数并输出数字。通过管道传输到 tee 后再将输出写入终端，并将相同的信息写入文件 tee.txt。如果 tee.txt 已经存在，它将被覆盖，如果不存在，将被创建。

```
[root@centos7 ~]# ls -l *.tar.gz
-rw-r--r-- 1 root root 13034487 Aug 30  2020 goInception-linux-amd64-v1.2.3.tar.gz
-rw-r--r-- 1 root root  9363314 Aug  5  2020 httpd-2.4.46.tar.gz
-rw-r--r-- 1 root root 31674465 Mar 10 09:42 mysql_backup.tar.gz
-rw-r--r-- 1 root root   398872 Mar 28 00:11 netcat-0.7.1.tar.gz
[root@centos7 ~]# ls -l *.tar.gz | wc -l
4
[root@centos7 ~]# ls -l *.tar.gz | wc -l | tee tee.txt
4
[root@centos7 ~]# cat tee.txt
4
```

tee.txt 已经存在，它将被覆盖

```
[root@centos7 ~]# cat tee.txt 
4
[root@centos7 ~]# ls -1 *.txt | wc -l 
3
[root@centos7 ~]# ls -l *.txt | wc -l |tee tee.txt
3
[root@centos7 ~]# cat tee.txt 
3
```

追加内容

```
[root@centos7 ~]# cat tee.txt 
3
[root@centos7 ~]# ls -1 *.tar.gz | wc -l
4
[root@centos7 ~]# ls -1 *.tar.gz | wc -l | tee -a tee.txt
4
[root@centos7 ~]# cat tee.txt 
3
4
```

[每天学一个 Linux 命令（101）：pstree](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=2&sn=bc76f7455e4786dbcee2fcd416b9ff56&chksm=e918c9ccde6f40da46a4ca2b4a6ffff8843b5797b01b6af07b88ee2c64b072711e73b14b4a33&scene=21#wechat_redirect)

[每天学一个 Linux 命令（102）：tac](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=3&sn=aed085c1bf6edd4f68ab7c3cf33bf9ec&chksm=e918c9ccde6f40dab747dd00998cd64b95820d505b3a6c23e2f4422d5aa4a0454656bbb023c3&scene=21#wechat_redirect)

[每天学一个 Linux 命令（103）：dstat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=3&sn=0c04d1dda26d472bd64efecef8a3340c&chksm=e918c87ade6f416c3bf96e75555e3d81a209b6261c4fcde612ff516a57d259e359694077f8b0&scene=21#wechat_redirect)

![](107-每天学一个 Linux 命令（105）：tee/img_001.jpeg)

![](107-每天学一个 Linux 命令（105）：tee/img_002.jpeg)

![](107-每天学一个 Linux 命令（105）：tee/img_003.jpeg)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

# [超实用！送你 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)
