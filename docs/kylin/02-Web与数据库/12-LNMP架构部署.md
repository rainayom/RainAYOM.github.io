---
tags:
  - kylin
  - v10
  - jf2152
---

# 第12课 LNMP架构部署

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— CGI 原理 → 架构流程 → 整合部署 → 博客上线 → 排错（第 12 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件2《Linux云计算基础服务篇》

## 一、概念篇：CGI 与 FastCGI（L 和 N 怎么合作）

- Nginx 只会发静态文件，遇到 .php 它自己不会算——必须请 PHP 解释器帮忙。谁来传话？FastCGI。类比：Nginx 是前台，PHP-FPM 是后厨，FastCGI 是前后台之间的传菜口。

| 名词 | 全称 | 一句话理解 |
| --- | --- | --- |
| CGI | Common Gateway Interface | 最早的传话规矩：每来一个请求就spawn一个解释器，太慢 |
| FastCGI | Fast CGI | 改进版：解释器常驻（一队厨师待命），传话更快 |
| PHP-FPM | PHP FastCGI Process Manager | FastCGI 的管家实现：管理一群 PHP 工人进程 |
| LNMP | Linux+Nginx+MySQL+PHP | 本课架构；LAMP 用 Apache，把 A 换成 N |

## 二、原理篇：请求流程（对着图走一遍）

![LNMP架构部署](../images/12/image1.png)

图：LNMP 请求处理流程

- 关键分工：Nginx 收到 .php 请求 → 通过 127.0.0.1:9000 交给 PHP-FPM → FPM 调 PHP 执行（需要数据就查 MySQL，要加速查 Redis）→ 结果按原路返回。全程 PHP 不直接面对用户。

## 三、安装篇：四件套一次装齐

```bash
dnf install -y nginx php-fpm php-mysqlnd mariadb-server
# php-mysqlnd = PHP 连 MySQL 的驱动；实验用 MariaDB 或装 MySQL 8.4 均可
systemctl enable --now php-fpm mariadb nginx
```

| PHP-FPM 核心配置（/etc/php-fpm.d/www.conf） | 作用 |
| --- | --- |
| listen = 127.0.0.1:9000 | FPM 在哪接活（Nginx fastcgi_pass 要对上） |
| user / group = apache | 跑 PHP 的用户——改成 nginx 保持一致防权限坑 |
| pm.max_children = 50 | 最多同时多少个工人（内存不够就调小） |

## 四、部署篇：Nginx+PHP-FPM 整合与验证

```bash
# 1) Nginx 站点里加动态转发（conf.d/blog.conf）
server {
    listen 80;  server_name blog.jfedu.net;
    root /data/blog;  index index.php index.html;
    location ~ \.php$ {
        fastcgi_pass 127.0.0.1:9000;
        fastcgi_index index.php;
        include fastcgi.conf;
    }
}

# 2) 写探针页验证四件套联通
mkdir -p /data/blog
cat > /data/blog/info.php <<'EOF'
<?php phpinfo();
EOF
nginx -t && systemctl reload nginx
curl -s http://blog.jfedu.net/info.php | head -3   # 出 PHP Version x.x 页面=全通
```

- 探针页验证后务必删除！phpinfo 会暴露服务器全部敏感信息，生产留下它等于裸奔。

- 上线真实应用（如 WordPress）：下载源码解压到 /data/blog → 建库 CREATE DATABASE blog → 浏览器访问按向导填库名/账号 → 完成。 LNMP+Redis 缓存加速：装 Redis 后装对象缓存插件，热点数据走内存，数据库压力骤降（下一课详讲 Redis）。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 直接下载 .php 文件而不是执行 | fastcgi_pass 没配，Nginx 当静态发了 | 补 location ~ \.php$ 块并 reload |
| 502 Bad Gateway | php-fpm 没起或 9000 没监听 | systemctl status php-fpm；ss -lntp \| grep 9000 |
| File not found | FPM 找不到脚本（root 路径不一致） | Nginx 与 FPM 的目录/权限对齐，user 统一 |
| 页面空白无报错 | PHP 错误被关闭 | php.ini 开 display_errors（实验）/查 error_log |

