---
tags: [nginx, lnmp, php, mysql, web服务, location, rewrite, https, 证书, 安装部署, 反向代理, 负载均衡, 模块, keepalived, 高可用, 索引, Linux运维, linux基础, 实验环境, 网络配置, ssh, 远程管理, systemd, 服务管理, 日志, 开机自启, 网络, http, 协议, rsync, lsync, 文件同步, 自动化, ansible, 脚本, 工具箱, role, docker, pssh, Shell脚本编程, mkdocs, 发布, 管理面板, 权限, 部署, 首页, kylin, v10, openEuler, 底座, portainer, 管理平台, shell, 项目实战, kvm, libvirt, 虚拟化, mall, 中间件, 监控, 容器, 运维, 账号]
---
# Nginx HTTPS 配置

HTTPS = HTTP + TLS。这一篇讲清证书类型、TLS 握手流程（面试高频），然后落地：自签证书、单机 443、HTTP 强制跳转 HTTPS、多台 web 场景下证书放哪、以及后端 PHP 需要跟着开的参数。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。

!!! tip "一句话记住证书三件套"
    `server.crt`（证书，给客户端看）、`server.key`（私钥，自己留着）、CA 链（证明证书是谁签的）。Nginx 只认 PEM 文本格式。

## HTTPS 基础与证书

### HTTPS 基础与证书安全证书基本概述

```Bash
    为什么需要使用HTTPS，因为HTTP不安全，当我们使用http网站时，会遭到劫持和篡改，如果采用https协议，那么数据在传输过程中是加密的，所以黑客无法窃取或者篡改数据报文信息，同时也避免网站传输时信息泄露。
    那么我们在实现https时，需要了解ssl协议，但我们现在使用的更多的是TLS加密协议。
    那么TLS是怎么保证明文消息被加密的呢？在OSI七层模型中，应用层是http协议，那么在应用层协议之下，我们的表示层，是ssl协议所发挥作用的一层，他通过（握手、交换秘钥、告警、加密）等方式，是应用层http协议没有感知的情况下做到了数据的安全加密
```

对称式和非对称式：

| 对比维度 | 对称加密            | 非对称加密                |
| -------- | ------------------- | ------------------------- |
| 密钥数量 | 1个（加解密同一把） | 2个（公钥加密，私钥解密） |
| 密钥分发 | 困难，易被截获      | 安全，公钥可公开          |
| 速度     | 快                  | 慢                        |
| 典型算法 | AES、DES、SM4       | RSA、ECC、SM2             |
| 主要用途 | 加密内容(数据本体)  | 加密密钥(协商) + 数字签名 |

申请证书流程:

```Bash
那么在数据进行加密与解密过程中，如何确定双方的身份，此时就需要有一个权威机构来验证双方身份，那么这个权威机构就是CA机构，那么CA机构又是如何颁发证书
1.web需要申请ssl/TLS证书
2.订阅人(个人、公司)需要向登记机构RA申请证书(我是谁，我要证书干什么等等)
3.RA（登记机构）负责审核申请人的身份和域名等信息。审核后将申请提交给CA权威机构
4.CA 验证并颁发证书(生成一堆公钥和私钥)
5.证书返回给订阅人，CA 将签发好的证书交给 RA。RA 再将证书交给订阅人。
6.网站部署证书。公钥会在CA证书链中保存，公钥和私钥证书我们拿到后，会将其部署在WEB服务器上
```

### https加密流程(面试题)

```Bash
1、浏览器发起往服务器的443端口发起请求，请求携带了浏览器支持的加密算法和哈希算法。
2、服务器收到请求，选择浏览器支持的加密算法和哈希算法。
3、服务器下将数字证书返回给浏览器，这里的数字证书可以是向某个可靠机构申请的，也可以是自制的。
4、浏览器进入数字证书认证环节，这一部分是浏览器内置的TLS完成的：
        4.1 首先浏览器会从内置的证书列表中索引，找到服务器下发证书对应的机构，如果没有找到，此时就会提示用户该证书是不是由权威机构颁发，是不可信任的。如果查到了对应的机构，则取出该机构颁发的公钥。
        4.2 用机构的证书公钥解密得到证书的内容和证书签名，内容包括网站的网址、网站的公钥、证书的有效期等。浏览器会先验证证书签名的合法性（验证过程类似上面Bob和Susan的通信）。签名通过后，浏览器验证证书记录的网址是否和当前网址是一致的，不一致会提示用户。如果网址一致会检查证书有效期，证书过期了也会提示用户。这些都通过认证时，浏览器就可以安全使用证书中的网站公钥了。
        4.3 浏览器生成一个随机数R，并使用网站公钥对R进行加密。
5、浏览器将加密的R传送给服务器。
6、服务器用自己的私钥解密得到R。
7、服务器以R为密钥使用了对称加密算法加密网页内容并传输给浏览器。
8、浏览器以R为密钥使用之前约定好的解密算法获取网页内容。
```

流程：

