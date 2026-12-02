---
tags:
  - nginx
  - lnmp
  - php
  - mysql
---

# LNMP 架构部署

LNMP = Linux + Nginx + MySQL + PHP。Nginx 只发静态和转发，PHP-FPM 处理动态脚本，MySQL 存数据。这一篇从零把三者打通，再扩成「web01/web02 + 独立 MySQL + NFS 共享」的可扩展架构，最后补上多台 web 的会话保持。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。

| 角色 | 地址 | 装什么 |
| --- | --- | --- |
| web01 / web02 | 10.0.0.7 / 10.0.0.8 | nginx + php-fpm |
| db01 | 10.0.0.41 | mysql |
| nfs | 10.0.0.31 | nfs-server（共享上传目录） |

## LNMP架构

### 架构组成

```bash
LNMP: Linux+Nginx+MySQL+PHP
LNMP: Linux+Nginx+MySQL+python
LNMT: Linux+Nginx+MySQL+Tomcat
LNMT: Linux+Nginx+MySQL+Java
```

### LNMP架构是如何工作的

```ssh
1.Nginx服务是不能处理动态请求(没有交互;只能浏览;伪静态;不能评论;存储着图片js视频;没有数据库)，那么当用户发起动态请求时, Nginx又是如何进行处理的。
2.当用户发起http请求，请求会被Nginx处理，如果是静态资源请求Nginx则直接返回，如果是动态请求Nginx则通过fastcgi协议转交给后端的PHP程序处理，具体如下图所示
```

![image-20260829163117649](../../images/nginx/)

流程解释：

```bash
1.用户通过http协议发起请求，请求会先抵达LNMP架构中的Nginx
2.Nginx会根据用户的请求进行判断，这个判断是有Location进行完成
3.判断用户请求的是静态页面，Nginx直接进行处理
4.判断用户请求的是动态页面，Nginx会将该请求交给fastcgi协议下发
5.fastgi会将请求交给php-fpm管理进程, php-fpm管理进程接收到后会调用具体的工作进程warrap
6.warrap进程会调用php程序进行解析,如果只是解析代码php直接返回
7.如果有查询数据库操作，则由php连接数据库(用户 密码 IP)发起查询的操作
8.最终数据由*mysql->php->php-fpm->fastcgi->nginx->http->user
```

### LNMP架构环境部署

### 安装环境

1.配置官方仓库

```bash
cat /etc/yum.repos.d/nginx.repo
[nginx-stable]
name=nginx stable repo
baseurl=https://nginx.org/packages/centos/7/$basearch/
gpgcheck=0
enabled=1
gpgkey=https://nginx.org/keys/nginx_signing.key
module_hotfixes=true
```

2.安装nginx

```bash
yum -y install nginx
```

3.安装php

```bash
yum -y install php php-bcmath php-cli php-common php-devel php-embedded php-fpm php-gd php-intl php-mbstring php-mysqlnd php-opcache php-pdo   php-process php-xml php-json

rpm -qa |grep php | wc -l
15
```

4.修改php配置文件

```bash
vim /etc/php-fpm.d/www.conf
listen = 127.0.0.1:9000
php-fpm -t
[29-Aug-2026 16:43:04] NOTICE: configuration file /etc/php-fpm.conf test is successful
```

5.加入到开机自启

```bash
systemctl start php-fpm
systemctl enabel  php-fpm
```

6.安装mysql

```bash
yum -y install mariadb-server
```

7.数据库开机自启

```bash
systemctl start mariadb
systemctl enable mariadb
# 查看3306端口
netstat -tnulp
```

8.给Mariadb设置密码

```bash
mysqladmin password 'xuge123.com'
mysql -uroot -p'xuge123.com'	# ctrl + d  quit
Welcome to the MariaDB monitor.  Commands end with ; or \g.
Your MariaDB connection id is 16
Server version: 10.3.39-MariaDB MariaDB Server

Copyright (c) 2000, 2018, Oracle, MariaDB Corporation Ab and others.

Type 'help;' or '\h' for help. Type '\c' to clear the current input statement.

MariaDB [(none)]>
```

### 测试环境

#### nginx是否和php连通

```bash
cat php.conf
server {
        listen 80;
        server_name php.xuge.com;

        location / {
         root /code;
         index index.php index.html;
        }

        location ~ \.php$ {
         root /code;
         fastcgi_pass 127.0.0.1:9000;
         fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
         include fastcgi_params;	# 变量文件包含进来 相当于nginx的媒体配型
        }
}

#语法示例
#通过内置变量的方式接收Nginx过来的请求，通过自己的内置变量SCRIPT_FILENAME解析我们用户的请求
fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;

SCRIPT_FILENAME			# 这个变量会接收下面两个变量的值，php会通过这个变量来识别用户来访问的哪个资源/code/info.php
$document_root			# 这个变量获取的是location的值 比如/root/  $document_root=/code
$fastcgi_script_name	# 这个变量获取的是uri的值	比如info.php		$fastcgi_script_name=info.php
```

