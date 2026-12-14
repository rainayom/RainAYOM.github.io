---
title: "Nginx 服务器 Linux 内核参数优化详解"
author: "民工哥技术之路"
date: 2024-06-25
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247557235&idx=2&sn=6bf7285245ce9da817e905cb4c43ddb7&chksm=e919856fde6e0c799dc690e8e4df4d86201d32f15414a018073b7de4e020a9326c31066687f6#rd
tags: [wechat]
---
由于默认的 Linux 内核参数考虑的是最通用的场景，这明显不符合用于支持高并发访问的 Web 服务器的定义，所以需要修改 Linux 内核参数，使得 Nginx 可以拥有更高的性能。

在优化内核时，可以做的事件很多，不过，我们通常会根据业务特点来进行调整，当Nginx作为静态Web内容服务器、反向代理服务器或是提供图片缩略功能（实时压缩图片）的服务器时，其内核参数的调整都是不同的。

这里只针对最通用的使 Nginx 支持更多并发([**只知道 Nginx 牛逼！却不知道它怎么支持百万并发？**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247551542&idx=1&sn=436bedc41efbe17d0e8c28541bdd1fbc&chksm=e9186f2ade6fe63cc018cf79535fefa17402df1ee0a2835ccbd6f0f2ba4e23663eada93150cc&scene=21#wechat_redirect))请求的 TCP 网络参数做简单说明。

首先，需要修改`/etc/sysctl.conf`来更改内核参数，例如，最常用的配置：

```
#原有字段 
net.ipv4.tcp_syncookies = 1 
#新增字段 
fs.file-max = 999999 
net.ipv4.tcp_tw_reuse = 1 
net.ipv4.tcp_keepalive_time = 600 
net.ipv4.tcp_fin_timeout = 30 
net.ipv4.tcp_max_tw_buckets = 5000 
net.ipv4.ip_local_port_range = 1024 61000 
net.ipv4.ip_local_reserved_ports = 34733，35738，45487，46520，57557，53207，53478
net.ipv4.tcp_rmem = 10240 87380 12582912 
net.ipv4.tcp_wmem = 10240 87380 12582912 
net.core.netdev_max_backlog = 8096 
net.core.rmem_default = 6291456 
net.core.wmem_default = 6291456 
net.core.rmem_max = 12582912 
net.core.wmem_max = 12582912 
net.ipv4.tcp_max_syn_backlog = 1024
```

上面的参数意义解释如下：然后执行`sysctl -p`命令，使上述参数生效。

```
fs.file-max = 999999  #这个参数表示进程（比如一个worker进程）可以同时打开的最大句柄数，这个参数直线限制最大并发连接数，需根据实际情况配置。

net.ipv4.tcp_tw_reuse = 1  #这个参数设置为1，表示允许将TIME-WAIT状态的socket重新用于新的TCP连接，这对于服务器来说很有意义，因为服务器上总会有大量TIME-WAIT状态的连接。

net.ipv4.tcp_keepalive_time = 600  #这个参数表示当keepalive启用时，TCP发送keepalive消息的频度。默认是2小时，若将其设置的小一些，可以更快地清理无效的连接。

net.ipv4.tcp_fin_timeout = 30  #这个参数表示当服务器主动关闭连接时，socket保持在FIN-WAIT-2状态的最大时间。

net.ipv4.tcp_max_tw_buckets = 5000  #这个参数表示操作系统允许TIME_WAIT套接字数量的最大值，如果超过这个数字，TIME_WAIT套接字将立刻被清除并打印警告信息。该参数默认为180 000，过多的TIME_WAIT套接字会使Web服务器变慢。

net.ipv4.tcp_max_syn_backlog = 1024  #这个参数标示TCP三次握手建立阶段接受SYN请求队列的最大长度，默认为1024，将其设置得大一些可以使出现Nginx繁忙来不及accept新连接的情况时，Linux不至于丢失客户端发起的连接请求。

net.ipv4.ip_local_port_range = 1024 61000  #这个参数定义了在UDP和TCP连接中本地（不包括连接的远端）端口的取值范围。

net.ipv4.tcp_rmem = 10240 87380 12582912  #这个参数定义了TCP接受缓存（用于TCP接受滑动窗口）的最小值、默认值、最大值。

net.ipv4.tcp_wmem = 10240 87380 12582912 #这个参数定义了TCP发送缓存（用于TCP发送滑动窗口）的最小值、默认值、最大值。

net.core.netdev_max_backlog = 8096 #当网卡接受数据包的速度大于内核处理的速度时，会有一个队列保存这些数据包。这个参数表示该队列的最大值。

net.core.rmem_default = 6291456 #这个参数表示内核套接字接受缓存区默认的大小。
net.core.wmem_default = 6291456 #这个参数表示内核套接字发送缓存区默认的大小。
net.core.rmem_max = 12582912  #这个参数表示内核套接字接受缓存区的最大大小。
net.core.wmem_max = 12582912  #这个参数表示内核套接字发送缓存区的最大大小。
net.ipv4.tcp_syncookies = 1  #该参数与性能无关，用于解决TCP的SYN攻击。
```

注意：滑动窗口的大小与套接字缓存区会在一定程度上影响并发连接的数目。每个TCP连接都会为维护TCP滑动窗口而消耗内存，这个窗口会根据服务器的处理速度收缩或扩张。

参数`net.core.wmem_max = 12582912`的设置，需要平衡物理内存的总大小、Nginx并发处理的最大连接数量而确定。

当然，如果仅仅为了提供并发量使服务器不出现`Out Of Memory`问题而去降低滑动窗口大小，那么**并不合适**，因为滑动窗过小会影响大数据量的传输速度。

`net.core.rmem_default = 6291456`、`net.core.wmem_default = 6291456`、`net.core.rmem_max = 12582912`和`net.core.wmem_max = 12582912`这4个参数的设置需要**根据我们的业务特性以及实际的硬件成本**来综合考虑。

Nginx **并发处理的最大连接**量由`nginx.conf`中的`work_processes`和`work_connections`参数决定。

Nginx 是一款面向性能设计的HTTP服务器，相较于Apache、lighttpd具有占有内存少，稳定性高等优势。与旧版本（<=2.2）的apache不同，nginx不采用每客户机一线程的设计模型，而是充分使用异步逻辑，削减了上下文调度开销，所以并发服务能力更强。整体采用模块化设计，有丰富的模块库和第三方模块库，配置灵活。

![](009-Nginx 服务器 Linux 内核参数优化详解/img_002.jpeg)

在 Linux 操作系统下，nginx 使用 epoll 事件模型，得益于此，nginx 在 Linux 操作系统下效率相当高。同时 Nginx 在 OpenBSD 或 FreeBSD 操作系统上采用类似于 epoll 的高效事件模型 kqueue。

> *链接：https://cnblogs.com/zhangmingcheng/p/15031185.html*
