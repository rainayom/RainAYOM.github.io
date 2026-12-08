---
tags:
  - prometheus
  - grafana
  - node-exporter
  - 监控
---

# Prometheus 与 Grafana 主机监控部署

一套自建监控的最小闭环：**Node Exporter 采集 → Prometheus 存储 → Grafana 展示**。本文按「规划 → 装 → 接 → 看 → 验收 → 排障」的顺序给全命令，适用于 openEuler 24.03、Kylin V10、CentOS 7/Rocky 8 及以上。

| 组件 | 端口 | 安装路径 | 配置 | 数据 | 运行用户 |
| --- | --- | --- | --- | --- | --- |
| Prometheus | 9090 | `/usr/local/bin/prometheus` | `/etc/prometheus/` | `/var/lib/prometheus/` | `prometheus` |
| Node Exporter | 9100 | `/usr/local/bin/node_exporter` | 无 | 无 | `node_exporter` |
| Grafana | 3000 | 包管理器安装 | `/etc/grafana/` | `/var/lib/grafana/` | `grafana` |

> 单机试装时三者装在同一台即可；生产上 Prometheus + Grafana 放一台，Node Exporter 分发到每台被监控主机，只开 9100 一个端口。

## 一、前置检查

装之前先确认四件事，能省掉后面一大半排查。

```bash
# 1. 架构（amd64 / arm64，决定下载哪个包）
uname -m

# 2. 时间是否准确（TLS 证书校验、抓取时间戳都依赖它）
date
timedatectl status | grep -E 'System clock|NTP'

# 3. 内存与磁盘（Prometheus 吃内存，2G 是下限）
free -h
df -h /var

# 4. 出网是否正常
ping -c3 github.com
```

### 放行端口

生产环境**不要关防火墙**，只放行用到的三个端口：

```bash
firewall-cmd --permanent --add-port=9090/tcp
firewall-cmd --permanent --add-port=3000/tcp
firewall-cmd --permanent --add-port=9100/tcp
firewall-cmd --reload
firewall-cmd --list-ports
```

被监控主机只需要放行 **9100**，9090 和 3000 一般只对办公网开放。

### SELinux

用二进制包部署、数据目录放 `/var/lib` 下，SELinux 保持 enforcing 通常不影响。若 `systemctl status` 报 `Permission denied` 且 `ausearch -m avc -ts recent` 有记录，再针对性处理：

```bash
# 只临时放开（重启失效），确认是 SELinux 后再决定是否永久关闭
setenforce 0
getenforce
```

## 二、部署 Prometheus

### 2.1 建用户和目录

服务不用 root 跑，和系统里其他守护进程保持一致。

```bash
useradd --system --no-create-home --shell /sbin/nologin prometheus
mkdir -p /etc/prometheus /var/lib/prometheus
chown -R prometheus:prometheus /var/lib/prometheus
```

### 2.2 下载与安装

```bash
VERSION=2.53.0
cd /tmp
wget https://github.com/prometheus/prometheus/releases/download/v${VERSION}/prometheus-${VERSION}.linux-amd64.tar.gz

tar xf prometheus-${VERSION}.linux-amd64.tar.gz
cd prometheus-${VERSION}.linux-amd64
cp prometheus promtool /usr/local/bin/
cp -r consoles console_libraries /etc/prometheus/

prometheus --version
promtool --version
```

GitHub 慢的话用清华镜像 `https://mirrors.tuna.tsinghua.edu.cn/github-release/prometheus/prometheus/`，或 `wget -c` 断点续传。ARM 机器把 `amd64` 换成 `arm64`。

### 2.3 配置文件

```bash
cat > /etc/prometheus/prometheus.yml <<'EOF'
global:
  scrape_interval: 15s        # 抓取间隔
  evaluation_interval: 15s    # 告警规则评估间隔
  external_labels:
    monitor: 'kb-monitor'     # 多套 Prometheus 时用于区分数据来源

scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]
EOF

chown -R prometheus:prometheus /etc/prometheus
```

先用 `promtool` 验证语法，这一步养成习惯能少踩很多坑：

```bash
promtool check config /etc/prometheus/prometheus.yml
# 期望输出：SUCCESS: 1 rule files found（没有规则文件时只显示 SUCCESS）
```