2.在/code下创建一个info文件测试nginx连接PHP

```bash
mkdir /code
cat /code/info.php
<?php
        phpinfo();
?>
```

3.hosts域名劫持

```bash
10.0.0.7 php.xuge.com

# 浏览器访问
http://php.xuge.com/info.php
```

![image-20260829171631755](../../images/nginx/)

#### php连通mysql

````bash
cat mysql.php
<?php
    $servername = "localhost";
    $username = "root";
    $password = "xuge123.com";

    // 创建连接
    $conn = mysqli_connect($servername, $username, $password);

    // 检测连接
    if (!$conn) {
        die("Connection failed: " . mysqli_connect_error());
    }
    echo "小哥哥,php可以连接MySQL...";
?>

# 访问浏览器
10.0.0.7 php.xuge.com
````

![image-20260829171934253](../../images/nginx/)

### 部署服务

#### wordpress博客部署

1.配置nginx

```bash
cat wp.conf
server {
        listen 80;
        server_name xuge.wp.com;

        location / {
         root /code/wp;
         index index.php index.html;
        }

        location ~ \.php$ {
         root /code/wp;
         fastcgi_pass 127.0.0.1:9000;
         fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
         include fastcgi_params;
        }
}
```

2.上传代码

官网: https://cn.wordpress.org/

```bash
mkdir -p /code/wp

wget https://cn.wordpress.org/wordpress-6.9.7-zh_CN.tar.gz
unzip wordpress-7.1-zh_CN.zip
```

3.重启服务

```bash
systemctl restart nginx

```

4.hosts解析

```bash
10.0.0.7 xuge.wp.com
```

5.修改属主属组

```bash
chown -R apache. wp/
```

6.创建数据库

```bash
mysql -uroot -pxuge123.com -e 'create database wp;'
mysql -uroot -pxuge123.com -e 'show databases'
+--------------------+
| Database           |
+--------------------+
| information_schema |
| mysql              |
| performance_schema |
| wp                 |
+--------------------+
```

![image-20260829174746571](../../images/nginx/)

7.浏览器访问

```bash
http://xuge.wp.com/
```

![image-20260825154644182.png](../../images/nginx/image-20260825154644182.png)

![image-20260829175058641.png](../../images/nginx/image-20260829175058641.png)

![image-20260829175127638.png](../../images/nginx/image-20260829175127638.png)

http://xuge.wp.com/wp-admin/

![image-20260829175148029](../../images/nginx/)

查看图片位置

```bash
ll /code/wp/wp-content/uploads/2026
mysqldump -uroot -pxuge123.com -A > all.sql
```

#### 知乎部署

1.配置nginx

```bash
cat zh.conf
server {
        listen 80;
        server_name xuge.zh.com;

        location / {
         root /code/zh;
         index index.php index.html;
        }

        location ~ \.php$ {
         root /code/zh;
         fastcgi_pass 127.0.0.1:9000;
         fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
         include fastcgi_params;
        }
}
```

2.上传代码

```bash
mkdir /code/zh
ll
total 24648
-rw-r--r-- 1 root root 25238972 Aug 26 17:04 WeCenter_V3.6.2.zip
unzip WeCenter_V3.6.2.zip
```

3.授权

```bash
chown -R apache. /code/zh/
```

4.重复服务

```bash
systemctl restart nginx
```

5.创建数据库

```bash
mysql -uroot -pxuge123.com -e 'create database zh;'
mysql -uroot -pxuge123.com -e 'show databases'
+--------------------+
| Database           |
+--------------------+
| information_schema |
| mysql              |
| performance_schema |
| wp                 |
| zh                 |
+--------------------+
```

6.hosts解析

```bash
10.0.0.7 xuge.zh.com
#浏览器访问  无痕模式浏览
```

![image-20260829180427656.png](../../images/nginx/image-20260829180427656.png)

![image-20260829180446907](../../images/nginx/)

### 架构拆分MySQL、NFS

#### 数据库拆分

![image-20260829181826211.png](../../images/nginx/image-20260829181826211.png)

1.克隆一台服务器db01

```bash
IP地址：10.0.0.51 172.16.1.51
主机名：db01
# 注意： 打快照
```

