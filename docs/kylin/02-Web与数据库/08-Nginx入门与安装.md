---
tags:
  - kylin
  - v10
  - jf2152
---

# 第08课 Nginx入门与安装

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 概念 → 原理 → 安装 → 部署 → 验证 → 排错（第 08 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件2《Linux云计算基础服务篇》

## 一、概念篇：Nginx 是什么，为什么全行业用它

- Nginx 是高性能 Web 服务器 + 反向代理 + 负载均衡器。类比：餐厅的迎宾+传菜员——客人（请求）进门它先接待，能直接给的（静态文件）马上端上，需要厨房（后端程序）现做的就传进去。

| 三大角色 | 干什么 | 生活类比 |
| --- | --- | --- |
| Web 服务器 | 直接返回 html/css/js/图片 | 货架：现货直接拿 |
| 反向代理 | 把请求转发给后端 Tomcat/PHP | 传菜员：把点单送进厨房 |
| 负载均衡 | 请求分摊给多台后端 | 领班：给多个厨房分单，谁闲给谁 |

- 核心优点：① 高并发（epoll 事件驱动，单机轻松几万并发）；② 内存占用低；③ 配置简洁；④ 本课采用当前稳定版 nginx 1.30.6（主线版 1.31.8）。

## 二、原理篇：master/worker 模型（为什么它这么能扛）

![Nginx入门与安装](../images/08/image1.png)

图：Nginx 进程模型

- Master 只管三件事：读配置、管理 worker、监听端口。真正干活的全是 worker（默认数量=CPU 核数）。好处：worker 崩了 master 立刻补一个；改配置 reload 不中断服务（老 worker 处理完手头请求再退场）。

- epoll 事件驱动一句话：老式服务器一个请求派一个服务员守着（占人）；Nginx 是一个服务员盯一整层楼，谁按铃服务谁（事件通知），人少活多照样转。

## 三、安装篇：dnf 安装（最简方式）

```bash
# 麒麟 V10 官方仓库直接有
dnf install -y nginx
systemctl enable --now nginx     # enable 开机自启 + now 立即启动
systemctl status nginx           # 确认 active (running)
curl -I http://127.0.0.1         # 验证：HTTP/1.1 200 OK + Server: nginx
```

