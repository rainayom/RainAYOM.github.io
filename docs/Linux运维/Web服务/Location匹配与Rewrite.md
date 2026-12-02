---
tags:
  - nginx
  - web服务
  - location
  - rewrite
---

# Location 匹配与 Rewrite

`location` 决定「这个 URL 交给谁处理」，`rewrite` 决定「这个 URL 要不要改成另一个」。两者是 Nginx 配置里最容易配错、面试最爱问的部分。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。

先记结论：**location 先按「精确 → 前缀 → 正则」的优先级挑处理块，rewrite 再在块内改 URL，改完可能触发新一轮 location 匹配**（`last`）或就地继续（`break`）。

## Location优先级（面试题）

### Location语法优先级排列

| 匹配符 | 匹配符                       | 优先级 |
| ------ | ---------------------------- | ------ |
| =      | 精确匹配                     | 1      |
| ^~     | 以某个字符串开头             | 2      |
| ~      | 区分大小写的正则匹配         | 3      |
| ~*     | 不区分大小写的正则匹配       | 4      |
| /      | 通用匹配，任何请求都会匹配到 | 5      |

### location匹配规则

```bash
cat test.conf
server {
    listen 80;
    server_name test.xuge.com;
    default_type text/html;
    location = / {
    return 200 "configuration A";
    }
    location  / {
    return 200 "configuration B";
    }

    location /documents/ {
    return 200 "configuration C";
    }

    location ^~ /images/ {
    return 200 "configuration D";
    }

    location ~* \.(gif|jpg|jpeg|png)$ {
    return 200 "configuration E";
    }
}

cat /etc/hosts
10.0.0.7 test.xuge.com


#测试 curl命令
#默认返回A
curl test.xuge.com
configuration A

curl test.xuge.com/index.html
configuration B

curl test.xuge.com/documents/document.html
configuration C

curl test.xuge.com/images/1.gif
configuration D

curl test.xuge.com/documents/1.jpg
configuration E
```

### 应用场景

```bash
cat wordpress.conf
server{
	listen 80;
	server_name www.wordpress.com;

	location ~* \.(ico|png|jpeg|jpg|bmp|svg|gif)$ { 	#优先级高找图片则回去/cood/下的images下面找。
		root /code/images;
	}
	location / {
		root /code/wordpress;
		index index.php index.html;
	}
	location ~ \.php$ {
		root /code/wordpress;
		fastcgi_pass 127.0.0.1:9000;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
		include fastcgi_params;
	}
}
```

## Rewrite 跳转

### rewrite概述

1.什么是rewrite

```Bash
Rewrite主要实现url地址重写，以及重定向，就是把传入`web`的请求重定向到其他`url`的过程。
```

2.rewrite作用

```Bash
1.从一个页面跳转到另外一个页面
2.从一个资源跳转到另外一个资源
```

3.rewrite使用场景(类型)

```Bash
1、地址跳转，用户访问www.xuge.com这个URL时，将其定向至一个新的域名mobile.xuge.com
2、协议跳转，用户通过http协议请求网站时，将其重新跳转至https协议方式（加密传输）
3、伪静态，将动态页面显示为静态页面方式的一种技术，便于搜索引擎的录入，同时减少动态URL地址对外暴露过多的参数，提升更高的安全性。
4、搜索引擎，SEO优化依赖于url路径，好记的url便于支持搜索引擎录入（静态引擎录入，动态不支持，在浏览器搜索一些内容的时候，会优先被录入。在浏览器搜过关键词会优先到显示京东或者淘宝的连接地址到他的这个网站上面去）
```

### Rewrite配置示例

```Bash
句法：Syntax:  rewrite regex replacement [flag]
默认：Default: --
语境：Context: server,location,if

#用于切换维护页面场景
#rewrite ^(.*)$ /page/maintain.html break;
```

### Rewrite开启日志

在写rewrite规则之前，我们需要开启rewrite日志对规则的匹配进行调试。

```Bash
vim /etc/nginx/nginx.conf
/var/log/nginx/error.log notice;

http{
    rewrite_log on;
}
```