## 进阶篇：php.ini 关键项 / FPM 进程池 / 压测

### php.ini 必调项（上传/时区/报错）

| 配置项 | 默认 | 生产建议 |
| --- | --- | --- |
| upload_max_filesize / post_max_size | 2M / 8M | 按业务调大（如 50M），两者一起调 |
| date.timezone | UTC（时间差8小时） | Asia/Shanghai |
| display_errors | Off | 生产保持 Off（防信息泄露），错误进 log_errors |
| max_execution_time | 30 | 跑批脚本可单独 set_time_limit 放宽 |

```bash
php --ini                 # 看实际加载的是哪个 php.ini
php -m | grep -i mysql    # 确认扩展装上了
php-fpm -t                # FPM 配置语法检查（等价 nginx -t）
```

### FPM 进程池参数（pm 三兄弟）

| 参数 | 含义 | 建议 |
| --- | --- | --- |
| pm = dynamic | 动态：按需伸缩工人数量 | 通用首选 |
| pm.max_children | 工人上限 | 按内存算：可用内存/单进程约30M |
| pm.start_servers / min_spare / max_spare | 初始/最少空闲/最多空闲 | 5/2/8 起步 |
| pm.max_requests = 1000 | 每个工人处理 1000 请求后重生 | 防内存泄漏累积 |

- 502 排查进阶：FPM 工人打满时也会 502——看 /var/log/php-fpm/www.log 里出现 “server reached pm.max_children” 就是池子不够，调大 max_children 或查慢代码。

### 压测验证：ab 简单三连

```bash
dnf install -y httpd-tools
ab -n 1000 -c 50 http://127.0.0.1/info.php
# -n 总请求数 -c 并发数；看 Requests per second（QPS）与 Failed requests
# 优化前后各压一次对比，调优效果用数据说话
```

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| 504 Gateway Timeout | PHP 跑太慢超过 Nginx 等待 | fastcgi_read_timeout 120s；根治靠优化代码/加缓存 |
| 会话丢失/验证码失效 | session 目录权限/多机 session 不同步 | 统一 session 存 Redis（第 13 课正好用上） |
| 静态页正常 PHP 404 | FPM 找不到脚本（root 不一致） | fastcgi_param SCRIPT_FILENAME 用 $document_root$fastcgi_script_name |

## 六、请求生命周期逐步图解（11 步走完全程）

把图里的旅程拆成 11 步，每一步都知道“谁在干活、留下什么痕迹”，排错时才能定位到具体一层：

| 步骤 | 发生什么 | 在哪留痕/验证 |
| --- | --- | --- |
| 1 浏览器发起请求 | DNS 解析域名 -> TCP 三次握手连上 Nginx:80 | tcpdump 抓包可见 |
| 2 Nginx 匹配 server | 按域名找到对应 server{} 块 | nginx -T 看配置 |
| 3 Nginx 匹配 location | 按 location 优先级选处理方式 | 同上 |
| 4a 静态资源 | root 目录直接读文件返回 | access.log 状态码 200 |
| 4b 动态 .php | 命中 location ~ \.php$ | — |
| 5 建立 FastCGI 连接 | Nginx 连 127.0.0.1:9000 找 FPM | ss -ant \| grep 9000 |
| 6 FPM 分派工人 | 空闲 worker 进程接单 | ps 看进程池数量 |
| 7 执行 PHP 脚本 | 解释执行，可能查 MySQL/Redis | php error_log |
| 8 查询数据库 | 通过 php-mysqlnd 连 3306 | MySQL processlist |
| 9 结果回传 | worker 把结果沿 FastCGI 返回 Nginx | — |
| 10 Nginx 响应 | 加响应头发给浏览器 | curl -v 看 headers |
| 11 记日志 | Nginx 记访问日志，闭环 | tail access.log |

- 排错心法：请求在哪一步断，就查哪一层的日志。502 多在第 5~6 步（FPM 没接单），504 多在第 7~8 步（脚本/SQL 太慢），白屏多在第 7 步（PHP 报错被隐藏）。

