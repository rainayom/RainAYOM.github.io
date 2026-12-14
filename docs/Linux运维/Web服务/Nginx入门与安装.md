---
tags:
  - nginx
  - web服务
  - 安装部署
---

# Nginx 入门与安装

Nginx 是当前主流的 Web 服务器与反向代理软件。本手册从「它是什么」讲到「装好、配好、跑稳、排得动」，所有命令均可直接复制执行。

| 项目 | 内容 |
| --- | --- |
| 适用场景 | 单机 Web 服务、静态站点托管；后续反向代理、负载均衡、HTTPS 的基础 |
| 实验环境 | openEuler 24.03 LTS / Rocky Linux 9（最小化安装），root 或 sudo 权限 |
| 前置知识 | Linux 基本命令、`systemctl`、文件权限、firewalld / SELinux 概念 |
| 阅读顺序 | 概述 → 原理 → 安装 → 配置 → 运维 → 排障 |
| 版本说明 | 全篇以 nginx 1.30.8 为例；各发行版仓库版本可能不同，以 `nginx -v` 输出为准 |

!!! abstract "读完你会"
    - 说清 Nginx 的三大角色，以及它和 Apache 的本质差别
    - 看懂 `master/worker` 进程模型，会估算单机并发上限
    - 用包管理器 / 源码 / 容器三种方式装起 Nginx
    - 读懂 `nginx.conf` 的五层结构，独立上线一个虚拟主机
    - 用 `error.log` + 端口 + 防火墙 + SELinux 四步定位常见故障

## 1 概述

### 1.1 三个角色

Nginx 同时具备三种身份，很多初学者只把它当「放网页的」，忽略了后两种。

| 角色 | 干什么 | 生活类比 |
| --- | --- | --- |
| Web 服务器 | 直接返回 html / css / js / 图片 | 货架：现货直接拿 |
| 反向代理 | 把请求转发给后端 Tomcat / PHP-FPM | 传菜员：把点单送进厨房 |
| 负载均衡 | 把请求分摊给多台后端 | 领班：给多个厨房分单，谁闲给谁 |

### 1.2 为什么全行业都用它

- **高并发**：epoll 事件驱动，单机数万并发连接不是难事。
- **内存占用低**：固定几个进程，并发上涨内存也基本平稳。
- **配置简洁**：所有配置集中在一棵配置树里，没有散落的 `.htaccess`。
- **生态完整**：OpenResty、Tengine 等分支，以及大量第三方模块。

### 1.3 与 Apache 的差异

2000 年代是 LAMP（Linux + Apache + MySQL + PHP）的天下。Apache 经典工作模式是「一个请求派一个进程/线程全程陪同」——来 100 个客人就雇 100 个服务员，客人不走服务员也不能走。流量小时够用，并发上万时内存和 CPU 先撑不住，这就是著名的 **C10K 问题**（单机 1 万并发连接）。

2004 年 Igor Sysoev 针对这个问题发布 Nginx：一个 worker 盯一整层楼（成千上万个连接），谁按铃（事件就绪）就服务谁。凭借这套架构，Nginx 用极少内存扛住数万并发。

| 对比项 | Apache | Nginx |
| --- | --- | --- |
| 进程模型 | 一请求一进程/线程（同步阻塞） | 一 worker 管万级连接（事件驱动） |
| 高并发能力 | 几千并发就吃力 | 数万并发轻松 |
| 内存占用 | 并发越高涨得越快 | 固定几个进程，内存平稳 |
| 静态文件 | 一般 | 极快（sendfile 零拷贝） |
| 动态内容 | 模块内置（mod_php），处理 PHP 方便 | 自身不处理，转发给后端 |
| 配置风格 | 指令多、目录级 `.htaccess` 灵活 | 简洁统一，集中在一棵配置树 |
| 选型 | 老系统维护时遇到 | 新项目首选 |

架构演变可以记三步：

