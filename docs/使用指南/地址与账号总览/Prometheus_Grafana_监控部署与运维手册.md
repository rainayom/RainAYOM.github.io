---
tags:
  - 使用指南
---

# Prometheus + Grafana 主机监控部署与运维手册

> 目标主机：192.168.7.40（vm_7_40，openEuler 24.03 LTS-SP3，x86_64）
> 部署方式：一键脚本 `install-prometheus-grafana.sh`
> 部署时间：2026-12-14

---

## 一、部署结果

| 入口 | 地址 | 账号 |
|---|---|---|
| Prometheus | http://192.168.7.40:9090 | 无认证 |
| Grafana | http://192.168.7.40:3000 | admin / Grafana@2026 |
| Node Exporter | http://192.168.7.40:9100/metrics | 无认证 |
| Blackbox Exporter | http://192.168.7.40:9115 | 无认证 |

Grafana 内已自动创建「主机监控」文件夹，含 2 个看板：

- **主机监控 · Node Exporter Full**（官方 1860 看板，28 个面板，已离线导入）
- **mkdocs 文档服务监控**（自制，16 个面板，覆盖进程与站点可用性）

验收结果：4 个服务全部 active，4/4 采集目标 UP，配置语法 SUCCESS，8 条告警规则已装载。

---

## 二、组件清单

| 组件 | 功能 | 运行用户 | 端口 | 关键配置 |
|---|---|---|---|---|
| Prometheus | 时序数据库与告警引擎，拉取各 exporter 指标、执行规则 | prometheus | 9090 | `/etc/prometheus/prometheus.yml`（抓取任务）、`/etc/prometheus/rules/*.yml`（告警规则）、`/var/lib/prometheus/`（TSDB 数据，保留 15d）、启动参数 `--web.enable-lifecycle --web.enable-admin-api` |
| Node Exporter | 采集主机 CPU/内存/磁盘/网络/进程等系统指标，并读取 textfile 目录中的自定义指标 | node_exporter | 9100 | `--collector.textfile.directory=/var/lib/node_exporter/textfile`、`--collector.processes`；无配置文件，纯命令行参数 |
| Blackbox Exporter | 从外部探测 HTTP/ICMP 可用性与响应时间（用于探测文档站 8000 端口） | blackbox_exporter | 9115 | `/etc/blackbox_exporter/blackbox.yml`（`http_2xx`、`icmp` 两个 module） |
| Grafana | 可视化展示与看板管理，数据源自动供给 | grafana | 3000 | `/etc/grafana/grafana.ini`（主配置）、`/etc/grafana/provisioning/datasources/prometheus.yml`（数据源 uid=prometheus）、`/etc/grafana/provisioning/dashboards/kb.yml`（看板供给）、`/var/lib/grafana/dashboards/`（看板 JSON）、数据库 `/var/lib/grafana/grafana.db` |
| mkdocs-metrics（自制） | 扫描 `/proc` 抓取 mkdocs 相关进程指标，写入 textfile 供 Node Exporter 读取 | root（oneshot） | 无 | `/usr/local/bin/mkdocs-metrics.py`、`mkdocs-metrics.timer`（每 30s 触发）、输出 `/var/lib/node_exporter/textfile/mkdocs.prom` |

---

## 三、一键脚本用法

脚本位置：服务器 `/root/monitor-kit/install-monitor.sh`（同目录 `dashboards/` 放看板 JSON）

```bash
# 标准安装（全部默认值）
bash /root/monitor-kit/install-prometheus-grafana.sh

# 自定义参数
PROM_VER=2.53.0 \
NE_VER=1.8.1 \
BB_VER=0.25.0 \
GRAFANA_VER=11.1.0 \
RETENTION=15d \
GRAFANA_ADMIN_PASS='YourStrongPass' \
MK_SITE_PORT=8000 \
bash /root/monitor-kit/install-prometheus-grafana.sh
```

