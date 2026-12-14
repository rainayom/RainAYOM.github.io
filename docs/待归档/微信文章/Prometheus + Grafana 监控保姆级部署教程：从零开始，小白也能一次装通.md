---
title: "Prometheus + Grafana 监控保姆级部署教程：从零开始，小白也能一次装通"
author: "运维观测站"
date: 2026-11-25
source: https://mp.weixin.qq.com/s/NrxcN-LBlEUug845Se3AQg
tags: [wechat]
---
> 服务器 running 得好好的，你却不知道它 CPU 是不是快烧穿了、内存是不是只剩最后一口、磁盘是不是明天就满？等到网站打不开、用户投诉了才发现——这就是"没有监控"的代价。

> 今天这篇，我带你从零搭一套 **Prometheus + Grafana** 监控。不讲虚的架构概念，先把东西装起来、把图跑出来，让你亲眼看到自己服务器的"心电图"。全程命令复制粘贴，**零基础也能跟到底**。

![](Prometheus + Grafana 监控保姆级部署教程：从零开始，小白也能一次装通/img_001.png)

## 先别急着装，搞懂这几个"黑话"

很多教程一上来就甩名词，小白直接劝退。我用大白话先把四个词讲明白，后面你才知道自己在装什么。

### 监控到底在干嘛？

想象你开了家店，想知道生意好不好。你会看：今天来了多少人、卖了多少货、库存还剩多少。服务器监控也是一回事——**看它的"健康指标"**：CPU 用了多少、内存剩多少、磁盘满没满、网卡流量多大。

这些指标有个专业名字叫 **指标（Metric）**，监控系统的活儿就是：**定时去量这些数 → 存起来 → 画成图给你看**。就这三件事。

### Prometheus 是什么？

**Prometheus（普罗米修斯）就是一个"指标仓库 + 定时采集器"。**

它干两件事：

1. **定时去"量"**：每隔几秒，主动跑去问被监控的机器"你现在 CPU 多少？内存多少？"——这个"去问"的动作叫 **抓取（scrape）**。
2. **存起来**：把每次量到的数按时间存好，形成一个"时间序列数据库"，你想看过去一小时、一天的曲线都有。

一句话：**Prometheus 负责"采集 + 存储"，但它的画图功能很弱。**

### Grafana 是什么？

**Grafana 就是那个"画图的大屏"。**

它自己不采集数据，专职干一件事——**把 Prometheus 里存的数字，画成漂亮的折线图、仪表盘、数字卡片**。你看到的那些酷炫监控大屏，基本都是 Grafana 画的。

一句话：**Grafana 负责"展示"，它是给 Prometheus 装的一块显示屏。**

### Exporter 是什么？

这里有个问题：Prometheus 跑去问机器"你 CPU 多少"，机器自己也听不懂啊。所以需要一个小助手装在机器上，**专门把系统指标翻译成 Prometheus 能读懂的格式，并提供一个网址让它来取**——这个小助手就是 **Exporter（导出器）**。

监控 Linux 机器用得最多的叫 **Node Exporter**（node 就是节点，指一台机器）。

### 三个角色的关系（记住这张图）

- **Exporter**：装在目标机器上，负责" reporting 汇报数据"
- **Prometheus**：定时去找 Exporter"取数据"，存进仓库
- **Grafana**：去 Prometheus 仓库"读数据"，画成图

> 打个比方：Exporter 是**体温计**，Prometheus 是**拿着本子定时记录体温的护士**，Grafana 是**把记录画成体温曲线的医生**。三者配合，你就能看到服务器的"体温变化图"。

![](Prometheus + Grafana 监控保姆级部署教程：从零开始，小白也能一次装通/img_002.png)

## 准备工作：先把"地基"打好

### 机器要求

小白建议直接从云厂商买一台最便宜的云服务器（腾讯云/阿里云都可以），或者用 VMware 装一台虚拟机。**最低配置**：

- 系统：CentOS 7 / Rocky Linux 8 / Ubuntu 22.04（本文以 **CentOS/Rocky** 为主，Ubuntu 差异我会单独标注）
- 内存：2GB 起（4GB 更舒服）
- 磁盘：20GB 起
- 网络：能连外网（要下载软件包）

