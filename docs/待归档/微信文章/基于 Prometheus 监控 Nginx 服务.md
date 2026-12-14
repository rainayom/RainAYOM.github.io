---
title: "基于 Prometheus 监控 Nginx 服务"
author: "非凡wang咖"
date: 2026-12-02
source: https://mp.weixin.qq.com/s/YCahg5KMf8M9rziTTJK2yw
tags: [wechat]
---
![](基于 Prometheus 监控 Nginx 服务/img_001.png)

**Prometheus** 是一套开源的系统与服务监控告警框架，最初由 SoundCloud 于 2012 年开发，2016 年加入 CNCF（Cloud Native Computing Foundation），是继 Kubernetes 之后第二个从 CNCF 毕业的项目。其核心设计思想是**基于时间序列的拉取（Pull）模型**：Prometheus Server 周期性地通过 HTTP 主动抓取（scrape）被监控目标暴露的指标端点。

**Nginx** 是当前互联网使用最广泛的 Web 服务器与反向代理服务器之一。它内置了一个名为 `ngx_http_stub_status_module` 的状态模块，可以暴露一组基础的运行时统计信息（活跃连接数、累计接受/处理连接数、累计请求数等）。

**"Prometheus 监控 Nginx 服务"** 指的就是：让 Prometheus 周期性抓取 Nginx 暴露的指标，将其存储为时间序列，并借助 PromQL 查询、告警规则（Alerting Rules）和 Grafana 可视化，形成对 Nginx 服务的可观测闭环。

## 实验原理

**（1）Prometheus 监控模型**

Prometheus 采用 **Pull（拉取）模型**：Prometheus Server 周期性向被监控目标（Target）的 `/metrics` HTTP 端点发起 GET 请求，解析返回的文本格式指标（OpenMetrics 文本格式），写入本地时序数据库（TSDB）。其核心组件包括：

- **Prometheus Server**：抓取、存储、查询（PromQL）；
- **Exporter**：将不易直接暴露指标的服务（如 Nginx、MySQL、Node）转换为 Prometheus 可识别的 `/metrics` 格式；
- **Alertmanager**：接收告警并路由（本实验选做）；
- **Grafana**：从 Prometheus 查询数据并可视化。

**（2）Nginx 的内建状态模块 `stub_status`**

Nginx 自身不直接输出 Prometheus 格式指标，但可通过 `ngx_http_stub_status_module` 模块暴露一个纯文本状态页，内容包含：

![](基于 Prometheus 监控 Nginx 服务/img_002.png)

**（3）nginx-prometheus-exporter 的作用**

Exporter 定期抓取 `stub_status` 页面，将其转换为标准 Prometheus 指标（如 `nginx_connections_active`、`nginx_http_requests_total`），并在 `:9113/metrics` 暴露给 Prometheus 抓取。**这一层"翻译"是 Pull 模型适配非标准指标源的关键机制。**

### 实验架构图

![](基于 Prometheus 监控 Nginx 服务/img_003.png)

### 数据流时序图

![](基于 Prometheus 监控 Nginx 服务/img_004.png)

### 关键指标说明

![](基于 Prometheus 监控 Nginx 服务/img_005.png)

## 实验过程

### Step 1：前置服务监测

**操作目的**：在动手改动任何配置前，先确认 Prometheus / Grafana套件处于健康状态，避免后续排错时混淆问题来源。

```
[root@serverc ~]# systemctl status prometheus.service
[root@serverc ~]# systemctl status grafana-server.service
```

![](基于 Prometheus 监控 Nginx 服务/img_006.png)

### Step 2：Nginx源码编译

#### 编译nginx

```
# 安装依赖环境
yum clean all && yum makecache
yum groupinstall "Development Tools" -y
yum install -y gcc gcc-c++ make pcre-devel zlib-devel openssl-devel wget tar
dnf install -y libxml2-devel libxslt-devel gd-devel perl-devel perl-ExtUtils-Embed

# 创建Nginx用户
useradd -r -M -s /sbin/nologin nginx

# 下载源码包并解压
cd /usr/local/src
wget https://nginx.org/download/nginx-1.26.3.tar.gz
tar -zxvf nginx-1.26.3.tar.gz
nginx-1.26.3
```