1. **LAMP 时代**：Apache 一把梭，动态静态都它干。
2. **LNMP 时代**：Nginx 接管 Web 层，动态请求转发 PHP-FPM。
3. **前后端分离 / 微服务时代**：Nginx 只做入口——发静态、反向代理、负载均衡，请求转给 Tomcat、Node 或网关。

## 2 工作原理

### 2.1 master / worker 模型

![Nginx master/worker 工作模型](Nginx入门与安装/nginx-master-worker.png)

- **master** 只干三件事：读配置、管理 worker、监听端口。它不处理请求。
- **worker** 才是真正干活的，数量默认等于 CPU 核数。
- 好处一：worker 崩了，master 立刻补一个。
- 好处二：改配置 `reload` 不中断服务——老 worker 处理完手头请求再退场。
- 多个 worker 之间靠「惊群机制」抢连接，彼此独立，互不影响。

### 2.2 并发能力估算

!!! tip "并发上限公式"
    最大并发连接 ≈ `worker_processes` × `worker_connections`

2 核机器配 `worker_connections 1024`，理论上限约 2048 个连接。但每个浏览器访问一个页面通常会占 2 个连接（页面本身 + 静态资源），所以实际同时在线用户约为连接数的一半。

生产环境还要看系统层 `ulimit -n`（文件描述符上限），这个值不调大，配置写得再大也会被卡住。

### 2.3 epoll 为什么快

老式服务器一个请求派一个「服务员」守着，人不够就排队；Nginx 是一个服务员盯一整层楼，谁按铃服务谁（事件通知），人少活多照样转。这就是**事件驱动**，Linux 上的实现叫 epoll。

## 3 安装

### 3.1 三种安装方式对比

| 对比项 | 包管理器（dnf/yum） | 源码编译 | 容器 |
| --- | --- | --- | --- |
| 上手难度 | ★ 一条命令 | ★★★ 装依赖 + configure + make | ★★ 会 `docker run` 即可 |
| 版本 | 仓库自带，可能偏旧 | 官网任意版本 + 自定义模块 | 镜像给什么是什么 |
| 升级卸载 | `dnf update/remove`，干净 | 换目录重编，留好 prefix 也干净 | 删容器换镜像 |
| 生产场景 | 常规部署首选 | 要第三方模块 / 深度定制 | 容器化、云原生环境 |
| 本手册建议 | **学习与常规生产用它** | 流程要看得懂，按需使用 | 有容器基础后再用 |

### 3.2 包管理器安装（推荐）

```bash
dnf install -y nginx
systemctl enable --now nginx     # enable 开机自启 + now 立即启动
systemctl status nginx           # 确认 active (running)
curl -I http://127.0.0.1         # 验证：HTTP/1.1 200 OK + Server: nginx
```

看到 `200 OK` 且响应头带 `Server: nginx`，说明服务已正常工作。

### 3.3 源码编译

适合需要最新版本或第三方模块（更多压缩、安全模块等）的场景。

```bash
# 1) 编译依赖：gcc=编译器，make=构建工具，pcre-devel=rewrite 正则依赖，
#    zlib-devel=gzip 依赖，openssl-devel=HTTPS 依赖
dnf install -y gcc make pcre-devel zlib-devel openssl-devel

# 2) 取源码（以 1.30.8 为例）
wget http://nginx.org/download/nginx-1.30.8.tar.gz
tar xzf nginx-1.30.8.tar.gz && cd nginx-1.30.8

# 3) 配置编译参数
./configure \
  --prefix=/usr/local/nginx \          # 安装到哪，所有文件集中在这一个目录
  --with-http_ssl_module \             # 打开 HTTPS 能力
  --with-http_stub_status_module       # 打开状态页能力

# 4) 编译并安装；-j2 表示用 2 核并行
make -j2 && make install

# 5) 启动（编译版没有 systemd 单元，只能手工起）
/usr/local/nginx/sbin/nginx
```

!!! note "编译安装的代价"
    所有文件都在 `--prefix` 目录下，升级要整目录替换，也没有 `systemctl` 管理。
    好处是卸载干净、可以带自定义模块。生产上「要定制」才用，日常用 dnf 更省事。

### 3.4 容器方式

