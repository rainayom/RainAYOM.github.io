---
tags:
  - nginx
  - web服务
  - 反向代理
  - 负载均衡
---

# Nginx 反向代理与负载均衡

Nginx 的第二大身份：把请求转给后端。只转一台叫反向代理，转多台并按规则分配叫负载均衡。这一篇包含正向/反向代理的区别、`proxy_pass` 配置、`upstream` 四层调度算法、haproxy 对照，以及 502/504 这类故障的处理套路。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。

```text
客户端 → Nginx(lb01) ─┬─→ web01 10.0.0.7:80
                      └─→ web02 10.0.0.8:80
```

## 七层负载均衡

![image-20260829212632664](../../images/nginx/)

### 正向代理SNAT

作用：带着内部的pc电脑,手机，内部的局域网然后出去访问互联网。代理客户端，替内网用户访问外网资源（客户要出去上网，必须有一个服务器带着才能出去上网）

![正向代理](../../images/nginx/)

### 反向代理DNAT

作用：用户想要访问局域网的服务器（没有公网ip），得通过反向代理把公网IP转化为内网IP 。代理服务端，替外网用户分发请求到内网服务器

![反向代理](../../images/nginx/)

**正向代理与反向代理的区别：**

| 对比维度       | **正向代理**         | **反向代理**           |
| :------------- | :------------------- | :--------------------- |
| **代理的对象** | 客户端（替用户干活） | 服务端（替服务器接活） |
| **谁配置**     | 客户端手动设置       | 服务端部署，用户无感   |

#### 配置反向代理

1.克隆虚拟机

```bash
IP：10.0.0.5 172.16.1.5
主机名字：lb01
# 打快照
```

2.安装nginx

```bash
scp  /etc/yum.repos.d/nginx.repo  10.0.0.5:/etc/yum.repos.d/
yum -y install nginx
```

3.配置lb

```bash
cat lb.conf
server {
	listen 80;
	server_name xuge.lb.com;

	location / {
	proxy_pass http://10.0.0.7:80;
	include proxy;

	}
}


cat /etc/nginx/proxy
proxy_set_header Host $http_host;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_http_version 1.1;

proxy_connect_timeout 30;
proxy_send_timeout 60;
proxy_read_timeout 60;

proxy_buffering on;
proxy_buffer_size 32k;
proxy_buffers 4 128k;

nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx
```

**Nginx 代理配置参数总表**

| 分类       | 配置指令                                                     | 作用                                                         |
| :--------- | :----------------------------------------------------------- | :----------------------------------------------------------- |
| **请求头** | `proxy_set_header Host $http_host;`                          | 传递原始域名（非 IP），避免后端业务识别错误。(用户请求lb01的xuge.lb.com时，代理会向后端传递请求头还是xuge.lb.com，如果不加这个参数，头部信息会丢弃，默认改成后端的IP地址，以ip地址进行请求后端服务器，那么会返回第一个业务，第一个conf文件) |
| **请求头** | `proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;` | 记录客户端真实 IP，告诉后端请求的真实IP是谁(就是日志的最后一个字段信息) |
| **请求头** | `proxy_http_version 1.1;`                                    | 携带1.1长连接版本(如果不加，那么默认传到后端是1.0短链接)     |
| **超时**   | `proxy_connect_timeout 60;`                                  | Nginx 与后端**建连超时**(Nginx代理与后端建立连接的过程中超过6秒则给用户端报错) |
| **超时**   | `proxy_send_timeout 60;`                                     | Nginx代理 和客户TCP连接上了，但是要将客户的请求发给后端，发送请求，迟迟发不过去**请求超时**。(向后端发送数据过程中如果太慢超过60秒则报错) |
| **超时**   | `proxy_read_timeout 60;`                                     | Nginx 读取后端**响应超时**（后端服务器数据回传给nginx代理超时时间） |
| **缓冲区** | `proxy_buffering on;`                                        | 开启缓冲（边收边传，非全收再传，开启一个内存空间）。（nignx会把后端返回的内容先放到缓冲区当中，然后再返回给客户端,边收边传,不是全部接收完再传给客户端。案例：访问一个页面，都是一点一点来显示内容的） |
| **缓冲区** | `proxy_buffer_size 32k;`                                     | 响应头缓冲大小(占用内存32k大小)                              |
| **缓冲区** | `proxy_buffers 4 128k;`                                      | 响应体缓冲：4 块 × 128KB                                     |

4.配置web01

```bash
cat lb.conf
server {
	listen 80;
	server_name xuge.lb.com;

	location  / {
	  root /code/test;
	  index index.html;
	}
}

mkdir /code/test
echo web01..... > /code/test/index.html
systemctl restart nginx
```

