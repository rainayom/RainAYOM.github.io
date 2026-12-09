---
tags:
  - docker
  - 容器
  - openEuler
  - 运维手册
  - compose
---

# Docker 部署与运维手册（openEuler 24.03）

以 192.168.7.130 的实际环境为基线整理：从装 Docker、配 daemon.json、接镜像加速，到日常增删查改与排障，全部给可复制的命令。

镜像加速的完整原理与多源测速机制见 [Docker 镜像加速：单端口多仓库代理](./Docker镜像加速单端口多仓库代理.md)，本文只给结论和用法。

## 一、环境基线

| 项目 | 值 |
| --- | --- |
| 操作系统 | openEuler 24.03 (LTS-SP3) |
| 内核 | 6.6.0-145.3.38.169.oe2403sp3.x86_64 |
| 规格 | 4 核 / 7.2 GiB / 根分区 63G |
| Docker | docker-ce 29.10.1（el9 包） |
| containerd | 2.4.2（`disabled_plugins = ["cri"]`） |
| Compose / Buildx | v5.8.1 / v0.39.1 |
| 存储驱动 | overlay2（Backing Filesystem: extfs） |
| Cgroup | version 1，driver = cgroupfs |
| 数据目录 | `/var/lib/docker`（当前 2.6G，overlay2 占 2.6G） |
| 镜像加速 | `http://127.0.0.1:5100`（本地单端口多仓库代理） |
| 防火墙 | firewalld inactive，Docker 自管 iptables NAT |
| Live Restore | 开启 |

端口占用一览：

| 端口 | 用途 |
| --- | --- |
| 9000 / 9443 | Portainer（容器 portainer） |
| 2222 | oe-node1 容器 SSH（映射容器 22） |
| 5100 | 镜像加速代理（nginx，仅本机用） |

## 二、安装

二种装法，按场景选：

| 方式 | 适用 | 优点 | 代价 |
| --- | --- | --- | --- |
| dnf 装 docker-ce | 能上网、要长期维护 | 升级一条命令，有依赖与 SELinux 策略 | 依赖仓库可用性 |
| 二进制静态包 | 内网/离线、不能装 rpm 依赖 | 单文件、无依赖、想装哪个版本装哪个 | systemd 单元要手写，无自动升级 |

二种方式**不要混装**：

rpm 装的是 `/usr/bin/dockerd`，二进制与源码一般落 `/usr/local/bin/dockerd`，

PATH 里 `/usr/local/bin` 优先，容易出现「systemctl 起的是 A，命令行敲的是 B」。

**用两条命令确认：**

```bash
command -v dockerd; dockerd -v
systemctl cat docker | grep ExecStart
```

### 2.1 包管理器yum/dnf安装

#### 2.1.1配置源

openEuler 24.03 没有官方 docker-ce 源，直接用 CentOS/RHEL 9 的 el9 包，阿里云镜像站即可：

```bash
#安装依赖
dnf install -y yum-utils

#添加yum源
cat >/etc/yum.repos.d/docker-ce.repo <<'EOF'
[docker-ce-stable]
name=Docker CE Stable - aliyun
baseurl=https://mirrors.aliyun.com/docker-ce/linux/centos/9/x86_64/stable/
enabled=1
gpgcheck=1
gpgkey=https://mirrors.aliyun.com/docker-ce/linux/centos/gpg
EOF

dnf clean all && dnf makecache
```

#### 2.1.2 安装与启动

```bash
#安装
dnf -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin


##配置镜像加速器（国内必配）
mkdir -p /etc/docker
cat > /etc/docker/daemon.json <<'EOF'
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://dockerproxy.net"
  ],
  "insecure-registries": ["192.168.7.50:5000"]
}
EOF
systemctl daemon-reload && systemctl restart docker
# registry-mirrors：拉镜像走加速站；insecure-registries：私有仓库走HTTP


#设置启动与开机自启，查看服务状态
systemctl enable --now docker
systemctl status docker --no-pager

#查看版本
docker version        # 客户端 + 服务端都要有输出
docker compose version
```