### Rewrite标记Flag(参数)

```Bash
	rewrite指令根据表达式来重定向URL，或者修改字符串，可以应用于server，location，if环境下，每行rewrite指令最后跟一个flag标记，支持的flag标记有如下表格所示：
```

**参数：**

| flag      | 作用                                                         |
| --------- | ------------------------------------------------------------ |
| last      | 本条规则匹配完成后，停止匹配，不再匹配后面的规则，停止向下匹配，重新发起资源请求 |
| break     | 本条规则匹配完成后，停止匹配，不再匹配后面的规则，停止向下匹配，返回当前资源 |
| redirect  | 返回302临时重定向，地址栏会显示跳转后的地址                  |
| permanent | 返回301永久重定向，地址栏会显示跳转后的地址                  |

#### break和last测试

1.配置环境

```Bash
cat rewrite.conf
server {
        listen 80;
        server_name r.xuge.com;
        root /code/test/;

        location / {
        rewrite /1.html /2.html;
        rewrite /2.html /3.html;
        }

        location /2.html {
        rewrite /2.html /a.html;
        }

        location /3.html {
        rewrite /3.html /b.html;
        }
}
```

2.添加数据

```Bash
echo index.html > /code/test/index.html
echo 2.html.... > /code/test/2.html
echo 3.html.... > /code/test/3.html
echo a.html.... > /code/test/a.html
echo b.html.... > /code/test/b.html

nginx -t
synginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful

systemctl restart nginx
```

3.修改hosts文件解析测试

```Bash
http://r.xuge.com/        ->   index.html     # 默认会去找index.html
http://r.xuge.com/1.html  ->   /b.html
http://r.xuge.com/2.html  ->   /a.html
http://r.xuge.com/3.html  ->   /b.html
```

**1.测试break**

```Bash
1.在2.html后面添加break测试
...
rewrite /1.html /2.html break;         # break终止匹配返回2.html内容
....

nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

2.浏览器输入http://r.xuge.com/1.html  -->   /2.html  内容:2.html....

3.break 本条规则匹配完成后，停止匹配，不再匹配后面的规则,忽略break后所有的内容
```

**2.测试last**

```Bash
1.修改Nginx配置文件
# 匹配到2.html,停止匹配，并且重新向server发起请求，请求2.html
...
rewrite /1.html /2.html last;    # 停止向后匹配重新对资源发起请求 匹配到a.html
rewrite /2.html /a.html;         # 最后匹配到a.html
...

nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

2.浏览器访问http://r.xuge.com/1.html    -->   /a.html  内容: a.html...

3.last: 本条规则匹配完成后，停止匹配，不再匹配后面的规则。重新会向当前的server发起请求,重新请求2.html
```

#### 永久跳转和临时跳转

![1789219585217-6.png](../../images/nginx/1789219585217-6.png)

![img](../../images/nginx/)

1.修改Nginx配置文件

```Bash
cat rewrite.conf
server {
        listen 80;
        server_name r.xuge.com;
        root /code;

        location /test {
            rewrite ^(.*)$  http://www.baidu.com redirect;
            #return 302 http://www.baidu.com;

            #rewrite ^(.*)$  http://www.baidu.com permanent;
            #return 301 http://www.baidu.com;

        }
}
```

**1.测试redirect 临时跳转（302）**

```Bash
# 临时重定向 每次请求源站，通过源站跳转到新的网站
cat rewrite.conf
server {
        listen 80;
        server_name r.oldboy.com;
        root /code;

        location /test {
                rewrite ^(.*)$  http://www.baidu.com redirect;
                #rewrite ^(.*)$  http://www.baidu.com permanent;
                #return 301 http://www.baidu.com;
                #return 302 http://www.baidu.com;
        }
}
nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

1.第一次访问r.oldboy.com/test跳转到百度，用户请求/test资源，临时找百度资源。每次都会请求原站

2.将nginx服务关闭后，每次请求原站，那么原站nginx停了，那么也无法跳转了
systemctl stop nginx
http://r.oldboy.com/test      ->     无法访问此网站

3.将nginx服务开启后，可以恢复跳转
systemctl start nginx

302临时跳转：客户端去访问我们的维护网站，Nginx匹配location后返回302状态码和Location地址，浏览器收到后重新访问目标地址，由于302是临时跳转，浏览器通常不会缓存，所以每次都会先访问源站。如果源站不可用，浏览器无法获取302响应，就无法完成跳转。htpps过期那么让用户访问我们的http
```