## 七、php-fpm.conf 进程池参数逐条 + 计算公式

| 参数（www.conf） | 含义 | 类比 |
| --- | --- | --- |
| pm = dynamic | 工人数量动态伸缩 | 饭点加派服务员 |
| pm.max_children | 工人上限（最重要的数字） | 店里最多同时多少服务员 |
| pm.start_servers | 启动时就绪的工人数 | 开店先到岗的班底 |
| pm.min_spare_servers | 空闲工人下限，低于就补人 | 不能让柜台空着 |
| pm.max_spare_servers | 空闲工人上限，超出就辞退 | 闲人也别养太多 |
| pm.max_requests | 每个工人处理 N 单后“重生” | 轮岗防积劳成疾（防内存泄漏） |
| listen = 127.0.0.1:9000 | 接活窗口，必须与 fastcgi_pass 一致 | 传菜口编号对上 |
| user / group | 工人身份（文件权限来源） | 工牌决定能进哪些仓库 |

```bash
# max_children 计算公式（背下来）
# max_children = 可分配给 FPM 的内存 / 单个 PHP 进程平均内存
# 实测单进程内存：
ps --no-headers -o rss -C php-fpm | awk '{sum+=$1} END {print sum/NR/1024" MB/个"}'
# 例：2G 内存给 FPM 1.2G，单进程 30M -> max_children ≈ 40
# 设太大：内存耗尽触发 OOM/swap，全员卡死；设太小：打满后 502。宁小勿爆
pm.max_children = 40
pm.start_servers = 8
pm.min_spare_servers = 4
pm.max_spare_servers = 12
pm.max_requests = 1000
```

| 三种 pm 模式对比 | 特点 | 选择 |
| --- | --- | --- |
| static | 固定数量工人，内存占用恒定 | 大内存专用机，性能最稳 |
| dynamic | 按需伸缩（默认） | 通用首选 |
| ondemand | 有请求才起进程 | 低流量多站点机器，省内存 |

## 八、FastCGI 参数表与 fastcgi 缓存

| Nginx 侧 fastcgi 参数 | 作用 | 参考值 |
| --- | --- | --- |
| fastcgi_connect_timeout | 连 FPM 的超时 | 3~5s |
| fastcgi_read_timeout | 等 FPM 出结果的超时（超了 504） | 60~120s |
| fastcgi_send_timeout | 发请求体给 FPM 的超时 | 60s |
| fastcgi_buffers 8 16k | 接 FPM 响应的缓冲区 | 默认即可 |
| fastcgi_buffer_size | 响应头缓冲 | 16k~32k |

```bash
# fastcgi 缓存：把 PHP 输出整页缓存住，热点页不再每次跑 PHP（提速利器）
# http{} 区：
fastcgi_cache_path /var/cache/nginx_fcgi levels=1:2 keys_zone=fcgi:20m inactive=5m;
# server/location 区：
location ~ \.php$ {
    fastcgi_pass 127.0.0.1:9000;
    include fastcgi.conf;
    fastcgi_cache fcgi;                 # 启用上面定义的缓存区
    fastcgi_cache_valid 200 301 5m;     # 200/301 的页面缓存 5 分钟
    fastcgi_cache_bypass $request_uri ~^/admin;   # 后台页不缓存
}
# 注意：登录态/购物车等个性化页面不能整页缓存，只适合内容相对固定的页
```

## 九、phpMyAdmin 部署完整案例

```bash
# 1) 前提：LNMP 四件套已通（第 12 课前半部分）
# 2) 下载解压到站点目录
dnf install -y wget unzip php-mbstring php-json
wget https://files.phpmyadmin.net/phpMyAdmin/5.2.2/phpMyAdmin-5.2.2-all-languages.zip
unzip phpMyAdmin-5.2.2-all-languages.zip -d /data/
mv /data/phpMyAdmin-5.2.2-all-languages /data/pma
chown -R nginx:nginx /data/pma

# 3) Nginx 站点指向它（复用第 12 课的 php 转发配置）
server {
    listen 8081; server_name _;
    root /data/pma; index index.php;
    location ~ \.php$ { fastcgi_pass 127.0.0.1:9000; include fastcgi.conf; }
}
nginx -t && systemctl reload nginx
# 4) 浏览器访问 http://IP:8081，用 MySQL 账号登录即可图形化管理
```