2.db01下载mysql

```bash
yum -y install mariadb-server
```

3.将web01数据库中的内容导出，拷贝到db01中

```bash
mysqldump -uroot -pxuge123.com -A > all.sql
ll
-rw-r--r-- 1 root root 3826810 Aug 29 18:24 all.sql

# web01把sql语句 拷贝到 db01
scp all.sql  10.0.0.51:~

systemctl stop mariadb
systemctl disable  mariadb
```

4.将sql语句重新导入db01的数据库中

```bash
systemctl start mariadb
systemctl enable mariadb
mysql -uroot < all.sql
systemctl restart mariadb
mysql -uroot -pxuge123.com
Welcome to the MariaDB monitor.  Commands end with ; or \g.
Your MariaDB connection id is 8
Server version: 10.3.39-MariaDB MariaDB Server

Copyright (c) 2000, 2018, Oracle, MariaDB Corporation Ab and others.

Type 'help;' or '\h' for help. Type '\c' to clear the current input statement.

MariaDB [(none)]> Bye
```

5.db01创建数据库用户

```bash
mysql -uroot -pxuge123.com -e "grant all on  *.* to xuge@'%' identified by 'xuge123.com';"
```

6.修改web01的php配置文件

```bash
# wordpress的php配置文件
cat wp-config.php

/** The name of the database for WordPress */
define( 'DB_NAME', 'wp' );

/** Database username */
define( 'DB_USER', 'xuge' );				# 修改

/** Database password */
define( 'DB_PASSWORD', 'xuge123.com' );

/** Database hostname */
define( 'DB_HOST', '172.16.1.51' );			# 修改


# 修改zh的php配置文件
grep -r  xuge123.com  *

cat system/config/database.php
<?php

$config['charset'] = 'utf8mb4';
$config['prefix'] = 'aws_';
$config['driver'] = 'MySQLi';
$config['master'] = array (
  'charset' => 'utf8mb4',
  'host' => '172.16.1.51',
  'username' => 'xuge',
  'password' => 'xuge123.com',
  'dbname' => 'zh',
  'port' => '3306',
);
$config['slave'] = false;
$config['port'] = '3306';
```

7.hosts解析 浏览器访问

```bash
10.0.0.7 xuge.zh.com xuge.wp.com
```


#### 扩展web02服务器

![image-20260829184427644](../../images/nginx/)

1.克隆一个虚拟机

```bash
IP 10.0.0.8 172.16.1.51
主机名：web02
```

2.安装nginx+php

```bash
cat /etc/yum.repos.d/nginx.repo
[nginx-stable]
name=nginx stable repo
baseurl=https://nginx.org/packages/centos/7/$basearch/
gpgcheck=0
enabled=1
gpgkey=https://nginx.org/keys/nginx_signing.key
module_hotfixes=true

# 安装nginx
yum -y install nginx

# 安装php
yum -y install php php-bcmath php-cli php-common php-devel php-embedded php-fpm php-gd php-intl php-mbstring php-mysqlnd php-opcache php-pdo   php-process php-xml php-json

# 修改php监听方式
grep 9000 /etc/php-fpm.d/www.conf
listen = 127.0.0.1:9000
```

3.将web01的nginx配置文件拷贝到web02

```bash
scp   10.0.0.7:/etc/nginx/conf.d/*  /etc/nginx/conf.d/
```

4.将web01的code代码拷贝到web02

```bash
# 文件比较大的时候打包后再进行传输
scp -r 10.0.0.7:/code  /
chown -R apache. /code/
```

5.浏览器测试

```bash
测试: windows的hosts解析到10.0.0.8  和 解析到 10.0.0.7
10.0.0.8 www.wp.com www.zh.com
10.0.0.7 www.wp.com www.zh.com
```


#### 共享数据存储FNS

![image-20260829204734448.png](../../images/nginx/image-20260829204734448.png)


1.克隆虚拟机

```bash
ip:10.0.0.31   172.16.1.31
主机名：nfs
# 打快照
```

2.安装NFS服务

```bash
yum -y install nfs-utils
```

3.配置共享目录

```bash
cat /etc/exports
/data 172.16.1.0/24(rw,sync,all_squash)

第一列: 共享的目录 修改完配置文件必须要创建的
第二列: 允许哪个网段挂载我
挂载参数:
    ro		# 只读(所有客户端主机拥有只读权限)
    rw		# 可读写
    sync	# 将数据同时写入内存和磁盘,落盘(在将数据写入到NFS服务器的硬盘中后才会结束操作，最大限度保证数据不丢失)
    all_squash # 匿名用户压缩 默认压缩成uid和gid为65534的nobody虚拟用户(将所有用户映射为本地的匿名用户)
    anonuid=用户的uid  # 指定压缩成哪个虚拟用户
    anonuid=用户的gid
```