```bash
docker pull nginx:1.30.8                     # 拉指定版本镜像
docker run -d --name web -p 8080:80 nginx:1.30.8
# -d 后台运行；--name 起名；-p 把宿主机 8080 映射到容器 80

curl -I http://127.0.0.1:8080                # 看到欢迎页即成功
docker exec web cat /etc/nginx/nginx.conf    # 可直接翻容器内配置
```

### 3.5 安装后自检

```bash
nginx -v        # 只看版本号（应为 1.30.8）
nginx -V        # 版本 + 全部编译参数（大写 V）
nginx -t        # 只检查配置语法
ss -lntp | grep :80    # 确认 80 端口处于 LISTEN
```

!!! tip "`nginx -V` 是排障利器"
    面试常问「怎么确认这台 Nginx 支不支持 HTTPS」，答案就是 `nginx -V` 看有没有 `--with-http_ssl_module`。
    `-v` 看版本、`-V` 看模块、`-t` 看语法，三个别混。

### 3.6 换源安装：官方仓库与 EPEL

发行版自带仓库的版本通常偏旧（openEuler 24.03 给的是 1.26，Rocky 9 是 1.20）。想要「官方稳定版 + 统一目录结构」，加 nginx.org 的仓库：

```ini
# /etc/yum.repos.d/nginx.repo
[nginx-stable]
name=nginx stable repo
baseurl=https://nginx.org/packages/centos/9/$basearch/    # CentOS/Rocky 9 用 9；CentOS 7 用 7
gpgcheck=1
enabled=1
gpgkey=https://nginx.org/keys/nginx_signing.key
```

```bash
dnf -y install nginx
rpm -q nginx          # 形如 nginx-1.30.8-1.el9.ngx.x86_64，带 .ngx 就是官方源装的
```

| 来源 | 版本 | 目录结构 | 建议 |
| --- | --- | --- | --- |
| nginx.org 官方源 | 最新稳定版 | `/etc/nginx` + `conf.d` | **生产首选** |
| 发行版自带（openEuler/Rocky） | 略旧 | 同上 | 内网无外网时用 |
| EPEL | 偏低（如 1.21） | 同上，但配置被改过 | 只在测试机临时用 |

!!! warning "别把三种源的包装在同一台机器上"
    `rpm -q nginx` 只能看到一个版本，但 `/etc/nginx` 里的配置可能已经被不同来源覆盖。换源前先 `dnf remove nginx`，再装。

## 4 目录与文件布局

包管理器安装后的默认位置（建议背下来）：

| 路径 | 放什么 |
| --- | --- |
| `/etc/nginx/nginx.conf` | 主配置文件（总开关） |
| `/etc/nginx/conf.d/*.conf` | 子配置目录，虚拟主机都放这里 |
| `/usr/share/nginx/html` | 默认网站根目录（欢迎页 / 50x 页在这） |
| `/var/log/nginx/` | `access.log` 访问日志 + `error.log` 错误日志 |
| `/usr/sbin/nginx` | 程序本体 |
| `/run/nginx.pid` | master 进程号文件，日志切割脚本要用 |

源码编译版的对应位置都在 `/usr/local/nginx/` 下：`conf/`、`html/`、`logs/`、`sbin/`。

## 5 配置文件结构

### 5.1 层级模型

`nginx.conf` 的层级像一家公司：

- **main** 区 = 公司章程（全局生效）
- **events** = 前台接待规则（怎么接客）
- **http** = 业务部门（所有网站相关配置）
- **server** = 具体某个网站（某家门店）
- **location** = 门店里的柜台（哪类商品归谁管）

一句话：**大括号套大括号，谁在外层谁全局**。

### 5.2 nginx.conf 完整注释版

对照自己机器上的文件读一遍，比看十遍文档管用。