> 想省事？**一台机器就够了**：Prometheus、Grafana、Node Exporter 全装在这一台上，先跑通流程。等你会了，再把 Node Exporter 装到别的机器上实现"监控多台"。

### 统一操作约定

1. 下面命令默认你**用 root 用户**执行。如果不是 root，每条命令前加 `sudo`，或者先执行 `sudo -i` 切到 root。
2. 本文演示机器的 IP 是 `192.168.1.100`，**你要换成自己机器的 IP**（用 `ip addr` 或 `hostname -I` 查看）。
3. 遇到不懂的命令，直接整段复制粘贴回车即可，不用逐字敲。

### 第一步：关掉防火墙的"拦路虎"（新手最容易卡这）

新手为了少踩坑，建议先临时关闭防火墙和 SELinux（学会后再按需开回来）：

```bash
# 关闭防火墙（CentOS/Rocky）
systemctl stop firewalld
systemctl disable firewalld

# 临时关闭 SELinux
setenforce 0
sed -i 's/^SELINUX=enforcing/SELINUX=disabled/' /etc/selinux/config
```

> **说明**：生产环境不要长期关防火墙！正确做法是"放行需要的端口"（后面常见问题里会讲 9090/3000/9100 三个端口怎么放）。这里先关是为了让你一次装通，别被拦在门外。

确认一下时间和网络正常：

```bash
date                    # 看时间对不对，证书/下载会用到
ping -c3 baidu.com     # 确认能上网
```

## 第二步：安装 Prometheus（主角登场）

### 2.1 创建专用用户和目录

出于安全和规范，我们给 Prometheus 建一个专门的用户，不让它用 root 跑：

```bash
# 创建系统用户（不允许登录，专门跑服务）
useradd --system --no-create-home --shell /sbin/nologin prometheus

# 创建程序目录和数据目录
mkdir -p /etc/prometheus
mkdir -p /var/lib/prometheus

# 把数据目录的归属给 prometheus 用户
chown prometheus:prometheus /var/lib/prometheus
```

### 2.2 下载 Prometheus

去官网下载最新版。这里用变量自动拼下载链接（避免你手动找版本）：

```bash
# 定义版本和架构（x86_64 是大多数服务器的架构）
VERSION=2.53.0

# 下载安装包
wget https://github.com/prometheus/prometheus/releases/download/v${VERSION}/prometheus-${VERSION}.linux-amd64.tar.gz
```

> **下载慢/失败怎么办？** GitHub 在国内有时慢，可以用国内镜像站，比如：`https://mirrors.tuna.tsinghua.edu.cn/github-release/prometheus/prometheus/` 找到对应版本下载，再上传到服务器。或者用 `wget` 加 `-c` 断点续传。

如果你的服务器是 **ARM 架构**（比如华为云鲲鹏、树莓派），把 `amd64` 换成 `arm64`。不确定架构？执行 `uname -m` 看一下。

### 2.3 解压并安装

```bash
# 解压
tar xvf prometheus-${VERSION}.linux-amd64.tar.gz

# 进入解压目录
cd prometheus-${VERSION}.linux-amd64

# 把主程序复制到系统命令目录
cp prometheus promtool /usr/local/bin/

# 把控制台模板和页面文件复制到配置目录
cp -r consoles console_libraries /etc/prometheus/
```

验证一下装好了没：

```bash
prometheus --version
```

能看到版本号就说明 OK。

### 2.4 写配置文件

Prometheus 的所有行为都写在一个 `prometheus.yml` 文件里。先写一个最基础的版本：

```bash
cat > /etc/prometheus/prometheus.yml <<'EOF'
# 全局配置
global:
  scrape_interval: 15s      # 每 15 秒抓取一次数据
  evaluation_interval: 15s  # 每 15 秒评估一次告警规则

# 抓取配置：告诉 Prometheus 去哪里取数据
scrape_configs:
  # 监控 Prometheus 自己
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]
EOF
```

> **重点理解**`scrape_configs` 这一段：这是 Prometheus 的核心。每个 `- job_name` 就是一个"监控任务"，`targets` 里写的是"去哪取数据"（地址:端口）。现在这里只有 Prometheus 自己，等会儿装了 Node Exporter，我们会往这里再加一条。

设置文件归属：

```bash
chown -R prometheus:prometheus /etc/prometheus
```

