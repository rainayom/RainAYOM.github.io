---
tags:
  - 项目实战
  - mall
  - openEuler
  - 中间件
  - 监控
---

# mall 电商全栈：传统二进制部署与监控实战

> 目标：不使用 Docker，在 **192.168.7.130（openEuler 24.03 LTS-SP3，4C / 7.3G / 50G 可用）** 上用 tar 包 + systemd 落地一套可交付的电商全栈：Nginx、MySQL、Redis、ZooKeeper、Kafka、ELK，外加 Prometheus + Grafana 全链路监控，并把开源项目 [macrozheng/mall](https://github.com/macrozheng/mall) 跑在上面。
>
> 读完并照着做完，你手上会有：一套能开机自启、能自愈、能看指标、能查日志的电商环境，以及一份可以写进简历和知识库的排障记录。

## 零、先说三件必须知道的事

!!! warning "这三条不看清，后面一定返工"
    1. **mall 原生不用 Kafka 和 ZooKeeper**。它的消息队列是 RabbitMQ（订单超时取消），日志链路原本是 Logstash 直读文件。这份清单里的 Kafka + ZooKeeper 是按你的组件要求**接入**的：Kafka 承担「Filebeat → Kafka → Logstash → ES」的日志总线，ZooKeeper 作为 Kafka 的协调服务。文档中凡属改造项都会标 `【改造】`。
    2. **mall 还依赖 MongoDB 和 RabbitMQ**，清单里没有，但不装应用起不来。这两项按「项目原生依赖」补齐，不占主要篇幅。
    3. **7.3G 内存装全套会贴上限**。130 上已跑着 mkdocs、Docker、webvirt 等约 2.8G 常驻，剩余可用不到 4.5G。第 17 章给了两套取舍方案，**先看完再决定装不装全量**。

### 0.1 组件对照表

| 组件 | 清单版本 | 本篇落地版本 | 项目里承担什么 | 端口 | 是否 mall 原生 |
| --- | --- | --- | --- | --- | --- |
| Nginx | 1.28 | 1.28.3（源码编译） | 前端静态站点 + 三个后端服务反向代理 + stub_status | 80 / 443，18080（stub） | 是（原生用 1.22） |
| MySQL | 5.7 | 5.7.44（glibc2.12 tar） | 业务主库：商品、订单、会员、权限 | 3306 | 是 |
| Redis | 5.0.5 / 6.2.17 | 6.2.17（源码编译） | 缓存、购物车、验证码、分布式锁、限流 | 6379 | 是 |
| ZooKeeper | 3.8.4 | 3.8.4（bin tar） | Kafka 元数据协调、broker 注册 | 2181 / 2888 / 3888 | 否【改造】 |
| Kafka | 3.8.0 | 3.8.0（ZK 模式） | 日志总线 + 业务异步（下单、通知） | 9092 | 否【改造】 |
| Elasticsearch | 7.17.4 | 7.17.4（自带 JDK17） | 商品全文检索 + 日志存储检索 | 9200 / 9300 | 是（原生 7.17.3） |
| Logstash | 7.17.4 | 7.17.4 | 消费 Kafka 日志写入 ES，字段清洗 | 5044 / 9600 | 是 |
| Kibana | 7.17.4 | 7.17.4 | 日志检索面板 + 业务看板 | 5601 | 是 |
| Filebeat | 7.17.4 | 7.17.4 | 采集应用日志投递 Kafka | 无 | 否【改造，替代直读文件】 |
| MongoDB | — | 5.0.24 | 会员浏览记录、收藏、评论 | 27017 | 是（清单未列） |
| RabbitMQ | — | 3.10.5 | 订单超时取消延迟队列 | 5672 / 15672 | 是（清单未列） |
| mall-admin | — | 1.0-SNAPSHOT | 后台管理 API | 8080 | 应用 |
| mall-portal | — | 1.0-SNAPSHOT | 前台商城 API | 8085 | 应用 |
| mall-search | — | 1.0-SNAPSHOT | 商品搜索 API | 8081 | 应用 |
| Prometheus | — | 2.55.1 | 指标抓取与告警判定 | 9090 | 监控 |
| Grafana | — | 11.3.0 | 监控大盘 | 3000 | 监控 |

### 0.2 调用链（出问题就照这条链查）

```text
浏览器 → Nginx:80
           ├─ /            → /data/www/mall-admin 静态页（Vue）
           ├─ /admin-api   → 127.0.0.1:8080  mall-admin
           ├─ /portal-api  → 127.0.0.1:8085  mall-portal
           └─ /search-api  → 127.0.0.1:8081  mall-search

mall-admin/portal → MySQL:3306 / Redis:6379 / MongoDB:27017 / RabbitMQ:5672
mall-search       → Elasticsearch:9200

应用日志 /var/log/mall/*.log
   → Filebeat → Kafka:9092(topic: mall-log) → Logstash:9600 → ES:9200(索引 mall-log-*)
   → Kibana:5601 查询

Kafka ← ZooKeeper:2181（broker 注册与元数据）

Prometheus:9090 抓 9100/9104/9121/9113/9308/9114 → Grafana:3000
```

## 一、环境基线

### 1.1 目录与账号规范

统一约定，后面每个组件都照这个来：

| 类型 | 路径 | 说明 |
| --- | --- | --- |
| 程序 | `/opt/app/<组件>` | 解压即用，升级只换目录 |
| 数据 | `/data/<组件>` | 与程序分离，便于备份和扩容 |
| 日志 | `/var/log/<组件>` | 统一交给 journald / logrotate |
| 配置 | `/opt/app/<组件>/conf` 或 `/etc/<组件>` | 少量改动走 drop-in |
| 单元 | `/etc/systemd/system/<组件>.service` | 全部 systemd 托管 |

```bash
# 一次性建好账号与目录
groupadd -r appgrp
for u in mysql redis zookeeper kafka elasticsearch logstash kibana mongo rabbitmq prometheus; do
  useradd -r -s /sbin/nologin -g appgrp -d /opt/app/$u $u 2>/dev/null
done
mkdir -p /opt/app /data /var/log/mall
mkdir -p /data/{mysql,redis,zookeeper,kafka,elasticsearch,logstash,mongodb,rabbitmq,prometheus,grafana}
chown -R mysql:appgrp /data/mysql
chown -R redis:appgrp /data/redis
chown -R zookeeper:appgrp /data/zookeeper
chown -R kafka:appgrp /data/kafka
chown -R elasticsearch:appgrp /data/elasticsearch
chown -R logstash:appgrp /data/logstash
chown -R mongo:appgrp /data/mongodb
chown -R prometheus:appgrp /data/prometheus
chown -R grafana:appgrp /data/grafana
```

### 1.2 内核参数与文件句柄

ES 起不来 90% 是 `max_map_count`；Kafka 大量连接会撞 `somaxconn`；Redis 后台保存会撞 `overcommit`。一次写全：

```bash
cat > /etc/sysctl.d/99-mall.conf <<'EOF'
vm.max_map_count=262144
vm.overcommit_memory=1
fs.file-max=655360
net.core.somaxconn=1024
net.ipv4.tcp_tw_reuse=1
net.ipv4.ip_local_port_range=10240 65000
EOF
sysctl -p /etc/sysctl.d/99-mall.conf

cat > /etc/security/limits.d/99-mall.conf <<'EOF'
*    soft nofile 65535
*    hard nofile 65535
*    soft nproc  65535
*    hard nproc  65535
elasticsearch soft memlock unlimited
elasticsearch hard memlock unlimited
EOF
```

!!! note "limits 对 systemd 服务不生效"
    `limits.conf` 只管登录 shell。systemd 托管的进程必须在 unit 里写 `LimitNOFILE=` / `LimitMEMLOCK=`，本篇每个 unit 都写了，别漏。

### 1.3 内存与 swap

7.3G 装全套必须留后手，先加 4G swap 兜底（SSD 上会有性能损失，但能避免 OOM 直接杀 ES）：

```bash
free -m | grep -i swap
dd if=/dev/zero of=/swapfile bs=1M count=4096 status=progress
chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
sysctl -w vm.swappiness=10
```

### 1.4 防火墙与 SELinux

```bash
# 放行（firewalld 存在才执行）
systemctl is-active firewalld && {
  firewall-cmd --permanent --add-port={80,443,8080,8081,8085,9090,3000,5601}/tcp
  firewall-cmd --permanent --add-port={3306,6379,9092,2181,2888,3888,9200,9300,27017,5672,15672}/tcp
  firewall-cmd --reload
}

# SELinux 若为 enforcing，先临时放开验证部署，再按需加策略
getenforce
setenforce 0    # 临时；生产应写 policy 而不是永久关闭
```

### 1.5 JDK 与 Maven

mall 是 SpringBoot 2.x，**必须 JDK 8**；Kafka 3.8 / ZK 3.8.4 也都支持 Java 8，所以全机统一 JDK 8 最省事；ES / Logstash / Kibana 用自带 JDK，不依赖系统 Java。

```bash
dnf -y install java-1.8.0-openjdk-headless maven git
java -version
```

若源里没有 8（openEuler 新版可能只给 17/21），改用 Temurin 8：

```bash
cd /opt/app
curl -LO https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u422-b05/OpenJDK8U-jdk_x64_linux_hotspot_8u422b05.tar.gz
tar xf OpenJDK8U-jdk_x64_linux_hotspot_8u422b05.tar.gz -C /opt/app
ln -s /opt/app/jdk8u422-b05 /opt/app/java8
cat >> /etc/profile.d/java.sh <<'EOF'
export JAVA_HOME=/opt/app/java8
export PATH=$JAVA_HOME/bin:$PATH
EOF
source /etc/profile.d/java.sh && java -version
```

### 1.6 时间同步

Kafka、ES、日志时间戳错乱会导致索引对不上日期：

```bash
systemctl enable --now chronyd
chronyc sources -v | head -5
timedatectl set-timezone Asia/Shanghai
```

### 1.7 源码包下载清单（官网 / GitHub）

> 全部走官方渠道：产品官网的下载页 + 官方 CDN 直链，GitHub 项目一律用 releases 页。第三方镜像只作应急，版本号和校验值容易对不上。

| # | 组件 | 版本 | 下载页面（官网 / GitHub） | 直链 | 文件 | 大小 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Nginx | 1.28.3 | https://nginx.org/en/download.html | https://nginx.org/download/nginx-1.28.3.tar.gz | `nginx-1.28.3.tar.gz` | 1.3 MB |
| 2 | MySQL | 5.7.44 | https://dev.mysql.com/downloads/mysql/5.7.html | https://cdn.mysql.com/archives/mysql-5.7/mysql-5.7.44-linux-glibc2.12-x86_64.tar.gz | `mysql-5.7.44-linux-glibc2.12-x86_64.tar.gz` | 662.6 MB |
| 3 | Redis | 6.2.17 | https://redis.io/downloads/ | https://download.redis.io/releases/redis-6.2.17.tar.gz | `redis-6.2.17.tar.gz` | 2.4 MB |
| 4 | ZooKeeper | 3.8.4 | https://zookeeper.apache.org/releases.html | https://archive.apache.org/dist/zookeeper/zookeeper-3.8.4/apache-zookeeper-3.8.4-bin.tar.gz | `apache-zookeeper-3.8.4-bin.tar.gz` | 13.9 MB |
| 5 | Kafka | 3.8.0 | https://kafka.apache.org/downloads | https://archive.apache.org/dist/kafka/3.8.0/kafka_2.13-3.8.0.tgz | `kafka_2.13-3.8.0.tgz` | 110 MB |
| 6 | Elasticsearch | 7.17.4 | https://www.elastic.co/downloads/past-releases/elasticsearch-7-17-4 | https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-7.17.4-linux-x86_64.tar.gz | `elasticsearch-7.17.4-linux-x86_64.tar.gz` | 327 MB |
| 7 | Logstash | 7.17.4 | https://www.elastic.co/downloads/past-releases/logstash-7-17-4 | https://artifacts.elastic.co/downloads/logstash/logstash-7.17.4-linux-x86_64.tar.gz | `logstash-7.17.4-linux-x86_64.tar.gz` | 302 MB |
| 8 | Kibana | 7.17.4 | https://www.elastic.co/downloads/past-releases/kibana-7-17-4 | https://artifacts.elastic.co/downloads/kibana/kibana-7.17.4-linux-x86_64.tar.gz | `kibana-7.17.4-linux-x86_64.tar.gz` | 296 MB |
| 9 | Filebeat | 7.17.4 | https://www.elastic.co/downloads/past-releases/filebeat-7-17-4 | https://artifacts.elastic.co/downloads/beats/filebeat/filebeat-7.17.4-linux-x86_64.tar.gz | `filebeat-7.17.4-linux-x86_64.tar.gz` | 41 MB |
| 10 | IK 分词插件 | 7.17.4 | https://github.com/medcl/elasticsearch-analysis-ik/releases | https://github.com/medcl/elasticsearch-analysis-ik/releases/download/v7.17.4/elasticsearch-analysis-ik-7.17.4.zip | `elasticsearch-analysis-ik-7.17.4.zip` | 7.2 MB |
| 11 | MongoDB | 5.0.24 | https://www.mongodb.com/try/download/community | https://fastdl.mongodb.org/linux/mongodb-linux-x86_64-rhel80-5.0.24.tgz | `mongodb-linux-x86_64-rhel80-5.0.24.tgz` | 83.7 MB |
| 12 | RabbitMQ | 3.10.5 | https://www.rabbitmq.com/download.html | https://github.com/rabbitmq/rabbitmq-server/releases/download/v3.10.5/rabbitmq-server-generic-unix-3.10.5.tar.xz | `rabbitmq-server-generic-unix-3.10.5.tar.xz` | 21 MB |
| 13 | JDK 8（Temurin） | 8u422-b05 | https://adoptium.net/temurin/releases/?version=8 | https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u422-b05/OpenJDK8U-jdk_x64_linux_hotspot_8u422b05.tar.gz | `OpenJDK8U-jdk_x64_linux_hotspot_8u422b05.tar.gz` | 103 MB |
| 14 | Prometheus | 2.55.1 | https://prometheus.io/download/ | https://github.com/prometheus/prometheus/releases/download/v2.55.1/prometheus-2.55.1.linux-amd64.tar.gz | `prometheus-2.55.1.linux-amd64.tar.gz` | 89 MB |
| 15 | node_exporter | 1.8.2 | https://github.com/prometheus/node_exporter/releases | https://github.com/prometheus/node_exporter/releases/download/v1.8.2/node_exporter-1.8.2.linux-amd64.tar.gz | `node_exporter-1.8.2.linux-amd64.tar.gz` | 9.9 MB |
| 16 | mysqld_exporter | 0.15.1 | https://github.com/prometheus/mysqld_exporter/releases | https://github.com/prometheus/mysqld_exporter/releases/download/v0.15.1/mysqld_exporter-0.15.1.linux-amd64.tar.gz | `mysqld_exporter-0.15.1.linux-amd64.tar.gz` | 9.9 MB |
| 17 | elasticsearch_exporter | 1.7.0 | https://github.com/prometheus-community/elasticsearch_exporter/releases | https://github.com/prometheus-community/elasticsearch_exporter/releases/download/v1.7.0/elasticsearch_exporter-1.7.0.linux-amd64.tar.gz | `elasticsearch_exporter-1.7.0.linux-amd64.tar.gz` | 10 MB |
| 18 | redis_exporter | 1.62.0 | https://github.com/oliver006/redis_exporter/releases | https://github.com/oliver006/redis_exporter/releases/download/v1.62.0/redis_exporter-v1.62.0.linux-amd64.tar.gz | `redis_exporter-v1.62.0.linux-amd64.tar.gz` | 10 MB |
| 19 | nginx-prometheus-exporter | 1.3.0 | https://github.com/nginx/nginx-prometheus-exporter/releases | https://github.com/nginx/nginx-prometheus-exporter/releases/download/v1.3.0/nginx-prometheus-exporter_1.3.0_linux_amd64.tar.gz | `nginx-prometheus-exporter_1.3.0_linux_amd64.tar.gz` | 8.7 MB |
| 20 | kafka_exporter | 1.7.0 | https://github.com/danielqsj/kafka_exporter/releases | https://github.com/danielqsj/kafka_exporter/releases/download/v1.7.0/kafka_exporter-1.7.0.linux-amd64.tar.gz | `kafka_exporter-1.7.0.linux-amd64.tar.gz` | 9.8 MB |
| 21 | Grafana | 11.3.0 | https://grafana.com/grafana/download | https://dl.grafana.com/oss/release/grafana-11.3.0.linux-amd64.tar.gz | `grafana-11.3.0.linux-amd64.tar.gz` | 126.5 MB |

合计约 1.9 GB。除 MySQL、MongoDB、Grafana 为实测值外，其余为官方包标称大小。

!!! tip "几个官方地址的取法"
    - **Elastic 历史版本**：`https://www.elastic.co/downloads/past-releases` 里按产品 + 版本搜，比在 `/downloads/elasticsearch` 首页猜路径稳；直链固定为 `artifacts.elastic.co/downloads/<产品>/<文件>`。
    - **Kafka / ZooKeeper**：当前版本在 `downloads.apache.org`，**已归档的版本只在 `archive.apache.org`**（3.8.0 就属归档，`downloads.apache.org` 返回 404）。
    - **MySQL 5.7**：官方下载页会引导到 `downloads.mysql.com/archives/`，真实直链在 `cdn.mysql.com/archives/mysql-5.7/`，速度比 archives 接口快一个量级。
    - **GitHub**：认 `releases/download/<tag>/<file>`，`latest` 类链接不要写进文档，版本会漂。

### 1.8 下载与校验

离线包统一存放：本机 `D:\study\源码包`，服务器 `/root/pkg`。两边同名，后续部署脚本只认文件名。

```bash
# 服务器上批量下载（断点续传，断线重跑同一条命令即可）
mkdir -p /root/pkg && cd /root/pkg
while read -r u; do
  curl -fL -C - --retry 3 --retry-delay 3 -O "$u"
done <<'EOF'
https://nginx.org/download/nginx-1.28.3.tar.gz
https://cdn.mysql.com/archives/mysql-5.7/mysql-5.7.44-linux-glibc2.12-x86_64.tar.gz
https://download.redis.io/releases/redis-6.2.17.tar.gz
https://archive.apache.org/dist/zookeeper/zookeeper-3.8.4/apache-zookeeper-3.8.4-bin.tar.gz
https://archive.apache.org/dist/kafka/3.8.0/kafka_2.13-3.8.0.tgz
https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-7.17.4-linux-x86_64.tar.gz
https://artifacts.elastic.co/downloads/logstash/logstash-7.17.4-linux-x86_64.tar.gz
https://artifacts.elastic.co/downloads/kibana/kibana-7.17.4-linux-x86_64.tar.gz
https://artifacts.elastic.co/downloads/beats/filebeat/filebeat-7.17.4-linux-x86_64.tar.gz
https://github.com/medcl/elasticsearch-analysis-ik/releases/download/v7.17.4/elasticsearch-analysis-ik-7.17.4.zip
https://fastdl.mongodb.org/linux/mongodb-linux-x86_64-rhel80-5.0.24.tgz
https://github.com/rabbitmq/rabbitmq-server/releases/download/v3.10.5/rabbitmq-server-generic-unix-3.10.5.tar.xz
https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u422-b05/OpenJDK8U-jdk_x64_linux_hotspot_8u422b05.tar.gz
https://github.com/prometheus/prometheus/releases/download/v2.55.1/prometheus-2.55.1.linux-amd64.tar.gz
https://github.com/prometheus/node_exporter/releases/download/v1.8.2/node_exporter-1.8.2.linux-amd64.tar.gz
https://github.com/prometheus/mysqld_exporter/releases/download/v0.15.1/mysqld_exporter-0.15.1.linux-amd64.tar.gz
https://github.com/prometheus-community/elasticsearch_exporter/releases/download/v1.7.0/elasticsearch_exporter-1.7.0.linux-amd64.tar.gz
https://github.com/oliver006/redis_exporter/releases/download/v1.62.0/redis_exporter-v1.62.0.linux-amd64.tar.gz
https://github.com/nginx/nginx-prometheus-exporter/releases/download/v1.3.0/nginx-prometheus-exporter_1.3.0_linux_amd64.tar.gz
https://github.com/danielqsj/kafka_exporter/releases/download/v1.7.0/kafka_exporter-1.7.0.linux-amd64.tar.gz
https://dl.grafana.com/oss/release/grafana-11.3.0.linux-amd64.tar.gz
EOF
```

下载完先验完整性，别等解压到一半才发现是半包（断点续传失败最常见的结果就是包被截断）：

```bash
cd /root/pkg
for f in *.tar.gz *.tgz; do
  printf "%-56s " "$f"
  tar -tzf "$f" >/dev/null 2>&1 && echo OK || echo BAD
done
for f in *.tar.xz; do
  printf "%-56s " "$f"
  tar -tJf "$f" >/dev/null 2>&1 && echo OK || echo BAD
done
unzip -tq elasticsearch-analysis-ik-7.17.4.zip

# 大小速查
ls -lh /root/pkg | awk '{print $5, $9}' | sort -k2
```

!!! warning "断点续传的两个坑"
    - `curl -C -` 对已经完整但被改名成 `.part` 的文件会返回 416（Requested Range Not Satisfiable）；这其实说明文件已完整，`mv x.part x` 再校验即可，别重新下载。
    - 服务器重启或 curl 被 kill 后，`.part` 文件保留才能续；本篇下载脚本里刻意不删 part，就是为了这个。

## 二、Nginx 1.28（80/443 + 反向代理 + stub_status）

### 2.1 先处理端口冲突

130 上 80 端口被系统包 nginx 1.24 占着（`--prefix=/usr/share/nginx`）。替换前先确认它在服务什么，别把现有页面弄丢：

```bash
curl -sI http://127.0.0.1/ | head -3
curl -s  http://127.0.0.1/ | head -10
ls /etc/nginx/conf.d/
cp -a /etc/nginx /root/nginx-1.24-backup-$(date +%F)
```

确认无误后停用系统版（**不卸载**，留着可回滚）：

```bash
systemctl disable --now nginx
ss -lntp | grep ':80 '
```

### 2.2 编译安装

```bash
cd /root/pkg && tar xf nginx-1.28.3.tar.gz && cd nginx-1.28.3
./configure \
  --prefix=/opt/app/nginx \
  --conf-path=/opt/app/nginx/conf/nginx.conf \
  --pid-path=/run/nginx.pid \
  --lock-path=/run/nginx.lock \
  --http-log-path=/var/log/nginx/access.log \
  --error-log-path=/var/log/nginx/error.log \
  --with-http_ssl_module \
  --with-http_v2_module \
  --with-http_stub_status_module \
  --with-http_gzip_static_module \
  --with-threads \
  --with-file-aio
make -j$(nproc) && make install
mkdir -p /var/log/nginx /data/www
chown -R nginx:appgrp /var/log/nginx 2>/dev/null || true
/opt/app/nginx/sbin/nginx -v
```

### 2.3 主配置

```nginx
# /opt/app/nginx/conf/nginx.conf（只列关键部分）
worker_processes auto;
pid /run/nginx.pid;

events {
    worker_connections 10240;
    use epoll;
    multi_accept on;
}

http {
    include       mime.types;
    default_type  application/octet-stream;
    sendfile      on;
    tcp_nopush    on;
    keepalive_timeout 65;
    server_tokens off;
    client_max_body_size 50m;

    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" rt=$request_time';
    access_log /var/log/nginx/access.log main;

    # 监控用：只允许本机抓，别暴露到公网
    server {
        listen 127.0.0.1:18080;
        location = /nginx_status {
            stub_status;
            allow 127.0.0.1;
            deny all;
        }
    }

    include /opt/app/nginx/conf/conf.d/*.conf;
}
```

### 2.4 业务站点

```nginx
# /opt/app/nginx/conf/conf.d/mall.conf
server {
    listen 80;
    server_name mall.local 192.168.7.130;

    root /data/www/mall-admin;
    index index.html;

    # Vue 单页应用刷新 404 的标准解法
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 静态资源长缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff2)$ {
        expires 7d;
        access_log off;
    }

    location /admin-api/ {
        proxy_pass http://127.0.0.1:8080/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 60s;
    }

    location /portal-api/ {
        proxy_pass http://127.0.0.1:8085/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /search-api/ {
        proxy_pass http://127.0.0.1:8081/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

443 用自签证书即可（内网实验），生产换 CA 证书：

```bash
mkdir -p /opt/app/nginx/conf/ssl && cd /opt/app/nginx/conf/ssl
openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
  -keyout mall.key -out mall.crt \
  -subj "/C=CN/ST=Beijing/L=Beijing/O=Rain/CN=192.168.7.130"
```

### 2.5 systemd 托管

```ini
# /etc/systemd/system/nginx.service
[Unit]
Description=Nginx 1.28 (mall frontend)
After=network-online.target
Wants=network-online.target

[Service]
Type=forking
PIDFile=/run/nginx.pid
ExecStartPre=/opt/app/nginx/sbin/nginx -t -c /opt/app/nginx/conf/nginx.conf
ExecStart=/opt/app/nginx/sbin/nginx -c /opt/app/nginx/conf/nginx.conf
ExecReload=/opt/app/nginx/sbin/nginx -s reload -c /opt/app/nginx/conf/nginx.conf
ExecStop=/bin/kill -s QUIT $MAINPID
Restart=on-failure
RestartSec=5
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now nginx
systemctl status nginx --no-pager
```

**验证**：

```bash
/opt/app/nginx/sbin/nginx -v                 # nginx version: nginx/1.28.3
ss -lntp | grep -E ':80|:18080'
curl -s http://127.0.0.1:18080/nginx_status  # Active connections / server accepts handled requests
```

!!! tip "为什么不 `make install` 后就启动"
    `nginx -t` 放在 `ExecStartPre`，配置写错时服务直接起不来而不是起个半死的进程；`QUIT` 而不是 `TERM`，让 Nginx 处理完存量请求再退出。

## 三、MySQL 5.7.44（3306）

### 3.1 安装

```bash
cd /root/pkg
tar xf mysql-5.7.44-linux-glibc2.12-x86_64.tar.gz -C /opt/app
ln -sfn /opt/app/mysql-5.7.44-linux-glibc2.12-x86_64 /opt/app/mysql
mkdir -p /data/mysql/{data,log,tmp,binlog}
chown -R mysql:appgrp /data/mysql /opt/app/mysql
```

!!! warning "MySQL 5.7 在新发行版上必装兼容库"
    MySQL 官方 5.7.44 只提供 `linux-glibc2.12` 版 tar 包（`glibc2.17` 版并不存在，别照旧教程找）。它动态链接 `libncurses.so.5` / `libtinfo.so.5`，而 openEuler 24.03 只有 ncurses6，直接启动会报：

    ```text
    mysqld: error while loading shared libraries: libncurses.so.5: cannot open shared object file
    ```

    解法：`dnf install ncurses-compat-libs`（本篇第 1.7 节的依赖清单已包含），装完 `ldd /opt/app/mysql/bin/mysqld | grep "not found"` 应为空。

### 3.2 配置

```ini
# /etc/my.cnf
[mysqld]
basedir=/opt/app/mysql
datadir=/data/mysql/data
socket=/data/mysql/mysql.sock
port=3306
user=mysql
pid-file=/data/mysql/mysql.pid

character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci
lower_case_table_names=1
default_authentication_plugin=mysql_native_password
skip-name-resolve

max_connections=300
max_connect_errors=1000
wait_timeout=600
interactive_timeout=600

innodb_buffer_pool_size=256M
innodb_log_file_size=128M
innodb_flush_log_at_trx_commit=2
innodb_file_per_table=1
innodb_flush_method=O_DIRECT

slow_query_log=1
slow_query_log_file=/data/mysql/log/slow.log
long_query_time=2

log_error=/data/mysql/log/error.log

[client]
socket=/data/mysql/mysql.sock
default-character-set=utf8mb4
```

### 3.3 初始化与启动

```bash
# 初始化（--initialize-insecure 生成无密码 root，随后立刻改）
/opt/app/mysql/bin/mysqld --defaults-file=/etc/my.cnf --initialize-insecure --user=mysql
tail -20 /data/mysql/log/error.log

cat > /etc/systemd/system/mysql.service <<'EOF'
[Unit]
Description=MySQL 5.7.44
After=network-online.target
Wants=network-online.target

[Service]
Type=forking
User=mysql
Group=appgrp
PIDFile=/data/mysql/mysql.pid
ExecStart=/opt/app/mysql/bin/mysqld --defaults-file=/etc/my.cnf --daemonize
ExecStop=/opt/app/mysql/bin/mysqladmin --defaults-file=/etc/my.cnf -uroot -p'Rain@123' shutdown
Restart=on-failure
RestartSec=10
TimeoutSec=600
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload && systemctl enable --now mysql
sleep 5 && systemctl status mysql --no-pager
```

### 3.4 建库、建账号、导数据

```bash
/opt/app/mysql/bin/mysql -uroot --socket=/data/mysql/mysql.sock <<'SQL'
ALTER USER 'root'@'localhost' IDENTIFIED BY 'Rain@123';
CREATE DATABASE mall DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'mall'@'127.0.0.1' IDENTIFIED BY 'Mall@123';
GRANT ALL PRIVILEGES ON mall.* TO 'mall'@'127.0.0.1';

-- 监控账号（给 mysqld_exporter 用，只给只读权限）
CREATE USER 'exporter'@'127.0.0.1' IDENTIFIED BY 'Exp@123';
GRANT PROCESS, REPLICATION CLIENT, SELECT ON *.* TO 'exporter'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

# 克隆项目后导入 mall.sql
git clone --depth 1 https://github.com/macrozheng/mall.git /opt/app/mall-src
/opt/app/mysql/bin/mysql -umall -p'Mall@123' -h127.0.0.1 mall < /opt/app/mall-src/document/sql/mall.sql
```

**验证**：

```bash
/opt/app/mysql/bin/mysql -umall -p'Mall@123' -h127.0.0.1 -e "select count(*) tables from information_schema.tables where table_schema='mall';"
# 期望：100 左右
/opt/app/mysql/bin/mysql -uroot -p'Rain@123' -h127.0.0.1 -e "show variables like 'lower_case_table_names';"
```

## 四、Redis 6.2.17（6379）

```bash
cd /root/pkg && tar xf redis-6.2.17.tar.gz && cd redis-6.2.17
make -j$(nproc) MALLOC=libc        # jemalloc 编译失败时用 libc，见排障章
make PREFIX=/opt/app/redis install
mkdir -p /data/redis/{data,log} /opt/app/redis/conf
chown -R redis:appgrp /data/redis /opt/app/redis
```

```conf
# /opt/app/redis/conf/redis.conf
bind 0.0.0.0
protected-mode yes
port 6379
daemonize no
supervised systemd
pidfile /run/redis.pid
dir /data/redis/data
logfile /data/redis/log/redis.log
requirepass Redis@123

maxmemory 200mb
maxmemory-policy allkeys-lru
appendonly yes
appendfsync everysec
timeout 300
tcp-keepalive 60
slowlog-log-slower-than 10000
```

```ini
# /etc/systemd/system/redis.service
[Unit]
Description=Redis 6.2.17
After=network-online.target

[Service]
Type=notify
User=redis
Group=appgrp
ExecStart=/opt/app/redis/bin/redis-server /opt/app/redis/conf/redis.conf
ExecStop=/opt/app/redis/bin/redis-cli -a Redis@123 shutdown
Restart=on-failure
RestartSec=5
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now redis
systemctl status redis --no-pager
/opt/app/redis/bin/redis-cli -a Redis@123 ping        # PONG
/opt/app/redis/bin/redis-cli -a Redis@123 info memory | grep used_memory_human
```

!!! note "`supervised systemd` 与 `Type=notify` 必须配对"
    `supervised systemd` 让 Redis 通过 sd_notify 告诉 systemd「我好了」；unit 写成 `Type=simple` 也能跑，但 `systemctl start` 会立刻返回，脚本里紧接着连 Redis 可能被拒。

## 五、ZooKeeper 3.8.4（2181/2888/3888）

### 5.1 安装与配置

```bash
cd /root/pkg && tar xf apache-zookeeper-3.8.4-bin.tar.gz -C /opt/app
ln -sfn /opt/app/apache-zookeeper-3.8.4-bin /opt/app/zookeeper
mkdir -p /data/zookeeper/{data,datalog,log} /var/log/zookeeper
echo 1 > /data/zookeeper/data/myid
chown -R zookeeper:appgrp /data/zookeeper /var/log/zookeeper /opt/app/zookeeper

cat > /opt/app/zookeeper/conf/zoo.cfg <<'EOF'
tickTime=2000
initLimit=10
syncLimit=5
dataDir=/data/zookeeper/data
dataLogDir=/data/zookeeper/datalog
clientPort=2181
maxClientCnxns=200
autopurge.snapRetainCount=5
autopurge.purgeInterval=24
# 单机也保留 server.1 行，后续扩集群只需加 server.2/3
server.1=192.168.7.130:2888:3888
4lw.commands.whitelist=ruok,stat,mntr,conf
admin.serverPort=8081
EOF
```

!!! warning "admin.serverPort 与 mall-search 的 8081 撞车"
    ZK 3.5+ 默认开 AdminServer 监听 8080；本篇改到 8081 —— 但 8081 又是 mall-search。**这里必须再改**，否则后启动的那个服务起不来：

```bash
sed -i 's/admin.serverPort=8081/admin.serverPort=18081/' /opt/app/zookeeper/conf/zoo.cfg
grep admin.serverPort /opt/app/zookeeper/conf/zoo.cfg
```

### 5.2 内存与日志参数

ZK 默认吃机器 1/4 内存，必须显式压住：

```bash
cat > /opt/app/zookeeper/conf/java.env <<'EOF'
export SERVER_JVMFLAGS="-Xms256m -Xmx256m -XX:+UseG1GC -XX:MaxGCPauseMillis=20 -Dzookeeper.root.logger=INFO,ROLLINGFILE"
export ZOO_LOG_DIR=/var/log/zookeeper
export ZOO_LOG4J_PROP=INFO,ROLLINGFILE
EOF
```

### 5.3 systemd

```ini
# /etc/systemd/system/zookeeper.service
[Unit]
Description=ZooKeeper 3.8.4 (Kafka coordinator)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=zookeeper
Group=appgrp
Environment=ZOO_LOG_DIR=/var/log/zookeeper
Environment=SERVER_JVMFLAGS=-Xms256m -Xmx256m -XX:+UseG1GC
ExecStart=/opt/app/zookeeper/bin/zkServer.sh start-foreground
Restart=on-failure
RestartSec=10
TimeoutStopSec=30
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now zookeeper
sleep 8
echo ruok | nc 127.0.0.1 2181        # imok
echo stat | nc 127.0.0.1 2181        # 含 Mode: standalone
systemctl status zookeeper --no-pager
```

!!! tip "ZK 起不来的固定排查顺序"
    1. `journalctl -u zookeeper -n 50` 看 Java 异常；
    2. 端口冲突：`ss -lntp | grep -E ':2181|:8080|:18081'`；
    3. 权限：`dataDir` 必须 zookeeper 可写，root 建过目录要重新 chown；
    4. `myid` 是否写了内容（空文件会报 `myid file is missing`）。

## 六、Kafka 3.8.0（9092，ZK 模式）

### 6.1 安装

```bash
cd /root/pkg && tar xf kafka_2.13-3.8.0.tgz -C /opt/app
ln -sfn /opt/app/kafka_2.13-3.8.0 /opt/app/kafka
mkdir -p /data/kafka/logs /var/log/kafka
chown -R kafka:appgrp /data/kafka /var/log/kafka /opt/app/kafka
```

### 6.2 broker 配置

```properties
# /opt/app/kafka/config/server.properties（只列改动项，其余保持默认）
broker.id=0
listeners=PLAINTEXT://0.0.0.0:9092
advertised.listeners=PLAINTEXT://192.168.7.130:9092
num.network.threads=3
num.io.threads=8
socket.send.buffer.bytes=102400
socket.receive.buffer.bytes=102400
socket.request.max.bytes=104857600
log.dirs=/data/kafka/logs
num.partitions=3
num.recovery.threads.per.data.dir=1
offsets.topic.replication.factor=1
transaction.state.log.replication.factor=1
transaction.state.log.min.isr=1
log.retention.hours=72
log.segment.bytes=1073741824
log.retention.check.interval.ms=300000
zookeeper.connect=127.0.0.1:2181
zookeeper.connection.timeout.ms=18000
group.initial.rebalance.delay.ms=0
auto.create.topics.enable=false
delete.topic.enable=true
```

!!! warning "单机必须把副本因子改成 1"
    `offsets.topic.replication.factor` 默认 3，单 broker 会导致 `__consumer_offsets` 创建失败，消费端一直报 `NOT_ENOUGH_REPLICAS`。上面三行 `=1` 就是为单机准备的。

### 6.3 systemd

```ini
# /etc/systemd/system/kafka.service
[Unit]
Description=Kafka 3.8.0 broker
After=network-online.target zookeeper.service
Wants=network-online.target
Requires=zookeeper.service

[Service]
Type=simple
User=kafka
Group=appgrp
Environment=KAFKA_HEAP_OPTS=-Xms512m -Xmx512m
Environment=LOG_DIR=/var/log/kafka
ExecStart=/opt/app/kafka/bin/kafka-server-start.sh /opt/app/kafka/config/server.properties
ExecStop=/opt/app/kafka/bin/kafka-server-stop.sh
Restart=on-failure
RestartSec=15
TimeoutStopSec=60
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now kafka
sleep 20
journalctl -u kafka -n 30 --no-pager | grep -E "started|ERROR"
```

### 6.4 建 topic 与收发验证

```bash
/opt/app/kafka/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 \
  --create --topic mall-log --partitions 3 --replication-factor 1
/opt/app/kafka/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list
# mall-log

# 生产一条
echo "hello-mall $(date)" | /opt/app/kafka/bin/kafka-console-producer.sh \
  --bootstrap-server 127.0.0.1:9092 --topic mall-log

# 另开窗口消费（或加 --timeout-ms 3000 单次取）
/opt/app/kafka/bin/kafka-console-consumer.sh --bootstrap-server 127.0.0.1:9092 \
  --topic mall-log --from-beginning --timeout-ms 3000
```

## 七、Elasticsearch 7.17.4（9200/9300）

### 7.1 安装（绝不能用 root 跑）

```bash
cd /root/pkg && tar xf elasticsearch-7.17.4-linux-x86_64.tar.gz -C /opt/app
ln -sfn /opt/app/elasticsearch-7.17.4 /opt/app/elasticsearch
chown -R elasticsearch:appgrp /opt/app/elasticsearch /data/elasticsearch
```

### 7.2 配置

```yaml
# /opt/app/elasticsearch/config/elasticsearch.yml
cluster.name: mall-es
node.name: node-130
path.data: /data/elasticsearch/data
path.logs: /data/elasticsearch/logs
network.host: 0.0.0.0
http.port: 9200
transport.port: 9300
discovery.type: single-node
bootstrap.memory_lock: true
http.cors.enabled: true
http.cors.allow-origin: "*"
action.destructive_requires_name: true
```

```bash
# 堆内存：7G 机器给 1G，紧的时候压到 768m（必须 Xms=Xmx）
mkdir -p /opt/app/elasticsearch/config/jvm.options.d
cat > /opt/app/elasticsearch/config/jvm.options.d/heap.options <<'EOF'
-Xms1g
-Xmx1g
EOF
chown -R elasticsearch:appgrp /opt/app/elasticsearch /data/elasticsearch
```

```ini
# /etc/systemd/system/elasticsearch.service
[Unit]
Description=Elasticsearch 7.17.4
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=elasticsearch
Group=appgrp
LimitNOFILE=65535
LimitNPROC=4096
LimitMEMLOCK=infinity
ExecStart=/opt/app/elasticsearch/bin/elasticsearch
Restart=on-failure
RestartSec=20
TimeoutStopSec=60

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now elasticsearch
# 首次启动 30~60 秒，别急着重启
for i in $(seq 1 20); do
  curl -s http://127.0.0.1:9200/_cluster/health && break
  sleep 5
done
```

**验证**：

```bash
curl -s http://127.0.0.1:9200 | jq -r '.version.number, .tagline'
curl -s http://127.0.0.1:9200/_cluster/health | jq
# status: green，number_of_nodes: 1
```

!!! warning "启动直接退出，日志里这三条最常见"
    - `max virtual memory areas vm.max_map_count [65530] is too low` → 第 1.2 节没生效，`sysctl -w vm.max_map_count=262144`；
    - `can not run elasticsearch as root` → 用了 root 启动，unit 里必须 `User=elasticsearch`；
    - `failed to obtain node locks` → 上次进程没死透，`pkill -f org.elasticsearch` 后再起。

### 7.3 中文分词（mall 商品搜索需要）

```bash
cd /opt/app/elasticsearch
./bin/elasticsearch-plugin install --batch \
  https://github.com/medcl/elasticsearch-analysis-ik/releases/download/v7.17.4/elasticsearch-analysis-ik-7.17.4.zip
systemctl restart elasticsearch
sleep 30
curl -s "http://127.0.0.1:9200/_cat/plugins?v"
```

!!! note "装完 IK 一定要重启"
    插件是启动时加载的，只装不重启，`_cat/plugins` 能看到但分词不生效。

## 八、Logstash 7.17.4（5044 / 9600）

```bash
cd /root/pkg && tar xf logstash-7.17.4-linux-x86_64.tar.gz -C /opt/app 2>/dev/null || \
tar xf logstash-7.17.4.tar.gz -C /opt/app
ln -sfn /opt/app/logstash-7.17.4 /opt/app/logstash
chown -R logstash:appgrp /opt/app/logstash /data/logstash
```

### 8.1 管道：Kafka → ES

```ruby
# /opt/app/logstash/config/mall-log.conf
input {
  kafka {
    bootstrap_servers => "127.0.0.1:9092"
    topics            => ["mall-log"]
    group_id          => "logstash-mall"
    consumer_threads  => 3
    codec             => json
    auto_offset_reset => "earliest"
  }
}

filter {
  # 统一字段，避免 Kibana 里出现 json.payload 这种难用的结构
  mutate {
    add_field => { "env" => "prod" }
    remove_field => ["@version", "event"]
  }
  date {
    match  => ["timestamp", "ISO8601"]
    target => "@timestamp"
  }
}

output {
  elasticsearch {
    hosts    => ["http://127.0.0.1:9200"]
    index    => "mall-log-%{+YYYY.MM.dd}"
    # 单节点无认证，生产加 user/password
  }
  # 调试期打开，上线关掉
  # stdout { codec => rubydebug }
}
```

### 8.2 堆内存与 systemd

```bash
sed -i 's/^-Xms.*/-Xms256m/; s/^-Xmx.*/-Xmx256m/' /opt/app/logstash/config/jvm.options
grep -E "^-Xm" /opt/app/logstash/config/jvm.options
```

```ini
# /etc/systemd/system/logstash.service
[Unit]
Description=Logstash 7.17.4
After=network-online.target elasticsearch.service kafka.service
Wants=network-online.target

[Service]
Type=simple
User=logstash
Group=appgrp
ExecStart=/opt/app/logstash/bin/logstash -f /opt/app/logstash/config/mall-log.conf --path.settings /opt/app/logstash/config
Restart=on-failure
RestartSec=20
TimeoutStopSec=60
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now logstash
sleep 40
curl -s http://127.0.0.1:9600 | jq '.version, .http_address'
journalctl -u logstash -n 20 --no-pager
```

## 九、Kibana 7.17.4（5601）

```bash
cd /root/pkg && tar xf kibana-7.17.4-linux-x86_64.tar.gz -C /opt/app
ln -sfn /opt/app/kibana-7.17.4-linux-x86_64 /opt/app/kibana
chown -R kibana:appgrp /opt/app/kibana
```

```yaml
# /opt/app/kibana/config/kibana.yml
server.port: 5601
server.host: "0.0.0.0"
server.name: "mall-kibana"
elasticsearch.hosts: ["http://127.0.0.1:9200"]
i18n.locale: "zh-CN"
logging.dest: /var/log/kibana/kibana.log
```

```ini
# /etc/systemd/system/kibana.service
[Unit]
Description=Kibana 7.17.4
After=network-online.target elasticsearch.service
Requires=elasticsearch.service

[Service]
Type=simple
User=kibana
Group=appgrp
ExecStart=/opt/app/kibana/bin/kibana --config /opt/app/kibana/config/kibana.yml
Restart=on-failure
RestartSec=20
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
mkdir -p /var/log/kibana && chown kibana:appgrp /var/log/kibana
systemctl daemon-reload && systemctl enable --now kibana
sleep 30
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:5601/app/kibana   # 200
```

浏览器访问 `http://192.168.7.130:5601`，Stack Management → 索引模式 → 建 `mall-log-*`（时间字段 `@timestamp`），Discover 里能看到 mall 的日志。

!!! note "「Kibana server is not ready yet」怎么办"
    这是 Kibana 还没连上 ES 或 ES 还没 green。等 30 秒刷一次；超过 2 分钟就查 `journalctl -u kibana -n 50`，看是不是 `Unable to connect to Elasticsearch`（多半是 ES 挂了或 `elasticsearch.hosts` 写错端口）。

## 十、Filebeat 7.17.4（日志采集）

```bash
cd /root/pkg && tar xf filebeat-7.17.4-linux-x86_64.tar.gz -C /opt/app
ln -sfn /opt/app/filebeat-7.17.4-linux-x86_64 /opt/app/filebeat
chown -R root:appgrp /opt/app/filebeat
```

```yaml
# /opt/app/filebeat/filebeat.yml
filebeat.inputs:
  - type: log
    enabled: true
    paths:
      - /var/log/mall/*.log
    fields:
      app: mall
      env: prod
    fields_under_root: true
    multiline:
      pattern: '^\d{4}-\d{2}-\d{2}'
      negate: true
      match: after
    json.keys_under_root: true
    json.overwrite_keys: true

processors:
  - add_host_metadata: ~

output.kafka:
  hosts: ["192.168.7.130:9092"]
  topic: "mall-log"
  partition.round_robin:
    reachable_only: true
  required_acks: 1
  compression: gzip
  max_message_bytes: 1000000

logging.level: info
logging.to_files: true
logging.files:
  path: /var/log/filebeat
  name: filebeat
  keepfiles: 5
```

```ini
# /etc/systemd/system/filebeat.service
[Unit]
Description=Filebeat 7.17.4
After=network-online.target kafka.service
Wants=network-online.target

[Service]
Type=simple
User=root
ExecStart=/opt/app/filebeat/filebeat -c /opt/app/filebeat/filebeat.yml
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
mkdir -p /var/log/filebeat
systemctl daemon-reload && systemctl enable --now filebeat
journalctl -u filebeat -n 20 --no-pager | grep -Ei "error|kafka"
sleep 10
curl -s "http://127.0.0.1:9200/_cat/indices/mall-log-*?v"
```

!!! warning "Filebeat 读日志的权限坑"
    应用日志由 root 或 appgrp 写，Filebeat 用 root 读最省事；如果坚持非 root，必须保证日志文件对 filebeat 用户可读（644），否则报 `permission denied` 却不会重试成功。

## 十一、mall 原生依赖：MongoDB 5.0 与 RabbitMQ 3.10

### 11.1 MongoDB

```bash
cd /root/pkg && tar xf mongodb-linux-x86_64-rhel80-5.0.24.tgz -C /opt/app
ln -sfn /opt/app/mongodb-linux-x86_64-rhel80-5.0.24 /opt/app/mongodb
mkdir -p /data/mongodb/{db,log} && chown -R mongo:appgrp /data/mongodb
cat > /etc/mongod.conf <<'EOF'
storage:
  dbPath: /data/mongodb/db
systemLog:
  destination: file
  path: /data/mongodb/log/mongod.log
  logAppend: true
net:
  port: 27017
  bindIp: 0.0.0.0
processManagement:
  fork: false
EOF
```

```ini
# /etc/systemd/system/mongodb.service
[Unit]
Description=MongoDB 5.0.24
After=network-online.target

[Service]
Type=simple
User=mongo
Group=appgrp
ExecStart=/opt/app/mongodb/bin/mongod --config /etc/mongod.conf
Restart=on-failure
RestartSec=10
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now mongodb
sleep 5
/opt/app/mongodb/bin/mongosh --quiet --eval 'db.runCommand({ping:1})' 2>/dev/null || \
  /opt/app/mongodb/bin/mongo --quiet --eval 'db.runCommand({ping:1})'
```

### 11.2 RabbitMQ

```bash
cd /root/pkg && tar xf rabbitmq-server-generic-unix-3.10.5.tar.xz -C /opt/app
ln -sfn /opt/app/rabbitmq_server-3.10.5 /opt/app/rabbitmq
mkdir -p /data/rabbitmq/{mnesia,log} /var/log/rabbitmq
chown -R rabbitmq:appgrp /data/rabbitmq /var/log/rabbitmq /opt/app/rabbitmq
```

```ini
# /etc/systemd/system/rabbitmq.service
[Unit]
Description=RabbitMQ 3.10.5
After=network-online.target

[Service]
Type=simple
User=rabbitmq
Group=appgrp
Environment=RABBITMQ_MNESIA_BASE=/data/rabbitmq/mnesia
Environment=RABBITMQ_LOG_BASE=/var/log/rabbitmq
ExecStart=/opt/app/rabbitmq/sbin/rabbitmq-server
ExecStop=/opt/app/rabbitmq/sbin/rabbitmqctl stop
Restart=on-failure
RestartSec=15

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now rabbitmq
sleep 15
/opt/app/rabbitmq/sbin/rabbitmqctl status | head -20
/opt/app/rabbitmq/sbin/rabbitmq-plugins enable rabbitmq_management
curl -s -u guest:guest http://127.0.0.1:15672/api/overview | jq '.rabbitmq_version'
```

!!! warning "Erlang cookie 权限"
    `/var/lib/rabbitmq/.erlang.cookie`（或本机 home 下）必须是 `400` 且属主 rabbitmq，否则 `rabbitmqctl` 报 `unable to connect to node`。

## 十二、mall 应用部署（8080 / 8085 / 8081）

### 12.1 打包

```bash
cd /opt/app/mall-src
mvn -DskipTests clean package -pl mall-admin,mall-portal,mall-search -am
ls -lh mall-admin/target/*.jar mall-portal/target/*.jar mall-search/target/*.jar
```

!!! note "先 install 公共模块"
    直接 `package` 可能报找不到 `mall-common` / `mall-mbg` / `mall-security`，先执行一次 `mvn -DskipTests install -pl mall-common,mall-mbg,mall-security -am`，再打三个应用。

### 12.2 生产配置

三个服务的 `application-prod.yml` 都要改连接（以 mall-admin 为例，其余同理改端口与库名）：

```yaml
# mall-admin/src/main/resources/application-prod.yml
spring:
  datasource:
    url: jdbc:mysql://127.0.0.1:3306/mall?useUnicode=true&characterEncoding=utf-8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true
    username: mall
    password: Mall@123
    druid:
      initial-size: 5
      min-idle: 5
      max-active: 20
  data:
    mongodb:
      uri: mongodb://127.0.0.1:27017/mall-port
  redis:
    host: 127.0.0.1
    port: 6379
    password: Redis@123
    database: 0

logstash:
  host: 127.0.0.1

aliyun:
  oss:
    endpoint: oss-cn-beijing.aliyuncs.com
```

!!! warning "mall-search 的 ES 版本必须对得上"
    `mall-search` 用 Spring Data Elasticsearch，7.17.4 对应客户端版本要匹配；启动报 `Unsupported transport protocol` 基本都是客户端与 ES 大版本不一致，别去升 ES，改 pom 里的 client 版本。

### 12.3 systemd 托管三个服务

```ini
# /etc/systemd/system/mall-admin.service
[Unit]
Description=mall-admin (8080)
After=network-online.target mysql.service redis.service mongodb.service rabbitmq.service

[Service]
Type=simple
User=mall
Group=appgrp
WorkingDirectory=/opt/app/mall
Environment=JAVA_HOME=/usr/lib/jvm/jre-1.8.0-openjdk
ExecStart=/usr/bin/java -Xms256m -Xmx384m -Duser.timezone=Asia/Shanghai \
  -jar /opt/app/mall/mall-admin.jar --spring.profiles.active=prod
Restart=on-failure
RestartSec=15
SuccessExitStatus=143
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

`mall-portal.service`、`mall-search.service` 只改 `Description`、jar 名、端口即可（portal 8085、search 8081）。

```bash
useradd -r -s /sbin/nologin -g appgrp -d /opt/app/mall mall 2>/dev/null
mkdir -p /opt/app/mall /var/log/mall
cp mall-admin/target/mall-admin-1.0-SNAPSHOT.jar /opt/app/mall/mall-admin.jar
cp mall-portal/target/mall-portal-1.0-SNAPSHOT.jar /opt/app/mall/mall-portal.jar
cp mall-search/target/mall-search-1.0-SNAPSHOT.jar /opt/app/mall/mall-search.jar
chown -R mall:appgrp /opt/app/mall /var/log/mall
systemctl daemon-reload
systemctl enable --now mall-admin mall-portal mall-search
```

### 12.4 前端

```bash
cd /opt/app && git clone --depth 1 https://github.com/macrozheng/mall-admin-web.git
cd mall-admin-web
# 内网无 npm 源时先配镜像
npm config set registry https://registry.npmmirror.com
npm install && npm run build
mkdir -p /data/www && rsync -a dist/ /data/www/mall-admin/
chown -R nginx:appgrp /data/www 2>/dev/null || true
```

前端 `config/prod.env.js` 里的 `BASE_API` 改成 `/admin-api`，与 Nginx 的 location 对齐，否则页面能开但接口全 404。

**验证**：

```bash
ss -lntp | grep -E ':8080|:8085|:8081'
curl -s -o /dev/null -w "admin=%{http_code}\n" http://127.0.0.1:8080/swagger-ui.html
curl -s -o /dev/null -w "portal=%{http_code}\n" http://127.0.0.1:8085/swagger-ui.html
curl -s -o /dev/null -w "search=%{http_code}\n" http://127.0.0.1:8081/swagger-ui.html
curl -s -o /dev/null -w "nginx=%{http_code}\n" http://127.0.0.1/
tail -20 /var/log/mall/mall-admin.log
```

!!! note "mall 的日志目录要自己配"
    默认 SpringBoot 打到 stdout（被 journald 收走），要在 `logback-spring.xml` 里加 `RollingFileAppender` 到 `/var/log/mall/mall-admin.log`，Filebeat 才有文件可采。这一步不做，Kafka 就没有日志流，后面的验收会卡住。

## 十三、Prometheus + Grafana 监控（全链路）

### 13.1 exporter 清单

| exporter | 版本 | 监听 | 抓什么 |
| --- | --- | --- | --- |
| node_exporter | 1.8.2 | 9100 | CPU、内存、磁盘、网络、负载 |
| mysqld_exporter | 0.15.1 | 9104 | 连接数、QPS、慢查询、缓冲池命中 |
| redis_exporter | 1.62.0 | 9121 | 命中率、内存、连接、阻塞 |
| nginx-prometheus-exporter | 1.3.0 | 9113 | 连接数、请求数、状态码（读 stub_status） |
| kafka_exporter | 1.7.0 | 9308 | topic offset、分区、积压、ISR |
| elasticsearch_exporter | 1.7.0 | 9114 | 集群状态、分片、JVM 堆、索引文档数 |

```bash
mkdir -p /opt/app/{prometheus,grafana} /data/prometheus /data/grafana /root/pkg/exp && cd /root/pkg/exp
base=https://github.com/prometheus
curl -LO $base/prometheus/releases/download/v2.55.1/prometheus-2.55.1.linux-amd64.tar.gz
curl -LO $base/node_exporter/releases/download/v1.8.2/node_exporter-1.8.2.linux-amd64.tar.gz
curl -LO $base/mysqld_exporter/releases/download/v0.15.1/mysqld_exporter-0.15.1.linux-amd64.tar.gz
curl -LO $base/elasticsearch_exporter/releases/download/v1.7.0/elasticsearch_exporter-1.7.0.linux-amd64.tar.gz
curl -LO https://github.com/oliver006/redis_exporter/releases/download/v1.62.0/redis_exporter-v1.62.0.linux-amd64.tar.gz
curl -LO https://github.com/nginx/nginx-prometheus-exporter/releases/download/v1.3.0/nginx-prometheus-exporter_1.3.0_linux_amd64.tar.gz
curl -LO https://github.com/danielqsj/kafka_exporter/releases/download/v1.7.0/kafka_exporter-1.7.0.linux-amd64.tar.gz
curl -LO https://dl.grafana.com/oss/release/grafana-11.3.0.linux-amd64.tar.gz

tar xf prometheus-2.55.1.linux-amd64.tar.gz -C /opt/app && ln -sfn /opt/app/prometheus-2.55.1.linux-amd64 /opt/app/prometheus
tar xf grafana-11.3.0.linux-amd64.tar.gz -C /opt/app && ln -sfn /opt/app/grafana-11.3.0 /opt/app/grafana
```

exporter 二进制统一放 `/opt/app/exp`，省得建一堆目录：

```bash
mkdir -p /opt/app/exp
for f in node_exporter-1.8.2.linux-amd64.tar.gz mysqld_exporter-0.15.1.linux-amd64.tar.gz \
         elasticsearch_exporter-1.7.0.linux-amd64.tar.gz redis_exporter-v1.62.0.linux-amd64.tar.gz \
         kafka_exporter-1.7.0.linux-amd64.tar.gz; do
  tar xf $f -C /tmp && cp /tmp/*/$(echo $f | sed 's/-[0-9].*//;s/_v[0-9].*//')* /opt/app/exp/ 2>/dev/null
done
tar xf nginx-prometheus-exporter_1.3.0_linux_amd64.tar.gz -C /opt/app/exp
ls -l /opt/app/exp
```

> 上面这条循环在包名和目录名不完全规则时会漏文件，稳妥做法是解压后 `find /tmp -name "*_exporter" -o -name "nginx-prometheus-exporter"` 手动 `cp` 到 `/opt/app/exp`。

### 13.2 MySQL / Redis 监控账号

```bash
/opt/app/mysql/bin/mysql -uroot -p'Rain@123' -h127.0.0.1 <<'SQL'
CREATE USER IF NOT EXISTS 'exporter'@'127.0.0.1' IDENTIFIED BY 'Exp@123';
GRANT PROCESS, REPLICATION CLIENT, SELECT ON *.* TO 'exporter'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

cat > /opt/app/exp/mysqld_exporter.cnf <<'EOF'
[client]
user=exporter
password=Exp@123
host=127.0.0.1
port=3306
EOF
chmod 600 /opt/app/exp/mysqld_exporter.cnf
```

### 13.3 各 exporter 的 systemd

```ini
# /etc/systemd/system/node-exporter.service
[Unit]
Description=Node Exporter
After=network-online.target

[Service]
Type=simple
User=prometheus
ExecStart=/opt/app/exp/node_exporter \
  --collector.systemd --collector.processes \
  --web.listen-address=:9100
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/mysqld-exporter.service
[Unit]
Description=MySQLd Exporter
After=network-online.target mysql.service

[Service]
Type=simple
User=prometheus
ExecStart=/opt/app/exp/mysqld_exporter --config.my-cnf=/opt/app/exp/mysqld_exporter.cnf
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/redis-exporter.service
[Unit]
Description=Redis Exporter
After=network-online.target redis.service

[Service]
Type=simple
User=prometheus
ExecStart=/opt/app/exp/redis_exporter -redis.addr=127.0.0.1:6379 -redis.password=Redis@123
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/nginx-exporter.service
[Unit]
Description=Nginx Prometheus Exporter
After=network-online.target nginx.service

[Service]
Type=simple
User=prometheus
ExecStart=/opt/app/exp/nginx-prometheus-exporter -nginx.scrape-uri=http://127.0.0.1:18080/nginx_status
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/kafka-exporter.service
[Unit]
Description=Kafka Exporter
After=network-online.target kafka.service

[Service]
Type=simple
User=prometheus
ExecStart=/opt/app/exp/kafka_exporter --kafka.server=127.0.0.1:9092 --group.filter=".*"
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/elasticsearch-exporter.service
[Unit]
Description=Elasticsearch Exporter
After=network-online.target elasticsearch.service

[Service]
Type=simple
User=prometheus
ExecStart=/opt/app/exp/elasticsearch_exporter --es.uri=http://127.0.0.1:9200
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
chmod +x /opt/app/exp/*
chown -R prometheus:appgrp /opt/app/exp /data/prometheus /data/grafana /opt/app/prometheus /opt/app/grafana
systemctl daemon-reload
systemctl enable --now node-exporter mysqld-exporter redis-exporter nginx-exporter kafka-exporter elasticsearch-exporter
for p in 9100 9104 9121 9113 9308 9114; do
  printf "%s: " $p; curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:$p/metrics
done
```

### 13.4 prometheus.yml

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    instance: mall-130

alerting:
  alertmanagers: []          # 本篇只用 Grafana 告警，如需 Alertmanager 再补

rule_files:
  - /opt/app/prometheus/rules/mall-alert.yml

scrape_configs:
  - job_name: node
    static_configs:
      - targets: ['127.0.0.1:9100']

  - job_name: mysql
    static_configs:
      - targets: ['127.0.0.1:9104']

  - job_name: redis
    static_configs:
      - targets: ['127.0.0.1:9121']

  - job_name: nginx
    static_configs:
      - targets: ['127.0.0.1:9113']

  - job_name: kafka
    static_configs:
      - targets: ['127.0.0.1:9308']

  - job_name: elasticsearch
    static_configs:
      - targets: ['127.0.0.1:9114']

  - job_name: mall-app
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['127.0.0.1:8080', '127.0.0.1:8085', '127.0.0.1:8081']
```

!!! note "mall-app 这个 job 要开 Spring Boot Actuator"
    mall 默认没暴露 `/actuator/prometheus`。要么在三个服务里加 `management.endpoints.web.exposure.include=health,info,prometheus` 与 `micrometer-registry-prometheus` 依赖，要么先把这段删掉，别让它一直 DOWN 拉低整体健康度。

### 13.5 告警规则

```yaml
# /opt/app/prometheus/rules/mall-alert.yml
groups:
  - name: mall-infra
    rules:
      - alert: ServiceDown
        expr: up == 0
        for: 2m
        labels: { severity: critical }
        annotations:
          summary: "{{ $labels.job }} 抓取失败"
          description: "{{ $labels.instance }} 已 2 分钟无响应"

      - alert: DiskSpaceHigh
        expr: (node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"}) < 0.15
        for: 10m
        labels: { severity: warning }
        annotations:
          summary: "根分区可用低于 15%"

      - alert: MemoryHigh
        expr: (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) > 0.90
        for: 5m
        labels: { severity: warning }
        annotations:
          summary: "内存使用超过 90%，注意 OOM"

      - alert: ESClusterNotGreen
        expr: elasticsearch_cluster_health_status{color="green"} == 0
        for: 5m
        labels: { severity: warning }
        annotations:
          summary: "ES 集群非 green 状态"

      - alert: KafkaConsumerLag
        expr: kafka_consumergroup_lag > 10000
        for: 10m
        labels: { severity: warning }
        annotations:
          summary: "Kafka 消费积压 {{ $value }}"

      - alert: RedisMemoryHigh
        expr: redis_memory_used_bytes / redis_memory_max_bytes > 0.85
        for: 5m
        labels: { severity: warning }
        annotations:
          summary: "Redis 内存超过 maxmemory 85%"
```

```ini
# /etc/systemd/system/prometheus.service
[Unit]
Description=Prometheus 2.55.1
After=network-online.target

[Service]
Type=simple
User=prometheus
ExecStart=/opt/app/prometheus/prometheus \
  --config.file=/opt/app/prometheus/prometheus.yml \
  --storage.tsdb.path=/data/prometheus \
  --storage.tsdb.retention.time=15d \
  --web.listen-address=:9090
Restart=on-failure
RestartSec=10
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
```

```bash
mkdir -p /opt/app/prometheus/rules
# 把上面两份 yaml 写进 /opt/app/prometheus/prometheus.yml 与 rules/mall-alert.yml
/opt/app/prometheus/promtool check config /opt/app/prometheus/prometheus.yml
systemctl daemon-reload && systemctl enable --now prometheus
sleep 20
curl -s http://127.0.0.1:9090/-/healthy
curl -s 'http://127.0.0.1:9090/api/v1/targets' | jq -r '.data.activeTargets[] | "\(.labels.job)\t\(.health)"'
```

### 13.6 Grafana

```bash
mkdir -p /opt/app/grafana/conf /opt/app/grafana/data /opt/app/grafana/log
cat > /opt/app/grafana/conf/custom.ini <<'EOF'
[server]
http_port = 3000
domain = 192.168.7.130
root_url = http://192.168.7.130:3000/
[paths]
data = /opt/app/grafana/data
logs = /opt/app/grafana/log
[security]
admin_user = admin
admin_password = Grafana@123
[analytics]
reporting_enabled = false
check_for_updates = false
EOF
chown -R grafana:appgrp /opt/app/grafana
```

```ini
# /etc/systemd/system/grafana.service
[Unit]
Description=Grafana 11.3.0
After=network-online.target prometheus.service

[Service]
Type=simple
User=grafana
Group=appgrp
ExecStart=/opt/app/grafana/bin/grafana-server \
  --config=/opt/app/grafana/conf/custom.ini \
  --homepath=/opt/app/grafana
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now grafana
sleep 10
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:3000/login   # 200
```

浏览器登录 `http://192.168.7.130:3000`（admin / Grafana@123），加数据源 `Prometheus` → `http://127.0.0.1:9090`，然后导入社区大盘：

| 面板 | Grafana.com ID | 用途 |
| --- | --- | --- |
| Node Exporter Full | 1860 | 主机 CPU/内存/磁盘/网络 |
| MySQL Overview | 7362 | 连接、QPS、慢查询 |
| Redis Dashboard | 11835 | 命中率、内存、keyspace |
| Kafka Exporter Overview | 7589 | topic 速率与积压 |
| Elasticsearch | 4358 | 集群健康、分片、JVM |

!!! warning "导入大盘前先确认数据源的指标名"
    社区面板依赖特定 metric 名（如 `node_cpu_seconds_total`），exporter 版本差异会导致空图。导入后先看一两个 panel 有没有数，再决定改查询还是换面板。

## 十四、验收清单（照着敲，全绿才算完）

| # | 检查项 | 命令 | 期望 |
| --- | --- | --- | --- |
| 1 | Nginx 版本与端口 | `nginx -v`、`ss -lntp \| grep -E ':80\|:18080'` | 1.28.3，两个端口都 LISTEN |
| 2 | Nginx 反代 | `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1/admin-api/swagger-ui.html` | 200 |
| 3 | MySQL | `mysqladmin -umall -p'Mall@123' -h127.0.0.1 ping` | `mysqld is alive` |
| 4 | 数据导入 | `select count(*) from information_schema.tables where table_schema='mall'` | ≥ 90 |
| 5 | Redis | `redis-cli -a Redis@123 ping` | `PONG` |
| 6 | ZooKeeper | `echo ruok \| nc 127.0.0.1 2181` | `imok` |
| 7 | Kafka topic | `kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --describe --topic mall-log` | 3 分区、ISR 完整 |
| 8 | Kafka 收发 | 生产者发一条 + 消费者 `--from-beginning` | 收到同一条 |
| 9 | ES 健康 | `curl -s :9200/_cluster/health` | `status: green` |
| 10 | ES 分词 | `_analyze` 用 `ik_max_word` 切「小米手机」 | 返回多个 token |
| 11 | Logstash | `curl -s :9600` | 返回 version |
| 12 | 日志入库 | `curl -s ":9200/_cat/indices/mall-log-*?v"` | 有当天索引，docs.count 增长 |
| 13 | Kibana | `curl -o /dev/null -w "%{http_code}" :5601/app/kibana` | 200 |
| 14 | 三个应用 | `curl -o /dev/null -w "%{http_code}" :8080/:8085/:8081` swagger | 三个 200 |
| 15 | 前端页面 | 浏览器访问 `http://192.168.7.130/` | 登录页正常，能登录 |
| 16 | 业务链路 | 后台加商品 → 前台搜索 | 搜到刚加的商品（走 ES） |
| 17 | 监控抓取 | `/api/v1/targets` 全部 `up` | 无 DOWN（除刻意关掉的） |
| 18 | 告警生效 | 停掉 redis → 看 Prometheus Alerts | `ServiceDown` pending→firing |
| 19 | 开机自启 | `systemctl is-enabled nginx mysql redis zookeeper kafka elasticsearch logstash kibana prometheus grafana` | 全部 `enabled` |
| 20 | 重启自愈 | `reboot` 后等 3 分钟重跑 1~6 项 | 全部恢复 |

## 十五、排障手册（都是这套组合里真实会撞的）

| 现象 | 原因 | 解法 |
| --- | --- | --- |
| `mysqld: error while loading shared libraries: libncurses.so.5` | 5.7 官方包依赖 ncurses5，新系统只有 ncurses6 | `dnf install ncurses-compat-libs`，再 `ldd mysqld | grep "not found"` 确认 |
| `Job for mysql.service failed ... status=203/EXEC` | unit 里 ExecStart 路径错，或 SELinux 拦执行 | `ls -l` 核对路径；`ausearch -m avc -ts recent` 看拒绝 |
| MySQL 起但 `mysql.sock` 连不上 | `[client]` 段 socket 与新配置不一致 | 客户端统一加 `--socket=/data/mysql/mysql.sock` |
| Redis `make` 报 `jemalloc` 相关错误 | 缺 jemalloc 头文件 | `make MALLOC=libc` |
| Redis 启动立刻退出 | 配置里 `daemonize yes` 与 systemd 冲突 | 改 `daemonize no`，用 `supervised systemd` |
| ZK `myid file is missing` | myid 文件空或不存在 | `echo 1 > /data/zookeeper/data/myid`，注意属主 |
| ZK 起不来且日志无异常 | AdminServer 端口与别的服务撞（8080/8081） | `admin.serverPort=18081` |
| Kafka `NOT_ENOUGH_REPLICAS` / `__consumer_offsets` 建不出来 | 单 broker 但副本因子是 3 | 三个 `*.replication.factor=1` |
| Kafka 客户端连不上但服务是起的 | `advertised.listeners` 写了 localhost | 改成客户端能访问的 IP |
| ES `max virtual memory areas ... too low` | `vm.max_map_count` 没生效 | `sysctl -w vm.max_map_count=262144` 并写进 sysctl.d |
| ES `can not run elasticsearch as root` | 用 root 启动 | unit 加 `User=elasticsearch` |
| ES 启动后立刻退出，日志 `failed to obtain node locks` | 旧进程未退干净 | `pkill -f org.elasticsearch`；确认 `path.data` 没被两个实例共用 |
| Kibana 页面一直 `server is not ready yet` | ES 未 green 或 hosts 配错 | `curl :9200` 先确认；再看 `journalctl -u kibana` |
| Logstash 起不来，日志 `Failed to install plugin` / `Permission denied /usr/share/logstash` | 用了包管理器的路径假设 | 用 tar 包目录启动，`--path.settings` 指到自己的 config |
| Filebeat 不投递，`kafka: client has run out of available brokers` | advertised.listeners 不可达或 topic 不存在 | 先手工 `kafka-console-producer` 验证；`auto.create.topics.enable=false` 时先建 topic |
| 应用日志里没有文件输出 | logback 只配了 console appender | 加 RollingFileAppender 指向 `/var/log/mall/` |
| 前端能开但接口 404 | `BASE_API` 与 Nginx location 前缀不一致 | 统一成 `/admin-api`、`/portal-api`、`/search-api` |
| 整机突然卡死、ES 被杀 | 内存超卖触发 OOM Killer | `journalctl -k \| grep -i "out of memory"`；降 ES/Kafka 堆，加 swap |
| Grafana 面板空图 | dashboard 指标名与 exporter 版本不匹配 | 先 `curl :9100/metrics` 确认指标名，再改 panel query |

!!! tip "统一看日志的姿势"
    ```bash
    journalctl -u <服务> -n 100 --no-pager -o cat
    systemctl status <服务> --no-pager -l
    ```
    systemd 托管的服务先看这两条，比翻组件自己的日志快得多；组件日志（`/data/*/log`）再看细节。

## 十六、资源预算与取舍

### 16.1 全量方案的内存账（单位 MB）

| 组件 | 常驻估算 | 说明 |
| --- | --- | --- |
| Nginx | 30 | 4 worker |
| MySQL | 450 | buffer 256 + 连接与线程 |
| Redis | 200 | maxmemory 200 |
| ZooKeeper | 320 | 堆 256 + 元空间 |
| Kafka | 750 | 堆 512 + page cache 不计入 |
| Elasticsearch | 1300 | 堆 1G + Lucene 直接内存 |
| Logstash | 520 | 堆 256 + JVM 开销 |
| Kibana | 450 | Node 进程 |
| Filebeat | 80 | |
| MongoDB | 250 | WiredTiger 缓存默认偏大，可调 |
| RabbitMQ | 260 | Erlang VM |
| mall × 3 | 1200 | 每进程 384 堆 + 开销 |
| Prometheus + Grafana + exporters | 500 | |
| 系统与现有服务 | 2800 | mkdocs、Docker、webvirt 等 |
| **合计** | **≈ 8.9G** | 物理 7.3G + swap 4G 才够，且会频繁换页 |

### 16.2 两套可执行方案

| 方案 | 做法 | 适合 |
| --- | --- | --- |
| A 全量（推荐先做） | 加 4G swap；ES 堆 1g、Kafka 512m、三个应用各 384m；先把 130 上非必要服务（webvirt、Portainer、k3s 类）`systemctl stop` 并 disable | 要完整复现清单，接受响应变慢 |
| B 精简（更稳） | 停用 mall-search（搜索页降级为数据库查询）；Kibana 按需启；ES 堆压到 768m；Logstash 只在演示时启 | 只验收中间件与监控，不跑全业务 |
| C 拆机（最接近生产） | 用 130 上的 KVM 再起 2 台虚机：一台跑 ELK，一台跑 Kafka+ZK，130 只跑 Nginx/MySQL/Redis/应用/监控 | 有 8G+ 空闲内存时最优，但 4C 物理机上虚机 CPU 会互相抢 |

> 结论：**7.3G 单机不要硬上全量**。要么先按 A 加 swap 并停掉无关服务，要么按 B 砍掉 search 与 Kibana 常驻，跑通链路再逐步加回。

## 十七、上线检查清单

- [ ] 系统基线：`sysctl` 五项生效、`limits` 生效、swap 已启用、chronyd 同步、时区 Asia/Shanghai
- [ ] 目录规范：程序在 `/opt/app`、数据在 `/data`、日志在 `/var/log`，属主全部正确
- [ ] 每个组件都有 systemd unit，`systemctl is-enabled` 全为 enabled
- [ ] 所有 unit 都写了 `LimitNOFILE`，ES/ZK/Kafka 都显式限了堆
- [ ] 所有服务非 root 运行（除 Filebeat 因读日志需要）
- [ ] 80/443 由 1.28 接管，系统 1.24 已 disable 且配置有备份
- [ ] stub_status 只监听 127.0.0.1:18080，未暴露公网
- [ ] MySQL 有独立业务账号与只读监控账号，root 密码已改
- [ ] Redis 设了 `requirepass` 与 `maxmemory-policy`
- [ ] Kafka 单机副本因子全 1，topic 预先建好，未开自动建 topic
- [ ] ES 单节点模式、`bootstrap.memory_lock` 与 `LimitMEMLOCK` 匹配
- [ ] 日志链路端到端验证：写一条 → Kibana 能查到
- [ ] Prometheus 全部 target UP，告警规则 `promtool check` 通过
- [ ] Grafana 有主机 + 四个中间件面板，能看到实时曲线
- [ ] 做一次 `reboot`，3 分钟后全部服务自动恢复
- [ ] 做一次故障演练：`systemctl stop redis` → 告警触发 → 启动恢复
- [ ] 备份策略：`/data/mysql` 每日 `mysqldump`、ES 快照、配置目录纳入 git

## 附：本篇产出的快捷命令

```bash
# 一键看全套状态
for s in nginx mysql redis zookeeper kafka elasticsearch logstash kibana filebeat \
         mongodb rabbitmq mall-admin mall-portal mall-search prometheus grafana; do
  printf "%-14s %s\n" "$s" "$(systemctl is-active $s 2>/dev/null)"
done

# 一键看端口
ss -lntp | grep -E ':(80|443|18080|3306|6379|2181|2888|3888|9092|9200|9300|5601|27017|5672|8080|8081|8085|9090|3000|9100|9104|9121|9113|9308|9114) '

# 一键看内存占用 Top10
ps -eo pid,comm,rss --sort=-rss | head -11
```