```
# 配置编译参数
./configure \
  --prefix=/usr/local/nginx \
  --user=nginx \
  --group=nginx \
  --with-compat \
  --with-threads \
  --with-file-aio \
  --with-http_ssl_module \
  --with-http_v2_module \
  --with-http_realip_module \
  --with-http_addition_module \
  --with-http_xslt_module \
  --with-http_image_filter_module \
  --with-http_sub_module \
  --with-http_dav_module \
  --with-http_flv_module \
  --with-http_mp4_module \
  --with-http_gunzip_module \
  --with-http_gzip_static_module \
  --with-http_auth_request_module \
  --with-http_random_index_module \
  --with-http_secure_link_module \
  --with-http_degradation_module \
  --with-http_slice_module \
  --with-http_stub_status_module \
  --with-http_perl_module \
  --with-mail \
  --with-mail_ssl_module \
  --with-stream \
  --with-stream_ssl_module \
  --with-stream_realip_module \
  --with-stream_ssl_preread_module \
  --with-cc-opt="-fPIC -fPIE " \
  --with-ld-opt="-pie"
```

```
# 编译安装
make -j$(nproc) && make install
/usr/local/nginx/sbin/nginx -V
```

![](基于 Prometheus 监控 Nginx 服务/img_007.png)

#### 配置systemd服务管理

```
[root@serverc ~]# vim /etc/systemd/system/nginx.service
[root@serverc ~]# cat /etc/systemd/system/nginx.service
[Unit]
Description=The NGINX HTTP and reverse proxy server
After=network-online.target remote-fs.target nss-lookup.target
Wants=network-online.target

[Service]
Type=forking
PIDFile=/usr/local/nginx/logs/nginx.pid
ExecStartPre=/usr/local/nginx/sbin/nginx -t -q
ExecStart=/usr/local/nginx/sbin/nginx
ExecReload=/usr/local/nginx/sbin/nginx -s reload
ExecStop=/bin/kill -s QUIT $MAINPID
PrivateTmp=true

[Install]
WantedBy=multi-user.target
[root@serverc ~]#
```

```
ln -sf /usr/local/nginx/sbin/nginx /usr/sbin/nginx
systemctl daemon-reload
systemctl enable --now nginx
systemctl status nginx
```

![](基于 Prometheus 监控 Nginx 服务/img_008.png)

### Step 3：Nginx 开启 `stub_status` 模块

**操作目的**：让 Nginx 通过一个专用 URI（本实验使用 `/nginx_status`）输出原始运行状态，作为 Exporter 的数据源。

```
# 确认当前 Nginx 是否已编译 stub_status 模块
[root@serverc ~]# nginx -V 2>&1 | grep -o http_stub_status_module
http_stub_status_module
[root@serverc ~]#
```

> 编辑 /usr/local/nginx/conf/nginx.conf，在 http 块内添加一个仅限本机或监控网段访问的 /nginx_status 路由（避免公网暴露）：

```
user nginx;
worker_processes auto;

events {
    worker_connections 1024;
}

http {
    include       mime.types;
    default_type  application/octet-stream;
    sendfile      on;
    keepalive_timeout 65;

    server {
        listen       80;
        server_name  localhost;

        location / {
            root   html;
            index  index.html index.htm;
        }

        # 供 nginx-prometheus-exporter 抓取的基础指标接口
        location /nginx_status {
            stub_status on;
            access_log off;
            allow 127.0.0.1;
            # 如 exporter 运行在其他节点，可放行对应 IP，例如: allow 192.168.1.10;
            deny all;
        }
    }
}
```

```
# 检查配置语法并创建目录权限
mkdir -p /usr/local/nginx/client_body_temp /usr/local/nginx/proxy_temp
chown -R nginx:nginx /usr/local/nginx
/usr/local/nginx/sbin/nginx -t
systemctl reload nginx
```