可调变量：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `PROM_VER` | 2.53.0 | Prometheus 版本 |
| `NE_VER` | 1.8.1 | Node Exporter 版本 |
| `BB_VER` | 0.25.0 | Blackbox Exporter 版本 |
| `GRAFANA_VER` | 11.1.0 | Grafana 版本（仅 x86_64 rpm） |
| `RETENTION` | 15d | TSDB 数据保留时长 |
| `GRAFANA_ADMIN_USER` | admin | Grafana 管理员账号 |
| `GRAFANA_ADMIN_PASS` | Grafana@2026 | Grafana 管理员密码 |
| `MK_SITE_PORT` | 8000 | 被探测的 mkdocs 站点端口 |

脚本特性：

- **幂等**：已存在同版本二进制、已存在的 `prometheus.yml` 会跳过，重复执行不会覆盖手工改过的配置（`prometheus.yml` 仅在不存在时生成，规则文件每次覆盖）
- **多源回退**：下载失败自动换源（GitHub → 清华镜像 / Grafana 官方 → 清华镜像）
- **自动验收**：结束时逐项打勾检查服务状态、健康端点、配置语法、Grafana 登录与看板数量
- **失败即停**：`set -Eeuo pipefail` + ERR trap，出错打印行号和失败命令

---

## 四、脚本执行流程

1. **环境检查** — root 权限、systemd、架构识别（amd64/arm64）、内存与磁盘下限告警、依赖命令补齐
2. **Prometheus** — 建 `prometheus` 系统用户与目录 → 下载解压 → 装 `prometheus`/`promtool` → 生成 `prometheus.yml` → 写入 `host.yml`/`mkdocs.yml` 规则 → systemd 单元（15d 保留 + 热加载 + 管理 API）
3. **Node Exporter** — 建用户 → 下载 → 装二进制 → 单元含 textfile 目录与 processes 采集器
4. **Blackbox Exporter** — 建用户 → 下载 → 生成 `blackbox.yml` → 单元监听 9115
5. **Grafana** — 下载 rpm（官方/清华）→ `dnf install`（回落 `rpm -ivh`）→ 写数据源与看板供给 → 拷入 2 个看板 JSON → 启动 → 用 CLI 重设 admin 密码
6. **防火墙** — firewalld 活跃时放行 9090/3000/9100/9115
7. **验收检查** —Grafana 登录与看板数、采集目标 UP 明细
9. **输出摘要** — 访问地址、账号、路径清单

---

## 五、mkdocs 进程监控设计

### 5.1 进程识别规则

采集脚本扫描 `/proc/*/cmdline`，按命令行特征匹配 4 类角色：

| 角色 | 匹配特征 | 说明 |
|---|---|---|
| `editor` | `editor_server.py` | 文档编辑器后端 |
| `serve` | `kb-serve.py` | 文档站服务本体，监听 0.0.0.0:8000 |
| `admin` | `admin_server.py` | 管理端，会周期性触发构建 |
| `build` | `mkdocs build` | 构建进程，单独统计（不计入 up） |

### 5.2 指标清单

| 指标 | 类型 | 说明 |
|---|---|---|
| `mkdocs_process_up{role}` | gauge | 该角色进程是否存在（1/0），build 不计 |
| `mkdocs_process_count{role}` | gauge | 该角色进程数量 |
| `mkdocs_process_cpu_seconds_total{role}` | counter | 累计 CPU 秒数，配 `rate()` 算占用率 |
| `mkdocs_process_rss_bytes{role}` | gauge | 常驻内存字节数 |
| `mkdocs_process_threads{role}` | gauge | 线程数 |
| `mkdocs_process_age_seconds{role}` | gauge | 进程运行时长，突降说明被重启 |
| `mkdocs_build_running` | gauge | 是否有 build 在执行 |
| `mkdocs_site_last_modified_seconds` | gauge | 站点产物目录 mtime |
| `mkdocs_scrape_timestamp` | gauge | 采集脚本最后执行时间，用于判断采集是否存活 |

### 5.3 告警规则