5.hosts解析

```bash
10.0.0.5 xuge.lb.com
```

### 负载均衡nginx

**作用：**

```bash
当我们的Web服务器直接面向用户，往往要承载大量并发请求，单台服务器难以负荷，我使用多台Web服务器组成集群，前端使用Nginx负载均衡，将请求分散的打到我们的后端服务器集群中，实现负载的分发。那么会大大提升系统的吞吐率、请求性能、高容灾
```

![f9f04f5d-ccbe-441e-8ab5-ebf67cf07e65.png](../../images/nginx/f9f04f5d-ccbe-441e-8ab5-ebf67cf07e65.png)

**常见的负载均衡的软件**

| 软件           | 类型                  | 适用场景                    | 关键特点                              |
| :------------- | :-------------------- | :-------------------------- | :------------------------------------ |
| **Nginx**      | 软件（七层）应用层    | 中小型互联网公司            | 配置简单、功能丰富、支持7层转发       |
| **HAProxy**    | 软件（四/七层）传输层 | 通用场景                    | 性能稳定、支持TCP/HTTP、高可用强      |
| **LVS**        | 软件（四层）          | 高并发场景                  | 性能极高、工作在Linux内核、抗压能力强 |
| **F5（硬件）** | 硬件                  | 高并发场景（金融/大型企业） | 性能顶级、功能全面、价格昂贵          |

#### 七层负载配置

1.web01配置

```bash
cat test.conf
server {
	listen 80;
	server_name xuge.lb.com;

	location  / {
	root /code/test;
	index index.html;
	}
}

nginx -t
snginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
mkdir /code/test
cat /code/test/index.html
web01.....
systemctl restart nginx
```

2.web02配置

```bash
cat test.conf
server {
	listen 80;
	server_name xuge.lb.com;

	location  / {
	root /code/test;
	index index.html;
	}
}

mkdir /code/test
echo web02.... > /code/test/index.html
nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx
```

3.单台测试

```bash
#进行单台访问测试
10.0.0.7 xuge.lb.com  测试能看到web01...
10.0.0.8 xuge.lb.com  测试能看到web02...
```

4.lb配置

```bash
cat  lb.conf
upstream webs{
	server 10.0.0.7:80;
	server 10.0.0.8;
}
server {
	listen 80;
	server_name xuge.lb.com;

	location / {
	proxy_pass http://webs;
	include proxy;
	}
}

nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx
```

5.修改hosts

```bash
10.0.0.5 xuge.lb.com
# 10.0.0.7 和 10.0.0.8 页面互相切换
```

#### 调度算法(面试题)

| 调度算法       | 概述                                                         |
| -------------- | ------------------------------------------------------------ |
| rr轮询         | 按时间顺序逐一分配到不同的后端服务器(默认)                   |
| weight加权轮询 | 加权轮询,weight值越大,分配到的访问几率越高  weight=5 给自己五个，给下个服务器1个（服务器配置不相等的情况下使用）   案例：server 10.0.0.7:80 weight=5; |
| ip_hash        | 每个请求按访问IP的hash结果分配,这样来自同—IP的会固定访问一个后端服务器（固定ip请求一个服务器，能够解决会话保持问题）Session保存在服务器端的用户的身份表示信息，Cookie保存在浏览器端的一小段文本数据，由服务器下发，浏览器存储。 |
| url_hash       | 按照访问URL的hash结果来分配请求,是每个URL定向到同一个后端服务器（固定请求数量 每人10个请求） |
| least_conn     | 最少链接数。将请求分发到当前活动连接数最少的后端服务器（哪一个tcp连接数少就找哪一个） |

weight加权轮询设置：

```bash
cat lb.conf
upstream webs{
	server 10.0.0.7 weight=5;
	server 10.0.0.8;
}
server {
	listen 80;
	server_name xuge.lb.com;

	location / {
	proxy_pass http://webs;
	include proxy;
	}
}
systemctl restart nginx
```

ip_hash设置：

```bash
# ip_hash 如果来源IP地址第一次转发到了web01，后面IP再来每次都是转发到web01
vim lb.conf
upstream webs {
        server 10.0.0.7;
        server 10.0.0.8;
        ip_hash;
}
server {
        listen 80;
        server_name xuge.lb.com;

        location / {
        proxy_pass http://webs;
        include proxy;
        }
}

nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

#测试访问第一次找的谁，后面一直找谁
```

### 负载均衡haproxy

1.安装haproxy（ubuntu系统）

```bash
root@oldboy:~# apt install -y haproxy
```

2.编辑配置文件

