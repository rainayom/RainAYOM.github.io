---
title: "一个小工具帮你搞定实时监控Nginx服务器"
author: "民工哥技术之路"
date: 2019-08-21
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490118&idx=2&sn=31bd9afa62b27afcacbca1be0675dc7a&chksm=e91b7f5ade6cf64c8a05ab3f7a2379a2ae101097a1a363690aee261c4ab3d82243fd36a17eb2#rd
tags: [wechat]
---
每天**10点**为你分享不一样的干货

Linux运维工程师的首要职责就是保证业务7 x 24小时稳定的运行，监控Web服务器对于查看网站上发生的情况至关重要。关注最多的便是日志变动，查看实时日志文件变动大家第一反应应该是'tail -f /path/to/log'命令吧，但是如果每个网站的访问日志都是使用这种方式查看也是相当崩溃的，今天小编就跟大家分享一个强大的Nginx日志监控工具。

ngxtop是一个基于python的程序，可以在Python上安装。ngxtop通过实时解析nginx访问日志，并将结果（nginx服务器的有用指标）输出到终端。

![](070-一个小工具帮你搞定实时监控Nginx服务器/img_002.jpeg)

# 主要的功能

- 当前有效请求
- 总请求计数摘要
- 按状态代码提供的总请求数（2xx，3xx，4xx，5xx）
- 发送平均字节
- 顶级远程地址

不仅能实时监控Nginx日志的访问还可以对以前的日志进行排查整理。

# 在Linux上安装ngxtop

> 以下操作是在CentOS 7-64bit上测试

首先，你需要安装PIP（Python包管理系统）

- 使用root凭据登录你的服务器
- 通过安装以下包启用EPEL存储库

```
wget http://dl.fedoraproject.org/pub/epel/7/x86_64/e/epel-release-7-6.noarch.rpm
rpm -ivh epel-release-7-6.noarch.rpm

然后执行以下命令安装pip
yum install python-pip

最后使用下面安装ngxtop
pip install ngxtop
```

# ngxtop使用详解

用法：

```
 ngxtop [选项]
 ngxtop [选项]（print | top | avg | sum）<var>
 ngxtop info
```

选项：

![](070-一个小工具帮你搞定实时监控Nginx服务器/img_003.jpeg)

# ngxtop实践

1.使用ngxtop命令查看请求计数摘要，请求的URI，状态码请求的数量。

```
$ ngxtop
```

![](070-一个小工具帮你搞定实时监控Nginx服务器/img_004.jpeg)

2.检查顶级客户端的IP

查看谁向你的Nginx服务器发出大量请求。

```
ngxtop top remote_addr
```

3.仅显示出404的HTTP请求

```
ngxtop -i 'status> = 404'
```

![](070-一个小工具帮你搞定实时监控Nginx服务器/img_005.jpeg)

4.分析access.log

```
ngxtop -l /path/access.log
```

5.解析Apache的offline access.log

```
ngxtop -f common -l /path/access.log
```

另外你可以可以使用多种组合来过滤access.log以获取有用的数据

> Github地址：https://github.com/lebinh/ngxtop