不需要 `--setopt` 装 docker.io 包，也不要用 openEuler 自带的 podman-docker 混装。

#### 2.1.3 验证

```bash
## 看 Registry Mirrors 是否生效
docker info | grep -E 'Server Version|Storage Driver|Docker Root Dir|Cgroup Driver'

## 能打出 Hello from Docker! = 全链路通
docker run --rm hello-world

docker run --rm -d --name t nginx:alpine && curl -sI http://127.0.0.1 | head -1 && docker rm -f t
systemctl is-enabled docker
```

### 2.4 二进制静态包安装（离线可用）

官方把 dockerd、containerd、runc、ctr、docker-proxy、containerd-shim-runc-v2 全打进一个 tar 包，解压即用，不需要任何 rpm 依赖。7.130 实测该地址可达，`docker-29.10.1.tgz` 约 75 MB。

```bash
VER=29.10.1
ARCH=x86_64                       # aarch64 机器改成 aarch64

# 官方源；国内可换阿里云静态镜像（内容一致）
curl -fLO https://download.docker.com/linux/static/stable/${ARCH}/docker-${VER}.tgz
# curl -fLO https://mirrors.aliyun.com/docker-ce/linux/static/stable/${ARCH}/docker-${VER}.tgz

# 有 checksum 时务必核对：https://download.docker.com/linux/static/stable/${ARCH}/ 目录里的 .sha256
sha256sum docker-${VER}.tgz

tar xzf docker-${VER}.tgz          # 解压 docker/ 目录
install -m 0755 docker/* /usr/local/bin/
#install -m 0755 docker/* /usr/local/bin/
#        └ 权限  └ 源（glob 展开多个文件）  └ 目标目录（必须已存在）


groupadd -f docker && usermod -aG docker "$USER"    # 普通用户免 sudo

dockerd --version && containerd --version && runc --version
```

二进制包**不含 systemd 单元**，两个都要自己写。

`/etc/systemd/system/containerd.service`：

```ini
[Unit]
Description=containerd container runtime
Documentation=https://containerd.io
After=network.target local-fs.target

[Service]
ExecStartPre=-/sbin/modprobe overlay
ExecStart=/usr/local/bin/containerd
Type=notify
Delegate=yes
KillMode=process
Restart=always
RestartSec=5
LimitNPROC=infinity
LimitCORE=infinity
LimitNOFILE=1048576
TasksMax=infinity
OOMScoreAdjust=-999

[Install]
WantedBy=multi-user.target
```

`/etc/systemd/system/docker.service`：

```ini
[Unit]
Description=Docker Application Container Engine
Documentation=https://docs.docker.com
After=network-online.target containerd.service
Wants=network-online.target
Requires=containerd.service

[Service]
Type=notify
ExecStart=/usr/local/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock
ExecReload=/bin/kill -s HUP $MAINPID
TimeoutStartSec=0
Restart=always
RestartSec=2
StartLimitBurst=3
LimitNOFILE=1048576
LimitNPROC=infinity
LimitCORE=infinity
TasksMax=infinity
Delegate=yes
KillMode=process
OOMScoreAdjust=-500

[Install]
WantedBy=multi-user.target
```

启动与验证（daemon.json 用第三节那份，二进制版同样读 `/etc/docker/daemon.json`）：

```bash
mkdir -p /etc/docker && vi /etc/docker/daemon.json
systemctl daemon-reload
systemctl enable --now containerd docker
systemctl status docker --no-pager
docker info | grep -E 'Server Version|Storage Driver|Docker Root Dir'
docker run --rm hello-world
```

注意事项：