```Bash
1. 客户端访问网站 web网站返回证书（和公钥）
2. 客户端验证证书的合法性，如果不合法警告提示
3. 如果合法则客户端生成R序列 用服务端的公钥进行加密传递给服务端
4. 服务端收到后用自己的私钥进行解密拿到R序列
5. 服务端使用R序列进行加密传输给客户端
6. 客户端使用R序列进行解密拿到真实的数据
7. 实现了对称式加密
```

### 证书类型介绍

类型：域名型DV、企业型OV、增强型EV。

| 对比         | 域名型 DV                            | 企业型 OV                           | 增强型 EV                               |
| ------------ | ------------------------------------ | ----------------------------------- | --------------------------------------- |
| 绿色地址栏   | 小锁标记+https                       | 小锁标记+https                      | 小锁标记+企业名称+https                 |
| 一般用途     | 个人站点和应用； 简单的https加密需求 | 电子商务站点和应用； 中小型企业站点 | 大型金融平台； 大型企业和政府机构站点   |
| 审核内容     | 域名所有权验证                       | 全面的企业身份验证； 域名所有权验证 | 最高等级的企业身份验证； 域名所有权验证 |
| 颁发时长     | 1分钟左右                            | 3-5个工作日                         | 5-7个工作日                             |
| 单次申请年限 | 3个月                                | 1-2年                               | 1-2年                                   |
| 赔付保障金   | ——                                   | 125-175万美金                       | 150-175万美金                           |

证书购买选择:

```Bash
1.保护一个域名 www.xuge.com         # 一个证书对应一个域名
2.保护五个域名 www images cdn test m  # 一个证书对应多个域名
3.通配符域名 *.xuge.com             # 一个证书对应全部域名
    a.xuge.com->业务1
    b.xuge.com->业务2
    n.xuge.com->n个业务
```

HTTPS注意事项:

```Bash
1.https不支持续费，证书到期需要重新申请并进行替换 （算法需要更新，算法不更新可能会被破解,为了安全。）
2.https不支持三级域名解析，如 test.m.xuge.com
3.https显示绿色，说明整个网站的url都是https的
4.https显示黄色，因为网站代码中包含http的不安全链接 (可能外链接到一个http协议的一个文章或者一个请求，导致显示黄色)
5.https显示红色，那么证书是假的或者证书过期。
```

### 单台实现HTTPS

1.Nginx必须有ssl模块

```Bash
nginx -V
--with-http_ssl_module          #默认有这个模块
```

2.生成证书(公钥+私钥、锁+钥匙)

```Bash
1.创建存放ssl证书的路径
mkdir -p /etc/nginx/ssl_key
cd /etc/nginx/ssl_key

2.生成证书(生成一个证书自己充当CA机构给自己颁发证书，不被互联网认可的黑户证书，正常需要去CA机构购买)
openssl genrsa -idea -out server.key 2048
Enter pass phrase for server.key:                        # 输入密码1234
Verifying - Enter pass phrase for server.key:  # 输入密码1234

# 生成了私钥
ll
total 4
-rw------- 1 root root 1747 Sep  3 14:56 server.key
```

3.签发证书

```Bash
# 生成自签证书，同时去掉私钥的密码
openssl req -days 36500 -x509 \
-sha256 -nodes -newkey rsa:2048 -keyout server.key -out server.crt
Generating a RSA private key
....+++++
........................................+++++
writing new private key to 'server.key'
-----
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:CN
State or Province Name (full name) [Some-State]:BJ
Locality Name (eg, city) []:SH
Organization Name (eg, company) [Internet Widgits Pty Ltd]:oldboy
Organizational Unit Name (eg, section) []:oldboy
Common Name (e.g. server FQDN or YOUR name) []:oldboy
Email Address []:123@qq.com

# req  --> 用于创建新的证书
# new  --> 表示创建的是新证书
# x509 --> 表示定义证书的格式为标准格式
# key  --> 表示调用的私钥文件信息
# out  --> 表示输出证书文件信息
# days --> 表示证书的有效期

ll
total 8
-rw-r--r-- 1 root root 1399 Sep  3 14:58 server.crt        # 公钥
-rw------- 1 root root 1708 Sep  3 14:57 server.key        # 私钥
```

4.配置证书语法

```Bash
#启动ssl功能
Syntax:  ssl on | off;                #默认关闭，需要开启
Default: ssl off;
Context: http,server

#证书文件
Syntax:  ssl_certificate file;        #file需要加文件路径
Default: -
Context: http,server

#私钥文件
Syntax:  ssl_certificate_key file;     #file需要加文件路径
Default: -
Context: http,server
```

5.Nginx配置SSL证书

流程：

```Bash
    用户第一次通过HTTP访问网站时，请求到达Nginx的80端口，根据server_name匹配到HTTP虚拟主机，然后通过return 302返回HTTPS地址。浏览器收到302后重新发起HTTPS请求，请求到达443端口，Nginx加载SSL证书完成TLS握手，之后匹配location处理静态资源并返回页面。
```

配置：

