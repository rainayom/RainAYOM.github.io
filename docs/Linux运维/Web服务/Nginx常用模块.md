---
tags:
  - nginx
  - web服务
  - 模块
---

# Nginx 常用模块

Nginx 装好之后，真正决定「能干什么」的是模块。这一篇收录四个最常用、面试也最常问的模块：目录索引、访问控制、用户认证、状态监控。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。

| 模块 | 作用 | 典型场景 |
| --- | --- | --- |
| `autoindex` | 把目录列成网页 | 文件下载站、临时共享 |
| `access` | 按 IP 网段放行/拒绝 | 后台只允许办公网访问 |
| `auth_basic` | 用户名密码登录 | 测试站、内部文档 |
| `stub_status` | 暴露连接数、请求数 | 监控采集、压测观察 |


地址：https://nginx.org/en/docs/

模块查找：打开nginx.org网址--->documentation--->下滑找到 Modules reference 查看模块

## 目录索引模块 autoindex

模块名称：[ngx_http_autoindex_module](https://nginx.org/en/docs/http/ngx_http_autoindex_module.html)

作用：以列表的形式显示站点目录的资源

语法参数：

```bash
Syntax:	autoindex on | off;			# 语法
Default:	autoindex off;			# 默认(off关闭)
Context:	http, server, location	# http sever location

# 常用模块
Syntax:	autoindex_localtime on | off;
Default:	autoindex_localtime off;
Context:	http, server, location

Syntax:	autoindex_exact_size on | off;
Default:	autoindex_exact_size on;
Context:	http, server, location
```

案例：

```bash
# 配置文件
cat index.conf
server {
        listen 80;
        server_name www.index.com;

        location / {
        root /code/index;
        index  index.html;
        autoindex on;				# 开启目录索引
	 	charset utf-8,gbk;			# 字符集(ngx_http_charset_module模块)
	 	autoindex_localtime on;		# 显示本地时间
	 	autoindex_exact_size off;	# 以K M G的方式显示文件大小
	 	limit_rate_after 10M;	    # 限速(10M前下载不限速) ngx_http_core_module.html --> limit_rate_after
        limit_rate       500k;      # 限速(10M后按照每秒500k速度下载)  limit_rate
        }
}

# 重启
systemctl restart nginx

# 站点目录
ll /code/index/
total 27484
-rw-r--r-- 1 root root 28141636 Jul 25 15:22 01-linux先导.mp4
-rw-r--r-- 1 root root        0 Aug 29 14:59 1.txt
-rw-r--r-- 1 root root        0 Aug 29 14:59 2.txt
-rw-r--r-- 1 root root        0 Aug 29 14:59 3.txt
```

## 限制访问模块 access

作用：基于IP的访问控制

模块：http_access_module

```bash
# 允许配置语法
Syntax:	allow address | CIDR | unix: | all;
Default:	—
Context:	stream, server
# 拒绝配置语法
Syntax:	deny address | CIDR | unix: | all;
Default:	—
Context:	stream, server
```

配置：

```bash
cat index.conf
server {
        listen 80;
        server_name www.index.com;

        location / {
         root /code/index;
         index  index.html;
         autoindex on;
	 	charset utf-8,gbk;
	 	autoindex_localtime on;
	 	autoindex_exact_size off;
	 	limit_rate_after 10M;
     	limit_rate       500k;
	 	allow 10.0.0.0/24;			# 允许这个网段可以访问
	 	deny all;					# 其他网段拒绝
        }
}

# 使用 curl 10.0.0.7 本机 那么是通的
# 使用浏览器 是不通的
```

## 用户登陆认证 basic

模块：[ngx_http_auth_basic_module](https://nginx.org/en/docs/http/ngx_http_auth_basic_module.html)

```bash
# 访问提示字符串
Syntax:	auth_basic string | off;
Default:	auth_basic off;
Context:	http, server, location, limit_except

# 账号密码文件
Syntax:	auth_basic_user_file file;
Default:	—
Context:	http, server, location, limit_except
```

配置：

```bash
yum -y install httpd-tools
htpasswd -b -c /etc/nginx/htpasswd xuge xuge123.com

cat /etc/nginx/conf.d/index.conf
server {
        listen 80;
        server_name www.index.com;

        location / {
         root /code/index;
         index  index.html;
         autoindex on;
	 	charset utf-8,gbk;
	 	autoindex_localtime on;
	 	autoindex_exact_size off;
	 	limit_rate_after 10M;	    # 限速(10M前下载不限速) ngx_http_core_module.html --> limit_rate_after
         limit_rate       500k;      # 限速(10M后按照每秒500k速度下载)  limit_rate

		auth_basic           "xuge";
        auth_basic_user_file htpasswd;

        }
}
systemctl restart nginx

```

## 监控状态模块 status

作用：显示nginx状态

模块：[ngx_http_stub_status_module](https://nginx.org/en/docs/http/ngx_http_stub_status_module.html)

```bash
Syntax:	stub_status;
Default:	—
Context:	server, location
```

配置：

```bash
cat status.conf
server{
	listen 80;
	server_name www.status.com;
	location /status{
	  stub_status;
	}

}
nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

# 浏览器访问 首先需要做hosts解析
http://www.status.com/status

Active connections: 1
server accepts handled requests
 1 1 10
Reading: 0 Writing: 1 Waiting: 0
```

七种状态信息：

```bash
Active connections: 1 	# 当前活跃的连接数 TCP连接(哪个客户跟我连接);http1.1每个浏览器会针对同一个域名同时开 6 个左右的 TCP 连接。
accepts					# 已接收总的TCP连接数量(握手成功 还没有被nginx处理)
handled					# 已处理总的TCP连接数量(nginx处理成功的连接数 分配了资源)
requests			    # 服务启动以来http请求总数 请求资源数量(网页点击F12查看请求总数，左下角有request)

Reading                 # 当前读取请求头数量(每一个请求都会有一个头部信息，正在接收数据，如果值偏高可能有攻击行为)
Writing                 # 当前响应的请求头数量(已经读取完请求，处理完业务，正处于输出数据的阶段，相应会慢一些 如图片)
Waiting                 # 等待的请求数，开启了keepalive，减少握手开销(连接并未关闭，保持连接等待下次个请求，会占用nginx的文件描述符和内存资源)
```