- 包内是静态链接的二进制，不依赖系统 glibc，但 **overlay2 与 iptables 仍靠内核**，`/sbin/modprobe overlay` 失败就是内核模块没装。
- 没有 SELinux 策略、没有 dnf 记录，`rpm -qa | grep docker` 查不到，安全扫描与补丁管理要自己维护。
- 升级 = 停服务 → 覆盖 `/usr/local/bin` 下的二进制 → `systemctl start`，镜像与容器数据保留在 `/var/lib/docker`。
- 需要 compose 时单独放插件：`mkdir -p /usr/local/lib/docker/cli-plugins`，把 `docker-compose` 二进制丢进去并 `chmod +x`。

### 2.5 源码编译安装（要改代码 / 要指定 commit / 要审计）

参考 [第 28 课 Docker 平台安装部署](../../kylin/04-容器与云原生/28-Docker平台安装部署.md) 的组织方式，这一节按「清场 → 依赖 → 编译 → 装二进制 → 写 unit → 验证 → 排错」走一遍，照着敲就能出一份自己的 dockerd。

!!! warning "先想清楚再动手"
    源码编译只解决「dockerd 是我编的」这一件事。containerd、runc、docker 命令行客户端都不在 moby 仓库里，要另外准备；装完没有自动升级、没有 rpm 校验、SELinux 策略也没人管。生产环境优先 dnf，源码版只在要打补丁、要复现某个 commit、要做代码审计时用。

**步骤 1｜清场：先拆掉会冲突的包**

麒麟课第一句就是 `dnf remove docker podman runc`，这里同理——混装过 podman-docker 或老 docker.io 的机器，`/usr/bin/dockerd` 会抢在 `/usr/local/bin` 前面。

```bash
dnf -y remove docker docker-client docker-common podman runc 2>/dev/null
# 确认 PATH 里已经没有旧 dockerd
command -v dockerd; command -v containerd; ls -l /usr/bin/dockerd 2>/dev/null
```

**步骤 2｜构建依赖**

openEuler 24.03 仓库有 `btrfs-progs-devel`、`libseccomp-devel`；没有 `glibc-static`、`device-mapper-devel`，所以走 **dynbinary**（动态链接），不走 static。

```bash
dnf -y install git make gcc gcc-c++ pkgconf-pkg-config btrfs-progs-devel libseccomp-devel
```

**步骤 3｜Go 工具链**

openEuler 仓库只有 go 1.21.4，moby 新版 `go.mod` 要求更高（v29 分支是 `go 1.26.8`），必须用官方包：

```bash
curl -fLO https://go.dev/dl/go1.26.8.linux-amd64.tar.gz
rm -rf /usr/local/go && tar -C /usr/local -xzf go1.26.8.linux-amd64.tar.gz
export PATH=/usr/local/go/bin:$PATH
go version          # go version go1.26.8 linux/amd64
```

**步骤 4｜取源码（用 tag，不用 master）**

```bash
mkdir -p /usr/src && cd /usr/src
git clone --depth 1 --branch v29.10.1 https://github.com/moby/moby.git
cd moby
head -3 go.mod      # 确认 require 的 go 版本 ≤ 本机版本
```

**步骤 5｜编译 dockerd**

```bash
export GOFLAGS=-mod=vendor          # 仓库自带 vendor，不联网也能编
export GOPROXY=https://goproxy.cn,direct
go build -trimpath -ldflags "-s -w" -o /tmp/dockerd ./cmd/dockerd
/tmp/dockerd --version              # 不带 -X 时显示 dev
```

要带正确版本号就注入 `dockerversion`：

```bash
go build -trimpath \
  -ldflags "-s -w -X github.com/moby/moby/v2/dockerversion.Version=29.10.1 -X github.com/moby/moby/v2/dockerversion.GitCommit=$(git rev-parse --short HEAD)" \
  -o /tmp/dockerd ./cmd/dockerd
```

**步骤 6｜装二进制 + 写 systemd 单元**