### 2.5 做成系统服务（这样开机自启、后台运行）

手工启动的进程，终端一关就没了。我们要把它注册成 **systemd 服务**，让它后台常驻、开机自启：

```bash
cat > /etc/systemd/system/prometheus.service <<'EOF'
[Unit]
Description=Prometheus Monitoring System
After=network.target

[Service]
User=prometheus
Group=prometheus
Type=simple
ExecStart=/usr/local/bin/prometheus \
  --config.file=/etc/prometheus/prometheus.yml \
  --storage.tsdb.path=/var/lib/prometheus/ \
  --web.listen-address=:9090
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF
```

启动服务：

```bash
# 重新加载 systemd 配置
systemctl daemon-reload

# 启动 Prometheus
systemctl start prometheus

# 设为开机自启
systemctl enable prometheus

# 查看运行状态（active (running) 就是成功）
systemctl status prometheus
```

### 2.6 验证：打开 Prometheus 自带界面

浏览器访问：

```
http://192.168.1.100:9090
```

能看到 Prometheus 的蓝色界面就成功了！点顶部菜单 **Status → Targets**，如果看到 `prometheus` 这个 job 状态是绿色 **UP**，说明它在正常抓取自己的数据。

> 如果是云服务器，记得去控制台的"安全组"放行 **9090** 端口，否则外网访问不了。在本机/虚拟机里则用服务器 IP 直接访问。

## 第三步：安装 Node Exporter（让机器开口"报数"）

Prometheus 装好了，但它现在只能看自己。要监控这台机器的 CPU、内存、磁盘，就得装 **Node Exporter**。

### 3.1 下载并安装

```bash
# Node Exporter 版本
NV=1.8.1

# 下载
wget https://github.com/prometheus/node_exporter/releases/download/v${NV}/node_exporter-${NV}.linux-amd64.tar.gz

# 解压
tar xvf node_exporter-${NV}.linux-amd64.tar.gz

# 复制主程序
cp node_exporter-${NV}.linux-amd64/node_exporter /usr/local/bin/
```

同样建个专用用户：

```bash
useradd --system --no-create-home --shell /sbin/nologin node_exporter
```

### 3.2 做成系统服务

```bash
cat > /etc/systemd/system/node_exporter.service <<'EOF'
[Unit]
Description=Node Exporter
After=network.target

[Service]
User=node_exporter
Group=node_exporter
Type=simple
ExecStart=/usr/local/bin/node_exporter --web.listen-address=:9100
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl start node_exporter
systemctl enable node_exporter
systemctl status node_exporter
```

### 3.3 验证 Node Exporter

在浏览器访问：

```
http://192.168.1.100:9100/metrics
```

你会看到一大堆密密麻麻的文字，类似：

```
node_cpu_seconds_total{cpu="0",mode="idle"} 12345.67
node_memory_MemAvailable_bytes 1234567890
node_filesystem_avail_bytes{mountpoint="/"} 987654321
```

**别被吓到**——这就是 Exporter 提供的"原始数据"，每一行是一个指标的名字 + 数值。Prometheus 就是来读这个页面的。（对应端口 **9100**）

## 第四步：让 Prometheus 去抓 Node Exporter（把两者连起来）

现在"护士"和"体温计"都在了，要让护士知道去哪量体温。编辑配置文件：

```bash
vi /etc/prometheus/prometheus.yml
```

在 `scrape_configs` 下面再加一段（注意缩进，YAML 对缩进敏感，**用空格不要用 Tab**）：

```yaml
scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]

  # 新增：监控本机系统指标
  - job_name: "node_exporter"
    static_configs:
      - targets: ["localhost:9100"]
```

> **要监控别的机器？** 很简单，把 `targets` 里加上对方的 IP 就行，比如 `targets: ["192.168.1.100:9100", "192.168.1.101:9100"]`，前提那台机器也装了 Node Exporter、并放行 9100 端口。

改完配置先**检查语法**（重要习惯，避免写错导致服务起不来）：

```bash
promtool check config /etc/prometheus/prometheus.yml
```

看到 `SUCCESS` 就对了。然后让 Prometheus 重新加载配置（不用重启服务）：

```bash
curl -X POST http://localhost:9090/-/reload
```

> 如果报错说 reload 没开启，就直接 `systemctl restart prometheus` 重启，效果一样。

