---
title: "70.3K Star！最强开源网络穿透工具推荐"
author: "民工哥技术之路"
date: 2023-08-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542637&idx=1&sn=4d40c77921be77c5ee219789bc650a37&chksm=e9184271de6fcb679b9f2b5126d057cc206830cc13439121d2aee56f51d3f45b578e7bd09a57#rd
tags: [wechat]
---
## 内网穿透简介

我们常见的传统 NAT 技术，只是通过内网外地转换，将我们企业内部服务或应用的真实地址对外部隐藏了，也可以达到通信的目的，也可以有效的保护企业内部网络安全，减少网络攻击。![](assets/img_001.png)所谓的内网穿透，指的是 NAT 穿透技术。NAT 技术的穿透就是通过 NAT设备（或软件）去维护一个状态表，用来把内部网络的私有IP地址映射到外部网络的合法IP地址上去，从而达到内外通信的目的。

下面简单介绍一下内网穿透的应用场景有哪些？

#### 内网穿透的应用场景

- 应用开发
- 内网应用的访问
- 远程操控硬件设备

所以，我们程序员的日常工作对于内网穿透是非常有需求的。今天，给大家介绍一款简单好用的内网穿透代理工具：Frp。![](assets/img_002.png)

## frp 介绍

frp 是一个专注于内网穿透的高性能的反向代理应用，支持 TCP、UDP、HTTP、HTTPS 等多种协议。可以将内网服务以安全、便捷的方式通过具有公网 IP 节点的中转暴露到公网。![](assets/img_003.png)

#### frp 原理

frp 由客户端(frpc)和服务端(frps)组成，服务端部署在有公网 IP 的机器上，客户端部署在需要穿透的内网服务的机器上。用户可以通过访问frps服务端，然后由frp根据请求将数据包路由到对应的内网服务器，从而实现内外网之间的通信需求。

#### 代理类型

在 frp 中一个代理对应一个需要暴露的内网服务。一个客户端支持同时配置多个代理。![](assets/img_004.png)

#### frp 特点

通过在有公网 IP 的节点上部署 frp 服务端，可以轻松地将内网服务穿透到公网，同时提供很多的功能特性，这包括：

- 代理组间的负载均衡
- 服务端和客户端 UI 页面
- 端口复用，多个服务通过同一个服务端端口暴露
- 高度扩展性的服务端插件系统，方便结合自身需求进行功能扩展
- 多个原生支持的客户端插件，便于独立使用 frp 客户端完成某些工作
- 客户端服务端通信支持 TCP、KCP 以及 Websocket 等多种协议
- 采用 TCP 连接流式复用，在单个连接间承载更多请求，节省连接建立时间

## frp 安装

frp 采用 Golang 语言编写，支持跨平台，只需要下载你的系统对应的二制安装包即可，Github 上可以下载目前最新的客户端与服务端的文件。![](assets/img_005.png)

```
#下载安装包
$ wget https://github.com/fatedier/frp/releases/download/v0.51.2/frp_0.51.2_linux_amd64.tar.gz

# 启动服务端
$ ./frps -c ./frps.ini

# 启动客户端
$ ./frpc -c ./frpc.ini
```

安装完成后，建议使用 systemd 管理frp服务，具体配置可以参考：https://gofrp.org/docs/setup/systemd/

## 使用

#### 通过域名访问内部服务

```
$ vim frps.ini
[common]
bind_port = 7000  # 设置frp服务器用户接收客户端连接的端口
vhost_http_port = 8888  # 设置监听HTTP请求端口为8888
```

```
# 在内网IP的机器(部署frpc服务)
$ vim frpc.ini
[common]
server_addr = x.x.x.x  # 公网IP地址
server_port = 7000     # 公网设置frp服务器对应的端口

[web]
type = http      # 协议类型
local_port = 80  # 本地机器上Web服务监听的端口
custom_domains = www.mingongge.com  # 绑定自定义域名
```

启动服务

```
# 启动服务端
$ ./frps -c ./frps.ini

# 启动客户端
$ ./frpc -c ./frpc.ini

# 通过浏览器访问
$ http://www.mingongge:8888
```

#### 身份验证访问

目前 frpc 和 frps 之间支持两种身份验证方式:token 和 oidc，默认为 token验证方式。我们可以通过 frpc.ini 和 frps.ini 的`[common]`段落中配置 `authentication_method`来指定要使用的身份验证方式。只有通过身份验证的客户端(frpc)才能成功连接 frps 服务。

```
#在frps配置Token
bind_port = 7000
authentication_method = token
token = 12345678
```

```
#在frpc配置Token
[common]
server_addr = x.x.x.x
server_port = 7000
authentication_method = token
token = 12345678

[ssh]
type = tcp
local_ip = 127.0.0.1
local_port = 22
remote_port = 6666
```

这样配置之后，我们如果通过SSH访问内网机器

```
$ ssh -oPort=6666 usre_name@x.x.x.x
```

些时frp会将请求x.x.x.x:66666的流量转发到内网机器的22端口上，并且需要通过token验证才能正常访问。

#### 支持配置端口映射范围

在 frpc 的配置文件中可以指定映射多个端口，目前只支持 TCP 和 UDP 的代理类型。

```
#在frpc配置
#映射本地3333-3336/3339这些端口
[range:test_tcp]
type = tcp
local_ip = 127.0.0.1
local_port = 3333-3336,3339
remote_port = 3333-3336,3339
```

客户端会解析这个标记中的配置，将其拆分成多个 proxy，每一个 proxy 以数字为后缀命名。

frp 的功能很强大，感兴趣的可以自己下载安装体验。![](assets/img_006.png)

- 中文文档：https://gofrp.org/docs/