麒麟课二进制那节是 `cp docker/* /usr/bin/`，源码编译别跟着放 `/usr/bin`，统一落 `/usr/local/bin`，和 rpm 版天然隔离。

```bash
install -m 0755 /tmp/dockerd /usr/local/bin/dockerd
# containerd / runc / ctr 从静态包里取一份，版本要对齐 dockerd
install -m 0755 docker/containerd docker/runc docker/ctr /usr/local/bin/
```

两个单元文件（`/etc/systemd/system/`）：

```ini
# /etc/systemd/system/containerd.service
[Unit]
Description=containerd container runtime
After=network.target local-fs.target

[Service]
ExecStartPre=-/sbin/modprobe overlay
ExecStart=/usr/local/bin/containerd
Type=notify
Delegate=yes
KillMode=process
Restart=always
RestartSec=5
LimitNOFILE=1048576
TasksMax=infinity
OOMScoreAdjust=-999

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/docker.service
[Unit]
Description=Docker Application Container Engine
After=network-online.target containerd.service
Wants=network-online.target
Requires=containerd.service

[Service]
Type=notify
ExecStart=/usr/local/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock
ExecReload=/bin/kill -s HUP $MAINPID
TimeoutStartSec=0
Restart=always
RestartSec=2
LimitNOFILE=1048576
TasksMax=infinity
Delegate=yes
KillMode=process
OOMScoreAdjust=-500

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now containerd docker
systemctl cat docker | grep ExecStart     # 必须指向 /usr/local/bin/dockerd
```

**步骤 7｜编译命令行客户端（另一个仓库）并验证**

```bash
cd /usr/src
git clone --depth 1 --branch v29.10.1 https://github.com/docker/cli.git
cd cli
GOFLAGS=-mod=vendor go build -trimpath -ldflags "-s -w" -o /tmp/docker ./cmd/docker
install -m 0755 /tmp/docker /usr/local/bin/docker
```

```bash
docker version                       # Client / Server 都有版本号
docker info | grep -E 'Storage Driver|Cgroup Driver|Docker Root Dir'
docker run --rm hello-world          # 能打出 Hello from Docker! 即全链路通
```

**报错对照表（现象 → 原因 → 解决）**

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| `go: module requires Go >= 1.26.8` | 用了仓库自带 go 1.21.4 | 按步骤 3 装官方 Go，`export PATH=/usr/local/go/bin:$PATH` |
| `pkg-config: seccomp` / `btrfs` 找不到 | 少 devel 包 | `dnf -y install libseccomp-devel btrfs-progs-devel` |
| 编译通过，`systemctl start docker` 秒退 | containerd 没起或 socket 路径不对 | 先 `systemctl status containerd`，再核对 `--containerd=` 路径 |
| `docker version` 报 `Cannot connect to the Docker daemon` | 客户端和服务端不是同一份/服务没起 | `systemctl start docker`；`command -v docker` 确认客户端位置 |
| `systemctl cat docker` 里是 `/usr/bin/dockerd` | 旧 rpm 版还在，PATH 优先 | 回到步骤 1 清场，`rpm -q docker-ce` 确认卸干净 |
| `docker version` 显示 `dev` | 没注入版本号 | 用步骤 5 的 `-X ...dockerversion.Version=...` 重编 |
| 容器起不来，日志报 shim 版本不匹配 | containerd/runc 与 dockerd 版本错配 | 三个二进制同一版本来源，别混用旧静态包 |
| `cgroup driver` 不一致告警 | 单元里没指定 | `daemon.json` 加 `"exec-opts": ["native.cgroupdriver=cgroupfs"]` |

**回滚**：编坏了就把旧二进制放回去再 `systemctl restart docker`；`live-restore: true` 能让 restart 期间容器不断，但编到一半的 dockerd 不要直接替换正在跑的那份，先 `docker info` 留个版本记录。