**2.测试permanent 永久跳转（301）**

```Bash
#永久重定向 只有第一次请求源站，后面所有请求直接请求新的网站，而不在请求源站，走浏览器缓存
cat rewrite.conf
server {
        listen 80;
        server_name r.xuge.com;
        root /code;

        location /test {
                #rewrite ^(.*)$  http://www.baidu.com redirect;
                #return 302 http://www.baidu.com;

                rewrite ^(.*)$  http://www.baidu.com permanent;
                #return 301 http://www.baidu.com;
        }
}

systemctl reload nginx

1.第一次访问r.xuge.com/test,请求/test资源会跳转到百度页面

2.将nginx停止后，第二次访问r.oldboy.com/test,会直接跳转到百度页面,浏览器生成缓存直接走的缓存
systemctl stop nginx

301永久跳转：客户端访问我们的维护网站，会将请求返回给浏览器，浏览器拿着请求,去访问我们新的网站。第二次浏览器产生缓存，直接访问新的域名网站，不再请求维护网站来跳转。如果新的网站挂掉了则，报错。永久跳转，如果我们https过期那么报错
```

![img](../../images/nginx/)

### rewrite跳转案例

案例1.用户访问/abc/1.html实际上真实访问的是/ccc/bbb/2.html

```Bash
cat rewrite.conf
server {
        listen 80;
        server_name r.xuge.com;
        root /code;

        location /abc {
            rewrite ^(.*)$ /ccc/bbb/2.html redirect;
        }
}
mkdir /code/ccc/bbb -p
echo 2.html....... > /code/ccc/bbb/2.html

# 访问r.oldboy.com/abc  -->  2.html.......
```

### 错误页面跳转

```Bash
# error_page(内置指令名称) + rewrite break 是 Nginx内部跳转，浏览器不会重新发起请求。
cat rewrite.conf
server {
        listen 80;
        server_name r.xuge.com;
        root /code;
        index index.html;

        error_page 403 404 500 501 502 @error_test;    #如果出现403、404、500、501、502错误，不直接返回给用户，而是交给 @error_test 处理(@error_test名字可以自定义)。
        location @error_test {                        # 定义一个内部专用的 location（@ 开头表示只能内部调用，外部无法直接访问）
            rewrite ^(.*)$ /404.html break;
        }
}

# 测试:
r.xuge.com/aaaa  可以随便访问一个不存在的页面   -> /code/404.html
```

### IP实现网站维护与内网正常访问

案例8：用户访问业务返回维护页面，公司内部访问正常

```Bash
# 应用到企业新功能发布，版本迭代
cat rewrite.conf
server {
    listen 80;
    server_name r.xuge.com;
    root /code;
    charset utf-8,gbk;

    location / {
        index index.html;
        set $ip 0;       # 设置变量为0
        # $remote_addr ~ "10.0.0." 匹配10.0.0.0整个网段
        if ($remote_addr = "10.0.0.1"){
            set $ip 1;   # 如果来源IP为10.0.0.1则设置为1
        }
        if ($ip = 0){    # 判断如果变量为0 则跳转维护页面
            rewrite ^(.*)$ /wh.html break;
        }
    }
}
nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

echo "您访问的游戏正在维护" > /code/wh.html
cat /code/index.html
公司页面

# 测试
1.公司内部人员: ip=1 http://r.xuge.com/  -->  返回/code/inddex.html
2.正常用户: ip=0  在web01中curl r.xuge.com --> /code/wh.html  返回维护页面
```

![img](../../images/nginx/)