再回到浏览器 **Status → Targets**，现在应该能看到 **两个** job 都是绿色 **UP**——恭喜，采集链路通了！

![](Prometheus + Grafana 监控保姆级部署教程：从零开始，小白也能一次装通/img_003.png)

## 第五步：安装 Grafana（请出"画图大屏"）

数据采集和存储都好了，现在装 Grafana 把它们画成图。

### 5.1 用官方仓库安装（CentOS/Rocky）

```bash
# 写入 Grafana 官方 yum 源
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

# 安装
yum install -y grafana
```

**Ubuntu 用户**改用下面这套：

```bash
sudo apt-get install -y apt-transport-https software-properties-common wget
wget -q -O - https://packages.grafana.com/gpg.key | sudo apt-key add -
echo "deb https://packages.grafana.com/oss/deb stable main" | sudo tee -a /etc/apt/sources.list.d/grafana.list
sudo apt-get update
sudo apt-get install -y grafana
```

### 5.2 启动 Grafana

```bash
systemctl daemon-reload
systemctl start grafana-server
systemctl enable grafana-server
systemctl status grafana-server
```

### 5.3 登录 Grafana

浏览器访问（默认端口 **3000**）：

```
http://192.168.1.100:3000
```

默认账号密码都是 **admin**：

- 用户名：`admin`
- 密码：`admin`

第一次登录会让你**改密码**，改完就进入主界面了。

> 云服务器记得放行 **3000** 端口。

## 第六步：在 Grafana 里配置数据源 + 导入仪表盘（见证奇迹）

这是最后一步，也是最有成就感的一步——把 Prometheus 的数据接到 Grafana，然后导入一个现成的漂亮大屏。

### 6.1 添加 Prometheus 数据源

1. 左侧菜单点 **Connections（连接）→ Data sources（数据源）**
2. 点右上角 **Add new data source**
3. 搜索并选择 **Prometheus**
4. 在 **URL** 一栏填：`http://localhost:9090`因为 Prometheus 和 Grafana 装在同一台机器，用 localhost 即可。如果不在一台机器，填 Prometheus 那台的 IP。
5. 拉到最下面点 **Save & test**
6. 看到绿色的 **"Data source is working"** 就成功了

### 6.2 导入现成的仪表盘（一行数字不用写）

Grafana 强大的地方在于——全世界网友分享了海量现成仪表盘，直接导入就能用。

1. 左侧菜单点 **Dashboards → New → Import**
2. 在 **Import via grafana.com** 输入框填仪表盘 ID：**`1860`**1860 是 Node Exporter Full，最经典的主机监控大屏，显示 CPU、内存、磁盘、网络等全套指标。
3. 点 **Load**
4. 在下面的 **Prometheus** 下拉框选刚才建的数据源
5. 点 **Import**

瞬间，一张信息量巨大的监控大屏就出来了——CPU 曲线、内存占用、磁盘读写、网络流量全都有，还在实时跳动！

![](Prometheus + Grafana 监控保姆级部署教程：从零开始，小白也能一次装通/img_004.png)

> **想导入更多大屏？** 去 grafana.com/dashboards 搜索，找到喜欢的记下 ID，用同样方法导入。常用 ID：1860（主机监控）、9276（Docker 监控）、11074（MySQL 监控）。

### 6.3 自己动手画一张简单的图（选学）

想理解图表怎么来的？试一下：

1. 新建 Dashboard，添加一个 Panel（面板）
2. 数据源选 Prometheus
3. 在 Metrics 框里输入查询：`node_memory_MemAvailable_bytes`
4. 右边就能看到可用内存的曲线了

这行 `node_memory_MemAvailable_bytes` 就是第三步里你在 `:9100/metrics` 页面看到的指标名——**Grafana 查的就是这些指标**。是不是串起来了？

## 第七步：验证整套系统是否在正常工作

按顺序核对，全绿就说明部署成功：

| 检查项 | 怎么验证 | 成功标志 |
| --- | --- | --- |
| Prometheus 服务 | `systemctl status prometheus` | active (running) |
| Node Exporter 服务 | `systemctl status node_exporter` | active (running) |
| Grafana 服务 | `systemctl status grafana-server` | active (running) |
| 采集链路 | Prometheus 的 Status → Targets | node_exporter 是绿色 UP |
| 数据源 | Grafana 的 Data sources | Data source is working |
| 仪表盘 | 打开的 1860 大屏 | 图表有数据、在跳动 |