![](基于 Prometheus 监控 Nginx 服务/img_009.png)

![](基于 Prometheus 监控 Nginx 服务/img_010.png)

```
[root@serverc conf]# curl -s http://127.0.0.1/nginx_status
Active connections: 1
server accepts handled requests
 5 5 5
Reading: 0 Writing: 1 Waiting: 0
[root@serverc conf]#
```

### Step 4：部署 nginx-prometheus-exporter

**操作目的**：将 Nginx 的 `stub_status` 文本转换为 Prometheus 标准指标，并在 `:9113/metrics` 暴露。

```
# 创建运行用户
useradd --system --no-create-home --shell /sbin/nologin nginx_exporter

id nginx_exporter

# 下载Nginx Exporter
VERSION=1.5.3

ARCH=$(uname -m)

case"$ARCH"in
    x86_64)
        GOARCH=amd64
        ;;
    aarch64)
        GOARCH=arm64
        ;;
    *)
        echo"不支持的系统架构: $ARCH"
        exit 1
        ;;
esac

FILE="nginx-prometheus-exporter_${VERSION}_linux_${GOARCH}.tar.gz"

wget "https://github.com/nginx/nginx-prometheus-exporter/releases/download/v${VERSION}/${FILE}"
```

```
# 解压并安装
tar -zxvf "$FILE"

install -m 0755 nginx-prometheus-exporter /usr/local/bin/nginx-prometheus-exporter
# 检查版本
/usr/local/bin/nginx-prometheus-exporter --version

# 创建相关目录
mkdir -p /etc/nginx_exporter

chown -R nginx_exporter:nginx_exporter /etc/nginx_exporter
```

### Step 5：以 systemd 服务方式运行 Exporter

**操作目的**：将 Exporter 交由 systemd 托管，实现开机自启、崩溃重启、日志集中管理，符合生产运维规范。

```
[root@serverc ~]# vim /etc/systemd/system/nginx_exporter.service
[root@serverc ~]# cat /etc/systemd/system/nginx_exporter.service
[Unit]
Description=NGINX Prometheus Exporter
Documentation=https://github.com/nginx/nginx-prometheus-exporter
After=network-online.target
Wants=network-online.target

[Service]
Type=simple

# 使用独立用户运行
User=nginx_exporter
Group=nginx_exporter

# 启动 Exporter
# 从本机 Nginx stub_status 获取指标
# 在 9113 端口暴露 Prometheus 指标
ExecStart=/usr/local/bin/nginx-prometheus-exporter --nginx.scrape-uri=http://127.0.0.1/nginx_status --web.listen-address=0.0.0.0:9113 --web.telemetry-path=/metrics

# 自动重启
Restart=on-failure
RestartSec=5

# 进程退出时清理
KillSignal=SIGTERM
TimeoutStopSec=30

# 安全加固
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true

[Install]
WantedBy=multi-user.target
[root@serverc ~]#
```

```
# 重载 systemd 单元缓存
systemctl daemon-reload

# 启动并设置开机自启
systemctl enable --now nginx-prometheus-exporter

# 查看运行状态
systemctl status nginx-prometheus-exporter --no-pager
```

![](基于 Prometheus 监控 Nginx 服务/img_011.png)

```
# 检查 9113 端口监听
ss -lntp | grep 9113

# 访问 /metrics，应输出大量 nginx_* 指标
curl -s http://127.0.0.1:9113/metrics | grep '^nginx_'
```

![](基于 Prometheus 监控 Nginx 服务/img_012.webp)

### Step 6：配置 Prometheus 抓取 Nginx Exporter

**操作目的**：将 Exporter 加入 Prometheus 的 `scrape_configs`，让 Prometheus 周期性拉取指标并写入 TSDB。