```nginx
user  nginx;                          # worker 运行用户，决定它对文件的访问权限
worker_processes  auto;               # worker 数量；auto = CPU 核数（nproc 可查）
error_log  /var/log/nginx/error.log warn;   # 错误日志与级别（debug/notice/warn/error）
pid        /run/nginx.pid;            # master 进程号文件，kill -USR1 $(cat ...) 靠它

events {                              # ===== 全局接客规则，只能有一个 events 块 =====
    use epoll;                        # 事件模型，Linux 默认就是它，一般不用手写
    worker_connections  1024;         # 每个 worker 最多同时握多少连接
    multi_accept on;                  # 有新连接时尽量一次多接几个
}

http {                                # ===== 业务大区：所有网站配置都包在这里 =====
    include       /etc/nginx/mime.types;          # 扩展名 -> Content-Type 对照表
    default_type  application/octet-stream;       # 认不出的类型按二进制下载

    log_format  main  '$remote_addr - $remote_user [$time_local] "$request" '
                      '$status $body_bytes_sent "$http_user_agent"';
    access_log  /var/log/nginx/access.log  main;

    sendfile        on;               # 内核态直发文件，少一次拷贝，静态提速
    tcp_nopush      on;               # 配合 sendfile，攒满一个包再发
    keepalive_timeout  65;            # 连接闲置 65 秒关闭；0 = 用完就断
    server_tokens   off;              # 响应头不暴露版本号（安全加固）
    client_max_body_size 10m;         # 单次上传上限，默认 1m 偏小
    gzip on;                          # 响应压缩，省带宽

    include /etc/nginx/conf.d/*.conf; # ★ 子配置全部收编，虚拟主机都写在这里
}
```

### 5.3 main 区常用指令

| 指令 | 作用 | 常见值 |
| --- | --- | --- |
| `user` | worker 用什么用户跑（权限来源） | `nginx`；403 排错先看它 |
| `worker_processes` | worker 进程数 | `auto`（= CPU 核数） |
| `error_log` | 错误日志路径 + 级别 | 排错第一现场 |
| `pid` | master 进程号文件 | 日志切割脚本要引用 |
| `sendfile` | 零拷贝发文件 | `on` |
| `client_max_body_size` | 上传体积上限 | `10m` 起 |

!!! note "并发公式再算一次"
    4 核机器：`4 × 1024 = 4096` 连接，按每用户 2 个连接估算，约 2000 人同时在线。
    再往上调就要同步调系统 `ulimit -n`，否则配置再大也白搭。

### 5.4 root 与 alias 的区别（面试高频）

同一个 URL `/tt/index.html`，两种写法落到完全不同的文件：

```nginx
server {
    listen 80;
    server_name _;

    location /tt {
        # root  /code;      # 拼接：/code + /tt/index.html → /code/tt/index.html
        alias /code;        # 替换：/tt 被换成 /code  → /code/index.html
        index index.html;
    }
}
```

| 指令 | 拼接方式 | 上面的请求实际读到的文件 |
| --- | --- | --- |
| `root` | `root` 路径 **拼上** 完整 URI | `/code/tt/index.html` |
| `alias` | 用 `alias` 路径 **替换** location 前缀 | `/code/index.html` |

!!! tip "两个细节"
    `alias` 结尾的斜杠要和 `location` 保持一致（`location /img/` 配 `alias /data/img/`），否则容易 404；
    `alias` 只能写在 `location` 里，写在 `server` 里会报错。

### 5.5 include 与三层包含关系

Nginx 配置不是一个大文件，而是「主配置 include 子配置」拼起来的：

```text
nginx.conf
├── http { ... }                 # 一个 http，管所有网站
│   ├── include mime.types
│   ├── include conf.d/*.conf    # ★ 虚拟主机都放这
│   └── server { ... }           # 一个 server = 一个网站
│       └── location { ... }     # 一个 location = 一类路径
```

| 层级 | 数量 | 作用 |
| --- | --- | --- |
| `http` | 一个 | 处理请求与响应的全局规则（日志、压缩、超时） |
| `server` | 多个 | 对应某个域名/端口的站点 |
| `location` | 多个 | 站点内按路径分流 |

`include` 只是「把文件内容原地展开」，被 include 的文件写错，`nginx -t` 一样会报错，报错行号指向子文件。

## 6 日常运维