```bash
# 回滚到 rpm 版
systemctl disable --now docker containerd
rm -f /usr/local/bin/{dockerd,docker,containerd,containerd-shim-runc-v2,ctr,runc,docker-proxy,docker-init}
rm -f /etc/systemd/system/docker.service /etc/systemd/system/containerd.service
systemctl daemon-reload
dnf -y install docker-ce docker-ce-cli containerd.io
systemctl enable --now docker
```

### 2.6 三种方式的选择建议

- **生产长期跑**：dnf（或内网自建 yum 镜像），升级、安全公告、依赖都有兜底。
- **内网整机隔离、只求装上**：二进制静态包。7.130 这种能出网的最省事，装完和 rpm 版行为一致。
- **要改 dockerd 行为、要审代码、要复现某个 commit**：源码编译。编完记得把 `containerd`/`runc` 一起对齐版本，否则 shim 与 daemon 版本错配会出现容器起不来。

### 2.7 卸载

按当初的安装方式选一条：

```bash
# A. dnf 安装
systemctl disable --now docker
dnf -y remove docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
rm -rf /var/lib/docker /var/lib/containerd /etc/docker

# B. 二进制 / 源码安装
systemctl disable --now docker containerd
rm -f /etc/systemd/system/docker.service /etc/systemd/system/containerd.service
systemctl daemon-reload
rm -f /usr/local/bin/{dockerd,docker,containerd,containerd-shim-runc-v2,ctr,runc,docker-proxy,docker-init}
rm -rf /var/lib/docker /var/lib/containerd /etc/docker /usr/local/lib/docker

# C. 混装过：先确认 systemctl 用的是哪一个，再删对应那份
command -v dockerd; systemctl cat docker | grep ExecStart
```

## 三、配置 daemon.json（镜像加速器）

`/etc/docker/daemon.json` 是 dockerd 的主配置入口，日常最常动的就是**镜像加速**这一项——国内不配，`docker pull` 基本就是超时。这一节先给能直接抄的最小配置，再给 7.130 上的完整版，最后是改完怎么验证。

### 3.1 最小必配：镜像加速器

**A. 有本地代理（7.130 的做法，推荐）**

```bash
mkdir -p /etc/docker
cat > /etc/docker/daemon.json <<'EOF'
{
  "registry-mirrors": ["http://127.0.0.1:5100"],
  "insecure-registries": ["127.0.0.1:5100"]
}
EOF
systemctl daemon-reload && systemctl restart docker
# registry-mirrors：拉镜像走加速站；insecure-registries：代理是明文 HTTP，必须放行

docker info | grep -A2 'Registry Mirrors'      # 能看到 5100 即生效
```

**B. 没有本地代理，用公网加速站（临时/测试）**

```bash
mkdir -p /etc/docker
cat > /etc/docker/daemon.json <<'EOF'
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://dockerproxy.net"
  ],
  "insecure-registries": ["192.168.7.50:5000"]
}
EOF
systemctl daemon-reload && systemctl restart docker
```

两个键的区别，别混：

| 键 | 管什么 | 常见错误 |
| --- | --- | --- |
| `registry-mirrors` | **只对 docker.io 生效**，给官方 Hub 换一条更快的路 | 以为配了它就能拉 `gcr.io`/`ghcr.io`/`quay.io`，实际无效 |
| `insecure-registries` | 允许用 **HTTP**（无 TLS）访问的仓库地址，私有仓库、本地代理都要放行 | 写成 `http://ip:port` 带协议头，正确写法是 `ip:port` |

!!! tip "`systemctl daemon-reload` 是习惯动作"
    只改 `daemon.json` 其实不需要 `daemon-reload`（它重载的是 unit 文件），`systemctl restart docker` 就够；但先 reload 再 restart 不会出错，脚本里一起写省得漏。

### 3.2 7.130 上的完整配置

除了加速，还压了日志、并发和 cgroup 驱动：

