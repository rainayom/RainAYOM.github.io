---
tags:
  - kylin
  - v10
  - jf2152
---

# 第09课 Nginx核心配置实战

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 虚拟主机 → Location → 日志 → 动静分离 → 排错（第 09 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件2《Linux云计算基础服务篇》

## 一、概念篇：虚拟主机——一台 Nginx 托管 N 个网站

一台服务器一个 IP，怎么同时开 3 个网站？靠虚拟主机：Nginx 根据“你访问的域名/端口”决定给哪个网站的内容。类比：一栋楼（一台服务器）多个公司（网站），前台按你找的公司名（域名）指路。三种类型：

| 类型 | 区分依据 | 示例场景 |
| --- | --- | --- |
| 基于域名（最常用） | server_name 不同 | www.a.com 和 www.b.com 同一台机器 |
| 基于端口 | listen 不同 | 80 是官网、8080 是测试站 |
| 基于 IP | server_name 填不同 IP | 多网卡机器，少用 |

```bash
# /etc/nginx/conf.d/a.conf —— 每个网站一个文件
server {
    listen 80;                    # 监听端口
    server_name www.a.com;        # 域名（写 /etc/hosts 做解析测试）
    root /data/www/a;             # 网站根目录
    index index.html;             # 默认首页文件
}
# b.conf 同理换 server_name 和 root；hosts 里加 'IP www.a.com www.b.com' 验证
```

## 二、原理篇：location 匹配规则（请求分给谁处理）

| 写法 | 含义 | 优先级 |
| --- | --- | --- |
| location = /login | 精确匹配，一字不差 | 最高 |
| location ^~ /static/ | 前缀匹配且命中后不再看正则 | 第二 |
| location ~ \.php$ | 正则匹配（区分大小写） | 第三 |
| location / | 兜底前缀匹配 | 最低（几乎都写它兜底） |

- 排错思路：请求走错 location 时，先看有没有 = 精确匹配截胡，再看正则 ~ 是不是命中了别的。

## 三、实战篇：日志配置与动静分离

```bash
# 日志：每个 server 里定义自己的访问日志，方便分网站统计
server {
    ...
    access_log /var/log/nginx/a.access.log;
}

# 动静分离：静态走本地，动态转给 PHP-FPM/Tomcat
server {
    location / {
        root /data/www/a;         # 图片/css/js/html 直接回
    }
    location ~ \.php$ {
        fastcgi_pass 127.0.0.1:9000;   # PHP 文件交给 PHP-FPM
        fastcgi_index index.php;
        include fastcgi.conf;
    }
}
```

- 动静分离的好处：静态文件 Nginx 秒回（epoll 强项），后端只专心处理动态逻辑，各干各的，整机吞吐翻倍。

```bash
# 验证日志真实输出（逐段读）
[root@jfedu ~]# tail -1 /var/log/nginx/a.access.log
192.168.7.1 - - [29/Oct/2026:09:40:01] "GET / HTTP/1.1" 200 615
# 客户端IP - 谁认证了 - [时间] "方法 路径 协议" 状态码 返回字节数
```

## 四、使用篇：状态码速查（排错必背）

| 状态码 | 含义 | 谁的问题 |
| --- | --- | --- |
| 200 | 成功 | 没问题 |
| 301/302 | 永久/临时跳转 | 正常跳转 |
| 403 | 禁止访问 | 权限/SELinux/没首页 |
| 404 | 找不到页面 | 路径写错或文件没有 |
| 500 | 后端程序内部错误 | 程序员的锅 |
| 502 | 网关错误：后端挂了/没响应 | PHP-FPM/Tomcat 没起 |
| 504 | 后端超时 | 后端太慢或卡死 |

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 访问域名出的是默认欢迎页 | server_name 没匹配上，落到默认站点 | hosts 解析对不对；conf.d 里有没有冲突的 default.conf |
| 502 Bad Gateway | 后端（9000/8080）没监听 | ss -lntp 查端口；起 PHP-FPM/Tomcat |
| 404 但文件明明在 | root 指错目录 / SELinux | nginx -T 看实际生效配置；restorecon 重打标签 |
| 日志文件暴涨占满磁盘 | 没做切割 | logrotate 每日切割（自带模板） |