### 6.1 四个高频命令

| 命令 | 作用 | 说明 |
| --- | --- | --- |
| `nginx -t` | 检查配置语法 | **改配置后必做**，语法错 reload 会失败 |
| `systemctl reload nginx` | 平滑重载配置 | 不断连接，生产标配 |
| `systemctl restart nginx` | 重启 | 配置大改或进程挂了才用 |
| `nginx -s stop` / `nginx -s quit` | 立即停 / 优雅停 | `quit` 等请求处理完再退 |

### 6.2 信号与 reload 机制

| 信号 | 等价命令 | 用途 |
| --- | --- | --- |
| `TERM` / `INT` | `nginx -s stop` | 立即停，手头请求不管了 |
| `QUIT` | `nginx -s quit` | 优雅停，处理完现有请求再退 |
| `HUP` | `nginx -s reload` | 重读配置，worker 换班不断服 |
| `USR1` | `kill -USR1 $(cat pid文件)` | 重开日志文件（切割日志专用） |
| `USR2` | — | 平滑升级：新起一个 master，新旧并存 |
| `WINCH` | — | 通知老 worker 逐步退场（配合 USR2） |

`reload` 的三步内幕：

1. master 重新读配置并做语法检查；
2. 检查通过，启动一批新 worker 用新配置干活；
3. 给老 worker 发 `QUIT`，它们不再接新请求，处理完手头请求才退出。

!!! warning "改配置的正确姿势"
    永远 `nginx -t && systemctl reload nginx`，不要直接 `restart`。
    语法错时 reload 会失败，但老进程照常服务——这是「改坏了也不当场翻车」的安全设计。

### 6.3 平滑升级（了解原理）

不停服换二进制，生产大版本升级时用：

```bash
cp /usr/local/nginx/sbin/nginx /usr/local/nginx/sbin/nginx.old   # 1) 备份旧二进制
cp 新版nginx /usr/local/nginx/sbin/nginx                          # 2) 替换二进制
kill -USR2 $(cat /usr/local/nginx/logs/nginx.pid)                 # 3) 新 master 用新二进制启动
kill -WINCH <老master的pid>                                       # 4) 老 worker 逐步退场
# 观察稳定后再 kill -QUIT <老master pid> 正式退役；出问题可以直接切回老进程
```

### 6.4 上线一个站点（完整示例）

```bash
# 1) 准备站点目录与首页
mkdir -p /data/www/mysite
echo '<h1>我的第一个网站</h1>' > /data/www/mysite/index.html

# 2) 写虚拟主机配置（放 conf.d，主配置已 include）
cat > /etc/nginx/conf.d/mysite.conf <<'EOF'
server {
    listen      8081;
    server_name _;
    root        /data/www/mysite;
    index       index.html;
}
EOF

# 3) 检查并平滑生效
nginx -t && systemctl reload nginx

# 4) 验证
curl http://127.0.0.1:8081          # 应输出「我的第一个网站」
```

若返回 403，按顺序排查：目录权限 `chmod -R 755 /data/www`、`getenforce` 是否为 Enforcing、以及第 9.3 节的 `restorecon`。

## 7 虚拟主机

一台机器、一个 80 端口跑多个站点，靠 `server_name`、`listen` 区分。生产上绝大多数是**基于域名**。

### 7.1 基于域名（最常用）

```nginx
# /etc/nginx/conf.d/a.conf
server {
    listen      80;
    server_name www.a.com a.com;      # 可写多个
    root        /data/www/a;
}

# /etc/nginx/conf.d/b.conf
server {
    listen      80;
    server_name www.b.com;
    root        /data/www/b;
}
```

测试机没有 DNS，写 hosts 即可：

```bash
echo '192.168.101.128 www.a.com www.b.com' >> /etc/hosts
curl http://www.a.com     # A 站
curl http://www.b.com     # B 站
```

### 7.2 基于端口

```nginx
server { listen 80;   server_name _; root /data/www/prod; }   # 正式站
server { listen 8080; server_name _; root /data/www/test; }   # 测试站
```

