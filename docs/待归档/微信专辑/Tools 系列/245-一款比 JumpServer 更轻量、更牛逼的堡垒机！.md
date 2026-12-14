---
title: "一款比 JumpServer 更轻量、更牛逼的堡垒机！"
author: "民工哥技术之路"
date: 2024-05-14
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247553968&idx=1&sn=77957dc7c5cba33e74cc442cc6e287c2&chksm=e91876acde6fffba2e554d70ccc1e9fb47b36365122b6fc5b5dca4d131906d0df73168e4d8be#rd
tags: [wechat]
---
**堡垒机，大家应该不陌生！这是我们日常工作中常用的工具设备之一。**

堡垒机主要用于保障网络和数据的安全。在特定的网络环境下，它运用各种技术手段对网络内的服务器、网络设备、安全设备、数据库等设备的操作行为进行监控和管理，以便于集中报警、及时处理及审计定责。

用最简单的一句话来描述就是：它管理着什么人能登录哪些服务器？还记录着这些登录之后做了哪些事。

再简单一点就是：访问控制、溯源。

堡垒机主要分为以下几种类型：

- 网关型堡垒机
- 运维审计型堡垒机

Jumpserver 是全球首款完全开源的堡垒机，交互界面美观、用户体验好。采纳分布式架构，支持多机房跨区域部署，中心节点提供 API，各机房部署登录节点，可横向扩展、无并发访问限制（[手把手从0开始教你搭建Jumpserver，为服务器安全保驾护航！](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247486964&idx=1&sn=a1c2b8a12df07ec6bfa55ff9db9316fd&chksm=e91b68e8de6ce1fea9c8b1fef76b4653f0a0de842873aaea09863b3b29e203cc654cc2a0c10e&token=604064082&lang=zh_CN&scene=21#wechat_redirect)）。

今天，民工哥给大家**介绍一款比 Jumpserver 更轻量、更牛逼的堡垒机**：Next Terminal！

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_002.png)

地址我放在文后了，需要的自取哈！

## Next Terminal 简介

Next Terminal是一个简单、好用且安全的开源交互审计系统，也被称为轻量级堡垒机系统。它支持多种协议，包括RDP、SSH、VNC、Telnet以及Kubernetes协议，使得用户可以在一套系统中方便地访问和管理各种资产，无需安装额外的插件。

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_003.png)

Next Terminal基于Apache Guacamole开发，并使用了guacd服务。同时，它采用了Golang和React进行开发，具有**小巧**、**易安装**、**易使用**以及**资源占用小**的特点。

Next Terminal 功能丰富：包括授权凭证管理、资产管理、指令管理、批量执行命令、在线会话管理（如监控和强制断开）、离线会话管理（如查看录屏）、双因素认证、资产标签、资产授权、多用户与用户分组、计划任务、SSH Server登录策略以及系统监控等。

## 安装部署

Next Terminal 的安装和配置相对简单，可以通过 Docker 等方式进行部署。安装完成后，用户可以通过 Web 界面进行登录和管理操作，非常方便。

#### docker 安装

Next Terminal 也支持MySQL数据库，这里使用 sqlite 存储数据。

在服务器上创建安装目录：next-terminal ，然后在此目录下创建 docker-compose.yml 文件并写入如下内容：

```
version: '3.3'
services:
  guacd:
    image: dushixiang/guacd:latest
    volumes:
      - ./data:/usr/local/next-terminal/data
    restart:
          always
  next-terminal:
    image: dushixiang/next-terminal:latest
    environment:
      DB: sqlite
      GUACD_HOSTNAME: guacd
      GUACD_PORT: 4822
    ports:
      - "8088:8088"
    volumes:
      - /etc/localtime:/etc/localtime
      - ./data:/usr/local/next-terminal/data
    restart:
      always
```

#### 启动服务

```
#前台启动
docker-compose up

#后台启动
docker-compose up -d
```

#### 登录系统

使用默认账户密码 admin/admin 登录系统。

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_004.png)

###### 控制面板

控制面板页面展示了在线会话、资产数量、授权凭证、在线会话等数据信息。

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_005.png)

###### 主机状态信息

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_006.png)

###### 资产管理

支持使用名称、IP、标签、协议作为筛选条件进行查询。

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_007.png)

- RDP 资产

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_008.png)

- SSH 资产

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_009.png)

###### 授权凭证

授权凭证是统一管理账号密码的功能。

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_010.png)![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_011.png)

接入网关是用于访问隐藏在某一个SSH主机后面的设备，Next Terminal所在服务器无法直接访问目标资产，只有这台SSH主机可以访问，其原理是SSH隧道功能。

![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_012.png)![](245-一款比 JumpServer 更轻量、更牛逼的堡垒机！/img_013.png)

#### 反向代理

推荐使用 nginx 等web服务器反向代理 next-terminal 使用，一是可有效避免伪造 IP 绕过系统限制，二是开启 https 后可无缝同步系统粘贴板。

nginx 反向代理配置如下：

```
location / {
    proxy_pass http://127.0.0.1:8088/;
    proxy_set_header Host      $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection $http_connection;
}
```

## 总结

总之，Next Terminal 是一个功能强大、易于使用的开源交互审计系统。适用于各种规模的组织和企业，通过 Next Terminal 用户可以实现对服务器、网络设备、安全设备等资源的集中管理，包括密码管理、账号管理以及操作行为审计等。

地址：https://github.com/dushixiang/next-terminal