```json
{
  "registry-mirrors": ["http://127.0.0.1:5100"],
  "insecure-registries": ["127.0.0.1:5100"],
  "log-driver": "json-file",
  "log-opts": { "max-size": "100m", "max-file": "3" },
  "storage-driver": "overlay2",
  "data-root": "/var/lib/docker",
  "live-restore": true,
  "default-ulimits": { "nofile": { "Name": "nofile", "Hard": 65535, "Soft": 65535 } },
  "max-concurrent-downloads": 12,
  "max-concurrent-uploads": 5,
  "exec-opts": ["native.cgroupdriver=cgroupfs"]
}
```

| 配置项 | 作用 | 注意 |
| --- | --- | --- |
| `registry-mirrors` | docker.io 镜像走本地代理 | 只对 docker.io 生效，gcr/ghcr/quay/k8s 无效 |
| `insecure-registries` | 允许 http 访问 5100 | 代理是明文 http，必须放行 |
| `log-opts` | 单容器日志上限 100m × 3 | 不设会写爆磁盘 |
| `data-root` | 数据目录 | 改之前先停容器，否则丢数据 |
| `live-restore` | 重启 docker 不杀容器 | 容器不重启，但网络与端口映射仍需重启容器才恢复 |
| `default-ulimits` | 默认文件句柄 65535 | 高并发服务必配 |
| `max-concurrent-downloads` | 单镜像并发拉层数 12 | 内网代理场景提速明显 |
| `exec-opts` | cgroupfs 驱动 | 与 k8s 的 systemd 驱动不一致时集群会有告警，单机无所谓 |

### 3.3 改完怎么确认生效

```bash
python3 -m json.tool /etc/docker/daemon.json >/dev/null && echo JSON OK
systemctl restart docker
docker info | grep -A2 'Registry Mirrors'
docker run --rm hello-world        # 能打出 Hello from Docker! 说明加速链路通
```

**坑**：daemon.json 一个字符写错，docker 直接起不来，`journalctl -u docker -n 30` 只能看到 `unable to configure the Docker daemon`。养成先 `json.tool` 校验再重启的习惯；真起不来就把备份的 `daemon.json.bak.*` 换回去，`systemctl restart docker` 立刻恢复。

## 四、镜像加速怎么用

| 仓库 | 命令 | 说明 |
| --- | --- | --- |
| docker.io | `docker pull nginx:alpine` | 自动走 5100，无需改 |
| gcr.io | `dpull gcr.io/distroless/static:nonroot` | 脚本拼前缀，拉完打回原名 |
| registry.k8s.io | `dpull registry.k8s.io/pause:3.9` | 同上 |
| ghcr.io | `dpull ghcr.io/containerd/nerdctl:v1.7.6` | 同上 |
| quay.io | `dpull quay.io/prometheus/busybox:latest` | 同上 |

非 docker.io 用 `docker pull` 会报 `denied`（路径没带前缀，被当 docker.io 处理）——这是最容易踩的一脚。

代理本身是 nginx + `probe.py` 定时测速，换源、加仓库、排错见 [镜像加速那篇](./Docker镜像加速单端口多仓库代理.md)。

## 五、常用命令速查

### 5.1 镜像

```bash
docker images                          # 本地镜像
docker pull nginx:1.25                 # 拉取
docker tag nginx:1.25 nginx:stable     # 打标签
docker push 192.168.7.130:5000/lab/nginx:1.25   # 推到私有仓库（如已部署 harbor/registry）
docker rmi nginx:stable                # 删镜像（有容器引用时加 -f 或先删容器）
docker image prune -a                  # 删除所有未被容器使用的镜像
docker save -o nginx.tar nginx:1.25    # 导出（离线分发）
docker load -i nginx.tar               # 导入
docker history nginx:1.25              # 看分层
docker inspect nginx:1.25 --format '{{.Config.Env}}'
```

### 5.2 容器生命周期