```bash
root@oldboy:~# cat /etc/haproxy/haproxy.cfg
# 全局配置
global
    daemon						# 以守护进程模式运行（后台运行）
    maxconn 4096				# 每个进程最大并发连接数，超过则排队等待
    log 127.0.0.1 local0 info	# 日志输出到本机，local0是日志设备，info为日志级别
# 默认配置
defaults
    mode http					 # 默认工作模式：http（七层），可改为 tcp（四层）
    timeout connect 5000ms		 # 连接后端服务器的超时时间，超过5秒则报错
    timeout client 50000ms		 # 客户端与HAProxy之间读写数据的超时时间
    timeout server 50000ms		 # HAProxy从后端服务器读取响应的超时时间
# 接收流量的入口
frontend http-in
    bind *:80					 # 监听所有网卡的80端口，接收客户端HTTP请求
    mode http					 # 工作在七层HTTP模式，能解析域名、URL等

    acl is_test hdr(host) -i xuge.lb.com	# 定义ACL规则：匹配域名为xuge.lb.com（-i忽略大小写）
    use_backend web_servers if is_test			# 如果域名匹配，转发到web_servers后端池
    default_backend web_servers					# 默认转发到web_servers后端池（兜底）
# 定义后端服务器池
backend web_servers
    balance roundrobin							# 调度算法：轮询（按顺序轮流分发）
    server web1 10.0.0.7:80 check				# 定义后端服务器，check表示开启健康检查
    server web2 10.0.0.8:80 check
# 监控统计页面
listen stats
    bind *:8080					# 监控页面监听端口
    stats enable				# 开启统计页面功能
    stats uri /stats			# 统计页面的访问路径（如 http://IP:8080/stats）
    stats auth admin:123456		# 登录账号和密码（格式：用户名:密码）

```

3.检测配置文件语法

```bash
root@oldboy:~# haproxy -c -f /etc/haproxy/haproxy.cfg
```

4.启动haproxy

```bash
# 启动服务
systemctl start haproxy

# 设置开机自启
systemctl enable haproxy

# 查看运行状态
systemctl status haproxy
```

5.配置hosts劫持

```bash
10.0.0.201 xuge.lb.com
访问浏览器：http://xuge.lb.com/
```

### 负载均衡常见典型故障

问题1.如果后端一台web服务器的nginx挂掉会出现什么问题？

````bash
没有影响，负载均衡不会在向挂掉的服务器发送请求
````

问题2.如果后端web服务器nginx正常 php挂掉出现什么问题？

```bash
# 页面报错，需要将报错对应的代码写入到next模块，如果页面出现对应的错误代码,会将请求发送到下一台web
cat wp.conf
upstream wp {
	server 10.0.0.7;
	server 10.0.0.8;
}
server {
	listen 80;
	server_name www.wp.com;

	location / {
	proxy_pass http://wp;
	include proxy;
	proxy_next_upstream error timeout http_500 http_502 http_503 http_504 http_404;
	}
}

# 解释: 如果后台服务连接超时，Nginx是本身是有机制的，如果出现一个节点down掉的时候，Nginx会更据你具体负载均衡的设置，将请求转移到其他的节点上，但是，如果后台服务连接没有down掉，但是返回错误异常码了如:504、502、500,这个时候你需要加一个负载均衡的设置，如下: proxy_next_upstream http_500 | http_502 | http_503 / http_504lhttp_404;意思是，当其中一台返回错误码404,500...等错误时，可以分配到下一台服务器程序继续处理，提高平台访问成功率。
```

### 负载均衡健康检查模块

注意：默认没有这个模块，需要编译安装这个模块才可以使用 (编译安装)

1.配置文件设置

```bash
cat wp.conf
upstream wp {
    server 172.16.1.7:80 max_fails=2 fail_timeout=10s;
    server 172.16.1.8:80 max_fails=2 fail_timeout=10s;
    check interval=3000 rise=2 fall=3 timeout=1000 type=tcp;
    #interval  检测间隔时间，单位为毫秒
    #rise      表示请求2次正常，标记此后端的状态为up
    #fall      表示请求3次失败，标记此后端的状态为down
    #type      类型为tcp
    #timeout   超时时间，单位为毫秒
}
server {
        listen 80;
        server_name xuge.wp.com;

        location / {
        proxy_pass http://wp;
        include proxy;
        proxy_next_upstream error timeout http_500 http_502 http_503 http_504;
        }
    location /check {
        check_status;
    }

}

nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx
```

2.做hosts解析，浏览器访问

```bash
10.0.0.5 xuge.wp.com
http://xuge.wp.com/check
```

![image-20260829234458957.png](../../images/nginx/image-20260829234458957.png)