4.根据配置创建所需要的信息

```bash
mkdir /data
```

5.启动服务

```bash
systemctl start nfs
systemctl enable nfs
Created symlink /etc/systemd/system/multi-user.target.wants/nfs-server.service → /usr/lib/systemd/system/nfs-server.service.

netstat -tnulp	#可以看到 好多rpc就说明启动成功了
```

6.检查有没有共享成功

```bash
showmount -e
Export list for nfs:
/data 172.16.1.0/24

cat /var/lib/nfs/etab
/data	172.16.1.0/24(rw,sync,wdelay,hide,nocrossmnt,secure,root_squash,all_squash,no_subtree_check,secure_locks,acl,no_pnfs,anonuid=65534,anongid=65534,sec=sys,rw,secure,root_squash,all_squash)
```

7.客户端挂载nfs网络文件系统

```bash
#发送图片到nfs中
scp -r  /code/wp/wp-content/uploads/* 172.16.1.31:/data


1.web01挂载
mount -t nfs 172.16.1.31:/data  /code/wp/wp-content/uploads/
df -h
Filesystem         Size  Used Avail Use% Mounted on
devtmpfs           459M     0  459M   0% /dev
tmpfs              475M     0  475M   0% /dev/shm
tmpfs              475M  6.9M  468M   2% /run
tmpfs              475M     0  475M   0% /sys/fs/cgroup
/dev/sda3           45G  4.0G   41G   9% /
/dev/sda1          195M  121M   75M  62% /boot
tmpfs               95M     0   95M   0% /run/user/0
172.16.1.31:/data   45G  3.4G   42G   8% /code/wp/wp-content/uploads

2.web02挂载
mount -t nfs 172.16.1.31:/data  /code/wp/wp-content/uploads/
df -h
Filesystem         Size  Used Avail Use% Mounted on
devtmpfs           459M     0  459M   0% /dev
tmpfs              475M     0  475M   0% /dev/shm
tmpfs              475M  6.9M  468M   2% /run
tmpfs              475M     0  475M   0% /sys/fs/cgroup
/dev/sda3           45G  3.7G   42G   9% /
/dev/sda1          195M  121M   75M  62% /boot
tmpfs               95M     0   95M   0% /run/user/0
172.16.1.31:/data   45G  3.4G   42G   8% /code/wp/wp-content/uploads

# 开机自动挂载
tail -1 /etc/fstab
172.16.1.31:/data   /code/wp/wp-content/uploads   nfs   defaults   0   0

tail -1 /etc/fstab
172.16.1.31:/data   /code/wp/wp-content/uploads   nfs   defaults   0   0

# 如果df -h  夯住了 卡住了 看一下 /proc/mounts 内存的信息 是不是占用着，如在占用写在挂载点就好了
cat /proc/mounts
umount /code/wp/wp-content/uploads

```

![image-20260829210910136](../../images/nginx/)

8.修改nfs数据目录的属主属组

```bash
chown -R nobody. /data/
```

## 会话保持（session）

```bash
在使用负载均衡的时候会遇到会话保持的问题，可通过如下方式进行解决。
1.使用nginx的ip_hash，根据客户端的IP，将请求分配到对应的IP上
2.基于服务端的session会话共享（NFS，MySQL，memcache，redis，file）
在解决负载均衡会话问题，我们需要了解session和cookie的区别。
浏览器端存的是cookie每次浏览器发请求到服务端时，报文头是会自动添加cookie信息的。
服务端会查询用户的cookie作为key去存储里找对应的value(session)
```

![image-20260830174609150](../../images/nginx/)

### web01部署phpmyadmin

```bash
cat admin.conf
server {
        listen 80;
        server_name www.admin.com;

        location / {
         root /code/admin;
         index index.php index.html;
        }

        location ~ \.php$ {
         root /code/admin;
         fastcgi_pass 127.0.0.1:9000;
         fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
	 	 include fastcgi_params;
        }
}
nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

# 创建目录
mkdir /code/admin
cd /code/
# 上传代码
rz -E
rz waiting to receive.
ll
total 16056
drwxr-xr-x  2 root   root          6 Aug 30 17:48 admin
-rw-r--r--  1 root   root   16431330 Aug 28 10:51 phpMyAdmin-5.2.3-all-languages.zip
drwxr-xr-x  2 root   root         24 Aug 29 21:47 test
drwxr-xr-x  5 apache apache     4096 Aug 29 18:32 wp
drwxr-xr-x 14 apache apache     4096 Aug 29 17:59 zh
# 解压
unzip phpMyAdmin-5.2.3-all-languages.zip
mv phpMyAdmin-5.2.3-all-languages/* admin/

# 修改配置文件 指定 mysql地址
mv config.sample.inc.php config.inc.php
vim config.inc.php
$cfg['Servers'][$i]['host'] = '172.16.1.51';


# 修改hosts解析 访问测试
10.0.0.7 www.admin.com
```

