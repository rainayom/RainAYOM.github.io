---
title: "你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手"
author: "民工哥技术之路"
date: 2023-03-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537425&idx=1&sn=61c8d6d6bce821ddbfa50f644a6f888b&chksm=e918360dde6fbf1b7306d5f1842948b0c685c492f8e93a3209ae06c25bd9a960c324d7be507b#rd
tags: [wechat]
---
众所周知，[Nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535973&idx=1&sn=2e9371b3fe78570fa0fadb15967faea1&chksm=e9182879de6fa16f03edcae0ea9458b9a152ccfc62963d265a81dff9c89ae3d7fa0afab5cb93&scene=21#wechat_redirect)是程序员必须学会、掌握的神器之一。

Nginx 常见的应用场景有：[http 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526976&idx=1&sn=a61ae2a40c37aca08b5f69be3296eb6c&chksm=e9180f5cde6f864a4a74a7de149282eb4547c2ef710fed67128c9a365bcf9bc635f863598fe9&scene=21#wechat_redirect)、反向代理、[负载均衡](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489421&idx=1&sn=2878d9dd5257d96f7d307a47484558d0&chksm=e91b7291de6cfb87c7291694f6bbed5c52d043ad312f800b6905cf0002ee7bb7660852b287a2&scene=21#wechat_redirect)等。但是，纷繁复杂的配置也是让人非常头疼的一件事。

在这之前，民工哥也给大家推荐一些自动配置 Nginx的工具，比如：[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)。今天呢，再给大家推荐一款自动化配置管理神器，大家可以根据自己的使用习惯与需求去选择，没有好工具，只有最适合的工具。

希望大家能够从中收获多多！如有帮助，请点在看、转发支持一波！！！

这款 [Nginx 可视化管理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489371&idx=1&sn=f53d7e68964ab9178aa31dc75e43595f&chksm=e91b7247de6cfb519db17244f9a3598affe8744fb1c42661a5167349df9f80e66a80d08fa052&scene=21#wechat_redirect)工具，非常好用，小白也能立马轻松上手。![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_002.png)nginx-proxy-manager 是一个反向代理管理系统，它基于 NGINX，具有漂亮干净的 Web UI。还可以获得受信任的 SSL 证书，并通过单独的配置、自定义和入侵保护来管理多个代理。它是开源的，斩获 11.8K 的 Star 数。

## 特征

- 基于 Tabler(https://tabler.github.io/) 的美观安全的管理界
- 无需了解 Nginx 即可轻松创建转发域、重定向、流和 404 主机
- 使用 Let's Encrypt 的免费 SSL 或提供您自己的自定义 SSL 证书    - 主机的访问列表和基本 HTTP 身份验证
- 高级 Nginx 配置可供超级用户使用
- 用户管理、权限和审核日志

## 安装

安装 [Docker](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247485299&idx=1&sn=8873fcee47e12af8dd92bda8cf61ef1e&chksm=e91b626fde6ceb794057913c6b61fa0184b2aa48cb2a54f1f1b32e8c4b2f201a5bff5eb5c01f&scene=21#wechat_redirect) 和 Docker-Compose：大家可以参考：[容器技术｜Docker三剑客之Compose](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247486005&idx=1&sn=8588567be4bb8dddd042a4d260d49a59&chksm=e91b6f29de6ce63f15d237b19492974c1a0e436bf1b35f8e5a0b87dc78896b5fd11fec84bbf7&scene=21#wechat_redirect)，这里就不再赘述了。

#### 创建一个docker-compose.yml文件

```
version: '3'  
services:  
  app:  
    image: 'jc21/nginx-proxy-manager:latest'  
    restart: unless-stopped  
    ports:  
      - '80:80'  
      - '81:81'  
      - '443:443'  
    volumes:  
      - ./data:/data  
      - ./letsencrypt:/etc/letsencrypt  
```

#### 运行

```
docker-compose up -d  
  
#如果使用的是 docker-compose-plugin  
docker compose up -d  
```

#### 访问网页

运行成功后，访问 http://127.0.0.1:81 就能看到界面啦![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_003.png)

#### 登录

网站默认账号和密码为

```
账号：admin@example.com  
密码：changeme  
```

登录成功后第一次要求修改密码，按照步骤修改即可！

#### 登录成功主界面

![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_004.png)

## 实战：设置后台管理界面的反向代理

这里，我们就用 http://a.test.com 来绑定我们的端口号为81的后台管理界面，实现浏览器输入 http://a.test.com 即可访问后台管理界面，并且设置HTTPS。

#### 前提

- 安装好Nginx Proxy Manager
- 拥有一个域名
- 将 http://a.test.com 解析到安装Nginx Proxy Manager的服务器ip地址上

#### 反向代理操作

先用`ip:81` 访问后台管理界面，然后输入账号密码进入后台。

点击绿色图标的选项![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_005.png)点击右边`Add Proxy Host` ，在弹出的界面`Details`选项中填写相应的字段。![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_006.png)

- Domain Names: 填写要反向代理的域名，这里就是http://a.test.com
- Forward Hostname / IP: 填写的ip值见下文解释
- Forward Port: 反向代理的端口，这里就是81
- Block Common Exploits: 开启后阻止一些常见漏洞
- 其余两个暂不知作用

Forward Hostname/IP填写说明

如果搭建的服务和nginx proxy manager服务所在不是一个服务器，则填写能访问对应服务的IP。如果都在同一台服务器上，则填写在服务器中输入`ip addr show docker0` 命令获取得到的ip。![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_007.png)这里不填`127.0.0.1`的原因是使用的是docker容器搭建web应用，docker容器和宿主机即服务器不在同一个网络下，所以`127.0.0.1`并不能访问到宿主机，而`ip addr show docker0`获得的ip地址就是宿主机地址。![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_008.png)接下来即可用`a.test.com` 访问后台管理界面，此时还只是http协议，没有https。不过此时就可以把之前的81端口关闭了，输入`a.test.com` 访问的是服务器`80`端口，然后在转发给内部的81端口。

#### 申请ssl证书

申请一个`a.test.com` 证书，这样就可以提供https访问了。

在Nginx Proxy Manager管理后台，选择`Access Lists`->`Add SSL Certificate`->`Let's Encrypt`选项。![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_009.png)按照下图方式填写，点击Save就可以了![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_010.png)

#### 设置HTTPS

进入反向代理设置界面，编辑上文创建的反代服务，选择SSL选项，下拉菜单中选择我们申请的证书，然后可以勾选`Force SSL`即强制HTTPS。![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_011.png)

#### 端口转发

![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_012.png)

#### 访问控制

![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_013.png)

#### 域名重定向

![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_014.png)

#### 其它

![](019-你还在手撸 Nginx 配置？试试这款可视化配置工具吧！小白也能轻松上手/img_015.png)

## 总结

以上就是本教程的全部内容，更多的使用教程，大家可以访问官方文档。

官方文档：https://nginxproxymanager.com/guide/
