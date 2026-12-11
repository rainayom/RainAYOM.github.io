---
title: "每天学一个 Linux 命令（66）：ss"
author: "民工哥技术之路"
date: 2021-03-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=3&sn=ac31bc4049d0c97ffe7b6efb78884740&chksm=e918c2e7de6f4bf190a8eb41a7700aa22b67a3178a9e96122241c30ade2652783bdb3dc60fe9#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

**推荐阅读：**[每天学一个 Linux 命令（65）：netstat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=3&sn=6912a97076e268fb15d62661c7898b68&chksm=e918c28fde6f4b9997f8805bee8fd70cd51eeb186df841cd2ba7a85e581ce323c3725cd9e69e&scene=21#wechat_redirect)

## 命令简介

ss 命令用于查看网络状态。ss 命令可以用来获取 socket 统计信息，它显示的信息和 netstat 命令显示的信息类似，但 ss 的优势在于它能够显示更多更详细的有关 TCP 和连接状态的信息，而且比 netstat 更快速更高效。

当服务器的 socket 连接数量变得非常大时，无论是使用 netstat 命令还是直接 cat /proc/net/tcp，执行速度都会很慢。当服务器维持的连接达到上万个的时候，使用 ss命令比netstat 更节省时间。

## 语法格式

```
ss [OPTIONS]
ss [ OPTIONS ] [ FILTER ]
```

## 选项说明

```
-h   #打印帮助信息
-V   #程序版本信息
-n   #不解析服务名称
-r   #解析主机名
-a   #显示所有套接字（sockets）
-l   #显示监听状态的套接字（sockets）
-o   #显示计时器信息
-e   #显示详细的套接字（sockets）信息
-m   #显示套接字（socket）的内存使用情况
-p   #显示使用套接字（socket）的进程
-i   #显示 TCP内部信息
-s   #显示套接字（socket）使用概况
-4   #仅显示IPv4的套接字（sockets）
-6   #仅显示IPv6的套接字（sockets）
-0   #显示 PACKET 套接字（socket）
-t   #仅显示 TCP套接字（sockets）
-u   #仅显示 UCP套接字（sockets）
-d   #仅显示 DCCP套接字（sockets）
-w   #仅显示 RAW套接字（sockets）
-x   #仅显示 Unix套接字（sockets）
-f   #显示 FAMILY类型的套接字（sockets）
-D   #将原始TCP套接字（sockets）信息转储到文件
-F   #从文件中都去过滤器信息
```

## 应用举例

显示所有TCP连接信息

```
[root@CentOS7-1 ~]# ss -t -a
State      Recv-Q Send-Q     Local Address:Port                      Peer Address:Port                
LISTEN     0      128                    *:ssh                                  *:*                    
LISTEN     0      100            127.0.0.1:smtp                                 *:*                    
LISTEN     0      128            127.0.0.1:8125                                 *:*                    
LISTEN     0      128                    *:dnp-sec                              *:*                    
ESTAB      0      0          192.168.1.100:ssh                       192.168.1.93:59231                
LISTEN     0      128                 [::]:ssh                               [::]:*                    
LISTEN     0      100                [::1]:smtp                              [::]:*                    
LISTEN     0      128                [::1]:8125                              [::]:*                    
LISTEN     0      128                 [::]:dnp-sec                           [::]:*                    
```

显示所有UDP连接信息

```
[root@CentOS7-1 ~]# ss -u -a
State      Recv-Q Send-Q     Local Address:Port                      Peer Address:Port                
UNCONN     0      0              127.0.0.1:8125                                 *:*                    
UNCONN     0      0              127.0.0.1:323                                  *:*                    
UNCONN     0      0                  [::1]:8125                              [::]:*                    
UNCONN     0      0                  [::1]:323                               [::]:*    
```

显示Sockets 摘要信息

```
[root@CentOS7-1 ~]# ss -s
Total: 569 (kernel 1020)
TCP:   9 (estab 1, closed 0, orphaned 0, synrecv 0, timewait 0/0), ports 0

Transport Total     IP        IPv6
*   1020      -         -        
RAW   1         0         1        
UDP   4         2         2        
TCP   9         5         4        
INET   14        7         7        
FRAG   0         0         0        
```

```
#显示所有状态为established的SSH连接
[root@CentOS7-1 ~]# ss -o state established '( dport = :ssh or sport = :ssh )'
Netid  Recv-Q Send-Q       Local Address:Port                        Peer Address:Port                
tcp    0      52           192.168.1.100:ssh                         192.168.1.93:59231                 timer:(on,235ms,0)

ss -o state established '( dport = :smtp or sport = :smtp )' 
#显示所有状态为established的SMTP连接

ss -o state established '( dport = :http or sport = :http )' 
#显示所有状态为Established的HTTP连接
```

ss与netstat的效率对比

```
[root@CentOS7-1 ~]# time netstat -an|awk '/^tcp/{++S[$NF]}END{for(a in S) print a,S[a]}'  
LISTEN 8
ESTABLISHED 1

real 0m0.021s
user 0m0.009s
sys 0m0.009s
[root@CentOS7-1 ~]# time ss  -tan|awk 'NR>1{++S[$1]}END{for (a in S) print a,S[a]}'
LISTEN 8
ESTAB 1

real 0m0.009s
user 0m0.007s
sys 0m0.001s
```

查看TCP或UDP连接数的脚本

```
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh
Usage: sh  ./get_tcp_or_udp-connetios.sh [closed|closing|closewait|synrecv|synsent|finwait1|finwait2|listen|established|lastack|timewait]
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh timewait
0
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh listen
8
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh established
1
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh closed
0
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh closing
0
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh closewait
0
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh synrecv
0
[root@CentOS7-1 ~]# ./get_tcp_or_udp-connetios.sh lastack
0
```

有需要此脚本的读者，可以在本公众号后台对话框回复关键字【连接数脚本】下载本脚本。

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[彻夜怒肝！Docker 疑难杂症解决方案已撸完，快要裂开了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=1&sn=c78499a0684f7d7ef82bfdcedd4b4150&chksm=e918c28fde6f4b993d5a3ea0600b3a06b6cca768037425dae7142833c8f4cadfbae5dd9d0fc3&scene=21#wechat_redirect)

[蚂蚁金服 CEO 突然辞职！去向很意外。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=1&sn=d8354f065f446d3968238b26b040cfc3&chksm=e918c222de6f4b34a1ff3cf8ee02ea670c527aadcc55cd9b8dbb42b9d6c5008aa93c1a7c7a81&scene=21#wechat_redirect)

[再见 FTP/SFTP！下一代文件传输利器 Croc来 了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=1&sn=32e67afb406550e1ef6a6d9c75ac7689&chksm=e918c366de6f4a704487565617218264b15cd4b51a46fe7bc68766cc51505d35fc627ae41d7e&scene=21#wechat_redirect)

[比 ELK 更简洁、高效！企业级日志平台后起之秀 Graylog！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=1&sn=3efb5f41a49765596919e4f74d39fca7&chksm=e918c32fde6f4a39e9f252ae80628e58490bdb9995f43ac51cf97d10863e579649d4d2447a60&scene=21#wechat_redirect)

[搞懂这 9 步，DNS 访问原理就明明白白了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=2&sn=c84e80c45a4750f2c419d3f5efc2c570&chksm=e918c28fde6f4b9998414d055bb66e41cf6428dfbfe164b52af7b333011c91d7ba7a873e8595&scene=21#wechat_redirect)

[关于 Kubernetes 的这些原理，你一定要了解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509844&idx=2&sn=daa4fa549e9f139d0e16a14e79366a85&chksm=e918c248de6f4b5eb908c65748e916fd2cd2a3a422b0a61105b10c725f97a04771b3fe0a4d6b&scene=21#wechat_redirect)

[搞懂日志采集利器 Filebeat 并不难！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=2&sn=aa8c6f0dab0f7798193d844e7cc47965&chksm=e918c222de6f4b34f7c6c23feb31d8c5c1e3fc7e33a51e41851e00a987b58e98a2cc687c2f58&scene=21#wechat_redirect)

[这 5 种常用运维监控工具都不会？你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=2&sn=f787338f71d7a43bd49159cd6ce00aa6&chksm=e918c219de6f4b0faea8357e166ac712621cc4abbb9264b087bcaa659a349cf3cbaaa05020b8&scene=21#wechat_redirect)

[Docker 数据管理介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=2&sn=a1612d83aec08936950cc5bed3dc96af&chksm=e918c366de6f4a706cb9502afcb7f1e73911f053f4e4dadd17ccea1abd0e616e115e51024590&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