```
[root@serverc ~]# vim /etc/prometheus/prometheus.yml
[root@serverc ~]# cat /etc/prometheus/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["127.0.0.1:9090"]

  - job_name: "node_exporter"
    static_configs:
      - targets: ["127.0.0.1:9100"]
  # ==========================================================
  # Nginx Exporter 监控任务
  # ==========================================================
  - job_name: 'nginx'
    scrape_interval: 15s
    static_configs:
      - targets:
          - '192.168.1.103:9113'
        labels:
          instance: 'servera-nginx'
          hostname: 'serverc'
[root@serverc ~]#
# 语法检查
promtool check config /etc/prometheus/prometheus.yml
```

![](基于 Prometheus 监控 Nginx 服务/img_013.webp)

```
# 重载配置
# 方式一：systemctl reload（需 unit 中配置了 SIGHUP 或 ExecReload）
systemctl reload prometheus
# 方式二：调用 Prometheus 管理 API（-/-/reload 需启动时加 --web.enable-lifecycle）
curl -X POST http://192.168.1.103:9090/-/reload
```

> 浏览器打开 `http://192.168.1.103:9090/targets`，应看到 `nginx` 任务状态为 **UP**，`Last Scrape` 时间在 15 秒内刷新。

![](基于 Prometheus 监控 Nginx 服务/img_014.webp)

### Step 7：使用 PromQL 查询 Nginx 核心指标

**操作目的**：掌握 PromQL 基本查询与 Counter/Gauge 语义，为 Grafana 面板与告警规则打基础。

```
# 构建随机访问
while true; do target=$(shuf -e 192.168.1.103 127.0.0.1 -n 1); curl -s -o /dev/null -w "%{http_code} -> $target\n" "http://$target/"; sleep 0.5; done
```

```
# 对nginx进行负载压力
yum install -y httpd-tools
ulimit -n 65535
sysctl -w net.ipv4.ip_local_port_range="1024 65535"
ab -n 50000 -c 200 -k http://127.0.0.1/
curl -s http://127.0.0.1/nginx_status
ss -s
uptime
```

![](基于 Prometheus 监控 Nginx 服务/img_015.webp)

```
# 查询 1：当前活跃连接数（Gauge，直接取值）
nginx_connections_active
```

![](基于 Prometheus 监控 Nginx 服务/img_016.webp)

```
# 查询 2：最近 1 分钟每秒请求速率（Counter 必须用 rate 计算）
# rate 会自动处理 Counter 重置（如进程重启导致归零）
rate(nginx_http_requests_total[1m])
```

![](基于 Prometheus 监控 Nginx 服务/img_017.webp)

```
# 查询 3：累计请求数（直接取 Counter 值）
nginx_http_requests_total
```

![](基于 Prometheus 监控 Nginx 服务/img_018.webp)

```
# 查询 4：连接处理率（handled/accepted 比值，反映 Nginx 处理能力）
rate(nginx_connections_handled[5m]) / rate(nginx_connections_accepted[5m])
```

![](基于 Prometheus 监控 Nginx 服务/img_019.webp)

```
# 查询 5：Exporter 与 Nginx 连通性（告警常用）
nginx_up
```

![](基于 Prometheus 监控 Nginx 服务/img_020.webp)

### Step 8：在 Grafana 中配置数据源并导入仪表盘

**操作目的**：将 Prometheus 作为 Grafana 数据源，并使用社区成熟的 Nginx 仪表盘快速可视化。

**具体操作**：

**添加 Prometheus 数据源（若已存在则跳过）**

1. 浏览器打开 `http://192.168.1.103:3000`，使用管理员账号登录（默认 `admin/admin`，首次登录会强制改密）。
2. 左侧菜单 → **Connections → Data sources → Add data source → Prometheus**。
3. **Connection** 中 `Prometheus server URL` 填 `http://192.168.1.103:9090`。
4. 页面底部点击 **Save & test**，应显示 `Data source is working`。

**导入 Nginx 官方社区仪表盘**

1. 左侧菜单 → **Dashboards → New → Import**。
2. 在 `Import via grafana.com` 输入框填入仪表盘 ID：**`12708`**（Nginx Prometheus Exporter 官方面板），点击 **Load**。
3. 在 `Prometheus` 下拉框选择步骤 7.1 创建的数据源，点击 **Import**。
4. 仪表盘加载后应自动展示连接数、请求速率、状态码等面板。