### 2.4 systemd 单元

```bash
cat > /etc/systemd/system/prometheus.service <<'EOF'
[Unit]
Description=Prometheus Monitoring System
Documentation=https://prometheus.io/docs/
After=network-online.target
Wants=network-online.target

[Service]
User=prometheus
Group=prometheus
Type=simple
ExecStart=/usr/local/bin/prometheus \
  --config.file=/etc/prometheus/prometheus.yml \
  --storage.tsdb.path=/var/lib/prometheus/ \
  --storage.tsdb.retention.time=15d \
  --web.listen-address=:9090 \
  --web.enable-lifecycle \
  --web.enable-admin-api
Restart=on-failure
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now prometheus
systemctl status prometheus --no-pager
```

关键参数：

| 参数 | 作用 |
| --- | --- |
| `--storage.tsdb.retention.time=15d` | 数据保留 15 天，默认也是 15d，写死更直观 |
| `--web.enable-lifecycle` | 开启 `/-/reload` 热加载，改配置不用重启 |
| `--web.enable-admin-api` | 允许删除时间序列（清理异常数据用），不需要可去掉 |

### 2.5 验证

```bash
curl -s http://localhost:9090/-/ready        # 期望 Prometheus Server is Ready.
curl -s http://localhost:9090/-/healthy      # 期望 Prometheus Server is Healthy.
ss -lntp | grep 9090
```

浏览器打开 `http://<服务器IP>:9090`，进 **Status → Targets**，`prometheus` 这个 job 应为绿色 **UP**。

## 三、部署 Node Exporter

### 3.1 本机安装

```bash
NV=1.8.1
cd /tmp
wget https://github.com/prometheus/node_exporter/releases/download/v${NV}/node_exporter-${NV}.linux-amd64.tar.gz
tar xf node_exporter-${NV}.linux-amd64.tar.gz
cp node_exporter-${NV}.linux-amd64/node_exporter /usr/local/bin/

useradd --system --no-create-home --shell /sbin/nologin node_exporter

cat > /etc/systemd/system/node_exporter.service <<'EOF'
[Unit]
Description=Node Exporter
After=network-online.target
Wants=network-online.target

[Service]
User=node_exporter
Group=node_exporter
Type=simple
ExecStart=/usr/local/bin/node_exporter --web.listen-address=:9100
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now node_exporter
systemctl status node_exporter --no-pager
```

### 3.2 批量分发到其他主机

前提：已配好到各主机的 SSH 免密，且目标机也是同架构。把装好的二进制和单元文件推过去，比每台重复下载省事。

```bash
for h in 192.168.7.131 192.168.7.132; do
  scp /usr/local/bin/node_exporter root@${h}:/usr/local/bin/
  scp /etc/systemd/system/node_exporter.service root@${h}:/etc/systemd/system/
  ssh root@${h} 'getent passwd node_exporter >/dev/null || useradd --system --no-create-home --shell /sbin/nologin node_exporter;
                 systemctl daemon-reload && systemctl enable --now node_exporter && systemctl is-active node_exporter'
done
```

### 3.3 验证

```bash
curl -s http://localhost:9100/metrics | head -20
curl -s http://localhost:9100/metrics | grep -c '^node_'    # 指标条数，一般上千
```

页面里每行是「指标名{标签} 数值」，Grafana 画图用的就是这些名字：

```text
node_cpu_seconds_total{cpu="0",mode="idle"} 12345.67
node_memory_MemAvailable_bytes 1234567890
node_filesystem_avail_bytes{mountpoint="/"} 987654321
```

## 四、接入采集

### 4.1 加抓取任务

```bash
vi /etc/prometheus/prometheus.yml
```

`scrape_configs` 下追加（YAML 对缩进敏感，统一用空格）：

```yaml
scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: "node"
    static_configs:
      - targets:
          - "192.168.7.130:9100"
          - "192.168.7.131:9100"
          - "192.168.7.132:9100"
        labels:
          env: "prod"
```

主机多了手工维护 targets 容易漏，可以改成文件发现，把目标列表单独放一个文件：

```yaml
  - job_name: "node"
    file_sd_configs:
      - files: ["/etc/prometheus/targets/*.yml"]
        refresh_interval: 30s
```

