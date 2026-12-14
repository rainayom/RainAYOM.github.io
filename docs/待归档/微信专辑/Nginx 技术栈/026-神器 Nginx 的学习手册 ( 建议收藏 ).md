---
title: "神器 Nginx 的学习手册 ( 建议收藏 )"
author: "民工哥技术之路"
date: 2022-01-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526976&idx=1&sn=a61ae2a40c37aca08b5f69be3296eb6c&chksm=e9180f5cde6f864a4a74a7de149282eb4547c2ef710fed67128c9a365bcf9bc635f863598fe9#rd
tags: [wechat]
---
无论是运维、开发、测试，Nginx技术栈的学习总是必不可少的，只是不同的岗位掌握的深度与广度不同而已。所以，民工哥利用周末休息时间，将往期推送的Nginx文章给大家重新整理出来，整理出成体系的Nginx知识体系，供大家学习与参考。

码字不易，如有帮助，请点在看与转发朋友圈支持一波，感谢！！！！

## Nginx 简介

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_001.png)

Nginx 是`开源`、`高性能`、`高可靠`的 `Web` 和`反向代理服务器`，而且支持热部署，几乎可以做到 7 * 24 小时不间断运行，即使运行几个月也不需要重新启动，还能在不间断服务的情况下对软件版本进行热更新。性能是 Nginx 最重要的考量，其占用内存少、并发能力强、能支持高达 5w 个并发连接数，最重要的是， Nginx 是免费的并可以商业化，配置使用也比较简单。

官方网站：http://www.nginx.org

## Nginx 特点

###### Web服务器

高性能的WEB服务器软件，与Apache相比，它支持更多的并发连接且占用服务器资源少，效率高

###### 反向代理或负载均衡服务器

作为负载均衡服务器，它可以作为HTTP SERVER或DB等服务的代理服务器，类似Haproxy代理软件的功能，Nginx的代理功能相对简单，效率也不及Haproxy，同时它也是一个优秀的邮件代理服务软件

###### 缓存服务器

Nginx还可以作缓存服务器，类似于专业的缓存软件功能

## Nginx 优缺点

###### Nginx 优点

- 高并发：能支持1-2万甚至更多的并发连接（静态小文件）
- 内存消耗少
- 可以做HTTP反向代理——负载均衡的功能
- 内置对集群节点服务器的健康性查功能，不过功能相对较弱
- 通过cache插件可以实现缓存软件能够实现的功能

###### Nginx 的缺点

Nginx 仅能支持http、https和Email协议，这样就在适用范围上面小些，这个是它的缺点

对后端服务器的健康检查，只支持通过端口来检测，不支持通过 url来检测。不支持 Session 的直接保持，但能通过 ip_hash 来解决

## Nginx 应用场景

Nginx 的最重要的几个使用场景：

- 静态资源服务，通过本地文件系统提供服务；
- 反向代理服务，延伸出包括缓存、负载均衡等；
- API 服务， OpenResty ；

对于前端来说 Node.js 并不陌生， Nginx 和 Node.js 的很多理念类似， HTTP 服务器、事件驱动、异步非阻塞等，且 Nginx 的大部分功能使用 Node.js 也可以实现，但 Nginx 和 Node.js 并不冲突，都有自己擅长的领域。Nginx 擅长于底层服务器端资源的处理（静态资源处理转发、反向代理，负载均衡等）， Node.js 更擅长上层具体业务逻辑的处理，两者可以完美组合。

用一张图表示：

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_002.png)