> 若环境无外网，无法在线导入，可执行 7.3 手工创建最小面板。

**（备用）手工创建最小面板**

1. 新建 Dashboard → **Add visualization** → 选择 Prometheus 数据源。
2. 在查询框输入：`rate(nginx_http_requests_total[1m])`，Panel title 设为 `Nginx QPS`，保存。
3. 再添加一个 **Stat** 面板，查询 `nginx_connections_active`，标题 `Active Connections`。
4. 再添加一个 **Stat** 面板，查询 `nginx_up`，标题 `Nginx UP`，阈值设为 `0=red, 1=green`。

**验证方法**：在终端执行压测命令制造流量，观察 Grafana 面板曲线变化：

```
# 用 curl 循环 100 次请求，制造流量（ab 未安装时可用此法）
for i in $(seq 1 100); do curl -s -o /dev/null http://127.0.0.1/; done
```

![](基于 Prometheus 监控 Nginx 服务/img_021.webp)

### Step 9：配置告警规则并触发验证

**操作目的**：实现监控闭环中的"告警"环节，理解 `Pending → Firing` 状态机。

```
# 创建规则文件
mkdir -p /etc/prometheus/rules
[root@serverc ~]# mkdir -p /etc/prometheus/rules
[root@serverc ~]# vim /etc/prometheus/rules/nginx-alerts.yml
[root@serverc ~]# cat /etc/prometheus/rules/nginx-alerts.yml
groups:
  - name: nginx-alerts                          # 规则组名
    interval: 15s                               # 每 15s 评估一次
    rules:
      - alert: NginxDown                        # 告警名称
        expr: nginx_up == 0                     # 触发条件：Exporter 无法连通 Nginx
        for: 1m                                 # 持续 1 分钟满足条件才 Firing（Pending 阶段过滤抖动）
        labels:
          severity: critical                    # 严重级别标签
        annotations:
          summary: "Nginx 实例 {{ $labels.instance }} 不可达"
          description: "nginx_up=0 已持续 1 分钟，请检查 Nginx 与 Exporter。"

      - alert: NginxHighActiveConnections
        expr: nginx_connections_active > 100    # 活跃连接超过 100 触发
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "Nginx 活跃连接过高 ({{ $value }})"
[root@serverc ~]#
```

```
# 在 prometheus.yml 中引用规则文件
# 在 global: 同级添加 rule_files 段落（若已存在则追加路径）
grep -q '^rule_files:' /etc/prometheus/prometheus.yml || \
  echo "rule_files:" >> /etc/prometheus/prometheus.yml
grep -q 'nginx-alerts.yml' /etc/prometheus/prometheus.yml || \
  echo "  - /etc/prometheus/rules/nginx-alerts.yml" >> /etc/prometheus/prometheus.yml

# 校验并重载
promtool check rules /etc/prometheus/rules/nginx-alerts.yml
promtool check config /etc/prometheus/prometheus.yml
curl -X POST http://192.168.1.103:9090/-/reload
```

![](基于 Prometheus 监控 Nginx 服务/img_022.webp)

#### 触发验证

```
# 手动停掉 Exporter 模拟故障
systemctl stop nginx-prometheus-exporter

# 等待约 1 分钟，观察告警状态
curl -s http://192.168.1.103:9090/api/v1/alerts | grep -o '"alertname":"[^"]*"[^}]*"state":"[^"]*"'
```

> 浏览器打开 `http://192.168.1.103:9090/alerts`，`NginxDown` 应先进入 **Pending**（黄），约 1 分钟后转为 **Firing**（红）。

```
# 恢复服务，验证告警自动恢复
systemctl start nginx-prometheus-exporter
# 约 1 分钟内状态应回到 Inactive
```

![](基于 Prometheus 监控 Nginx 服务/img_023.webp)

![](基于 Prometheus 监控 Nginx 服务/img_024.png)