`/etc/prometheus/targets/hosts.yml` 内容：

```yaml
- targets:
    - "192.168.7.130:9100"
    - "192.168.7.131:9100"
  labels:
    env: "prod"
```

### 4.2 校验并热加载

```bash
promtool check config /etc/prometheus/prometheus.yml
curl -X POST http://localhost:9090/-/reload
```

热加载报 `Lifecycle API is not enabled`，说明单元里没加 `--web.enable-lifecycle`，补上后 `systemctl restart prometheus`。

### 4.3 验证

**Status → Targets** 里应看到 job `node` 下的每台主机都是 UP。点进某个 target 的 Endpoint 能直接跳到它的 `/metrics` 页面。

用查询接口确认数据进来了：

```bash
curl -s 'http://localhost:9090/api/v1/query?query=up' | python3 -m json.tool | head -20
```

`value` 为 `1` 表示该目标健康，`0` 表示抓取失败。

## 五、部署 Grafana

### 5.1 安装

```bash
cat > /etc/yum.repos.d/grafana.repo <<'EOF'
[grafana]
name=grafana
baseurl=https://packages.grafana.com/oss/rpm
repo_gpgcheck=1
enabled=1
gpgcheck=1
gpgkey=https://packages.grafana.com/gpg.key
sslverify=1
sslcacert=/etc/pki/tls/certs/ca-bundle.crt
EOF

dnf install -y grafana || yum install -y grafana
```

仓库访问不通时，直接装 rpm 包（版本号换成你要的）：

```bash
wget https://dl.grafana.com/oss/release/grafana-11.1.0-1.x86_64.rpm
rpm -ivh grafana-11.1.0-1.x86_64.rpm
```

### 5.2 启动

```bash
systemctl daemon-reload
systemctl enable --now grafana-server
systemctl status grafana-server --no-pager
ss -lntp | grep 3000
```

### 5.3 首次登录

访问 `http://<服务器IP>:3000`，默认 `admin / admin`，首登强制改密码。

改完密码建议顺手做两件事：**Administration → General → 关闭匿名访问和注册**，**给 admin 之外的账号分配 Viewer/Editor 角色**，别让所有人都用 admin。

## 六、配置数据源与看板

### 6.1 数据源

**Connections → Data sources → Add new data source → Prometheus**，URL 填 `http://localhost:9090`（分开部署时填 Prometheus 那台的 IP:9090），拉到最底下 **Save & test**，出现绿色的 *Data source is working* 即可。

### 6.2 导入官方看板

**Dashboards → New → Import**，在 `Import via grafana.com` 填 ID → **Load** → 数据源选刚建的 Prometheus → **Import**。

| 看板 ID | 内容 |
| --- | --- |
| 1860 | Node Exporter Full，主机 CPU/内存/磁盘/网络全套 |
| 11074 | MySQL 监控 |
| 9276 | Docker 监控 |
| 193 | 进程级监控 |

### 6.3 验证图表

打开 1860，右上角时间范围选 **Last 15 minutes**。刚装完只有几十秒数据，范围选 6 小时反而看着像空白。

## 七、验收清单

按顺序核，全过就算部署完成。

| # | 检查项 | 命令 / 位置 | 期望结果 |
| --- | --- | --- | --- |
| 1 | Prometheus 服务 | `systemctl is-active prometheus` | `active` |
| 2 | Node Exporter 服务 | `systemctl is-active node_exporter` | `active` |
| 3 | Grafana 服务 | `systemctl is-active grafana-server` | `active` |
| 4 | 配置语法 | `promtool check config /etc/prometheus/prometheus.yml` | `SUCCESS` |
| 5 | 抓取目标 | Prometheus → Status → Targets | 每条都是 UP |
| 6 | 数据源 | Grafana → Data sources | working |
| 7 | 看板 | 1860 | 曲线在动 |
| 8 | 开机自启 | `systemctl is-enabled prometheus node_exporter grafana-server` | 三行 `enabled` |
| 9 | 端口放行 | `firewall-cmd --list-ports` | 含 9090/3000/9100 |

## 八、日常运维

### 数据保留与容量