| Nginx 目录速查（背下来） | 放什么 |
| --- | --- |
| /etc/nginx/nginx.conf | 主配置文件（总开关） |
| /etc/nginx/conf.d/*.conf | 子配置目录（虚拟主机都放这里） |
| /usr/share/nginx/html | 默认网站根目录（50x/欢迎页在这） |
| /var/log/nginx/ | 访问日志 access.log + 错误日志 error.log |
| /usr/sbin/nginx | 程序本体 |

## 四、部署篇：主配置骨架逐行解读

```bash
# /etc/nginx/nginx.conf 核心骨架
user nginx;                       # worker 进程用什么用户跑（权限来源）
worker_processes auto;            # auto=自动等于CPU核数
error_log /var/log/nginx/error.log;   # 错误日志（排错第一现场）
events {
    worker_connections 1024;      # 每个 worker 最大并发连接数
}
http {                            # 所有网站相关配置都在 http{} 里
    include /etc/nginx/conf.d/*.conf;   # 子配置全收进来
}
```

- 最大并发理论值 = worker_processes × worker_connections。2 核机器 2×1024=2048 并发连接，够学习机用；生产再加反向代理场景翻倍。

## 五、使用篇：Nginx 日常操作四连

| 命令 | 作用 | 说明 |
| --- | --- | --- |
| nginx -t | 检查配置语法 | 改配置后必做！语法错 reload 会失败 |
| systemctl reload nginx | 平滑重载配置 | 不断连接，生产标配 |
| systemctl restart nginx | 重启 | 配置大改/挂了才用 |
| nginx -s stop / quit | 立即停 / 优雅停 | quit 等请求处理完再退 |

- 部署一个自己的页面验证：echo '<h1>hello jfedu</h1>' > /usr/share/nginx/html/index.html，然后浏览器/curl 访问 http://IP 看效果。

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| curl 拒绝连接 (Connection refused) | 服务没起或端口没监听 | systemctl status nginx；ss -lntp \| grep 80 |
| 403 Forbidden | 目录权限/SELinux/首页文件不存在 | 查 index.html 在不在；chmod；getenforce |
| nginx -t 报 bind() to 0.0.0.0:80 failed | 80 端口被占（常见：httpd） | ss -lntp \| grep :80 找到占用者停掉 |
| 改了配置不生效 | 没 reload 或没做 nginx -t | nginx -t && systemctl reload nginx |

## 进阶篇：编译安装 / 信号控制 / 日志切割

### yum 安装 vs 源码编译（两种都要会）

| 对比 | dnf 安装 | 源码编译 |
| --- | --- | --- |
| 速度 | 一条命令分钟级 | 十几分钟起步 |
| 版本 | 仓库给的版本 | 官网任意版本（要最新/定制模块时用） |
| 路径 | 分散在 /etc /usr /var | 集中在 --prefix 指定目录，升级卸载干净 |
| 选择 | 学习/常规生产 | 需要第三方模块（如 更多压缩/安全模块） |

```bash
# 源码编译完整流程（了解即可，重点是三步）
dnf install -y gcc make pcre-devel zlib-devel openssl-devel   # 编译依赖
wget http://nginx.org/download/nginx-1.30.6.tar.gz && tar xzf nginx-1.30.6.tar.gz
cd nginx-1.30.6
./configure --prefix=/usr/local/nginx --with-http_ssl_module --with-http_stub_status_module
make -j2 && make install
/usr/local/nginx/sbin/nginx            # 启动（编译版没有 systemd 单元）
```

### 信号控制：不重启完成“重读配置”

/usr/local/nginx/sbin/nginx -s reload   # 平滑重载（worker 换班，不断连接） /usr/local/nginx/sbin/nginx -s quit     # 优雅退出（处理完现有请求） /usr/local/nginx/sbin/nginx -s stop     # 立即停 # 原理：给 master 发信号，kill -HUP $(cat logs/nginx.pid) 是老写法，-s 封装了它

### 访问日志格式与按天切割

```bash
# nginx.conf 里自定义日志格式（第 46 课 JSON 化的前置知识）
log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                '$status $body_bytes_sent "$http_user_agent"';
access_log logs/access.log main;

# 按天切割（cron 凌晨执行）：mv 旧日志 + USR1 让 nginx 重开日志文件
mv /usr/local/nginx/logs/access.log /usr/local/nginx/logs/access-$(date +%F).log
kill -USR1 $(cat /usr/local/nginx/logs/nginx.pid)
```

### 第一个静态网站完整部署（对着敲）

```bash
mkdir -p /data/www/mysite && echo '<h1>我的第一个网站</h1>' > /data/www/mysite/index.html
cat > /etc/nginx/conf.d/mysite.conf <<'EOF'
server {
    listen 8081;
    server_name _;
    root /data/www/mysite;
    index index.html;
}
EOF
nginx -t && systemctl reload nginx
curl http://127.0.0.1:8081            # 应输出“我的第一个网站”
# 若 403：chmod -R 755 /data/www；getenforce 为 Enforcing 时
# restorecon -Rv /data/www 重打 SELinux 标签
```

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| root 与 alias 混淆 | root 会拼上 location 路径，alias 是替换 | location /img/ { alias /data/img/; } 结尾斜杠都带上 |
| 网页中文乱码 | 没声明编码 | server 里加 charset utf-8; |
| 上传文件 413 | 默认 1M 上传限制 | client_max_body_size 20m; |

## 七、背景篇：从 LAMP 到 LNMP，Nginx 为什么能后来居上

2000 年代是 LAMP（Linux + Apache + MySQL + PHP）的天下，Apache 长期垄断 Web 服务器市场。但 Apache 的经典工作模式是“一个请求派一个进程/线程全程陪同”：来 100 个客人就雇 100 个服务员，客人不走了服务员也不能走。网站流量小的年代够用，等到并发上万，服务器内存和 CPU 就先撑不住了——这就是著名的 C10K 问题（单机 1 万并发连接难题）。

- 2004 年，俄罗斯工程师 Igor Sysoev 为解决 C10K 问题发布了 Nginx。它的思路完全不同：一个服务员（worker 进程）盯一整层楼（成千上万个连接），谁按铃（事件就绪）服务谁。凭着这套事件驱动（epoll）架构，Nginx 用极少的内存就能扛住数万并发，如今全球过半网站由 Nginx 或其分支（如 OpenResty、Tengine）支撑。

| 对比项 | Apache | Nginx |
| --- | --- | --- |
| 进程模型 | 一请求一进程/线程（同步阻塞） | 一 worker 管万级连接（事件驱动） |
| 高并发能力 | 几千并发就吃力 | 数万并发轻松 |
| 内存占用 | 并发越高内存涨得越快 | 固定几个进程，内存平稳 |
| 静态文件 | 一般 | 极快（sendfile 零拷贝） |
| 动态内容 | 模块内置（mod_php），处理 PHP 方便 | 自身不处理，转发给后端（职责更清晰） |
| 配置风格 | 指令多、目录级 .htaccess 灵活 | 简洁统一，全集中在一个配置树 |
| 选型一句话 | 老系统维护遇到 | 新项目首选 |

- 架构演变史三步走：① LAMP 时代（Apache 一把梭）；② LNMP 时代（Nginx 接管 Web 层，动态转发 PHP-FPM）；③ 前后端分离 + 微服务时代（Nginx 只做入口：发静态 + 反向代理 + 负载均衡，把请求转给 Tomcat/Node/网关）。本课程第 08~09 课学 Nginx 本体，第 12 课 LNMP 整合，第 14 课对接 Tomcat，一脉相承。

面试常问“Nginx 和 Apache 的区别”，答出三要点就及格：进程模型不同（事件驱动 vs 进程/线程池）、并发能力差距、Nginx 不处理动态内容靠转发。

## 八、配置精讲篇：nginx.conf 全结构逐行解读

nginx.conf 的层级像一家公司：最外层 main 区是公司章程（全局生效）；events 是前台接待规则（怎么接客）；http 是业务部门（所有网站相关）；server 是具体某个网站（某家门店）；location 是门店里的柜台（哪类商品归谁管）。记住“大括号套大括号，谁在外层谁全局”。

```bash
# /etc/nginx/nginx.conf 完整注释版（对照自己机器上的文件读一遍）
user  nginx;                        # worker 进程的运行用户，决定它对文件/目录的访问权限
worker_processes  auto;             # worker 数量；auto=自动等于 CPU 核数（nproc 可查）
error_log  /var/log/nginx/error.log warn;   # 错误日志；warn 起记，可调 debug/notice/error
pid        /run/nginx.pid;          # master 进程号文件，脚本里 kill -USR1 $(cat ...) 靠它

events {                            # ===== 全局接客规则（只能有一个 events 块）=====
    use epoll;                      # 事件模型；Linux 上默认就是 epoll，一般不用手写
    worker_connections  1024;       # 每个 worker 最多同时握 1024 个连接
    multi_accept on;                # 有新连接时一次性尽量多接几个（默认一次一个）
}

http {                              # ===== 业务大区：所有网站配置都包在这里 =====
    include       /etc/nginx/mime.types;   # 文件扩展名 -> Content-Type 对照表
    default_type  application/octet-stream;  # 认不出的类型按二进制流下载
    log_format  main  '...';        # 日志格式模板（第十二节详讲）
    access_log  /var/log/nginx/access.log  main;
    sendfile        on;             # 内核态直发文件，少一次用户态拷贝，静态提速
    tcp_nopush      on;             # 配合 sendfile，攒满一个数据包再发
    keepalive_timeout  65;          # 连接闲置 65 秒后关闭；0=用完就断
    server_tokens   off;            # 响应头不暴露 Nginx 版本号（安全加固）
    client_max_body_size 10m;       # 允许客户端单次上传的最大体积，默认 1m 太小
    gzip on;                        # 响应压缩，省带宽（详细见第 09 课）
    include /etc/nginx/conf.d/*.conf;   # ★ 子配置全部收编，虚拟主机都写在这里
}
```

| main 区指令速记 | 作用 | 常见值 |
| --- | --- | --- |
| user | worker 用什么用户跑（权限来源） | nginx；403 排错先看它 |
| worker_processes | worker 进程数 | auto（=CPU 核数） |
| error_log | 错误日志路径+级别 | 排错第一现场 |
| pid | master 进程号文件 | 日志切割脚本引用它 |

- 并发上限公式再算一遍：最大并发连接 ≈ worker_processes × worker_connections。4 核机器 4×1024=4096；每个浏览器会占 2 个连接（页面+资源），所以实际能扛约 2000 个同时在线用户。系统层面还有 ulimit -n（文件描述符上限）卡脖子，生产要一并调大（第 36 课详讲）。

## 九、安装方式全对比：dnf / 源码 / 容器三种装法

| 对比项 | dnf 安装 | 源码编译 | Docker 容器 |
| --- | --- | --- | --- |
| 上手难度 | ★ 一条命令 | ★★★ 要装依赖再 configure/make | ★★ 会 docker run 即可 |
| 版本 | 仓库自带（可能旧） | 官网任意版本+自定义模块 | 镜像仓库，拉哪个是哪个 |
| 升级卸载 | dnf update/remove 干净 | 换目录重编，留好 prefix 也干净 | 删容器换镜像 |
| 生产场景 | 常规部署首选 | 要第三方模块/深度定制 | 容器化/云原生环境 |
| 本课选择 | 学习用 dnf 装最快 | 流程要看得懂 | 第 27 课后容器课再细学 |

```bash
# 容器方式体验 Nginx（装好 Docker 的机器上，3 行跑起来）
docker pull nginx:1.30.6                    # 拉指定版本镜像
docker run -d --name web -p 8080:80 nginx:1.30.6
# -d 后台运行；--name 起名；-p 8080:80 把宿主机 8080 映射到容器 80
curl -I http://127.0.0.1:8080               # 看到欢迎页即成功
docker exec web cat /etc/nginx/nginx.conf   # 还能直接翻容器里的配置
```

```bash
# 源码编译每一步在干什么（面试考流程）
dnf install -y gcc make pcre-devel zlib-devel openssl-devel
# gcc=编译器 make=构建工具；pcre-devel=rewrite 正则依赖；zlib-devel=gzip 依赖；openssl-devel=HTTPS 依赖
./configure \
  --prefix=/usr/local/nginx \          # 安装到哪（所有文件集中这一个目录）
  --with-http_ssl_module \             # 打开 HTTPS 能力
  --with-http_stub_status_module       # 打开 stub_status 状态页能力
make -j2 && make install               # -j2 用 2 核并行编译；install 落盘
```

- 必会命令 nginx -V（大写 V）：显示版本号 + 全部编译参数。面试问“怎么确认这台 Nginx 支不支持 HTTPS”，答 nginx -V 看有没有 --with-http_ssl_module。小写 -v 只看版本，-t 只查语法。

## 十、进程深挖篇：master/worker 细节与信号全解

```bash
# 看进程树：master 一个 + worker 若干
[root@jfedu ~]# ps -ef | grep nginx
root      1023      1  0 09:00 ?        00:00:00 nginx: master process /usr/sbin/nginx
nginx     1024   1023  0 09:00 ?        00:00:00 nginx: worker process
# 逐段读：第一列=属主；第三列=父进程号。
# master 属 root——绑 80/443 特权端口需要 root 起步；
# worker 属 nginx 用户——按配置里的 user 降权干活，就算被攻破也拿不到 root。
```

| 信号速查表 | 等价命令 | 用途场景 |
| --- | --- | --- |
| TERM / INT | nginx -s stop | 立即停（工单不做完了） |
| QUIT | nginx -s quit | 优雅停：把手头请求处理完再退 |
| HUP | nginx -s reload | 重读配置：worker 换班不断服 |
| USR1 | kill -USR1 $(cat pid文件) | 重开日志文件（切割日志专用） |
| USR2 | — | 平滑升级时新起 master（新旧并存） |
| WINCH | — | 通知老 worker 逐步退场（配合 USR2） |

- reload 的内幕三步：① master 重新读一遍配置并做语法检查；② 检查通过就启动一批新 worker 用新配置干活；③ 给老 worker 发 QUIT，老 worker 不再接新请求，把手里正在处理的请求做完才退出。所以 reload 期间服务不中断——这就是生产改配置永远用 reload 不用 restart 的原因。语法错时 reload 会失败但老进程照常服务，属于“改坏了也不会当场翻车”的安全设计。

```bash
# 平滑升级思路（不停服换二进制，了解原理即可）
cp nginx nginx.old          # 1) 备份旧二进制
cp 新版nginx /usr/local/nginx/sbin/   # 2) 替换二进制
kill -USR2 $(cat logs/nginx.pid)      # 3) 新 master 用新二进制启动（新旧并存）
kill -WINCH 老masterpid               # 4) 老 worker 退场，流量全到新进程
# 观察稳定后 kill -QUIT 老masterpid 正式退役；出问题还能切回老进程
```

## 十一、虚拟主机实战篇：域名 / 端口 / IP 三种类型完整落地

```bash
# 类型一：基于域名（企业最常用）——一台机器一个 80 端口跑 N 个站
# /etc/nginx/conf.d/a.conf
server {
    listen 80;
    server_name www.a.com;        # 可写多个：server_name a.com www.a.com;
    root /data/www/a;
}
# /etc/nginx/conf.d/b.conf
server {
    listen 80;
    server_name www.b.com;
    root /data/www/b;
}
# 测试机没有 DNS，往 /etc/hosts 加一行即可：
echo '192.168.7.50 www.a.com www.b.com' >> /etc/hosts
curl http://www.a.com     # 看到A站内容；curl http://www.b.com 看到B站
```

```bash
# 类型二：基于端口——测试站/管理后台常用
server {
    listen 80;   server_name _;   root /data/www/prod;    # 80 正式站
}
server {
    listen 8080; server_name _;   root /data/www/test;    # 8080 测试站
}
# 类型三：基于 IP——多网卡机器，每个 IP 一个站（少见，会认即可）
server { listen 80; server_name 192.168.7.50; root /data/www/site1; }
server { listen 80; server_name 192.168.7.51; root /data/www/site2; }
```

| 域名匹配的三条规则（面试点） | 说明 |
| --- | --- |
| 先精确后通配 | server_name 优先精确匹配（www.a.com），再匹配 *.a.com 这类通配符，最后才轮到正则 |
| 全都匹配不上 | 落到 default_server（默认站）；不指定时取 server_name 匹配到的第一个文件 |
| 指定默认站 | listen 80 default_server; 显式声明，防止乱七八糟的域名解析过来也打出你的页面 |

## 十二、日志深挖篇：log_format 变量字典与自动化切割

访问日志是运维的“行车记录仪”：出了问题看它是谁在什么时间访问了什么、返回了什么状态码；做统计看它算 PV/UV。日志格式由 log_format 模板定义，模板里的变量才是灵魂——背下这张变量字典表：

| 日志变量 | 含义 | 示例值 |
| --- | --- | --- |
| $remote_addr | 客户端真实 IP（有代理时不准） | 192.168.7.1 |
| $http_x_forwarded_for | 经过代理链后的客户端 IP | 客户端IP, 代理IP |
| $time_local | 请求时间 | 29/Oct/2026:10:00:01 |
| $request | 请求行：方法+路径+协议 | GET /index.html HTTP/1.1 |
| $status | 响应状态码 | 200 / 404 / 502 |
| $body_bytes_sent | 发给客户端的响应体字节数 | 615 |
| $http_referer | 从哪个页面点进来的（防盗链用） | https://www.baidu.com/ |
| $http_user_agent | 浏览器/爬虫标识 | Mozilla/5.0 ... |

- 防盗链思路提前埋个种子：valid_referers 判断 $http_referer，不是自家域名来的图片请求直接 return 403——图片站防白嫖的标配（第 09 课 rewrite 精讲里实操）。

```bash
# 日志切割用系统自带的 logrotate 最省心（dnf 安装版自带配置文件）
cat /etc/logrotate.d/nginx
/var/log/nginx/*.log {
    daily                 # 每天切一次
    rotate 14             # 保留最近 14 份，更旧的自动删除
    missingok             # 日志不存在也不报错
    compress              # 旧日志 gzip 压缩省磁盘
    dateext               # 切出的文件名带日期：access.log-20261029
    sharedscripts         # 多个日志只执行一次下面的脚本
    postrotate
        /usr/sbin/nginx -s reopen   # 等价 kill -USR1：让 nginx 换写新文件
    endscript
}
```

为什么切完必须 reopen？直接 mv 或 rm 旧日志后，nginx 手里还握着老文件的“句柄”，会继续往已被移走的文件里写——磁盘空间也不会释放。USR1/reopen 让它把句柄切到新文件，这是日志管理必懂的坑。

## 十三、面试题篇：Nginx 入门八问速答

| 面试题 | 参考答法 |
| --- | --- |
| Nginx 为什么快？ | epoll 事件驱动 + 少量 worker 处理海量连接 + sendfile 零拷贝 |
| master 和 worker 各干什么？ | master 读配置/管 worker/绑端口；worker 真正处理请求，数量=CPU核数 |
| 改配置怎么生效才安全？ | nginx -t 检查 → systemctl reload 平滑生效（不中断连接） |
| 最大并发怎么估算？ | worker_processes × worker_connections，再受系统 ulimit 约束 |
| 403 和 404 分别查什么？ | 403 查文件权限/SELinux/首页文件；404 查 root 路径与文件是否存在 |
| 怎么知道 Nginx 支持哪些模块？ | nginx -V 看编译参数 |
| 日志怎么按天切割？ | logrotate daily + postrotate 里 nginx -s reopen（USR1） |
| 502 说明什么？ | Nginx 后面的后端（PHP-FPM/Tomcat）挂了或没响应——第 09 课深挖 |

## 十四、防火墙与 SELinux 专项（403 和“连不上”的另一半真凶）

Linux 上服务跑起来了还不等于外部能访问，中间隔着两道关卡：firewalld 防火墙（网络层门卫）和 SELinux（进程级保安）。很多学员排错卡在“curl 本机通、别人访问不通”，九成是这两位拦的。先记住判断顺序：本机 curl 通 + 远程不通 = 防火墙；本机也 403 且权限没问题 = SELinux。

```bash
# firewalld：放行 Web 端口（改完必须 --reload 才生效）
firewall-cmd --state                          # 看防火墙在不在岗
firewall-cmd --permanent --add-service=http   # 放行 80（用服务名）
firewall-cmd --permanent --add-port=8080/tcp  # 放行 8080（非标准端口用端口写法）
firewall-cmd --permanent --add-service=https  # 放行 443
firewall-cmd --reload
firewall-cmd --list-all                       # 验证：services 和 ports 里能看到即可

# SELinux：Nginx 相关的两个高频动作
getenforce                                    # Enforcing=在执法；Disabled=关闭
restorecon -Rv /data/www                      # 自定义站点目录重打默认安全标签（治403）
setsebool -P httpd_can_network_connect on     # 允许 Nginx 反代外连（治502）
# 最后这条最容易被忽略：Nginx 主动连后端 9000/8080 属于“网络外连”行为，
# 默认布尔值是关的，开着 SELinux 做反向代理必踩 502
```

| SELinux 常用命令速查 | 用途 |
| --- | --- |
| getenforce / setenforce 0 | 看状态 / 临时改宽容模式（重启复原，只做排查用） |
| ls -Z 文件 | 看文件的安全标签（对比 /usr/share/nginx/html 下的就知道差异） |
| restorecon -Rv 目录 | 按策略重打标签，治自定义目录 403 |
| semanage fcontext -a -t httpd_sys_content_t '/data/www(/.*)?' | 永久登记新目录的标签规则（先装 policycoreutils-python-utils） |
| ausearch -m avc -ts recent | 查 SELinux 拒绝记录，报错里会写清谁访问什么被拒 |

生产建议不要图省事直接关闭 SELinux，而是学会标签与布尔值两招；实验环境排查时可以先 setenforce 0 验证“是不是 SELinux 的问题”，确认后回到 Enforcing 再用正确手段修复。

## 十五、Nginx 在企业架构里的位置（一张拓扑讲明白）

学了两天 Nginx，最后把它放回企业全景图里看：用户的请求往往先过 CDN（就近缓存静态资源），再过云的负载均衡（如 CLB/SLB），然后到达你的 Nginx 接入层（通常两台做 Keepalived 高可用，第 21 课学），Nginx 后面才挂 Tomcat/PHP/网关。

- 每层的分工：CDN 抗流量+省带宽；云 LB 抗 DDoS+四层转发；Nginx 做七层路由（按域名/路径分发）、动静分离、限流、HTTPS 卸载；后端只管业务。面试被问“你们架构怎么画”，能把这条链路讲顺就已经超过大部分初级候选人。

| 接入层 Nginx 常见职责清单 | 对应本课程 |
| --- | --- |
| HTTPS 统一卸载 | 第 09 课第十一节 |
| 按域名/路径分发多业务 | 第 08 课虚拟主机 + 第 09 课 location |
| 动静分离与缓存 | 第 09 课 + 第 12 课 LNMP |
| 限流防刷 | 第 09 课第十节 |
| 负载均衡多台后端 | 第 09 课第九节 |
| 双机高可用（VIP 漂移） | 第 21 课 Keepalived |

## 十六、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 进程模型 | Master 管人，Worker 干活，数量=核数 |
| 两目录 | conf.d 放虚拟主机，log/nginx 放日志 |
| 改配置三步 | nginx -t 检查 → reload 平滑生效 → curl 验证 |
| 排错入口 | error.log 是第一现场 |

口诀：master 管家 worker 忙，epoll 一人盯全场；conf.d 里放站点，nginx -t 后 reload；403 找权限，refused 看端口。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