```bash
docker run -d --name web -p 8080:80 -v /data/web:/usr/share/nginx/html:ro \
  --restart unless-stopped nginx:1.25

docker ps                              # 运行中
docker ps -a                           # 含已停止
docker start|stop|restart|kill web
docker rm -f web                       # 强制删除运行中的容器
docker rename web web2

# 提交成镜像 / 导出容器文件系统
docker commit web web:snapshot
docker export web -o web.tar
```

`--restart` 三档：`no`（默认）、`on-failure[:次数]`、`always` / `unless-stopped`（后者手动 stop 后不会被拉起，生产推荐）。

### 5.3 观察与排障

```bash
docker logs -f --tail 100 web
docker logs --since 30m web
docker stats --no-stream               # CPU/内存/网络快照
docker top web                         # 容器内进程
docker inspect web --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}'
docker inspect web --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'
docker port web
docker diff web                        # 容器可写层相对镜像的改动
```

### 5.4 进容器与传文件

```bash
docker exec -it web /bin/sh            # 无 bash 的镜像用 sh
docker exec -u root -it web bash       # 指定用户
docker cp web:/etc/nginx/nginx.conf ./nginx.conf
docker cp ./index.html web:/usr/share/nginx/html/
```

### 5.5 资源限制

```bash
docker run -d --name api \
  --cpus 1.5 -m 1g --memory-swap 1g \
  --pids-limit 200 \
  --ulimit nofile=65535:65535 \
  --blkio-weight 300 \
  nginx:1.25
```

`-m` 与 `--memory-swap` 相等表示禁用 swap，可避免容器被换出后响应抖动。

### 5.6 网络

```bash
docker network ls
docker network create --subnet 172.28.0.0/16 appnet
docker network inspect appnet
docker run -d --name db --network appnet redis:7
docker run -d --name api --network appnet -p 8080:8080 myapi:1.0   # 同网络内用容器名互访
docker network connect appnet web
```

自定义 bridge 网络内可用**容器名**做 DNS，默认 bridge 不行。

### 5.7 存储卷

```bash
docker volume create pgdata
docker volume ls
docker volume inspect pgdata
docker run -d --name pg -v pgdata:/var/lib/postgresql/data postgres:16
docker volume rm pgdata                # 有容器占用时删不掉
docker volume prune                    # 清理无用卷
```

bind mount 与 volume 的选择：配置文件、代码用 bind mount（`-v /host/path:/ctr/path`，改完生效快）；数据库数据用 volume（性能与权限更省心）。

### 5.8 Compose

```bash
docker compose up -d                   # 后台起
docker compose ps
docker compose logs -f --tail 50 svc
docker compose exec svc sh
docker compose restart svc
docker compose down                    # 停并删容器/网络
docker compose down -v                 # 连卷一起删（数据会没）
docker compose pull && docker compose up -d   # 更新镜像
```

### 5.9 服务与守护进程

```bash
systemctl status docker
systemctl restart docker               # 开了 live-restore，容器不跟着重启
journalctl -u docker -n 100 --no-pager
journalctl -u docker --since '10 min ago' | grep -i error
dockerd --validate --config-file /etc/docker/daemon.json   # 只校验配置
```

## 六、日常运维实务

### 6.1 磁盘清理（按顺序做）

```bash
docker system df                       # 先看占用分布
docker container prune                 # 已停止的容器
docker image prune -a                  # 无引用的镜像
docker volume prune                    # 无引用的卷
docker builder prune                   # 构建缓存
docker system prune -a --volumes       # 一把梭（会删卷，慎用）
```

overlay2 占用大且 `system df` 显示正常时，多半是**已删容器/镜像的日志文件被进程占着**：

```bash
du -sh /var/lib/docker/overlay2
lsof +L1 | grep deleted | head            # 看 deleted 但未释放的文件
systemctl restart docker                  # 释放
```

### 6.2 日志控制

全局在 daemon.json 里限（见第三节）。单容器临时改：

```bash
docker run -d --log-opt max-size=50m --log-opt max-file=3 nginx:1.25
```