| 告警 | 表达式 | 阈值 | 级别 |
|---|---|---|---|
| HostDown | `up{job="node"} == 0` | 持续 2m | critical |
| HostHighCpu | CPU 使用率 > 85% | 持续 5m | warning |
| HostHighMemory | 内存使用率 > 90% | 持续 5m | warning |
| HostLowDisk | 根分区使用率 > 85% | 持续 10m | critical |
| MkdocsSiteDown | `probe_success{job="mkdocs_http"} == 0` | 持续 2m | critical |
| MkdocsProcessMissing | `mkdocs_process_up{role=~"editor\|serve\|admin"} == 0` | 持续 3m | critical |
| MkdocsBuildStuck | `mkdocs_build_running == 1` | 持续 15m | warning |
| MkdocsMetricsStale | `time() - mkdocs_scrape_timestamp > 180` | 持续 1m | warning |

> 规则文件：`/etc/prometheus/rules/host.yml`、`/etc/prometheus/rules/mkdocs.yml`

---

## 六、日常运维命令

```bash
# 服务状态与启停
systemctl status prometheus node_exporter blackbox_exporter grafana-server
systemctl restart prometheus
systemctl restart grafana-server

# 改完配置先验语法，再热加载（不重启）
/usr/local/bin/promtool check config /etc/prometheus/prometheus.yml
curl -X POST http://127.0.0.1:9090/-/reload

# 查看采集目标健康
curl -s http://127.0.0.1:9090/api/v1/targets | python3 -m json.tool | grep -E '"job"|"health"'

# 查看已装载规则与触发中的告警
curl -s http://127.0.0.1:9090/api/v1/rules
curl -s http://127.0.0.1:9090/api/v1/alerts

# 手工触发一次 mkdocs 指标采集（排障用）
systemctl start mkdocs-metrics.service && cat /var/lib/node_exporter/textfile/mkdocs.prom

# 看采集定时器下次执行时间
systemctl list-timers mkdocs-metrics.timer

# 重置 Grafana 密码（务必带 GF_PATHS_DATA，见第八节）
GF_PATHS_DATA=/var/lib/grafana /usr/share/grafana/bin/grafana cli \
  --homepath /usr/share/grafana admin reset-admin-password 'NewPass'

# Prometheus 数据快照备份（需 --web.enable-admin-api）
curl -X POST http://127.0.0.1:9090/api/v1/admin/tsdb/snapshot
# 快照落在 /var/lib/prometheus/snapshots/
tar czf /root/prom-backup-$(date +%F).tar.gz -C /var/lib/prometheus/snapshots .

# Grafana 数据库备份
systemctl stop grafana-server && cp /var/lib/grafana/grafana.db /root/grafana-$(date +%F).db && systemctl start grafana-server
```

常用 PromQL：

```promql
# CPU 使用率
100 - (avg by(instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)
# 内存使用率
(1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100
# 根分区使用率
(1 - node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"}) * 100
# 系统负载
node_load1 / node_load5 / node_load15
# 开机时长（天）
node_time_seconds - node_boot_time_seconds
# mkdocs 各进程 CPU 占用
sum by(role) (rate(mkdocs_process_cpu_seconds_total[2m])) * 100
# mkdocs 各进程内存（MB）
sum by(role) (mkdocs_process_rss_bytes) / 1024 / 1024
```

---

## 七、看板说明

**主机监控 · Node Exporter Full**（uid `node-exporter-full`）

官方 1860 看板的离线版。原始 JSON 带 `${DS_PROMETHEUS}` 输入变量，直接放供给目录面板会空，脚本构建时已把变量替换成数据源 uid `prometheus` 并移除 `__inputs`。

**mkdocs 文档服务监控**（uid `mkdocs-monitor`）

顶部 6 个状态卡（站点可用、进程在线数、构建中、采集新鲜度、响应耗时、内存占用），中部按角色展示 CPU/内存/在线/运行时长，底部是构建频率、主机 CPU/内存/磁盘/负载与采集目标表。刷新 30s，默认看最近 30 分钟。

---

## 八、安装过程中遇到的问题（已修复）

**问题 1：`curl | grep -q` 被判为失败**

验收时 node_exporter 显示 FAIL，但 Prometheus 那边该目标明明是 up。原因是 `/metrics` 输出 70KB+，`grep -q` 命中后立即退出关闭管道，curl 写入失败返回 23，配上 `set -o pipefail` 整条管道判失败。

修法：先 `curl -o 临时文件`，再 `grep` 该文件。