默认保留 15 天，磁盘占用约为「每秒采集样本数 × 15 天」。单机 15s 间隔大约 1–2GB。改保留期就改单元里的 `--storage.tsdb.retention.time`，改完 `systemctl daemon-reload && systemctl restart prometheus`。

想按容量控制，用 `--storage.tsdb.retention.size=50GB`。

### 备份

Prometheus 数据目录可以直接打快照，不用停服务：

```bash
curl -X POST http://localhost:9090/api/v1/admin/tsdb/snapshot
# 快照落在 /var/lib/prometheus/snapshots/<时间戳>/
```

Grafana 的看板和数据源配置在 `/var/lib/grafana/grafana.db`（SQLite），定期拷一份即可：

```bash
sqlite3 /var/lib/grafana/grafana.db ".backup '/var/backups/grafana-$(date +%F).db'"
```

### 常用 PromQL

看板里点开任意面板的 **Edit → Query** 可以直接试。

```promql
# CPU 使用率（%）
100 - (avg by(instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# 内存使用率（%）
(1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100

# 根分区使用率（%）
(1 - node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"}) * 100

# 1 分钟负载
node_load1

# 开机时长（秒）
time() - node_boot_time_seconds

# 目标存活状态
up
```

### 服务启停顺序

无强依赖，但排障时按这个顺序看：先确认 Node Exporter（数据源），再 Prometheus（采集端），最后 Grafana（展示端）。前一个不通，后面必然是空的。

## 九、故障排查

| 现象 | 优先怀疑 | 排查命令 |
| --- | --- | --- |
| 9090/3000/9100 打不开 | 防火墙或云安全组 | `firewall-cmd --list-ports`、`ss -lntp`（看三个端口是否在监听） |
| Targets 里 node 显示 DOWN | exporter 没跑 / 端口不通 | `systemctl status node_exporter`、`curl http://<目标IP>:9100/metrics` |
| 改了配置不生效 | 没热加载 | `promtool check config ...`、`curl -X POST :9090/-/reload` |
| Prometheus 起不来 | 配置语法 / 目录权限 | `journalctl -u prometheus -n 50 --no-pager` |
| Grafana 数据源 Bad Gateway | URL 填错 | 同机填 `http://localhost:9090`，不要写成 3000 |
| 看板空白 | 时间范围 / 数据源 / 目标 DOWN | 时间改 Last 15 minutes，先看 Targets |
| 忘记 Grafana 密码 | — | `grafana-cli admin reset-admin-password 新密码 && systemctl restart grafana-server` |
| 磁盘被数据撑满 | 保留期过长 | `du -sh /var/lib/prometheus`，调 `retention.time` |

排错通用三件套：

```bash
systemctl status <服务名> --no-pager
journalctl -u <服务名> -n 100 --no-pager
promtool check config /etc/prometheus/prometheus.yml
```

## 十、可选：落一条告警规则

告警不装 Alertmanager 也能先跑——规则命中后在 Prometheus 的 **Alerts** 页面能看到 FIRING 状态，后续接 Alertmanager 发邮件/钉钉只是加一个出口。

```bash
mkdir -p /etc/prometheus/rules
cat > /etc/prometheus/rules/host.yml <<'EOF'
groups:
  - name: host-alert
    rules:
      - alert: HostHighCpu
        expr: 100 - (avg by(instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 85
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: '{{ $labels.instance }} CPU 使用率 {{ $value | printf "%.1f" }}%'

      - alert: HostLowDisk
        expr: (1 - node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"}) * 100 > 85
        for: 10m
        labels:
          severity: critical
        annotations:
          summary: '{{ $labels.instance }} 根分区使用率 {{ $value | printf "%.1f" }}%'

      - alert: HostDown
        expr: up == 0
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: '{{ $labels.instance }} 采集目标失联'
EOF

chown -R prometheus:prometheus /etc/prometheus/rules
```

在 `prometheus.yml` 里引用规则目录：

```yaml
rule_files:
  - "/etc/prometheus/rules/*.yml"
```

校验并生效：

```bash
promtool check rules /etc/prometheus/rules/host.yml
promtool check config /etc/prometheus/prometheus.yml
curl -X POST http://localhost:9090/-/reload
```

浏览器 **Alerts** 页能看到三条规则处于 `inactive`（未触发）即配置成功。