- phpMyAdmin 面向公网等于数据库后台裸奔：务必套 auth_basic 二次认证（第 09 课学过）+ 限内网 allow/deny + 用完即关站点。这是安全审计的高频扣分项。

## 十、WordPress 部署完整案例（LNMP 毕业作业）

```bash
# 1) 建库建专用账号（别用 root 连应用）
mysql> CREATE DATABASE wordpress DEFAULT CHARSET utf8mb4;
mysql> CREATE USER 'wp'@'localhost' IDENTIFIED BY 'Wp@123456';
mysql> GRANT ALL PRIVILEGES ON wordpress.* TO 'wp'@'localhost';
# 2) 下载解压
wget https://cn.wordpress.org/latest-zh_CN.tar.gz
tar xzf latest-zh_CN.tar.gz -C /data/blog/
chown -R nginx:nginx /data/blog/wordpress
# 3) 首次配置可手工写配置（或走网页向导）
cp /data/blog/wordpress/wp-config-sample.php /data/blog/wordpress/wp-config.php
vim wp-config.php   # 填 DB_NAME=wordpress DB_USER=wp DB_PASSWORD=Wp@123456
# 4) 浏览器访问 http://blog.jfedu.net 按向导 5 分钟装完
```

| WordPress 高频坑 | 原因 | 解决 |
| --- | --- | --- |
| 向导提示“无法创建目录/写文件” | 站点目录属主不是 FPM 用户 | chown -R nginx:nginx；FPM 与 Nginx 用户统一 |
| 装插件要 FTP 账号 | 同上，无写权限 | 同上；或 define('FS_METHOD','direct') |
| 固定链接全部 404 | 伪静态规则没配 | location / { try_files $uri $uri/ /index.php?$args; } |
| 上传图片提示 413 | Nginx 限制 1M | client_max_body_size 20m；php.ini 两个 upload 项同步调 |

## 十一、502/504 排错树（照着走不迷路）

502 和 504 是 LNMP 排错的两大主角。502 = 后端“没接电话”（FPM 挂了/端口没听/进程打满被拒）；504 = 后端“接了电话但一直不说话”（脚本/SQL 跑太慢）。先分清这两种，再沿树往下走：

- 502 决策树：① ss -lntp | grep 9000 有没有监听？没有 -> systemctl start php-fpm；② 有监听 -> tail /var/log/php-fpm/www.log 看是否 reached pm.max_children（进程打满 -> 调大或查慢代码）；③ 都正常 -> 看 FPM 与 Nginx 的 user 是否一致（sock 文件权限）；④ 内存满导致 OOM -> dmesg | grep -i oom 确认，加内存或减 max_children。

- 504 决策树：① 开 FPM 慢日志（下方配置）抓出慢在哪一行；② MySQL 侧 SHOW PROCESSLIST 看是否有慢 SQL 长时间卡住；③ 外部 API 调用超时（curl 超时未设置）；④ 确实是长任务 -> fastcgi_read_timeout 调大只是续命，根治要改异步队列。

```bash
# FPM 慢日志：抓出超过 3 秒的 PHP 调用栈（www.conf 里加）
slowlog = /var/log/php-fpm/slow.log
request_slowlog_timeout = 3s
systemctl restart php-fpm
# slow.log 输出样例（逐行读）：
#   pool www
#   pid 12345
#   exec_uri = /index.php              <- 慢的入口脚本
#   script_filename = /data/blog/index.php
#   [0x0000...] sleep() /data/blog/test.php:10   <- 卡在第10行的 sleep
```

## 十二、面试题篇：LNMP 八问速答

