---
title: "Nginx为什么高效？一文搞明白Nginx核心原理"
author: "民工哥技术之路"
date: 2019-10-02
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490458&idx=3&sn=96dcec75c47a58ea935bf559f687be5f&chksm=e91b7e86de6cf790c3306f8bb36ec5117d383fb3a98a5937d5c5f1f49ad8e308cbf8cdb59402#rd
tags: [wechat]
---
每天**10点**为你分享不一样的干货

![](068-Nginx为什么高效？一文搞明白Nginx核心原理/img_002.png) [**读者福利！多达 2048G 各种资源免费赠送**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490223&idx=5&sn=ae26450d2006d7f086c729495b406b6a&chksm=e91b7fb3de6cf6a5b22940c673e0b5f57ae9c8c8aa7f3d753802fa278ecb07d218c0ac4d4bf4&scene=21#wechat_redirect)![](068-Nginx为什么高效？一文搞明白Nginx核心原理/img_003.png)

# Nginx 的进程模型

![](068-Nginx为什么高效？一文搞明白Nginx核心原理/img_004.jpeg)

Nginx 服务器，正常运行过程中：

- 多进程：一个 Master 进程、多个 Worker 进程
- Master 进程：管理 Worker 进程
- 对外接口：接收外部的操作（信号）
- 对内转发：根据外部的操作的不同，通过信号管理 Worker
- 监控：监控 worker 进程的运行状态，worker 进程异常终止后，自动重启 worker 进程
- Worker 进程：所有 Worker 进程都是平等的
- 实际处理：网络请求，由 Worker 进程处理；
- Worker 进程数量：在 nginx.conf 中配置，一般设置为核心数，充分利用 CPU 资源，同时，避免进程数量过多，避免进程竞争 CPU 资源，增加上下文切换的损耗。

**思考：**

- 请求是连接到 Nginx，Master 进程负责处理和转发？
- 如何选定哪个 Worker 进程处理请求？请求的处理结果，是否还要经过 Master 进程？

![](068-Nginx为什么高效？一文搞明白Nginx核心原理/img_005.jpeg)

# HTTP 连接建立和请求处理过程：

- Nginx 启动时，Master 进程，加载配置文件
- Master 进程，初始化监听的 socket
- Master 进程，fork 出多个 Worker 进程
- Worker 进程，竞争新的连接，获胜方通过三次握手，建立 Socket 连接，并处理请求

**Nginx 高性能、高并发：**

1. Nginx 采用：多进程 + 异步非阻塞方式（IO 多路复用 epoll）
2. 请求的完整过程：
3. 建立连接
4. 读取请求：解析请求
5. 处理请求
6. 响应请求
7. 请求的完整过程，对应到底层，就是：读写 socket 事件

Nginx 的事件处理模型

request：Nginx 中 http 请求。

基本的 HTTP Web Server 工作模式：

1. 接收请求：逐行读取请求行和请求头，判断段有请求体后，读取请求体
2. 处理请求
3. 返回响应：根据处理结果，生成相应的 HTTP 请求（响应行、响应头、响应体）

Nginx 也是这个套路，整体流程一致。

![](068-Nginx为什么高效？一文搞明白Nginx核心原理/img_006.jpeg)

# 模块化体系结构

![](068-Nginx为什么高效？一文搞明白Nginx核心原理/img_007.jpeg)

nginx的模块根据其功能基本上可以分为以下几种类型：

- event module: 搭建了独立于操作系统的事件处理机制的框架，及提供了各具体事件的处理。包括ngx_events_module， ngx_event_core_module和ngx_epoll_module等。nginx具体使用何种事件处理模块，这依赖于具体的操作系统和编译选项。
- phase handler: 此类型的模块也被直接称为handler模块。主要负责处理客户端请求并产生待响应内容，比如ngx_http_static_module模块，负责客户端的静态页面请求处理并将对应的磁盘文件准备为响应内容输出。
- output filter: 也称为filter模块，主要是负责对输出的内容进行处理，可以对输出进行修改。例如，可以实现对输出的所有html页面增加预定义的footbar一类的工作，或者对输出的图片的URL进行替换之类的工作。
- upstream: upstream模块实现反向代理的功能，将真正的请求转发到后端服务器上，并从后端服务器上读取响应，发回客户端。upstream模块是一种特殊的handler，只不过响应内容不是真正由自己产生的，而是从后端服务器上读取的。
- load-balancer: 负载均衡模块，实现特定的算法，在众多的后端服务器中，选择一个服务器出来作为某个请求的转发服务器。

版权申明：文章源自原文：http://ningg.top/nginx-series-principle/，版权归原创者所有。除非无法确认，我们都会标明作者及出处，如有侵权烦请告知，我们会立即删除并表示歉意，谢谢。