### 7.3 基于 IP

多网卡机器才用，会认即可：

```nginx
server { listen 80; server_name 192.168.101.128; root /data/www/site1; }
server { listen 80; server_name 192.168.101.129; root /data/www/site2; }
```

### 7.4 匹配规则

| 规则 | 说明 |
| --- | --- |
| 先精确后通配 | 先精确匹配 `www.a.com`，再匹配 `*.a.com`，最后才轮到正则 |
| 全都匹配不上 | 落到 `default_server`；未显式指定时取第一个读到的 server 块 |
| 显式指定默认站 | `listen 80 default_server;`，避免乱七八糟的域名解析过来也打出你的页面 |

## 8 日志管理

访问日志是运维的「行车记录仪」：出问题看谁在什么时间访问了什么、返回什么状态码；做统计用它算 PV/UV。

### 8.1 日志格式与变量

```nginx
log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                '$status $body_bytes_sent "$http_user_agent"';
access_log /var/log/nginx/access.log main;
```

常用变量：

| 变量 | 含义 | 示例 |
| --- | --- | --- |
| `$remote_addr` | 客户端 IP（有代理时是代理 IP） | `192.168.101.1` |
| `$http_x_forwarded_for` | 代理链后的真实客户端 IP | `客户端IP, 代理IP` |
| `$time_local` | 请求时间 | `29/Oct/2026:10:00:01` |
| `$request` | 请求行：方法 + 路径 + 协议 | `GET /index.html HTTP/1.1` |
| `$status` | 响应状态码 | `200` / `404` / `502` |
| `$body_bytes_sent` | 响应体字节数 | `615` |
| `$http_referer` | 从哪个页面点进来的（防盗链用） | `https://www.baidu.com/` |
| `$http_user_agent` | 浏览器 / 爬虫标识 | `Mozilla/5.0 ...` |

### 8.2 用 logrotate 按天切割

包管理器安装的版本自带一份配置，改它最省心：

```bash
cat /etc/logrotate.d/nginx
```

```conf
/var/log/nginx/*.log {
    daily                 # 每天切一次
    rotate 14             # 保留最近 14 份
    missingok             # 日志不存在不报错
    compress              # 旧日志 gzip 压缩
    dateext               # 文件名带日期：access.log-20261029
    sharedscripts         # 多个日志只跑一次脚本
    postrotate
        /usr/sbin/nginx -s reopen    # 等价 kill -USR1，让 nginx 换写新文件
    endscript
}
```

### 8.3 为什么切完必须 reopen

直接 `mv` 或 `rm` 旧日志后，nginx 手里还握着老文件的句柄，会继续往已被移走的文件里写——**磁盘空间也不会释放**。`USR1` / `reopen` 让它把句柄切到新文件，这是日志管理最容易踩的坑。

## 9 故障排查

### 9.1 现象速查

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| `Connection refused` | 服务没起或端口没监听 | `systemctl status nginx`；`ss -lntp \| grep :80` |
| `403 Forbidden` | 目录权限 / SELinux / 首页文件不存在 | 查 `index.html`；`chmod`；`getenforce` |
| `nginx -t` 报 `bind() to 0.0.0.0:80 failed` | 80 被占（常见是 httpd） | `ss -lntp \| grep :80` 找到占用者停掉 |
| 改了配置不生效 | 没 `reload` 或没做 `nginx -t` | `nginx -t && systemctl reload nginx` |
| 本机 `curl` 通、别人访问不通 | 防火墙 | 见 9.2 |
| 本机也 403 且权限正常 | SELinux | 见 9.3 |
| `502 Bad Gateway` | 后端（PHP-FPM / Tomcat）挂了或连不上 | 看 `error.log`；查后端进程与 `httpd_can_network_connect` |

### 9.2 防火墙

服务跑起来 ≠ 外部能访问，中间还隔着 firewalld。