Nginx 到底可以做什么？[看完这篇你就懂了](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487762&idx=1&sn=4294d75003e02fbd1493376544814785&chksm=e91b740ede6cfd1864f8c21605535f0487ef14b4f876cf0d542be48b4fab99f396a65e4c16e8&token=964501543&lang=zh_CN&scene=21#wechat_redirect)！

更多关于Nginx常用场景应用配置可参考：

- [请务必收藏！Nginx 五大常见应用场景](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=1&sn=31082f7c17d04ff42002d988a30885e0&chksm=e918c0d7de6f49c107db26408a6199e7606e2ce746f5b949149b7f689eb2b086d318d99915b9&token=964501543&lang=zh_CN&scene=21#wechat_redirect)
- [彻底搞懂 Nginx 五大应用场景！出去吹牛逼再也不担心了](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247519147&idx=1&sn=dc9eb6f0944104e866cdd93223f1261d&chksm=e918eeb7de6f67a10eac232bd0858151abea83db191ab36d4085f77be7a8249646c5070ffc27&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

## Apache VS Nginx

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_003.png)

Apache和Nginx都属于Web服务器，两者都实现了HTTP 1.1协议。无论是选择哪个，都是根据应用场景来决定的，所以些文件仅从应用场景出发，来对比两者之间的各自特点。要让正确的工具，做出正确的事。

###### 功能对比

Nginx和Apache一样，都是HTTP服务器软件，在功能实现上都采用模块化结构设计，都支持通用的语言接口，如PHP、Perl、Python等，同时还支持正向和反向代理、虚拟主机、URL重写、压缩传输、SSL加密传输等。

- 在功能实现上，Apache的所有模块都支持动、静态编译，而Nginx模块都是静态编译的，
- 对FastCGI的支持，Apache对Fcgi的支持不好，而Nginx对Fcgi的支持非常好；
- 在处理连接方式上，Nginx支持epoll，而Apache却不支持；
- 在空间使用上，Nginx安装包仅仅只有几百K，和Nginx比起来Apache绝对是庞然大物。

###### Nginx相对apache的优点

- 轻量级，同样起web 服务，比apache 占用更少的内存及资源
- 静态处理，Nginx 静态处理性能比 Apache 高 3倍以上
- 抗并发，nginx 处理请求是异步非阻塞的，而apache则是阻塞型的，在高并发下nginx 能保持低资源低消耗高性能。在- - Apache+PHP（prefork）模式下，如果PHP处理慢或者前端压力很大的情况下，很容易出现Apache进程数飙升，从而拒绝服务的现象。
- 高度模块化的设计，编写模块相对简单
- 社区活跃，各种高性能模块出品迅速啊

###### apache相对nginx的优点

- rewrite，比nginx 的rewrite 强大
- 模块超多，基本想到的都可以找到
- 少bug，nginx的bug相对较多
- 超稳定
- Apache对PHP支持比较简单，Nginx需要配合其他后端用

更多更详细的比较说明请参考：[Apache VS Nginx，你选对了吗？](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247485944&idx=1&sn=53e78b00c35e07f3394377e5a2d7444e&chksm=e91b6ce4de6ce5f29a7a38a40ebaf7f27b1984a0748bb73231d44fc8400677a2aee7e05cc756&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

## Nginx 安装

本文以CentOS 7.x 系统为例，使用 yum 安装 Nginx。

```
yum install nginx -y
```

安装完成后，通过 rpm -ql nginx 命令查看 Nginx 的安装信息。

```
# Nginx配置文件
/etc/nginx/nginx.conf # nginx 主配置文件
/etc/nginx/nginx.conf.default

# 可执行程序文件
/usr/bin/nginx-upgrade
/usr/sbin/nginx

# nginx库文件
/usr/lib/systemd/system/nginx.service # 用于配置系统守护进程
/usr/lib64/nginx/modules # Nginx模块目录

# 帮助文档
/usr/share/doc/nginx-1.16.1
/usr/share/doc/nginx-1.16.1/CHANGES
/usr/share/doc/nginx-1.16.1/README
/usr/share/doc/nginx-1.16.1/README.dynamic
/usr/share/doc/nginx-1.16.1/UPGRADE-NOTES-1.6-to-1.10

# 静态资源目录
/usr/share/nginx/html/404.html
/usr/share/nginx/html/50x.html
/usr/share/nginx/html/index.html

# 存放Nginx日志文件
/var/log/nginx
```

###### 主要关注的文件夹有两个：

- /etc/nginx/conf.d/是子配置项存放处，/etc/nginx/nginx.conf 主配置文件会默认把这个文件夹中所有子配置项都引入；
- /usr/share/nginx/html/静态文件都放在这个文件夹，也可以根据你自己的习惯放在其他地方；

## Nginx 常用命令

###### systemctl 系统命令：

```
# 开机配置
systemctl enable nginx # 开机自动启动
systemctl disable nginx # 关闭开机自动启动

# 启动Nginx
systemctl start nginx # 启动Nginx成功后，可以直接访问主机IP，此时会展示Nginx默认页面

# 停止Nginx
systemctl stop nginx

# 重启Nginx
systemctl restart nginx

# 重新加载Nginx
systemctl reload nginx

# 查看 Nginx 运行状态
systemctl status nginx

# 查看Nginx进程
ps -ef | grep nginx

# 杀死Nginx进程
kill -9 pid # 根据上面查看到的Nginx进程号，杀死Nginx进程，-9 表示强制结束进程
```

###### Nginx 应用程序命令：

```
nginx -s reload  # 向主进程发送信号，重新加载配置文件，热重启
nginx -s reopen  # 重启 
Nginxnginx -s stop    # 快速关闭
nginx -s quit    # 等待工作进程处理完成后关闭
nginx -T         # 查看当前 Nginx 最终的配置
nginx -t         # 检查配置是否有问题
```

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_004.png)

## Nginx 配置文件

Nginx 的配置文件结构如下：

```
# main段配置信息
user  nginx;                        # 运行用户，默认即是nginx，可以不进行设置
worker_processes  auto;             # Nginx 进程数，一般设置为和 CPU 核数一样
error_log  /var/log/nginx/error.log warn;   # Nginx 的错误日志存放目录
pid        /var/run/nginx.pid;      # Nginx 服务启动时的 pid 存放位置

# events段配置信息
events {
    use epoll;     # 使用epoll的I/O模型(如果你不知道Nginx该使用哪种轮询方法，会自动选择一个最适合你操作系统的)
    worker_connections 1024;   # 每个进程允许最大并发数
}

# http段配置信息
# 配置使用最频繁的部分，代理、缓存、日志定义等绝大多数功能和第三方模块的配置都在这里设置
http { 
    # 设置日志模式
    log_format  main  '$remote_addr - $remote_user [$time_local] "$request" '
                      '$status $body_bytes_sent "$http_referer" '
                      '"$http_user_agent" "$http_x_forwarded_for"';

    access_log  /var/log/nginx/access.log  main;   # Nginx访问日志存放位置

    sendfile            on;   # 开启高效传输模式
    tcp_nopush          on;   # 减少网络报文段的数量
    tcp_nodelay         on;
    keepalive_timeout   65;   # 保持连接的时间，也叫超时时间，单位秒
    types_hash_max_size 2048;

    include             /etc/nginx/mime.types;      # 文件扩展名与类型映射表
    default_type        application/octet-stream;   # 默认文件类型

    include /etc/nginx/conf.d/*.conf;   # 加载子配置项
    
    # server段配置信息
    server {
     listen       80;       # 配置监听的端口
     server_name  localhost;    # 配置的域名
      
     # location段配置信息
     location / {
      root   /usr/share/nginx/html;  # 网站根目录
      index  index.html index.htm;   # 默认首页文件
      deny 172.168.22.11;   # 禁止访问的ip地址，可以为all
      allow 172.168.33.44；# 允许访问的ip地址，可以为all
     }
     
     error_page 500 502 503 504 /50x.html;  # 默认50x对应的访问页面
     error_page 400 404 error.html;   # 同上
    }
}
```

- main 全局配置，对全局生效；
- events 配置影响 Nginx 服务器与用户的网络连接；
- http 配置代理，缓存，日志定义等绝大多数功能和第三方模块的配置；
- server 配置虚拟主机的相关参数，一个 http 块中可以有多个 server 块；
- location 用于配置匹配的 uri ；
- upstream 配置后端服务器具体地址，负载均衡配置不可或缺的部分；

更多关于Nginx配置文件的介绍可以参考下列文章：

- [史上最全的Nginx配置参数中文说明](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490919&idx=2&sn=d1bbbf3974565aa1cb41c3e9a4f3826b&chksm=e91b787bde6cf16dd8e208ec07188578d2b68683b01d7fe395a4f0372134cf8c57746b07ea42&token=964501543&lang=zh_CN&scene=21#wechat_redirect)
- [Nginx 常用配置汇总！从入门到干活足矣](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247515262&idx=1&sn=10e9933f4fc78d48fbe32197d552d0ec&chksm=e918d962de6f50741ecb210762de462f22bc257148b3ef38b0231d3437b9a2668a16fe0ccabf&token=964501543&lang=zh_CN&scene=21#wechat_redirect)
- [Nginx 实践：location 路径匹配](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247494640&idx=2&sn=3dff37a670abfaf7b64d7bfa798d5f5b&chksm=e9188eecde6f07fad24d3f05853b0b1a029ce44ff43194364ef0510e7613c113ef7b0e39aae9&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

如果你平时配置Nginx比较频繁，我推荐你使用这个神器：[强大！Nginx 配置在线一键生成“神器”](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489371&idx=1&sn=f53d7e68964ab9178aa31dc75e43595f&chksm=e91b7247de6cfb519db17244f9a3598affe8744fb1c42661a5167349df9f80e66a80d08fa052&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

## Nginx常用的内置变量

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_005.png)

## Nginx 的进程模型

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_006.png)

###### Nginx 服务器，正常运行过程中：

- 多进程：一个 Master 进程、多个 Worker 进程
- Master 进程：管理 Worker 进程
- 对外接口：接收外部的操作（信号）
- 对内转发：根据外部的操作的不同，通过信号管理 Worker
- 监控：监控 worker 进程的运行状态，worker 进程异常终止后，自动重启 worker 进程
- Worker 进程：所有 Worker 进程都是平等的
- 实际处理：网络请求，由 Worker 进程处理；
- Worker 进程数量：在 nginx.conf 中配置，一般设置为核心数，充分利用 CPU 资源，同时，避免进程数量过多，避免进程竞争 CPU 资源，增加上下文切换的损耗。

为什么[Nginx功能如此强大](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247492893&idx=2&sn=db5f10fcbd72d99edb6423a7859be023&chksm=e9188001de6f0917644c5894172e620a45fe4ddebcda3dc615c5a05e358693788ca14c8924ce&token=964501543&lang=zh_CN&scene=21#wechat_redirect)，可以参考：

- [Nginx为什么高效？一文搞明白Nginx核心原理](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490458&idx=3&sn=96dcec75c47a58ea935bf559f687be5f&chksm=e91b7e86de6cf790c3306f8bb36ec5117d383fb3a98a5937d5c5f1f49ad8e308cbf8cdb59402&token=964501543&lang=zh_CN&scene=21#wechat_redirect)
- [从 Nginx 优秀的核心架构设计，揭秘其为何能支持高并发？](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491116&idx=2&sn=e13451256e97fa889ec81043b0d04912&chksm=e91b7b30de6cf22664b0ae92e9e326aa339e0e8b0f3d49df1cfd337fe031b779e5b63dc00369&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

## Nginx优化配置

其实核心内容主要是通过修改 Nginx 配置文件来进行调优的！

- [Nginx优化配置详解](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484627&idx=1&sn=8626a39ab0a9dc7d2a7bf26db7fd1ce8&chksm=e91b61cfde6ce8d924fd82809f5faeb334d50d371a4912dd0e1619c4d297937623e4cc09159e&token=964501543&lang=zh_CN&scene=21#wechat_redirect)
- [加速 Nginx 响应的 5 个措施！](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247516174&idx=1&sn=c3a47548cdac175b746a7c14c57881bc&chksm=e918e512de6f6c04ca98b3395599aa210be5e9ced84349cc188cc883e75269c737553c3f06a4&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

在我们的日常工作学习中，我们会该如何去优化自己的Nginx服务器？遇到以下问题我们该如何处理呢？

- 如何自定义返回给客户端的404错误页面
- 如何查看服务器状态信息
- 如何优化Nginx并发量
- .......

这些问题都可以参考这篇文章的解决方案：[Nginx 高性能优化配置实战总结](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247502884&idx=1&sn=fd270a85e3e4613052eefb82144209ac&chksm=e918a938de6f202ee96a7b950bbcdcca6a66d0fd8229af8a72cdef2ddecb265816c930d3d31a&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

Nginx 是如何实现并发的？为什么 Nginx 不使用多线程？Nginx常见的优化手段有哪些？502错误可能原因有哪些？这种面试问题你肯定是经常被问到。

所以，[Nginx 如何实现高并发？常见的优化手段有哪些？](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247520574&idx=1&sn=a08f5fec0658cfa7f6e95d4a4f389f83&chksm=e918f422de6f7d34bd64b6ce6164cf88459963428a7ad14f148c13139fb56cd2a740a9d49a02&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

对于Nginx服务器的安全，在日常使用中也是非常重要的，这里给大家分享一点实践经验：[如何构建高效安全的Nginx Web服务器](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489066&idx=1&sn=e90f0bc81a487822428ea82b00fb09fa&chksm=e91b7336de6cfa203259a5c7d001031521d055eb7cf53f46c0c89b11512ac0c2677692a3e6c3&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

最后给大家分享2个基于HTTPS优化案例：

- [基于 Nginx 的 HTTPS 性能优化实践](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487854&idx=1&sn=d802df83e2e7b84b341a32e62ded4138&chksm=e91b7472de6cfd645d55aa734b85eff4ef1f2c6a7085277694fdf4faed69a541742ad3581c4a&token=964501543&lang=zh_CN&scene=21#wechat_redirect)
- [高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

## Nginx 日志相关

介绍完了安装、配置、优化这些常用的场景之后，日志这块也是非常重要的，大家都知道日常排错，日志起着举足轻重的作用。

Nginx日志主要分为两种：access_log(访问日志)和error_log(错误日志)。通过访问日志我们可以得到用户的IP地址、浏览器的信息，请求的处理时间等信息。错误日志记录了访问出错的信息，可以帮助我们定位错误的原因。

```
error_log  /var/log/nginx/error.log warn;
#配置错误日志的级别及存储目录

events {
    worker_connections  1024;
}
http {
..................
    log_format  main '$remote_addr - $remote_user [$time_local] "$request" '
                      '$status $body_bytes_sent "$http_referer" '
                      '"$http_user_agent" "$http_x_forwarded_for"';
    #配置日志的模式
    access_log  /var/log/nginx/access.log main;
    #配置访问日志存储目录
}
```

关于Nginx日志的配置实践看这篇：[Nginx 日志配置实践！超详细](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491798&idx=1&sn=39d92722fb2d7a9fcb95ec29bd96f6a7&chksm=e91885cade6f0cdcf256c36c827cc28dd15d01bd6a8cc09de9b67caab8673945f97ac35dfcef&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

由于nginx功能强大，性能突出，越来越多的web应用采用nginx作为http和反向代理的web服务器。而nginx的访问日志不管是做用户行为分析还是安全分析都是非常重要的数据源之一。如何有效便捷的采集nginx的日志进行有效的分析成为大家关注的问题。

通过几个实例来介绍[如何通过filebeat、logstash、rsyslog采集nginx的访问日志和错误日志](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247494581&idx=1&sn=cea78b2ae58fdf4066d926dd104bfdcb&chksm=e9188ea9de6f07bf3494df490ed22388bb9a37e90d1f804b3387ce7317c0d735d9e04449d513&token=964501543&lang=zh_CN&scene=21#wechat_redirect)，我也可以：[利用ELK分析Nginx日志](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488853&idx=1&sn=82a3d04d81d254bbb445fd10ad215dd9&chksm=e91b7049de6cf95f15df8264437786eb992519c45770c841bb902c01992192330424b94daf2a&token=964501543&lang=zh_CN&scene=21#wechat_redirect)。

## Nginx版本升级

这里我们来聊一聊，在企业实际生产环境中经常遇到的一个情况，如何升级Nginx到新的版本和如何回滚至旧版本。

版本升级其实就是针对二进制文件的升级，过程如下：

```
[root@nginx ~]# /usr/local/nginx-1.12.2/sbin/nginx -v
nginx version: nginx/1.12.2
[root@nginx ~]# cd /usr/local/nginx-1.12.2/sbin/
[root@nginx sbin]# mv nginx nginx-1.12.2
#首先备份原来的旧版本nginx二进制文件
[root@nginx sbin]# cp /usr/local/nginx-1.14.2/sbin/nginx ./
#拷贝新版本的二进制文件到当前目录
```

注：其实升级新版本，最重要的就是平滑升级，让前端用户无感知（也就是不中断服务，这个其实不难，生产中多台依次灰度升级）。

对于升级来说，最难的不是升级，而是回滚，因为在实际生产环境回滚的机率是存在，比如：新版本由于某些未知bug导致与现有应用不兼容、或出现运行不稳定的情况等等。

所以，对于我们来说，故障回滚是重点。这里给大家推荐我总结的：[1分钟搞定 Nginx 版本的平滑升级与回滚](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488666&idx=1&sn=91c77bddd39679e395ba05ee4eed1d65&chksm=e91b7186de6cf8906151518fed5c9f01df850b4677fe0974a210869d71f75372e6c76ae4732a&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

## Nginx 反向代理与负载均衡

###### 反向代理简介

反向代理（Reverse Proxy）方式是指以代理服务器来接受internet上的连接请求，然后将请求转发给内部网络上的服务器，并将从服务器上得到的结果返回给internet上请求连接的客户端，此时代理服务器对外就表现为一个反向代理服务器。反向代理是为服务端服务的，反向代理可以帮助服务器接收来自客户端的请求，帮助服务器做请求转发，负载均衡等。

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_007.png)

反向代理对服务端是透明的，对我们是非透明的，即我们并不知道自己访问的是代理服务器，而服务器知道反向代理在为他服务。

###### 配置实例

```
http {
.............
    upstream product_server{
        127.0.0.1:8081;
    }

    upstream admin_server{
        127.0.0.1:8082;
    }

    upstream test_server{
        127.0.0.1:8083;
    }

server {
      
  #默认指向product的server
  location / {
      proxy_pass http://product_server;
      }

  location /product/{
      proxy_pass http://product_server;
     }

  location /admin/ {
      proxy_pass http://admin_server;
     }

  location /test/ {
      proxy_pass http://test_server;
      }
    }
}
```

如果你对Nginx 配置中location 的规则不太熟悉，推荐你看看这篇文章：[Nginx 实践：location 路径匹配](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247494640&idx=2&sn=3dff37a670abfaf7b64d7bfa798d5f5b&chksm=e9188eecde6f07fad24d3f05853b0b1a029ce44ff43194364ef0510e7613c113ef7b0e39aae9&token=526214436&lang=zh_CN&scene=21#wechat_redirect)。nginx 每个location都是一个匹配目录，nginx的策略是：访问请求来时，会对访问地址进行解析，从上到下逐个匹配，匹配上就执行对应location大括号中的策略，并根据策略对请求作出相应。

所以，有时候就因为在配置时，少些了一个字符“/”，就造成访问不通报错，这种问题是非常觉的故障原因之一，正所谓：[Nginx配置中一个不起眼字符"/"的巨大作用，失之毫厘谬以千里](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247495940&idx=2&sn=d6a2cc996b287799e26ae9b72f22f513&chksm=e9189418de6f1d0edde14a41eaed995961fd905770c7c35940b9e33ae51c718f76eaf080c69f&token=964501543&lang=zh_CN&scene=21#wechat_redirect)，这篇文章详细进了相关的说明与举例验证。

###### 反向代理的优势：

- 隐藏真实服务器；
- 负载均衡便于横向扩充后端动态服务；
- 动静分离，提升系统健壮性；

###### Nginx 负载均衡

nginx能实现负载均衡，什么是负载均衡呢？就是说应用部署在不同的服务器上，但是通过统一的域名进入，nginx则对请求进行分发，将请求分发到不同的服务器上去处理，这样就可以有效的减轻了单台服务器的压力。

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_008.png)

###### 配置实例

```
upstream server_pools { 
  server 192.168.1.11:8880   weight=5;
  server 192.168.1.12:9990   weight=1;
  server 192.168.1.13:8989   weight=6;
  #weigth参数表示权值，权值越高被分配到的几率越大
}
server {  
  listen 80; 
  server_name mingongge.com;
  location / {    
  proxy_pass http://server_pools; 
   }
}
```

###### Nginx 实现负载均衡的策略

- 轮询策略：默认情况下采用的策略，将所有客户端请求轮询分配给服务端。这种策略是可以正常工作的，但是如果其中某一台服务器压力太大，出现延迟，会影响所有分配在这台服务器下的用户。
- 最小连接数策略：将请求优先分配给压力较小的服务器，它可以平衡每个队列的长度，并避免向压力大的服务器添加更多的请求。
- 最快响应时间策略：优先分配给响应时间最短的服务器。
- 客户端 ip 绑定策略：来自同一个 ip 的请求永远只分配一台服务器，有效解决了动态网页存在的 session 共享问题。

想要高可用？[搞定负载均衡架构是关键](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490217&idx=1&sn=7ddad83bdbe50f198ef6c3125356f166&chksm=e91b7fb5de6cf6a3b948d051bed72c86554d782380dbfabf97b4d6d5c2a66cfcff5efca74089&token=964501543&lang=zh_CN&scene=21#wechat_redirect)，

关于负载均衡和反向代理的区别可以参考：[一文详解负载均衡和反向代理的真实区别](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=2&sn=32122231816398034db76b99dc731d9c&chksm=e918b900de6f3016ba12d448d845132ac8c4aaf19f2f2cde2d23eec2f35449e791e33ae4f338&token=964501543&lang=zh_CN&scene=21#wechat_redirect)，关于 nginx 反向代理和负载均衡策略 [实战案例](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490447&idx=2&sn=f21a8c9dc6ed07fbcc5719bd8ae90979&chksm=e91b7e93de6cf785c844763185ad667323c61739b70f06d1c5e4973ffb31b30ad8d03b0874dc&token=964501543&lang=zh_CN&scene=21#wechat_redirect)。

## Nginx 动静分离

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_009.png)

Nginx动静分离是让动态网站里的动态网页根据一定规则把不变的资源和经常变的资源区分开来，动静资源做好了拆分以后，我们就可以根据静态资源的特点将其做缓存操作，这就是网站静态化处理的核心思路。推荐：[CentOS 7.3：LAMP 动静分离部署](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491863&idx=2&sn=65d8cee6fed8c9075eb48c59a6666e57&chksm=e918840bde6f0d1de1062a1095e338acc13b5d2deaec7878d0ad19675fe8b02684a196bd515b&scene=21#wechat_redirect)可以了解一下Apache的配置，然后再回过头理解Nginx的动静分离可更直观。

```
server {  
listen 80;  
server_name mingongge.com;  
location /static {      
  root /wwww/web/web_static_site; 
  }
}
```

也可以使用下面的方法

```
location /image {
 alias /web/nginx/static/image/;
}
注意:使用alias末尾一定要添加/,并且它只能位于location中
```

使用前后端分离后，可以很大程度提升静态资源的访问速度，即使动态服务不可用，静态资源的访问也不会受到影响。

小试牛刀！[Nginx 搭建静态资源服务器](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247515247&idx=2&sn=79328f21a66c55536fc56955ce86237d&chksm=e918d973de6f5065e49b26a4a3d369abe2763d042bd515cb285ff9ec8fa568886da5053bd915&token=964501543&lang=zh_CN&scene=21#wechat_redirect)，这篇文章是给大家介绍整个搭建过程，非常详细。

## Nginx 高级功能

除了负载均衡，[Nginx还可以做很多，限流、缓存、黑白名单等](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489421&idx=1&sn=2878d9dd5257d96f7d307a47484558d0&chksm=e91b7291de6cfb87c7291694f6bbed5c52d043ad312f800b6905cf0002ee7bb7660852b287a2&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

###### 重定向配置

```
location / {
 return 404; #直接返回状态码
}
location / {
 return 404 "pages not found"; #返回状态码 + 一段文本
}
location / {
 return 302 /blog ; #返回状态码 + 重定向地址
}
location / {
 return https://www.mingongge.com ; #返回重定向地址
}
```

示例如下

```
server { 
listen 80;
server_name www.mingongge.com;
return 301 http://mingongge.com$request_uri;
}
server {
listen 80; 
server_name www.mingongge.com; 
location /cn-url { 
   return 301 http://mingongge.com.cn; 
   }
}
server{
  listen 80;
  server_name mingongge.com; # 要在本地hosts文件进行配置
  root html;
  location /search {
   rewrite ^/(.*) https://www.mingongge.com redirect;
  }
  
  location /images {
   rewrite /images/(.*) /pics/$1;
  }
  
  location /pics {
   rewrite /pics/(.*) /photos/$1;
  }
  
  location /photos {
  
  }
}
```

###### 流量拷贝

需求：将生产环境的流量拷贝到预上线环境或测试环境，这样做有很多好处，比如：

- 可以验证功能是否正常，以及服务的性能；
- 用真实有效的流量请求去验证，又不用造数据，不影响线上正常访问；
- 这跟灰度发布还不太一样，镜像流量不会影响真实流量；
- 可以用来排查线上问题；
- 重构，假如服务做了重构，这也是一种测试方式；

为了实现流量拷贝，Nginx提供了ngx_http_mirror_module模块，这就是 [Nginx 又一牛X的功能！流量拷贝](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491997&idx=1&sn=6947541d9447dc8a0bb9114fbfe0a279&chksm=e9188481de6f0d979bca292fd41ca646cc461b17d9253ed95e21b3fad2ff06f71d91fb4d2da5&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

###### 限流

Nginx按请求速率限速模块使用的是漏桶算法，即能够强行保证请求的实时处理速度不会超过设置的阈值。

Nginx官方版本限制IP的连接和并发分别有两个模块：

- limit_req_zone 用来限制单位时间内的请求数，即速率限制,采用的漏桶算法 "leaky bucket"。
- limit_req_conn 用来限制同一时间连接数，即并发限制。

葵花宝典！[一文搞定 Nginx 限流配置](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247495030&idx=1&sn=7d9281730e380c612c4b8c3cf3399295&chksm=e918886ade6f017c754650aee18acb8215873848253042a417bb28acccf61456b31a0dc342e4&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

###### 缓存

Nginx 缓存作为性能优化的一个重要手段，可以极大减轻后端服务器的负载。下面我们将介绍 Nginx 缓存配置的相关指令以及 http 缓存机制，以及 Nginx 缓存实践案例分析。

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_010.png)

可参考：[Nginx 缓存机制详解！](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247522391&idx=1&sn=8eb46821e83b1845427abaf2081e16b3&chksm=e918fd4bde6f745d90a241e0f09c24f98d14afc93182c30dd103afe77d57a7a93a05928313a2&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

###### 灰度发布

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_011.png)

执行过程：

- 当用户请求到达前端代理服务Nginx，内嵌的lua模块解析Nginx配置文件中的lua脚本代码；
- Lua变量获得客户端IP地址，去查询memcached缓存内是否有该键值，如果有返回值执行@client_test，否则执行@client。
- Location @client_test把请求转发给部署了new版代码的服务器，location @client把请求转发给部署了normal版代码的服务器，服务器返回结果。整个过程完成。

下面是安装配置过程详细过程：[基于 Nginx+lua+Memcache 实现灰度发布](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247494347&idx=1&sn=9c8c772140add3abbf97f986b5834c64&chksm=e9188fd7de6f06c16dc3561c9739dd808306cd243b8629c3a55f5fda9846e725a256e14fbf15&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

这里还给大家推荐一篇文章：[基于 Nginx 实现灰度发布与 AB 测试](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247522673&idx=1&sn=2b7422b8c2836fe0caeb4172a272e5cb&chksm=e918fc6dde6f757b8e4cb0c3f477d0433936ef3607f51f1ffc4f4fbbb613f2365412da64e5c8&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

###### 封杀恶意访问

看了 nginx 的访问日志，发现每天有好多国外的 IP 地址来访问我的网站，并且访问的内容基本上都是恶意的。因此我决定禁止国外 IP 来访问我的网站

想要实现这个功能有很多方法，下面我就来介绍基于 NGINX 的 ngx_http_geoip2 模块 来禁止国外 IP 访问网站。详细的解决方案配置如：[通过 Nginx 来实现封杀恶意访问](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247513987&idx=1&sn=12676d7d16d20555aa575a83a68d914a&chksm=e918d29fde6f5b89af0ee6b65094a0f386c4f0ac361771c643bad30a90e5eb8f0892f1093bb7&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

###### Nginx+keepalived 实现高可用

Keepalived软件起初是专为LVS负载均衡软件设计的，用来管理并监控LVS集群系统中各个服务节点的状态，后来又加入了可以实现高可用的VRRP (Virtual Router Redundancy Protocol ,虚拟路由器冗余协议）功能。因此，Keepalived除了能够管理LVS软件外，还可以作为其他服务（例如：Nginx、Haproxy、MySQL等）的高可用解决方案软件。keepalived高可用集群服务

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_012.png)

安装及配置过程请参考：[Nginx+keepalived 实现高可用，防盗链及动静分离](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523267&idx=1&sn=50e4836e12fdb9f309df33aff41f6e6e&chksm=e918fedfde6f77c937000427a2fd7cb2167515e3c36c986dd8394ae4e16d4b1c01ab1388b5ae&token=964501543&lang=zh_CN&scene=21#wechat_redirect)配置，写得太好了！

## Nginx 终极指南

介绍用来提高Nginx服务器的安全性，稳定性和性能的12种操作。

- 保持Nginx的及时升级
- 去掉不用的Nginx模块
- 禁用server_tokens项
- 禁止非法的HTTP User Agents
- 禁掉不需要的 HTTP 方法
- 设置缓冲区容量上限
- 限制最大连接数
- 设置日志监控
- 阻止图片外链
- 禁止 SSL 并且只打开 TLS
- 证书加密（HTTPS）
- 重定向HTTP请求到HTTPS

以上12个具体的配置过程可参考：[提高Nginx服务器硬度的12个技巧](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247486476&idx=1&sn=44e306911ae9291fdbf7732f25884c18&chksm=e91b6910de6ce006feef2cfbc1764601203363a5bccbe504621a66460501081ec9e3b47baa53&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

## Nginx 监控

监控Web服务器对于查看网站上发生的情况至关重要。关注最多的便是日志变动，查看实时日志文件变动大家第一反应应该是'tail -f /path/to/log'命令吧，但是如果每个网站的访问日志都是使用这种方式查看也是相当崩溃的，今天小编就跟大家分享一个强大的Nginx日志监控工具。

一个小工具帮你搞定[实时监控Nginx服务器](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490118&idx=2&sn=31bd9afa62b27afcacbca1be0675dc7a&chksm=e91b7f5ade6cf64c8a05ab3f7a2379a2ae101097a1a363690aee261c4ab3d82243fd36a17eb2&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

日常生产环境搭建了Nginx集群后，就需要继续深入研究的就是日常Nginx监控。Nginx如何监控？相信百度就可以找到：nginx-status

通过Nginx-status，实时获取到Nginx监控数据后，如何和现有监控系统集成？一个很好的解决方案：[Nginx+Telegraf+Influxdb+Grafana](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247492496&idx=1&sn=4f24d5dd952b5181dbd957485971f7e8&chksm=e918868cde6f0f9a57e9758f688010043195e86e714987df6c193d830774184fe1983cef51bd&token=964501543&lang=zh_CN&scene=21#wechat_redirect)

即通过Telegraf监控插件定时收集Nginx的监控状态，存储到时序数据库Influxdb中，然后通过Grafana展现即可。

![](026-神器 Nginx 的学习手册 ( 建议收藏 )/img_013.png)

这是我发现的又一款管理神器，可以实现配置管理，和性能监控。具体的安装与配置过程，在这篇文章：[又一款 Nginx 管理可视化神器！配置、监控一条龙](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&token=964501543&lang=zh_CN&scene=21#wechat_redirect) 中介绍过了。

## Nginx 知识体系动态更新地址

关于Nginx 知识体系动态更新地址，大家可以持续关注民工哥技术之路公众号，然后查阅 [**Nginx 技术专栏**](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1463291332122017795#wechat_redirect) 可以实时查看更新的文章，无论是学习、还是查漏补缺都是非常实用的技术手册。