如果大屏上图表是空的，别慌——**多半是时间范围问题**：点右上角的时间选择器（默认 Last 6 hours），改成 **Last 15 minutes**，等一两分钟让数据攒起来就有了。

## 第八步：常见问题排查（小白踩坑集中营）

### 问题 1：浏览器打不开 9090 / 3000 / 9100 页面

**原因**：90% 是防火墙或云安全组没放行端口。

```bash
# 临时放行三个端口（CentOS/Rocky）
firewall-cmd --permanent --add-port=9090/tcp
firewall-cmd --permanent --add-port=3000/tcp
firewall-cmd --permanent --add-port=9100/tcp
firewall-cmd --reload
```

云服务器还要去控制台的**安全组**里放行这三个端口。

### 问题 2：Targets 里 node_exporter 显示 DOWN

按顺序排查：

```bash
# ① 确认 node_exporter 在跑
systemctl status node_exporter

# ② 确认本机能取到数据
curl http://localhost:9100/metrics | head

# ③ 确认 prometheus.yml 里 targets 地址和端口写对了
grep -A2 node_exporter /etc/prometheus/prometheus.yml
```

如果用了别的机器 IP，确认那台机器放行 9100、且能从 Prometheus 机器上 `curl` 通。

### 问题 3：改了配置不生效

Prometheus 改配置后**必须重载**才生效：

```bash
promtool check config /etc/prometheus/prometheus.yml   # 先查语法
curl -X POST http://localhost:9090/-/reload            # 再重载
# 或者直接重启
systemctl restart prometheus
```

### 问题 4：Grafana 数据源报 "Bad Gateway" 或连接失败

- 检查 URL 填的对不对：同机用 `http://localhost:9090`，别写成 `http://localhost:3000`（写错成自己）
- 检查 Prometheus 是不是活着：`curl http://localhost:9090`

### 问题 5：仪表盘一片空白、没数据

- 检查时间范围：改成 Last 15 minutes
- 检查数据源选对了没
- 确认 Targets 是 UP 状态（数据源没数据，图当然是空的）
- 等几分钟，Prometheus 需要时间攒数据

### 问题 6：忘记 Grafana 密码了

```bash
grafana-cli admin reset-admin-password 新密码
systemctl restart grafana-server
```

### 问题 7：服务起不来，怎么查日志？

万能排错三板斧：

```bash
# 看服务状态
systemctl status 服务名

# 看详细日志
journalctl -u 服务名 -f

# 检查配置文件语法
promtool check config /etc/prometheus/prometheus.yml
```

把日志里红色的报错信息复制到搜索引擎，**99% 的问题前人都遇到过**。

![](Prometheus + Grafana 监控保姆级部署教程：从零开始，小白也能一次装通/img_005.png)

## 收尾：一张清单 + 三句心里话

### 部署检查清单

- 建了 prometheus、node_exporter 两个专用用户
- Prometheus 装好、服务 running、9090 能打开
- Node Exporter 装好、服务 running、9100/metrics 有数据
- prometheus.yml 里加了 node_exporter 抓取任务
- promtool 检查配置返回 SUCCESS
- Grafana 装好、服务 running、3000 能登录
- 添加了 Prometheus 数据源，测试通过
- 导入了 1860 仪表盘，图表在跳动
- 三个端口在防火墙/安全组放行（生产环境）
- 所有服务都设了开机自启（enable）

### 三句心里话

1. **先跑通，再深究。** 别一上来就钻 PromQL 语法、告警规则。先把这套装起来、看到图，你就已经超过一大半"只看不练"的人了。
2. **改配置前先备份，改完先检查。**`promtool check config` 这个习惯能救你无数次。
3. **监控的价值不在"装好"，在"每天看一眼"。** 把大屏存成书签，养成随手看一眼的习惯，才是它真正的意义。

到这儿，你已经拥有了一套能实时显示服务器健康状况的监控系统。下一步可以研究 **告警规则 + Alertmanager**（CPU 超 80% 自动发邮件/钉钉），那是进阶话题——关注我，后面接着讲。

**你在部署过程中卡在哪一步了？评论区留言**
