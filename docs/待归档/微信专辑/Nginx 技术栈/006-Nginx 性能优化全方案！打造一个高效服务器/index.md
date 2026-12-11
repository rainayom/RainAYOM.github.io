---
title: "Nginx 性能优化全方案！打造一个高效服务器"
author: "民工哥技术之路"
date: 2024-12-06
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247566130&idx=1&sn=bc1ea49d35b3cfd69b72c916e5aaa45a&chksm=e919a62ede6e2f38ba9bb7b2b2132b46a4a10a93086e77b0b01f943b8c05405eb184f1b1f09f#rd
tags: [wechat]
---
**Nginx 性能优化全方案！帮你打造一个高效服务器。**

Nginx 是一款高性能的Web服务器，广泛应用于互联网领域。然而在高并发、大流量的情况下，Nginx的性能可能会受到一定的影响。因此，对Nginx 进行性能优化是非常必要的。

本文将从多个方面介绍如何基于Nginx进行性能优化。

## 调整工作进程数和线程数

Nginx采用异步非阻塞的方式处理请求，这种方式可以充分利用CPU资源，提高并发处理能力。但是，过多的工作进程和线程会导致系统资源浪费，降低性能。因此，需要根据实际情况调整Nginx的工作进程数和线程数。

#### 调整工作进程数

Nginx的工作进程数是指Nginx启动后生成的子进程数量。可以通过修改Nginx配置文件中的**worker_processes**参数来调整工作进程数。

例如：

```
worker_processes 4;
```

表示将Nginx的工作进程数设置为4。

#### 调整线程数

每个工作进程都有一个默认的线程数，即Nginx的事件处理模型中包含的线程数。可以通过修改Nginx配置文件中的worker_connections参数来调整线程数。

例如：

```
worker_connections 1024;
```

表示将每个工作进程的线程数设置为1024。

需要注意的是，线程数并不是越大越好，因为线程之间的竞争可能会导致性能下降。因此，需要根据实际情况进行调整。

## 启用Gzip压缩

Gzip压缩是一种常用的网页压缩技术，可以减少传输的数据量，提高页面加载速度。Nginx支持Gzip压缩功能，可以通过配置Nginx来实现。

#### 安装Gzip模块

首先需要在编译Nginx时安装Gzip模块。在Linux系统中，可以使用以下命令安装：

```
./configure --with-http_gzip_static_module --with-http_gzip_module
make && make install
```

#### 配置Gzip压缩

在Nginx配置文件中添加以下内容：

```
http {
    ...
    gzip on; # 开启Gzip压缩功能
    gzip_min_length 1k; # 设置最小压缩文件大小为1KB
    gzip_buffers 4 16k; # 设置压缩缓冲区个数和大小
    gzip_http_version 1.1; # 设置支持的HTTP协议版本为1.1
    gzip_comp_level 2; # 设置压缩级别为2（速度与压缩率的平衡）
    gzip_types text/plain application/x-javascript text/css application/xml; # 设置需要压缩的文件类型
    ...
}
```

## 配置缓存策略

缓存是提高网站性能的重要手段之一。Nginx提供了多种缓存策略，可以根据实际需求进行配置。以下是一些常见的缓存策略：

#### 配置浏览器缓存时间

通过设置`HTTP`响应头中的`Expires`和`Cache-Control`字段，可以控制浏览器缓存的时间。

例如：

```
location ~* \.(jpg|jpeg|gif|png|css|js)$ {
    add_header Cache-Control "public, max-age=31536000"; # 设置静态资源的缓存时间为1年（单位：秒）
}
```

#### 配置代理服务器缓存时间

如果Nginx作为反向代理服务器使用，可以通过设置`proxy_cache_valid`和`proxy_cache_valid`指令来控制代理服务器的缓存时间。

例如：

```
location / {
    proxy_pass http://backend; # 将请求转发到后端服务器
    proxy_cache mycache; # 启用缓存，命名为mycache
    proxy_cache_valid 200 302 60m; # 设置缓存有效时间为60分钟（单位：秒）
    proxy_cache_valid 404 1m; # 设置缓存有效时间为1分钟（单位：秒）
}
```

## 优化文件访问方式

在处理静态文件时，Nginx默认会将文件读取到内存中进行处理。这种方式在大文件或高并发情况下会导致内存消耗过大，影响性能。因此，可以采用优化文件访问方式来提高性能。以下是一些优化方法：

#### 使用sendfile()函数发送文件数据

`sendfile()`函数可以直接将文件从磁盘读取并发送到网络，避免了数据在用户空间和内核空间之间的拷贝，提高了性能。可以通过在 Nginx 配置文件中添加以下内容来启用`sendfile()`函数：

```
http {
    ...
    sendfile on; # 开启sendfile()函数支持功能（需要操作系统支持）
    ...
}
```

#### 启用sendfile_max_chunk和tcp_nopush参数

通过设置`sendfile_max_chunk`和`tcp_nopush`参数，可以控制 Nginx 在发送文件时的最大分片大小和`TCP_CORK`选项。

例如：

```
http {
    ...
    sendfile_max_chunk 1m; # 设置最大分片大小为1MB
    tcp_nopush on; # 开启TCP_CORK选项
    ...
}
```

## 优化日志配置

日志是排查问题的重要手段，但是过多的日志会导致磁盘空间不足，影响系统性能。因此，需要对Nginx的日志进行优化。以下是一些优化方法：

#### 调整日志级别

Nginx支持多种日志级别，如debug、info、notice、warn、error等。可以通过修改Nginx配置文件中的log_level参数来调整日志级别。

例如：

```
http {
    ...
    log_level info; # 将日志级别设置为info
    ...
}
```

#### 配置日志切割和压缩

为了减少日志占用的磁盘空间，可以配置日志切割和压缩功能。例如：

```
http {
    ...
    access_log /var/log/nginx/access.log combined buffer=32k flush=1m; # 配置访问日志切割和压缩功能
    error_log /var/log/nginx/error.log info; # 配置错误日志，并设置日志级别为info
    ...
}
```

## 其他优化建议

除了上述优化方法外，还有一些其他的优化建议：

#### 使用CDN加速静态资源访问

CDN（Content Delivery Network）是一种内容分发网络,可以将静态资源缓存到离用户更近的节点上，提高访问速度。可以使用阿里云、腾讯云等云服务商提供的CDN服务。

#### 使用HTTP/2协议提高传输效率

HTTP/2协议是一种新的HTTP协议，支持多路复用、头部压缩等功能，可以提高传输效率。需要在Nginx和客户端同时支持HTTP/2协议才能生效。可以通过修改Nginx配置文件中的`listen`指令来启用HTTP/2协议。例如：

```
server {
    listen 443 ssl http2; # 启用HTTPS并启用HTTP/2协议支持功能（需要操作系统和SSL库支持）
    ...
}
```

> *作者：M乔木
来源：**blog.csdn.net/qiaomuv/article/details/135607737*