**问题 2：rpm 版 Grafana 改密码"成功"但登不上**

`grafana cli admin reset-admin-password` 报 `Could not find config defaults`；加 `--homepath` 后报成功，登录仍 401。查库发现 CLI 在 `/usr/share/grafana/data/grafana.db` 新建了一个空库（还打印 `Created default admin`），真正在用的是 `/var/lib/grafana/grafana.db`。

修法：必须同时给 `--homepath /usr/share/grafana` 和 `GF_PATHS_DATA=/var/lib/grafana`（对应 systemd 单元里的 `cfg:default.paths.data`），并清掉 CLI 误建的 `/usr/share/grafana/data`。

**其他注意**

- 目标机 `grafana` / `grafana-server` 不在非登录 shell 的 PATH 里，脚本统一用绝对路径 `/usr/share/grafana/bin/grafana`
- 该机 Steamcommunity 302 把 github.com 等域名劫持到 127.0.0.1 走本地反代，所以本次 GitHub release 下载反而通畅；换到没装 302 的机器，下载可能失败，需提前把 tar 包放进 `/var/cache/monitor-install/`
- 下载缓存 `/var/cache/monitor-install` 占 527MB，确认不再重装后可 `rm -rf` 释放

---

## 九、卸载与回滚

```bash
# 停服务并禁用
systemctl disable --now prometheus node_exporter blackbox_exporter grafana-server mkdocs-metrics.timer

# 删除单元与程序
rm -f /etc/systemd/system/{prometheus,node_exporter,blackbox_exporter,mkdocs-metrics.service,mkdocs-metrics.timer}.service
rm -f /usr/local/bin/{prometheus,promtool,node_exporter,blackbox_exporter,mkdocs-metrics.py}
systemctl daemon-reload

# 删除配置与数据（确认后再执行）
rm -rf /etc/prometheus /var/lib/prometheus /etc/blackbox_exporter /var/lib/node_exporter

# 卸载 Grafana
systemctl disable --now grafana-server
dnf remove -y grafana
rm -rf /var/lib/grafana /etc/grafana

# 删除用户
userdel prometheus; userdel node_exporter; userdel blackbox_exporter
```

回滚提示：`prometheus.yml` 脚本不会覆盖已存在文件，改坏了直接从 `/root/monitor-kit/` 重跑补规则，或手工恢复备份。

---

## 十、容量与后续建议

- 当前内存 3.3GB，Prometheus + Grafana + 两个 exporter 常驻约 400–600MB，单机 15s 间隔 15 天保留约占 1–2GB 磁盘余量充足
- 若要接多台主机：在 `prometheus.yml` 的 `node` job 里加 targets，或改用 `file_sd_configs` 指向 `/etc/prometheus/targets/*.json` 做动态发现
- 告警目前只落 Prometheus 页面，没有通知出口。需要的话可接 Alertmanager（邮件/飞书 webhook）

## 脚本内容