| 面试题 | 参考答法 |
| --- | --- |
| CGI/FastCGI/PHP-FPM 关系？ | CGI 是老协议每请求起进程；FastCGI 常驻；FPM 是 PHP 的 FastCGI 进程管理器 |
| Nginx 和 FPM 怎么对接？ | fastcgi_pass 127.0.0.1:9000 或 unix sock，两边 listen 必须一致 |
| 502 排查思路？ | 端口监听 -> FPM 日志 -> max_children 打满 -> 用户权限/OOM |
| 502 和 504 区别？ | 502 后端没响应；504 后端在响应但超时 |
| max_children 怎么定？ | 可用内存 / 单进程平均内存，宁小勿爆 |
| phpinfo 探针页要注意什么？ | 验证完立即删，暴露全部环境信息 |
| 动静分离好处？ | 静态 Nginx epoll 秒回，后端专心算动态，吞吐翻倍 |
| WordPress 固定链接 404？ | try_files $uri $uri/ /index.php?$args 伪静态兜底 |

## 十四、PHP 连接 MySQL 的两种姿势（代码里怎么连的）

```bash
# 方式一：mysqli（MySQL 专用扩展，简单直白）
<?php
$conn = mysqli_connect('127.0.0.1', 'wp', 'Wp@123456', 'wordpress');
if (!$conn) { die('连接失败: ' . mysqli_connect_error()); }   // 先判连接
$res = mysqli_query($conn, 'SELECT name, age FROM students');
while ($row = mysqli_fetch_assoc($res)) { echo $row['name'], $row['age']; }

# 方式二：PDO（统一接口，可换数据库，支持预编译防注入——企业首选）
<?php
$pdo = new PDO('mysql:host=127.0.0.1;dbname=wordpress;charset=utf8mb4', 'wp', 'Wp@123456');
$stmt = $pdo->prepare('SELECT * FROM students WHERE age > :age');  // 预编译
$stmt->execute([':age' => 20]);      // 参数化传值，杜绝 SQL 注入
foreach ($stmt->fetchAll() as $row) { print_r($row); }
```

| mysqli vs PDO | 怎么选 |
| --- | --- |
| mysqli | 只连 MySQL，过程式风格，小项目快 |
| PDO | 一套代码换 MySQL/PG/SQLite，预编译防注入，现代框架全用它 |
| SQL 注入一句话 | 把用户输入拼进 SQL 字符串=灾难；永远用预编译参数化 |
| 验证扩展在不在 | php -m \| grep -Ei 'pdo\|mysqlnd'；探针页搜 pdo_mysql |

## 十五、LNMP+Redis 缓存加速落地（第 13 课提前连线）

```bash
# 1) 装 Redis 与 PHP 的 Redis 扩展
dnf install -y redis php-pecl-redis5
systemctl enable --now redis
php -m | grep redis        # 看到 redis 即扩展生效（FPM 要 restart）
systemctl restart php-fpm

# 2) WordPress 走 Redis 对象缓存（装插件 Redis Object Cache 即可用）
# wp-config.php 加一行：
define('WP_REDIS_HOST', '127.0.0.1');
define('WP_CACHE', true);

# 3) session 存 Redis（多台 FPM 共享会话，根治登录态丢失）
# /etc/php-fpm.d/www.conf 里：
php_value[session.save_handler] = redis
php_value[session.save_path] = 'tcp://127.0.0.1:6379'
```

- 效果验证：装 ab 压测首页，开启对象缓存前后 Requests per second 通常差一个数量级；redis-cli 里 keys '*' 能看到 wp 生成的缓存键。这套“LNMP+Redis”就是课件知识点原文，面试直接可以讲。

## 十六、综合排错实录：从 502 到上线的完整过程

跟着一个真实故障走一遍全套流程，体会“现象 -> 定位层级 -> 命令 -> 修复”的节奏：部署 WordPress 后首页 502。