```bash
firewall-cmd --state                            # 防火墙在不在岗
firewall-cmd --permanent --add-service=http     # 放行 80（用服务名）
firewall-cmd --permanent --add-port=8080/tcp    # 非标准端口用端口写法
firewall-cmd --permanent --add-service=https    # 放行 443
firewall-cmd --reload                           # 改完必须 reload
firewall-cmd --list-all                         # 验证 services / ports 里有即可
```

### 9.3 SELinux

```bash
getenforce                                  # Enforcing=在执法；Disabled=已关
restorecon -Rv /data/www                    # 给自定义目录重打默认标签（治 403）
setsebool -P httpd_can_network_connect on    # 允许 Nginx 反代外连（治 502）
```

最后一条最容易被忽略：Nginx 主动连后端的 9000/8080 属于「网络外连」行为，该布尔值默认关闭，开着 SELinux 做反向代理必踩 502。

| 命令 | 用途 |
| --- | --- |
| `getenforce` / `setenforce 0` | 看状态 / 临时宽容模式（重启复原，只做排查） |
| `ls -Z 文件` | 看文件安全标签（对比 `/usr/share/nginx/html` 下的差异） |
| `restorecon -Rv 目录` | 按策略重打标签，治自定义目录 403 |
| `semanage fcontext -a -t httpd_sys_content_t '/data/www(/.*)?'` | 永久登记目录标签规则（需 `policycoreutils-python-utils`） |
| `ausearch -m avc -ts recent` | 查 SELinux 拒绝记录，能看清谁访问什么被拒 |

!!! warning "不要图省事直接关 SELinux"
    实验环境可以用 `setenforce 0` 验证「是不是 SELinux 的问题」，确认后必须回到 Enforcing，再用标签与布尔值两个手段正确修复。

### 9.4 配置层三个高频坑

| 坑 | 原因 | 解法 |
| --- | --- | --- |
| `root` 与 `alias` 混淆 | `root` 会拼上 location 路径，`alias` 是直接替换 | `location /img/ { alias /data/img/; }`，结尾斜杠都带上 |
| 网页中文乱码 | 没声明编码 | `server` 里加 `charset utf-8;` |
| 上传报 `413` | 默认 1M 上传限制 | `client_max_body_size 20m;` |

## 10 在企业架构中的位置

把 Nginx 放回全景图：用户请求通常先过 CDN（就近缓存静态资源），再过云负载均衡（CLB/SLB），然后到达接入层 Nginx（生产一般两台做 Keepalived 高可用），Nginx 后面才挂 Tomcat / PHP / 网关。

各层分工：

- **CDN**：抗流量、省带宽；
- **云 LB**：抗 DDoS、四层转发；
- **Nginx**：七层路由（按域名/路径分发）、动静分离、限流、HTTPS 卸载；
- **后端**：只管业务逻辑。

| 接入层 Nginx 常见职责 | 说明 |
| --- | --- |
| HTTPS 统一卸载 | 证书只装在接入层，后端走内网 HTTP |
| 按域名 / 路径分发多业务 | 虚拟主机 + `location` 规则 |
| 动静分离与缓存 | 静态由 Nginx 直接吐，动态转后端 |
| 限流防刷 | `limit_req` / `limit_conn` |
| 负载均衡多台后端 | `upstream` 轮询、权重、健康检查 |
| 双机高可用 | Keepalived 管 VIP 漂移 |

## 11 速查卡

| 要点 | 一句话记忆 |
| --- | --- |
| 进程模型 | Master 管人，Worker 干活，数量 = 核数 |
| 两个目录 | `conf.d` 放虚拟主机，`/var/log/nginx` 放日志 |
| 改配置三步 | `nginx -t` 检查 → `reload` 平滑生效 → `curl` 验证 |
| 排错入口 | `error.log` 是第一现场 |
| 并发估算 | `worker_processes × worker_connections`，再受 `ulimit` 约束 |

> 口诀：master 管家 worker 忙，epoll 一人盯全场；conf.d 里放站点，nginx -t 后 reload；403 找权限，refused 看端口。

## 附录 A 常见面试问答