已有容器要改，得重建容器（`docker run` 参数不能热改）。

### 6.3 备份与迁移

```bash
# 镜像级
docker save -o app-1.0.tar app:1.0 && scp app-1.0.tar root@target:/root/

# 容器级（含数据卷）
docker run --rm -v pgdata:/data -v $(pwd):/backup alpine \
  tar czf /backup/pgdata-$(date +%F).tar.gz -C /data .
```

### 6.4 批量操作

```bash
docker ps -q | xargs -r docker stop                 # 停全部
docker ps -aq | xargs -r docker rm -f               # 删全部容器
docker images -q | xargs -r docker rmi              # 删全部镜像
docker ps -a --filter 'status=exited' -q | xargs -r docker rm
```

### 6.5 时间与时区

容器默认 UTC。挂时区或设变量：

```bash
docker run -d -e TZ=Asia/Shanghai -v /etc/localtime:/etc/localtime:ro nginx:1.25
```

## 七、排障对照表

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `Cannot connect to the Docker daemon` | 服务没起 / socket 权限 | `systemctl status docker`；普通用户加 `docker` 组 |
| docker 起不来，日志只有 `unable to configure` | daemon.json 语法错 | `python3 -m json.tool` 校验，或 `dockerd --validate` |
| `permission denied while trying to connect` | 用户不在 docker 组 | `usermod -aG docker $USER` 后重新登录 |
| 拉取报 `denied` | 非 docker.io 镜像没带仓库前缀 | 用 `dpull` |
| 拉取报 `unauthorized` / 401 | 源要 token | 换源，见镜像加速文档 |
| 拉取超时 | 代理源全挂 | `python3 /srv/registry-multi/probe.py` 重测 |
| 容器起不来，状态 `Exited (0)` | 主进程跑完就退出 | 换常驻命令，或 `-it` 调试 |
| 状态 `Exited (137)` | 被 SIGKILL，多为 OOM | `docker inspect --format '{{.State.OOMKilled}}'`；调 `-m` |
| 状态 `Exited (130)` | 收到 SIGINT | 检查是否有脚本/重启操作发了信号 |
| 端口被占 `bind: address already in use` | 宿主端口冲突 | `ss -ltnp \| grep :8080` 找占用者 |
| 容器内存正常但宿主内存涨 | page cache + 日志 | 看 `docker stats`、限制日志 |
| 容器内访问不了外网 | 宿主转发或 DNS | `sysctl net.ipv4.ip_forward`、`/etc/resolv.conf` |
| `no space left on device` | 数据盘满 | 按 6.1 清理；必要时迁 `data-root` |

## 八、本机现状（截至 2026-12-09）

容器：

| 名称 | 镜像 | 端口 | 状态 |
| --- | --- | --- | --- |
| portainer | 6053537/portainer-ce:2.45.2 | 9000、9443 | Up |
| oe-node1 | openeuler-ssh:latest | 2222→22 | Up |

管理入口：

- Portainer：http://192.168.7.130:9000
- 知识库面板：http://192.168.7.130:8090（本站）

数据卷：`portainer_data`、`portainer_data_zh`。网络：仅默认 `bridge` / `host` / `none`，未建自定义网络。

## 九、变更记录

| 日期 | 变更 |
| --- | --- |
| 2026-12-02 | 安装 docker-ce 29.x（el9 源），数据目录 `/var/lib/docker` |
| 2026-12-09 | 镜像加速从五端口（5000–5004）改为单端口 5100 + 测速；daemon.json 加并发与日志限制 |

## 十、一条命令装完

上面的手工步骤已经脚本化：[Docker 部署脚本：在线 / 二进制 / 离线一键安装](./Docker部署脚本在线与离线安装.md)。`./install-docker.sh` 一条命令覆盖 dnf 源安装、静态包安装、断网离线安装三条路径，装完自动写 daemon.json 并验证。