| 排错过程逐拍 | 动作与结论 |
| --- | --- |
| 第1拍 看状态码 | 502 -> 后端没接住，嫌疑是 FPM |
| 第2拍 查端口 | ss -lntp \| grep 9000 -> 无输出，FPM 根本没在听 |
| 第3拍 查服务 | systemctl status php-fpm -> active，服务活着却没监听 9000 |
| 第4拍 查配置 | www.conf 里 listen = /run/php-fpm/www.sock——装的包默认走 sock 不是 9000！ |
| 第5拍 定方案 | 两选一：listen 改 127.0.0.1:9000，或 Nginx 侧 fastcgi_pass unix:/run/php-fpm/www.sock |
| 第6拍 验证 | systemctl restart php-fpm && curl -I 首页 -> 200，修复 |

这个案例的教训：不同发行版 FPM 默认监听不同（.sock 或 :9000），Nginx 与 FPM 的“传菜口”必须两边对照着配——ss -lntp 确认实际监听，别背配置。

## 十七、面试题篇（补充三问）

| 面试题 | 参考答法 |
| --- | --- |
| mysqli 和 PDO 选哪个？ | PDO：可换库、预编译防注入，现代项目标准 |
| 多台 PHP 怎么共享 session？ | session.save_handler=redis，全站会话进 Redis |
| 502 但 php-fpm 是 active？ | 看两边监听是否一致（sock vs 9000），ss -lntp 是裁决者 |
| LNMP 四层各记什么日志？ | Nginx access/error、FPM www/slow、PHP error_log、MySQL slow——逐层锁定 |
| PHP-FPM 与 Nginx 用户不一致会怎样？ | sock 权限不通直接 502；站点目录写不进，上传失败 |
| 为什么探针页验证完必须删？ | phpinfo 暴露路径/版本/环境变量，等于给攻击者发地图 |

## 十八、新手练习清单（本课作业）

| 8 道练习 | 考核点 |
| --- | --- |
| 1. 四件套安装并 systemctl 全部 active | 部署基本功 |
| 2. 写探针 info.php 验证联通后删除 | 链路验证+安全意识 |
| 3. 改 FPM 用户与 Nginx 一致并重启 | 进程池配置 |
| 4. 部署 phpMyAdmin 到 8081 并套 auth_basic | 应用部署+访问控制 |
| 5. 建库建账号部署 WordPress 全流程 | 毕业作业 |
| 6. 人为停掉 php-fpm 制造 502 再修复 | 502 排错树实操 |
| 7. 开 FPM slowlog 造一条慢请求并读日志 | 504 定位 |
| 8. ab 压测 500 请求，记录优化前后 QPS | 数据化验证 |
| 9. 把 session.save_path 指向 Redis 并验证登录态 | 第 13 课衔接 |
| 10. 走一遍第十六节排错实录：改 listen 类型制造故障再修复 | 排错综合 |

## 十九、超时与会话专项速查（LNMP 四处时钟都在走）

| 四处超时参数 | 位置 | 默认 | 记法 |
| --- | --- | --- | --- |
| fastcgi_read_timeout | Nginx | 60s | Nginx 等 PHP 出结果的时间，超时报 504 |
| request_terminate_timeout | php-fpm www.conf | 0(不限) | FPM 强杀超时脚本，两边不一致会莫名 502 |
| max_execution_time | php.ini | 30 | PHP 自己的秒表，只算脚本执行时间 |
| session.gc_maxlifetime | php.ini | 1440 | 会话 24 分钟过期，用户“正操作着被踢”就查它 |

- 面试加分点：Nginx 的 fastcgi_read_timeout 必须大于 FPM 的 request_terminate_timeout，否则 FPM 还没杀脚本 Nginx 先报 504，客户端体验最差。三层超时从外到内递减才是正确姿势。

## 二十、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 分工 | Nginx 发静态，FPM 算动态，MySQL 存数据 |
| 关键对接点 | fastcgi_pass 127.0.0.1:9000 |
| 验证三步 | nginx -t → curl 探针 → 查 error.log |
| 安全 | phpinfo 探针用完删；FPM/Nginx 用户统一 |

口诀：前台 Nginx 后厨 FPM，九千端口传菜忙；静态秒回动态算，502 先看 fpm 崩没崩；探针验完立即删，权限统一不踩坑。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