| 问题 | 参考答法 |
| --- | --- |
| Nginx 为什么快？ | epoll 事件驱动 + 少量 worker 处理海量连接 + sendfile 零拷贝 |
| master 和 worker 各干什么？ | master 读配置 / 管 worker / 绑端口；worker 处理请求，数量 = CPU 核数 |
| 改配置怎么生效才安全？ | `nginx -t` 检查 → `systemctl reload` 平滑生效，不中断连接 |
| 最大并发怎么估算？ | `worker_processes × worker_connections`，再受系统 `ulimit` 约束 |
| 403 和 404 分别查什么？ | 403 查文件权限 / SELinux / 首页文件；404 查 `root` 路径与文件是否存在 |
| 怎么知道支持哪些模块？ | `nginx -V` 看编译参数 |
| 日志怎么按天切割？ | logrotate `daily` + `postrotate` 里 `nginx -s reopen`（USR1） |
| 502 说明什么？ | 后端（PHP-FPM / Tomcat）挂了或没响应 |

## 附录 B 安全与优化清单

课堂笔记里那 15 条优化点，按「改哪里」重排成这样，逐条都能在配置里找到落点：

| 类别 | 做法 | 配置/命令 |
| --- | --- | --- |
| 进程 | worker 数 = CPU 核数；绑核减少切换 | `worker_processes auto;`、`worker_cpu_affinity` |
| 连接 | 调大单 worker 连接数与系统 fd 上限 | `worker_connections 10240;`、`ulimit -n 65535` |
| 传输 | 零拷贝 + 攒包 | `sendfile on; tcp_nopush on; tcp_nodelay on;` |
| 长连接 | 客户端/后端都开 keepalive | `keepalive_timeout 65;` + upstream 里 `keepalive 32;` |
| 压缩 | 文本资源 gzip | `gzip on; gzip_types text/css application/javascript;` |
| 缓存 | 静态资源浏览器缓存 | `location ~* \.(jpg|png|css|js)$ { expires 30d; }` |
| 防盗链 | 校验 Referer | `valid_referers none blocked server_names *.a.com;` |
| 限流 | 限制单 IP 并发与速率 | `limit_conn_zone`、`limit_req_zone` |
| 安全头 | 隐藏版本号、禁目录穿越 | `server_tokens off;`、`autoindex off;` |
| HTTPS | 只留 TLS1.2/1.3，开 HSTS | `ssl_protocols TLSv1.2 TLSv1.3;`、`add_header Strict-Transport-Security ...` |
| 错误页 | 统一 40x/50x 页面 | `error_page 404 /404.html;` |
| 跨域 | 按需放行 | `add_header Access-Control-Allow-Origin ...` |

!!! note "优化顺序"
    先测出瓶颈再调参：`stub_status` 看连接数、`access.log` 看 QPS、`top` 看 CPU。上来就把参数拉满，往往只是把问题推到下一层。

## 相关文档

- [Nginx 常用模块](Nginx常用模块.md)：autoindex、access、basic、stub_status
- [Location 匹配与 Rewrite](Location匹配与Rewrite.md)：优先级、flag、跳转案例
- [LNMP 架构部署](LNMP架构部署.md)：Nginx + PHP-FPM + MySQL + NFS、会话保持
- [Nginx 反向代理与负载均衡](Nginx反向代理与负载均衡.md)：proxy_pass、upstream、调度算法
- [Nginx 高可用 Keepalived](Nginx高可用Keepalived.md)：VIP 漂移、脑裂、Nginx 挂掉自动让权
- [Nginx HTTPS 配置](Nginx%20HTTPS配置.md)：自签证书、强制跳转、集群证书
- [实验环境准备](../linux基础/6、实验环境准备.md)、[HTTP 协议基础](../网络/HTTP协议基础.md)

---

本手册整理自课堂笔记（第 08 课 · Nginx 入门与安装），并合入了《服务》笔记里 Nginx 基础配置部分：补上官方源与 EPEL 两种安装方式、`root`/`alias` 对比、`include` 层级关系，以及安全优化清单。进阶内容拆在同目录的模块、Location/Rewrite、LNMP、反向代理与负载均衡、Keepalived、HTTPS 六篇里。