## 进阶篇：try_files / 限流 / 访问控制 / gzip

### try_files：前端路由与优雅降级神器

location / {     root /data/www/a;     try_files $uri $uri/ /index.html;   # 依次找：文件→目录→兜底首页 } # 用途1：Vue/React 单页应用刷新 404 的标准解法 # 用途2：图片找不到时兜底占位图，避免一堆 404

### 访问控制与基础认证

```bash
# 只允许办公室网段访问后台，其他人 403
location /admin {
    allow 192.168.7.0/24;
    deny all;
}

# 弹窗输密码（auth_basic）
location /status {
    auth_basic "请登录";
    auth_basic_user_file /etc/nginx/htpasswd;   # dnf install httpd-tools
}                                             # htpasswd -c /etc/nginx/htpasswd admin
```

### stub_status 状态页 + gzip 压缩 + 缓存

```bash
# 状态页（Zabbix 监控 Nginx 就读它，第 16 课联动）
location = /nginx_status {
    stub_status;
    allow 127.0.0.1; deny all;
}
# 输出解读：Active connections 活跃连接 / accepts 已接受 /
#          handled 已处理 / requests 总请求数 / Reading Writing Waiting

# http{} 段开启压缩与静态资源缓存（页面提速立竿见影）
gzip on;
gzip_types text/css application/javascript application/json;
location ~* \.(jpg|png|css|js)$ { expires 7d; }   # 浏览器缓存 7 天
```

### 简单限流（防刷一行配置）

```bash
# http{} 里定义限速区：每个 IP 每秒 10 个请求
limit_req_zone $binary_remote_addr zone=one:10m rate=10r/s;
# server/location 里启用：
location / { limit_req zone=one burst=20 nodelay; }
# burst=20 允许突发 20 个排队；超了返回 503——被刷时的第一道闸
```

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| 域名解析了还是打到默认站 | server_name 冲突/没设默认站 | 把主站 listen 80 default_server |
| 反代后取不到真实客户端 IP | 没传 X-Real-IP 头 | proxy_set_header X-Real-IP $remote_addr; |
| 静态资源跨域报 CORS | 没放行来源 | add_header Access-Control-Allow-Origin "$http_origin"; |

## 六、location 匹配优先级逐级演算（拿到配置会推演）

location 是面试和排错的重灾区。先把规则说透，再拿真实配置逐条请求推演。匹配顺序只有四步：① = 精确匹配命中立即结束；② 记录最长前缀匹配，若它带 ^~ 则直接采用、不再看正则；③ 按配置文件出现顺序找正则 ~ / ~*，第一条命中的胜出；④ 正则全不中，就用第②步记下的前缀匹配；全都没有再落到 location / 兜底。

```bash
# 演算样本：同一个 server 里的 5 个 location
server {
    listen 80; server_name demo.jfedu.net;
    location = /login          { return 200 'exact'; }    # A 精确
    location ^~ /static/       { root /data/static; }     # B 前缀+跳过正则
    location ~ \.(png|jpg)$    { expires 7d; }            # C 正则(区分大小写)
    location ~* \.(css|js)$    { expires 1h; }            # D 正则(不区分大小写)
    location /                 { root /data/www; }        # E 兜底前缀
}
```

| 请求逐条演算 | 命中 | 推理过程 |
| --- | --- | --- |
| GET /login | A | = 精确命中，立即结束（哪怕 E 也能前缀匹配） |
| GET /static/logo.png | B | ^~ 前缀命中后跳过正则，C 没机会抢 |
| GET /pic/logo.png | C | 无精确/前缀特长生，正则 C 先于 D 配置且命中 |
| GET /app/style.CSS | D | ~* 不区分大小写，.CSS 也算 .css |
| GET /about | E | 正则全不中，最长前缀匹配落到 / 兜底 |
| GET /loginx | E | 注意！= /login 是一字不差，/loginx 只能走兜底 |

实战口诀：= 一票定音；^~ 一票否决正则；~ 比拼出现顺序；最后大家都听 / 的。排错时用 nginx -T 看全量生效配置，再照这张表推演。

## 七、rewrite 重写精讲：flag 对比与跳转链路

rewrite 改写 URL，类比快递改地址单：包裹（请求）还是那个包裹，但配送路径（URL）按规则改写。语法 rewrite 正则 替换目标 flag;。flag 决定“改完之后怎么办”，四种 flag 必须分清：

| flag | 行为 | 类比 | 常见用途 |
| --- | --- | --- | --- |
| last | 用新 URI 重新走一遍 location 匹配 | 改完单子重新分拣 | 伪静态、内部路由重写 |
| break | 停在当前 location，不再重新匹配 | 就地处理，不再改道 | 静态资源重写后直接取文件 |
| redirect | 返回 302 临时跳转，浏览器再发一次新地址 | 临时搬家通知 | 临时维护页 |
| permanent | 返回 301 永久跳转，浏览器会缓存 | 永久搬家通知 | 旧域名迁新域名、http 跳 https |

- last 和 break 都在服务器内部改写（用户地址栏不变）；redirect/permanent 会让浏览器重新发请求（地址栏变了）。last 会重新参与 location 匹配所以可能造成死循环，Nginx 循环 10 次后报 500。

```bash
# 实战一：旧域名永久跳新域名（301）
server {
    listen 80; server_name old.jfedu.net;
    return 301 https://www.jfedu.net$request_uri;   # 原路径原样带走
}
# 实战二：全站 http 跳 https
server {
    listen 80; server_name www.jfedu.net;
    return 301 https://$host$request_uri;
}
# 实战三：伪静态——用户访问 /product/123.html，实际取 product.php?id=123
location / {
    rewrite ^/product/(\d+)\.html$ /product.php?id=$1 last;
}
# $1 = 正则第一个括号捕获的内容；\d+ 表示一串数字
```

| rewrite 常用变量字典 | 含义 |
| --- | --- |
| $uri | 当前请求路径（不含参数，已解码） |
| $args | 问号后面的参数串，如 id=123 |
| $host | 访问的域名 |
| $request_uri | 完整原始 URI 含参数，跳转带回原路径用它 |

## 八、反向代理完整案例：proxy 参数逐条讲透

反向代理 = 用户访问的是 Nginx，真正干活的是后端 Tomcat/PHP，用户全程不知道后端存在。类比：房产中介（Nginx）对外接客，房东（后端）躲在后面，客户只跟中介说话。下面这套配置是生产原型，逐条看：

```bash
# /etc/nginx/conf.d/app.conf —— 完整反向代理案例
server {
    listen 80;  server_name app.jfedu.net;
    location / {
        proxy_pass http://127.0.0.1:8080;    # 转发目标：本机 8080 的 Tomcat
        proxy_set_header Host $host;             # 把用户访问的域名带给后端
        proxy_set_header X-Real-IP $remote_addr; # 把真实客户端 IP 带给后端
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;  # 代理链
        proxy_connect_timeout 5s;    # 连后端最多等 5 秒
        proxy_read_timeout 60s;      # 后端处理最多等 60 秒（超了报 504）
        proxy_next_upstream error timeout;  # 后端报错/超时换下一台重试
    }
}
```

| 指令 | 不写的后果 | 记忆点 |
| --- | --- | --- |
| proxy_set_header Host $host | 后端拿到的域名全是 proxy_pass 里的地址，多站点后端会判断错 | 把“门牌号”原样传递 |
| X-Real-IP / X-Forwarded-For | 后端日志里所有请求都来自 Nginx 本机，真实用户 IP 丢失 | 做统计/风控的前提 |
| proxy_read_timeout | 后端跑长任务时提前 504 | 默认 60s |
| proxy_next_upstream | 一台后端抖动就直接给用户报错 | 配合 upstream 自动重试 |

```bash
# 后端验证真实 IP 是否传到：改 Nginx 日志格式加 X-Forwarded-For
log_format upstream '$remote_addr - $http_x_forwarded_for [$time_local] "$request" $status';
# 多级代理场景（用户->CDN->Nginx->后端），后端要还原用户 IP 就取
# X-Forwarded-For 的第一段：由真实客户端写入，每过一代理追加一跳
```

## 九、负载均衡策略与健康检查（upstream 全解）

```bash
# upstream 定义一组后端，proxy_pass 指向组名即可
upstream backend {
    server 192.168.7.50:8080 weight=3;  # 权重3：承担3倍流量
    server 192.168.7.51:8080;           # 默认 weight=1
    server 192.168.7.52:8080 backup;    # 备机：全挂了才顶上
    server 192.168.7.53:8080 down;      # 手动下线（维护中）
    server 192.168.7.54:8080 max_fails=3 fail_timeout=30s;
    # 30 秒内失败 3 次 -> 踢出 30 秒不再分给它（被动健康检查）
}
server {
    location / { proxy_pass http://backend; }
}
```

| 五大负载策略 | 配置写法 | 适用场景 |
| --- | --- | --- |
| 轮询（默认） | 不写任何参数 | 后端性能接近时 |
| 权重轮询 | weight=N | 机器配置不均，好机器多干活 |
| ip_hash | ip_hash; | 需要会话保持（同一用户固定打同一台） |
| 最少连接 | least_conn; | 请求处理时长差异大的业务 |
| hash 自定义 | hash $cookie_jsessionid; | 精确会话保持（新写法） |

- ip_hash 的坑：它能保持会话，但会破坏流量均衡（某 IP 大户独占一台），且后端加减机器时映射关系会重排。现代方案更推荐把 session 放 Redis（第 13 课衔接）或用 sticky 会话。

| 健康检查要点 | 说明 |
| --- | --- |
| 被动检查（免费） | max_fails + fail_timeout：失败 N 次摘除一段时间，开源版默认能力 |
| 主动检查 | 定期探活后端，需商业版或第三方模块（nginx_upstream_check_module） |
| 验证负载生效 | 后端各自返回不同页面，curl 连打几次看是否轮流出现 |

## 十、限流限连深挖：漏桶算法与人肉压不垮

limit_req 用的漏桶算法：请求像水倒进漏桶，桶底以恒定速率漏出（匀速处理）；桶满了再来的水就溢出（拒绝，返回 503）。burst 参数相当于“桶的容量”，允许攒一波突发。类比：银行柜台每 3 分钟办一个号，大厅 10 个座位——座位满了后来的人直接请回。

```bash
# http{} 里定义两个限速区
limit_req_zone  $binary_remote_addr zone=req_zone:10m rate=10r/s;
limit_conn_zone $binary_remote_addr zone=conn_zone:10m;
# $binary_remote_addr：以客户端 IP 为维度（二进制形式省内存，一个 IP 占几十字节）
# zone:10m：共享内存区名和大小，10m 约能记 16 万个 IP

location /download/ {
    limit_req  zone=req_zone  burst=20 nodelay;   # 每秒10个，允许20个突发立即处理
    limit_conn zone=conn_zone 2;                  # 同一 IP 同时最多 2 个连接
    limit_req_status 429;   # 被限流返回 429（默认 503），语义更准
}
```

| 参数 | 含义 | 调法 |
| --- | --- | --- |
| rate=10r/s | 恒定处理速率（漏桶漏速） | 按后端承受力定，宁紧勿松 |
| burst=20 | 允许的突发排队量（桶容量） | 0 太生硬；太大失去限流意义 |
| nodelay | 突发名额立刻放行而不是排队 | 用户体检好，必加 |
| limit_conn | 同一 IP 并发连接数上限 | 防单 IP 开满连接拖死带宽 |
| 429 Too Many Requests | 被限流的标准状态码 | 配合前端提示“操作太快” |

- 验证方法：ab -n 100 -c 20 打限流接口，看响应里出现 429/503 即限流生效。生产限流再配合爬虫 UA 拦截与 CC 攻击防护一起做。

## 十一、HTTPS 配置逐行精讲（自签证书完整流程）

- HTTPS 三件套概念：证书=网站的“户口本+公章”（证明你是你），私钥=公章（绝不外泄），TLS 握手=双方验明正身后协商一把临时对称钥匙加密通信。

```bash
# 1) 一行生成自签证书（有效期 3650 天，测试用；生产找 CA 签发免费证书）
mkdir /etc/nginx/ssl
openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
  -keyout /etc/nginx/ssl/jfedu.key -out /etc/nginx/ssl/jfedu.crt \
  -subj "/CN=www.jfedu.net"

# 2) 站点启用 HTTPS
server {
    listen 443 ssl;
    server_name www.jfedu.net;
    ssl_certificate     /etc/nginx/ssl/jfedu.crt;   # 证书（给别人看的）
    ssl_certificate_key /etc/nginx/ssl/jfedu.key;   # 私钥（打死不外泄）
    ssl_protocols       TLSv1.2 TLSv1.3;            # 只留安全协议，禁掉老 TLS
    ssl_ciphers         HIGH:!aNULL:!MD5;           # 只用强加密套件
}
# 3) 80 端口全部 301 跳 443（见第七节实战二）
```

| 指令/概念 | 解释 |
| --- | --- |
| ssl_protocols | TLS 1.0/1.1 有漏洞必须禁用；1.2 兼容、1.3 更快更安全 |
| ssl_session_cache shared:SSL:10m | 会话复用缓存，二次握手更快（调优项） |
| HSTS（add_header） | 告诉浏览器以后永远走 https，防降级劫持 |
| 自签证书的代价 | 浏览器会弹“不安全”警告；生产用 Let's Encrypt 等 CA 免费签发 |

## 十二、性能调优表与大排错表

| 调优项（都在 http{} 或 events{}） | 建议值 | 为什么 |
| --- | --- | --- |
| worker_processes | auto | 跟 CPU 核数对齐，多了抢核反而慢 |
| worker_connections | 10240+ | 单 worker 并发上限，配合 ulimit 调 |
| sendfile | on | 内核直发文件，静态资源必开 |
| tcp_nopush / tcp_nodaly | on / on | 分包策略优化，配合 sendfile |
| keepalive_timeout | 30~65s | 复用连接省握手，太长占连接 |
| gzip on + gzip_types | css/js/json | 文本压缩 70%+，图片别压（已压缩） |
| open_file_cache | max=10000 inactive=20s | 缓存文件句柄/元数据，高频小文件提速明显 |

| 大排错表：异常状态码全景 | 典型原因 | 排查动作 |
| --- | --- | --- |
| 400 Bad Request | 请求头畸形/域名不符/头部过大 | client_header_buffer_size 调大；查请求头 |
| 413 Request Entity Too Large | 上传超过 client_max_body_size | http{} 或 server{} 调大该值并 reload |
| 499 Client Closed Request | 客户端等不及主动断开（常见后端慢） | 与 504 一起查后端耗时 |
| 500 Internal Error | rewrite 死循环/配置引用错误 | error.log 看具体行号 |
| 502 Bad Gateway | 后端挂了/9000 端口没监听/连接被拒 | ss -lntp 查后端；查 FPM/Tomcat 日志 |
| 503 Service Unavailable | 被 limit_req 限流，或后端全下线 | 看是否误伤正常用户 |
| 504 Gateway Timeout | 后端处理超过 proxy_read_timeout | 慢 SQL/慢接口，结合后端日志定位 |

## 十四、主配置优化清单（conf.d 之外的全局基本功）

```bash
# nginx.conf 全局优化常用项（改完 nginx -t 验证再 reload）
worker_rlimit_nofile 65535;      # master 能打开的文件数上限（先于 ulimit 生效）
worker_processes auto;
worker_cpu_affinity auto;        # worker 绑核，减少核间切换（4核以上机器收益明显）
events {
    worker_connections 10240;    # 配合 worker_rlimit_nofile 一起调大
    multi_accept on;
}
http {
    keepalive_requests 1000;     # 一条连接最多处理 1000 个请求后回收
    reset_timedout_connection on;  # 超时连接立即释放资源
    server_names_hash_bucket_size 64;  # 域名特别长/特别多时报错就调它
}
```

| 三个“报错才想起来”的全局项 | 报错场景 |
| --- | --- |
| worker_rlimit_nofile | 压测时报 too many open files |
| server_names_hash_bucket_size | reload 报 could not build server_names_hash |
| client_body_buffer_size | 大表单提交落临时文件变慢 |

## 十五、综合实战：官网 + API + 后台三合一（全课知识串烧）

把本课所有知识拼进一份真实感十足的企业配置：官网走静态+伪静态，API 转发后端 Tomcat 集群并限流，管理后台锁内网+加密码。看懂它，第 09 课就算真正毕业：

```bash
# conf.d/jfedu.conf —— 一个文件跑三个业务
upstream api_pool {
    server 192.168.7.51:8080 weight=2;
    server 192.168.7.52:8080 weight=1;
}
server {
    listen 443 ssl;  server_name www.jfedu.net;
    ssl_certificate /etc/nginx/ssl/jfedu.crt;  ssl_certificate_key /etc/nginx/ssl/jfedu.key;
    client_max_body_size 20m;                 # 官网要传附件
    location / {                              # 官网：静态+SPA 兜底
        root /data/www/official;
        try_files $uri $uri/ /index.html;
    }
    location /api/ {                          # API：转发集群+限流
        limit_req zone=req_zone burst=50 nodelay;
        proxy_pass http://api_pool/;          # 末尾斜杠：去掉 /api/ 前缀再转发
        proxy_set_header X-Real-IP $remote_addr;
    }
    location /admin/ {                        # 后台：限内网+弹窗密码
        allow 192.168.7.0/24;  deny all;
        auth_basic "Admin Only";  auth_basic_user_file /etc/nginx/htpasswd;
        proxy_pass http://127.0.0.1:8081;
    }
    location ~* \.(jpg|png|css|js)$ { root /data/www/official; expires 7d; }
}
server {                                       # 80 全部 301 到 443
    listen 80; server_name www.jfedu.net;
    return 301 https://$host$request_uri;
}
```

- 三个细节值得咀嚼：proxy_pass 末尾带不带斜杠行为不同（带=剥前缀）；try_files 兜底 index.html 解决前端路由刷新 404；静态资源 location 用 ~* 正则 + expires 让浏览器缓存一周，动态静态各走各路——这就是“动静分离”的完整落地形态。

## 十六、面试题篇（补充四问）

| 面试题 | 参考答法 |
| --- | --- |
| proxy_pass 带不带 / 的区别？ | 带 / 剥离 location 前缀再转发；不带则原样拼接全路径 |
| 前端路由刷新 404 怎么解？ | try_files $uri $uri/ /index.html 兜底回 index |
| HTTPS 配置后 http 还能访问？ | 保留 80 server 做 301 跳转；建议加 HSTS 头 |
| 压测报 too many open files？ | 调 worker_rlimit_nofile + 系统 ulimit -n（第 36 课联动） |

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 虚拟主机 | 一个 server{} 一个网站，conf.d 一站一文件 |
| location | = 精确 / ^~ 前缀 / ~ 正则 / / 兜底 |
| 动静分离 | 静态 root，动态 proxy_pass/fastcgi_pass |
| 排错 | 先看状态码，再查 error.log |

口诀：server 定店，location 定台；静态 root 秒回，动态代理转外；502 查后端，403 查门禁，404 查路径。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