![image-20260830175432022.png](../../images/nginx/image-20260830175432022.png)

![image-20260830175309234.png](../../images/nginx/image-20260830175309234.png)

### web02部署phpmyadmin

```bash
# 拷贝配置文件
scp 172.16.1.7:/etc/nginx/conf.d/admin.conf /etc/nginx/conf.d/

# 拷贝代码
scp -r  172.16.1.7:/code/admin /code
# 重启
systemctl restart nginx

# 修改hosts解析
10.0.0.8 www.admin.com
```

![image-20260830175847125](../../images/nginx/)

### 配置负载均衡

```bash
cat lb.conf
upstream admin {
	server 10.0.0.7;
	server 10.0.0.8;
}
server {
	listen 80;
	server_name www.admin.com;

	location / {
	proxy_pass http://admin;
	include proxy;
	}
}

}
nginx -t
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
systemctl restart nginx

# 做hosts解析
10.0.0.5 www.admin.com
```

### 安装redis会话保持

1.安装redis

```bash
yum -y install redis
```

2.修改配置文件

```bash
# 修改配置文件
egrep '123456|172.16' /etc/redis.conf
bind 127.0.0.1 172.16.1.51
requirepass 123456

# 启动redis
systemctl start redis
systemctl enable redis

netstat -tnulp
Active Internet connections (only servers)
Proto Recv-Q Send-Q Local Address           Foreign Address         State       PID/Program name
tcp        0      0 172.16.1.51:6379        0.0.0.0:*               LISTEN      3945/redis-server 1
tcp        0      0 127.0.0.1:6379          0.0.0.0:*               LISTEN      3945/redis-server 1

```

3.web01修改配置文件指向redis

```bash
# WEB01配置将会话指向到redis 修改php.ini文件。PHP是管理会话的需要修改php的文件
sed -n '1222p;1255p' /etc/php.ini
session.save_handler = redis
session.save_path = "tcp://172.16.1.51:6379?auth=123456"

# 注释
tail -5 /etc/php-fpm.d/www.conf
;php_value[session.save_handler] = files				# 注释
;php_value[session.save_path]    = /var/lib/php/session	# 注释
php_value[soap.wsdl_cache_dir]  = /var/lib/php/wsdlcache
;php_value[opcache.file_cache]  = /var/lib/php/opcache
```

4.web01编译php支持连接的redis模块

```bash
# 默认PHP没有这个模块，需要安装一下php中redis模块
rpm -qa | grep php
php -m

# WEB01客户端需要安装redis模块
第一步: 下载redis源码包
wget https://pecl.php.net/get/redis-5.3.7.tgz
第二步：解压
tar xf redis-5.3.7.tgz

第三步:配置
phpize # 执行这个命令才有configure命令
./configure 	# 生成Makefile文件

第四步：编译安装
make
make install

第五步：开启redis插件功能，配置文件增加以下一行内容
grep redis.so /etc/php.ini  -n
1357:extension=redis.so		# 启动 PHP 的时候，把这个 redis.so 模块加载进来。

systemctl restart php-fpm

php -m | grep redis
redis
```

5.web02编译php支持连接的redis模块

```bash
# 将web01中的包和配置文件 拷贝到web02
scp redis-5.3.7.tgz 10.0.0.8:~
scp /etc/php.ini 10.0.0.8:/etc/
scp /etc/php-fpm.d/www.conf 10.0.0.8:/etc/php-fpm.d/

# 解压
tar xf redis-5.3.7.tgz

第三步:配置
phpize # 执行这个命令才有configure命令
./configure 	# 生成Makefile文件

第四步：编译安装
make
make install

```

6.登录测试

```bash
修改hosts解析
10.0.0.5 www.admin.com

redis-cli -h 172.16.1.51 -a '123456'
Warning: Using a password with '-a' or '-u' option on the command line interface may not be safe.
172.16.1.51:6379> keys *
1) "PHPREDIS_SESSION:ekhh2aq2t7skgdvg64oh4nkp20"
```