```Bash
cat test.conf
# 下面跳转到443正好被这个server匹配到。（两个不同的server，每个server是不同的业务）
server {
        listen 443 ssl;                                  # 监听在443端口开启ssl
        server_name test.xuge.com;
        ssl_certificate   ssl_key/server.crt;           # 指定公钥的位置 注意路径（在/etc/nginx/）
        ssl_certificate_key  ssl_key/server.key;        # 指定私钥的位置
        location / {
             root /code;
             index index.html;
        }
}

# 配置将用户访问http请求强制跳转https
server {
        listen 80;                                          # 监听80端口
        server_name test.xuge.com;                        # 监听域名
        # 临时跳转到https。$server_name=域名，$request_uri域名后面请求的uri。
        return 302 https://$server_name$request_uri;        # 302跳转https协议被上面所接受
}

# 添加资源
cat /code/index.html
web01...

# 检测重启
nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

# 可以查看到443
netstat -tnulp
Proto Recv-Q Send-Q Local Address           Foreign Address         State       PID/Program name
tcp        0      0 0.0.0.0:443             0.0.0.0:*               LISTEN      38015/nginx: master
```

**wordpress单台实现HTTPS**

```Bash
cat wp.conf
server {
    listen 80;
    server_name www.wp.com;
    # 强制跳转 HTTPS
    return 302 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name www.wp.com;

    # SSL 证书配置（证书在本地）
    ssl_certificate /etc/nginx/ssl_key/server.crt;
    ssl_certificate_key /etc/nginx/ssl_key/server.key;

    # SSL 安全配置（推荐）
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        root /code/wordpress;
        index index.php index.html;
    }

    location ~ \.php$ {
        root /code/wordpress;
        fastcgi_pass 127.0.0.1:9000;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
        # ⚠️ 注意：单台 HTTPS 情况下，下面这行可以省略
        # fastcgi_param HTTPS on;  # 不需要！因为 Nginx 已经通过 443 端口传递了 HTTPS
        include fastcgi_params;
    }
}
```

### 集群实现HTTPS

| 主机名 | 外网IP(NAT) | 内网IP(LAN) | 角色      |
| ------ | ----------- | ----------- | --------- |
| lb01   | 10.0.0.5    | 172.16.1.5  | 负载均衡  |
| web01  | 10.0.0.7    | 172.16.1.7  | web服务器 |
| web02  | 10.0.0.8    | 172.16.1.8  | web服务器 |

1.web01部署静态页面

```Bash
cat test.conf
server {
        listen 80;
        server_name test.xuge.com;
        location / {
                root /code;
                index index.html;
        }
}
echo web01... > /code/index.html
systemctl restart nginx
```

2.WEB02部署静态页面

```Bash
cat test.conf
server {
        listen 80;
        server_name test.xuge.com;

        location  / {
        root /code;
        index index.html;
        }
}

echo web02... > /code/index.html
systemctl restart nginx
```

3.接入负载均衡，负载均衡配置HTTPS

```Bash
1.拷贝web01的证书到lb中
scp -r  10.0.0.7:/etc/nginx/ssl_key /etc/nginx/

2.配置证书
cat lb.conf
upstream webs {
        server 10.0.0.7;
        server 10.0.0.8;
}
server {
        listen 443 ssl;
        server_name test.xuge.com;
        ssl_certificate   ssl_key/server.crt;
        ssl_certificate_key  ssl_key/server.key;

        location / {
        proxy_pass http://webs;
        include proxy;
        }
}

server {
        listen 80;
        server_name test.xuge.com;
        return 302 https://$server_name$request_uri;
}

nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx
```

### web中PHP开启HTTPS参数

为什么要开启HTTPS：

```Bash
1.fastcgi_param HTTPS on;用户访问Nginx使用HTTPS，但是Nginx转发给后端PHP-FPM时可能使用HTTP，PHP不知道用户原始请求协议(HTTPS)，所以需要通过fastcgi_param HTTPS on告诉PHP用户访问的是HTTPS。

2.PHP-FPM在生成页面时，默认认为当前请求协议是HTTP(因为它从Nginx收到的就是HTTP协议),于是它会生成一堆 http://www.wp.com/xxx.css 这样的链接。

3.但用户访问的是 https://www.wp.com，浏览器加载页面时发现：页面主框架是 https://，但里面的CSS、JS、图片引用是 http://。浏览器的混合内容策略会拦截或警告，导致：页面样式乱掉（CSS加载失败）
```

Nginx配置：

```Bash
# 注意: 负载均衡配置了HTTPS，后端web上的PHP需要开启HTTPS参数
cat wp.conf
server {
        listen 80;
        server_name www.wp.com;

        location / {
          root /code/wordpress;
          index index.php index.html;
        }

        location ~ \.php$ {
          root /code/wordpress;
          fastcgi_pass 127.0.0.1:9000;
          fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
          #告诉PHP我前置的负载使用的是https协议
            fastcgi_param HTTPS on;                # 开启HTTPS
            include fastcgi_params;
        }
}

# 重启nginx
systemctl restart nginx

#查看证书的过期时间
openssl s_client -servername www.example.com -connect www.example.com:443 2>/dev/null | openssl x509 -noout -dates
```