```shell
#!/usr/bin/env bash
# =============================================================================
# Prometheus + Grafana 精简安装脚本（仅这两个组件）
# 目标系统: openEuler 24.03 / Kylin V10 / CentOS 7+ / Rocky 8+ / Anolis 8+
# 不含: Node Exporter / Blackbox Exporter / 自定义进程采集 / 告警规则 / 看板
# 用法: bash install-prometheus-grafana.sh
# 幂等: 可重复执行
# =============================================================================
set -Eeuo pipefail

# ------------------------------ 可调参数 -------------------------------------
PROM_VER="${PROM_VER:-2.53.0}"
GRAFANA_VER="${GRAFANA_VER:-11.1.0}"
RETENTION="${RETENTION:-15d}"
GRAFANA_ADMIN_USER="${GRAFANA_ADMIN_USER:-admin}"
GRAFANA_ADMIN_PASS="${GRAFANA_ADMIN_PASS:-Grafana@2026}"
PROM_DS_UID="${PROM_DS_UID:-prometheus}"
DOWNLOAD_DIR="/var/cache/monitor-install"

C_OK=$'\033[32m'; C_WARN=$'\033[33m'; C_ERR=$'\033[31m'; C_DIM=$'\033[2m'; C_END=$'\033[0m'
step_no=0
log()  { printf '%s[%2d]%s %s\n' "$C_OK" "$((++step_no))" "$C_END" "$*"; }
info() { printf '     %s%s%s\n' "$C_DIM" "$*" "$C_END"; }
warn() { printf '%s[WARN]%s %s\n' "$C_WARN" "$C_END" "$*"; }
die()  { printf '%s[FAIL]%s %s\n' "$C_ERR" "$C_END" "$*" >&2; exit 1; }
trap 'die "第 ${LINENO} 行执行失败，命令: ${BASH_COMMAND}"' ERR

# ------------------------------ 0. 前置检查 -----------------------------------
[ "$(id -u)" -eq 0 ] || die "请用 root 执行"
[ -d /run/systemd/system ] || die "未检测到 systemd，本脚本仅支持 systemd 发行版"

case "$(uname -m)" in
  x86_64|amd64)  ARCH="amd64" ;;
  aarch64|arm64) ARCH="arm64" ;;
  *) die "不支持的架构: $(uname -m)" ;;
esac

mkdir -p "$DOWNLOAD_DIR"

log "环境检查"
info "系统: $(. /etc/os-release && echo "$PRETTY_NAME")"
info "架构: $(uname -m)   主机名: $(hostname -s)"

MEM_MB=$(awk '/MemTotal/{print int($2/1024)}' /proc/meminfo)
[ "$MEM_MB" -lt 1500 ] && warn "内存 ${MEM_MB}MB 偏小，建议 2GB 以上"
info "内存: ${MEM_MB}MB   /var 可用: $(df -Pm /var | awk 'NR==2{print $4}')MB"

command -v curl >/dev/null 2>&1 || dnf install -y curl >/dev/null
command -v tar  >/dev/null 2>&1 || dnf install -y tar  >/dev/null
command -v python3 >/dev/null 2>&1 || dnf install -y python3 >/dev/null

# ------------------------------ 工具函数 --------------------------------------
fetch() {  # fetch <目标路径> <url...>
  local dest="$1"; shift
  local url
  for url in "$@"; do
    info "下载: $url"
    if curl -fL --retry 3 --retry-delay 2 --connect-timeout 15 \
            --max-time 900 -o "${dest}.part" "$url" 2>/dev/null; then
      mv -f "${dest}.part" "$dest"; return 0
    fi
    rm -f "${dest}.part"
    warn "失败，尝试下一个源"
  done
  return 1
}

# ============================== 1. Prometheus =================================
log "安装 Prometheus ${PROM_VER}"
getent group prometheus >/dev/null 2>&1 || groupadd --system prometheus
getent passwd prometheus >/dev/null 2>&1 || \
  useradd --system --no-create-home --shell /sbin/nologin --gid prometheus prometheus
mkdir -p /etc/prometheus /var/lib/prometheus

PKG="prometheus-${PROM_VER}.linux-${ARCH}"
if [ ! -x /usr/local/bin/prometheus ]; then
  fetch "${DOWNLOAD_DIR}/${PKG}.tar.gz" \
    "https://github.com/prometheus/prometheus/releases/download/v${PROM_VER}/${PKG}.tar.gz" \
    || die "下载失败，可手工放到 ${DOWNLOAD_DIR}/${PKG}.tar.gz 后重跑"
  tar xf "${DOWNLOAD_DIR}/${PKG}.tar.gz" -C "$DOWNLOAD_DIR"
  install -m 0755 "${DOWNLOAD_DIR}/${PKG}/prometheus" /usr/local/bin/prometheus
  install -m 0755 "${DOWNLOAD_DIR}/${PKG}/promtool"   /usr/local/bin/promtool
  cp -r "${DOWNLOAD_DIR}/${PKG}/consoles" "${DOWNLOAD_DIR}/${PKG}/console_libraries" /etc/prometheus/
else
  info "已存在，跳过下载"
fi
info "版本: $(/usr/local/bin/prometheus --version 2>&1 | head -1)"

# 仅在不存在时生成，避免覆盖已有配置
if [ ! -f /etc/prometheus/prometheus.yml ]; then
  cat > /etc/prometheus/prometheus.yml <<'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["127.0.0.1:9090"]
EOF
  info "已生成 /etc/prometheus/prometheus.yml（仅自采集）"
else
  info "prometheus.yml 已存在，保留原文件"
fi
chown -R prometheus:prometheus /etc/prometheus /var/lib/prometheus

cat > /etc/systemd/system/prometheus.service <<EOF
[Unit]
Description=Prometheus Monitoring System
Documentation=https://prometheus.io/docs/
After=network-online.target
Wants=network-online.target

[Service]
User=prometheus
Group=prometheus
Type=simple
ExecStart=/usr/local/bin/prometheus \\
  --config.file=/etc/prometheus/prometheus.yml \\
  --storage.tsdb.path=/var/lib/prometheus/ \\
  --storage.tsdb.retention.time=${RETENTION} \\
  --web.listen-address=:9090 \\
  --web.enable-lifecycle \\
  --web.enable-admin-api
Restart=on-failure
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable prometheus >/dev/null 2>&1
systemctl restart prometheus
info "服务: $(systemctl is-active prometheus)"

# ============================== 2. Grafana ====================================
log "安装 Grafana ${GRAFANA_VER}"
GF_RPM="grafana-${GRAFANA_VER}-1.x86_64.rpm"
if ! rpm -q grafana >/dev/null 2>&1; then
  [ "$ARCH" = "arm64" ] && die "Grafana 官方 rpm 仅提供 x86_64，ARM 请改用 tar 包"
  [ -f "${DOWNLOAD_DIR}/${GF_RPM}" ] || \
    fetch "${DOWNLOAD_DIR}/${GF_RPM}" \
      "https://dl.grafana.com/oss/release/${GF_RPM}" \
      "https://mirrors.tuna.tsinghua.edu.cn/grafana/yum/rpm/Packages/${GF_RPM}" \
      || die "Grafana 下载失败"
  dnf install -y "${DOWNLOAD_DIR}/${GF_RPM}" >/dev/null 2>&1 \
    || rpm -ivh --nodeps "${DOWNLOAD_DIR}/${GF_RPM}" \
    || die "Grafana 安装失败"
else
  info "已安装，跳过"
fi
info "版本: $(rpm -q --qf '%{VERSION}-%{RELEASE}' grafana 2>/dev/null)"

# 数据源自动供给（否则 Grafana 起来也是空壳）
mkdir -p /etc/grafana/provisioning/datasources
cat > /etc/grafana/provisioning/datasources/prometheus.yml <<EOF
apiVersion: 1
datasources:
  - name: Prometheus
    uid: ${PROM_DS_UID}
    type: prometheus
    access: proxy
    url: http://127.0.0.1:9090
    isDefault: true
    editable: true
    jsonData:
      httpMethod: POST
      timeInterval: 15s
EOF
chown -R grafana:grafana /etc/grafana/provisioning

systemctl daemon-reload
systemctl enable grafana-server >/dev/null 2>&1
systemctl restart grafana-server
for _ in $(seq 1 30); do
  curl -sf -o /dev/null "http://127.0.0.1:3000/api/health" && break
  sleep 1
done
info "服务: $(systemctl is-active grafana-server)"

# 改密码: rpm 版必须同时给 --homepath 与 GF_PATHS_DATA，
# 否则 CLI 会在 /usr/share/grafana/data 另建空库，改密不生效
GF_CLI_BIN="/usr/share/grafana/bin/grafana"
GF_HOMEPATH="/usr/share/grafana"
rm -rf "${GF_HOMEPATH}/data" 2>/dev/null || true
if [ -x "$GF_CLI_BIN" ] && \
   GF_PATHS_DATA=/var/lib/grafana GF_PATHS_LOGS=/var/log/grafana \
   "$GF_CLI_BIN" cli --homepath "$GF_HOMEPATH" admin reset-admin-password \
   "$GRAFANA_ADMIN_PASS" >/dev/null 2>&1; then
  info "admin 密码已设置: ${GRAFANA_ADMIN_USER} / ${GRAFANA_ADMIN_PASS}"
  rm -rf "${GF_HOMEPATH}/data" 2>/dev/null || true
else
  warn "改密失败，手工执行:"
  warn "  GF_PATHS_DATA=/var/lib/grafana ${GF_CLI_BIN} cli --homepath ${GF_HOMEPATH} admin reset-admin-password '<密码>'"
fi

# ============================== 3. 防火墙 ====================================
log "配置防火墙"
if systemctl is-active firewalld >/dev/null 2>&1; then
  firewall-cmd --permanent --add-port=9090/tcp >/dev/null 2>&1 || true
  firewall-cmd --permanent --add-port=3000/tcp >/dev/null 2>&1 || true
  firewall-cmd --reload >/dev/null 2>&1 || true
  info "已放行: $(firewall-cmd --list-ports 2>/dev/null)"
else
  info "firewalld 未启用，跳过"
fi

# ============================== 4. 验收 ======================================
log "验收检查"
sleep 3
FAIL=0

chk_active() {
  if systemctl is-active "$1" >/dev/null 2>&1; then
    printf '     %s✓%s %-16s active\n' "$C_OK" "$C_END" "$1"
  else
    printf '     %s✗%s %-16s NOT active\n' "$C_ERR" "$C_END" "$1"; FAIL=1
  fi
}

chk_http() {  # 先落盘再 grep，避免 curl 被 SIGPIPE 误判
  local url="$1" name="$2" expect="$3" tmp
  tmp="$(mktemp)"
  if curl -sf --max-time 15 -o "$tmp" "$url" && grep -q "$expect" "$tmp"; then
    printf '     %s✓%s %-16s OK\n' "$C_OK" "$C_END" "$name"
  else
    printf '     %s✗%s %-16s FAIL (%s)\n' "$C_ERR" "$C_END" "$name" "$url"; FAIL=1
  fi
  rm -f "$tmp"
}

chk_active prometheus
chk_active grafana-server
chk_http "http://127.0.0.1:9090/-/ready"    "prometheus" "Ready"
chk_http "http://127.0.0.1:3000/api/health" "grafana"    "ok"

if /usr/local/bin/promtool check config /etc/prometheus/prometheus.yml >/dev/null 2>&1; then
  printf '     %s✓%s %-16s SUCCESS\n' "$C_OK" "$C_END" "配置语法"
else
  printf '     %s✗%s %-16s FAIL\n' "$C_ERR" "$C_END" "配置语法"; FAIL=1
fi

if curl -sf --max-time 10 -u "${GRAFANA_ADMIN_USER}:${GRAFANA_ADMIN_PASS}" \
     -o /dev/null "http://127.0.0.1:3000/api/search?type=dash-db"; then
  printf '     %s✓%s %-16s OK\n' "$C_OK" "$C_END" "grafana 登录"
else
  printf '     %s✗%s %-16s FAIL\n' "$C_ERR" "$C_END" "grafana 登录"; FAIL=1
fi

sleep 10
curl -s 'http://127.0.0.1:9090/api/v1/targets' \
  | python3 -c '
import sys, json
d = json.load(sys.stdin)
for t in d["data"]["activeTargets"]:
    print("     · %-12s %-24s %s" % (t["labels"].get("job","?"), t["labels"].get("instance","?"), t["health"]))
' 2>/dev/null || true

IP_S=$(hostname -I 2>/dev/null | awk '{print $1}')
echo
echo "================================================================"
if [ "$FAIL" -eq 0 ]; then
  printf '%s安装完成，全部检查通过%s\n' "$C_OK" "$C_END"
else
  printf '%s安装完成，但有检查项未通过，请看上面的 ✗%s\n' "$C_WARN" "$C_END"
fi
echo "================================================================"
echo "  Prometheus : http://${IP_S}:9090"
echo "  Grafana    : http://${IP_S}:3000"
echo "     账号     : ${GRAFANA_ADMIN_USER} / ${GRAFANA_ADMIN_PASS}"
echo
echo "  配置: /etc/prometheus/prometheus.yml"
echo "  数据: /var/lib/prometheus/  (保留 ${RETENTION})"
echo "  提示: 未装 Node Exporter，暂无主机指标；"
echo "        需要时在 scrape_configs 里加 node job 即可"
echo "================================================================"
```

