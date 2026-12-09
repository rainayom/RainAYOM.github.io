---
tags:
  - docker
  - 容器
  - openEuler
  - 运维手册
  - compose
---

# Docker 部署与运维手册（openEuler 24.03）

以 192.168.7.130 的实际环境为基线整理：从装 Docker、配 daemon.json、接镜像加速，到日常增删查改与排障，全部给可复制的命令。每个代码块里的 `#` 开头的行都是解释，照抄命令、不用抄解释。

镜像加速的完整原理与多源测速机制见 [Docker 镜像加速：单端口多仓库代理](./Docker镜像加速单端口多仓库代理.md)；想一条命令装完，见 [Docker 部署脚本：在线 / 二进制 / 离线一键安装](./Docker部署脚本在线与离线安装.md)。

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

两种装法，按场景选：

| 方式 | 适用 | 优点 | 代价 |
| --- | --- | --- | --- |
| dnf 装 docker-ce | 能上网、要长期维护 | 升级一条命令，有依赖与 SELinux 策略 | 依赖仓库可用性 |
| 二进制静态包 | 内网/离线、不能装 rpm 依赖 | 单文件、无依赖、想装哪个版本装哪个 | systemd 单元要手写，无自动升级 |

两种方式**不要混装**：rpm 装的是 `/usr/bin/dockerd`，二进制落 `/usr/local/bin/dockerd`，而 PATH 里 `/usr/local/bin` 优先，容易出现「systemctl 起的是 A，命令行敲的是 B」。装完用两条命令确认：

```bash
#
# 1. 看命令行实际调用的是哪个二进制
command -v dockerd; dockerd -v

# 2. 看 systemd 启动的是哪一个（两者必须指向同一份）
systemctl cat docker | grep ExecStart
```

### 2.1 包管理器 yum/dnf 安装

#### 2.1.1 配置源

openEuler 24.03 没有官方 docker-ce 源，直接用 CentOS/RHEL 9 的 el9 包，阿里云镜像站即可：

```bash
#
# 1. 装 yum-utils（提供 yum-config-manager，排查源问题时也用得上）
dnf install -y yum-utils

# 2. 手写 docker-ce 源文件（el9 = CentOS/RHEL 9 的包，openEuler 24.03 兼容）
cat >/etc/yum.repos.d/docker-ce.repo <<'EOF'
[docker-ce-stable]
name=Docker CE Stable - aliyun
baseurl=https://mirrors.aliyun.com/docker-ce/linux/centos/9/x86_64/stable/
enabled=1
gpgcheck=1
gpgkey=https://mirrors.aliyun.com/docker-ce/linux/centos/gpg
EOF

# 3. 清缓存并重建元数据，否则可能读到旧的包索引
dnf clean all && dnf makecache

# 4. 确认源可用（能列出 docker-ce 的版本号即正常）
dnf list --showduplicates docker-ce | tail -5
```

#### 2.1.2 安装与启动

```bash
#
# 1. 装四个核心包：引擎、客户端、运行时、构建插件（compose 可选）
dnf -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 2. 配镜像加速（国内必配，不配基本拉不动；完整参数见第三节）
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

# 3. 重载配置并启动（registry-mirrors 决定拉取走哪个加速站）
systemctl daemon-reload && systemctl restart docker

# 4. 设开机自启，并确认服务是 running
systemctl enable --now docker
systemctl status docker --no-pager

# 5. 看版本：客户端与服务端都要有输出
docker version
docker compose version
```

不需要 `--setopt` 装 docker.io 包，也不要用 openEuler 自带的 podman-docker 混装——那套只是给 podman 套了个 docker 命令壳，行为和真 docker 不一致。

#### 2.1.3 验证

```bash
#
# 1. 看关键项是否生效（Registry Mirrors 里应出现配的加速站）
docker info | grep -E 'Server Version|Storage Driver|Docker Root Dir|Cgroup Driver|Registry Mirrors' -A1

# 2. 跑一次 hello-world：能打出 Hello from Docker! 说明 拉取→解压→运行 全链路通
docker run --rm hello-world

# 3. 起一个临时 nginx 验证端口映射，验完立刻删掉
docker run --rm -d --name t nginx:alpine && curl -sI http://127.0.0.1 | head -1 && docker rm -f t

# 4. 确认开机自启已生效（输出 enabled 才对）
systemctl is-enabled docker
```

### 2.2 二进制静态包安装（离线可用）

官方把 dockerd、containerd、runc、ctr、docker-proxy、containerd-shim-runc-v2 全打进一个 tar 包，解压即用，不需要任何 rpm 依赖。7.130 实测该地址可达，`docker-29.10.1.tgz` 约 75 MB。

```bash
#
# 1. 定义版本与架构变量（aarch64 机器把 ARCH 改成 aarch64）
VER=29.10.1
ARCH=x86_64

# 2. 下载静态包：官方源优先；国内可换阿里云静态镜像（注意该镜像版本滞后）
curl -fLO https://download.docker.com/linux/static/stable/${ARCH}/docker-${VER}.tgz
# curl -fLO https://mirrors.aliyun.com/docker-ce/linux/static/stable/${ARCH}/docker-${VER}.tgz

# 3. 有 .sha256 文件时务必核对，防止下到半截的包（大小约 75 MB）
sha256sum docker-${VER}.tgz

# 4. 解压出 docker/ 目录，里面是 8 个平铺的二进制
tar xzf docker-${VER}.tgz

# 5. 复制到 /usr/local/bin 并统一给 0755 权限（install 会先 unlink，可覆盖运行中的旧文件）
install -m 0755 docker/* /usr/local/bin/

# 6. 建 docker 组，把当前用户加进去，普通用户才能免 sudo 用 docker
groupadd -f docker && usermod -aG docker "$USER"

# 7. 确认三个关键二进制的版本一致（dockerd / containerd / runc 版本错配会导致容器起不来）
dockerd --version && containerd --version && runc --version
```

二进制包**不含 systemd 单元**，两个都要自己写。

`/etc/systemd/system/containerd.service`：

```ini
# containerd 单元：dockerd 依赖它，必须先起
[Unit]
Description=containerd container runtime
Documentation=https://containerd.io
After=network.target local-fs.target

[Service]
# 先加载 overlay 内核模块，失败不阻断（- 前缀表示忽略错误）
ExecStartPre=-/sbin/modprobe overlay
ExecStart=/usr/local/bin/containerd
Type=notify
Delegate=yes
KillMode=process
Restart=always
RestartSec=5
# 容器多时文件句柄容易打满，直接给到上限
LimitNPROC=infinity
LimitCORE=infinity
LimitNOFILE=1048576
TasksMax=infinity
# 尽量不被 OOM killer 杀掉
OOMScoreAdjust=-999

[Install]
WantedBy=multi-user.target
```

`/etc/systemd/system/docker.service`：

```ini
# dockerd 单元：Requires=containerd.service 保证顺序
[Unit]
Description=Docker Application Container Engine
Documentation=https://docs.docker.com
After=network-online.target containerd.service
Wants=network-online.target
Requires=containerd.service

[Service]
Type=notify
# -H fd:// 走 systemd socket 激活；--containerd 指到 containerd 的 sock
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
#
# 1. 准备 daemon.json：可以直接抄第三节 3.1 的最小配置
mkdir -p /etc/docker && vi /etc/docker/daemon.json

# 2. 让 systemd 认识新写的两个单元
systemctl daemon-reload

# 3. 启动并设开机自启（containerd 在前，docker 在后）
systemctl enable --now containerd docker

# 4. 看服务状态，active (running) 才算成功
systemctl status docker --no-pager

# 5. 验证运行时与存储驱动
docker info | grep -E 'Server Version|Storage Driver|Docker Root Dir'

# 6. 跑 hello-world 做端到端验证
docker run --rm hello-world
```

注意事项：

- 包内是静态链接的二进制，不依赖系统 glibc，但 **overlay2 与 iptables 仍靠内核**，`modprobe overlay` 失败就是内核模块没装。
- 没有 SELinux 策略、没有 dnf 记录，`rpm -qa | grep docker` 查不到，安全扫描与补丁管理要自己维护。
- 升级 = 停服务 → 覆盖 `/usr/local/bin` 下的二进制 → `systemctl start`，镜像与容器数据保留在 `/var/lib/docker`。
- 需要 compose 时单独放插件：

```bash
# 建插件目录，把 docker-compose 二进制放进去并给执行权限
mkdir -p /usr/local/lib/docker/cli-plugins
install -m 0755 docker-compose /usr/local/lib/docker/cli-plugins/docker-compose

# 验证插件被识别
docker compose version
```

### 2.3 两种方式的选择建议

- **生产长期跑**：dnf（或内网自建 yum 镜像），升级、安全公告、依赖都有兜底。
- **内网整机隔离、只求装上**：二进制静态包。7.130 这种能出网的最省事，装完和 rpm 版行为一致。
- **要改代码、要指定 commit、要审计**：源码编译，步骤见 [第 28 课 Docker 平台安装部署](../../kylin/04-容器与云原生/28-Docker平台安装部署.md)，装完记得把 containerd/runc 版本一起对齐。

### 2.4 卸载

按当初的安装方式选一条：

```bash
#
# A. dnf 安装的卸载
systemctl disable --now docker
dnf -y remove docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
rm -rf /var/lib/docker /var/lib/containerd /etc/docker

# B. 二进制 / 源码安装的卸载
systemctl disable --now docker containerd
rm -f /etc/systemd/system/docker.service /etc/systemd/system/containerd.service
systemctl daemon-reload
rm -f /usr/local/bin/{dockerd,docker,containerd,containerd-shim-runc-v2,ctr,runc,docker-proxy,docker-init}
rm -rf /var/lib/docker /var/lib/containerd /etc/docker /usr/local/lib/docker

# C. 混装过的：先确认 systemctl 用的是哪一份，再删对应目录，别两头都删
command -v dockerd; systemctl cat docker | grep ExecStart
```

## 三、配置 daemon.json（镜像加速器）

`/etc/docker/daemon.json` 是 dockerd 的主配置入口，日常最常动的就是**镜像加速**这一项——国内不配，`docker pull` 基本就是超时。这一节先给能直接抄的最小配置，再给 7.130 上的完整版，最后是改完怎么验证。

### 3.1 最小必配：镜像加速器

**A. 有本地代理（7.130 的做法，推荐）**

```bash
#
# 1. 建配置目录
mkdir -p /etc/docker

# 2. 写入最小配置：registry-mirrors 指向本机 5100 代理
cat > /etc/docker/daemon.json <<'EOF'
{
  "registry-mirrors": ["http://127.0.0.1:5100"],
  "insecure-registries": ["127.0.0.1:5100"]
}
EOF

# 3. 重载并重启（registry-mirrors：拉镜像走加速站；insecure-registries：代理是明文 HTTP，必须放行）
systemctl daemon-reload && systemctl restart docker

# 4. 验证：能看到 5100 即生效
docker info | grep -A2 'Registry Mirrors'
```

**B. 没有本地代理，用公网加速站（临时/测试）**

```bash
#
# 1. 建目录并写入公网加速配置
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

# 2. 重启生效
systemctl daemon-reload && systemctl restart docker

# 3. 拉个小镜像验证加速是否可用
docker pull alpine:3.19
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

```bash
#
# 备份现有配置（改坏了能立刻换回来）
cp -a /etc/docker/daemon.json /etc/docker/daemon.json.bak.$(date +%F-%H%M%S)

# 写入完整配置
cat > /etc/docker/daemon.json <<'EOF'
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
EOF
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
#
# 1. 先校验 JSON 语法，写错字符 docker 会直接起不来
python3 -m json.tool /etc/docker/daemon.json >/dev/null && echo JSON OK

# 2. 重启服务
systemctl restart docker

# 3. 看加速是否被读取
docker info | grep -A2 'Registry Mirrors'

# 4. 跑个镜像确认链路通（能打出 Hello from Docker! 即 OK）
docker run --rm hello-world
```

**坑**：daemon.json 一个字符写错，docker 直接起不来，`journalctl -u docker -n 30` 只能看到 `unable to configure the Docker daemon`。养成先 `json.tool` 校验再重启的习惯；真起不来就把备份的 `daemon.json.bak.*` 换回去：

```bash
# 回滚：把最近一次备份换回来，再重启
cp -a $(ls -t /etc/docker/daemon.json.bak.* | head -1) /etc/docker/daemon.json
systemctl restart docker
```

## 四、镜像加速怎么用

| 仓库 | 命令 | 说明 |
| --- | --- | --- |
| docker.io | `docker pull nginx:alpine` | 自动走 5100，无需改 |
| gcr.io | `dpull gcr.io/distroless/static:nonroot` | 脚本拼前缀，拉完打回原名 |
| registry.k8s.io | `dpull registry.k8s.io/pause:3.9` | 同上 |
| ghcr.io | `dpull ghcr.io/containerd/nerdctl:v1.7.6` | 同上 |
| quay.io | `dpull quay.io/prometheus/busybox:latest` | 同上 |

```bash
#
# docker.io 镜像：不用任何额外参数，自动走 registry-mirrors
docker pull nginx:alpine

# 非 docker.io 镜像：必须用 dpull 拼仓库前缀，否则报 denied
dpull gcr.io/distroless/static:nonroot
dpull registry.k8s.io/pause:3.9
```

非 docker.io 用 `docker pull` 会报 `denied`（路径没带前缀，被当 docker.io 处理）——这是最容易踩的一脚。

代理本身是 nginx + `probe.py` 定时测速，换源、加仓库、排错见 [镜像加速那篇](./Docker镜像加速单端口多仓库代理.md)。

## 五、常用命令速查

### 5.1 镜像

```bash
#
# 查看本地镜像
docker images

# 拉取镜像（docker.io 自动走加速）
docker pull nginx:1.25

# 打标签（改名前先备份一个 tag，方便回滚）
docker tag nginx:1.25 nginx:stable

# 推到私有仓库（前提是已部署 harbor / registry）
docker push 192.168.7.130:5000/lab/nginx:1.25

# 删镜像（有容器引用时会失败，先删容器或加 -f）
docker rmi nginx:stable

# 删除所有未被容器使用的镜像（回收空间用）
docker image prune -a

# 导出成 tar（离线分发）
docker save -o nginx.tar nginx:1.25

# 从 tar 导入
docker load -i nginx.tar

# 看镜像分层，定位哪一层把体积撑大
docker history nginx:1.25

# 看镜像的环境变量
docker inspect nginx:1.25 --format '{{.Config.Env}}'
```

### 5.2 容器生命周期

```bash
#
# 起一个后台 nginx，映射 8080，挂只读目录，异常自动重启
docker run -d --name web -p 8080:80 -v /data/web:/usr/share/nginx/html:ro \
  --restart unless-stopped nginx:1.25

# 只看运行中的容器
docker ps

# 含已停止的容器（排障必看）
docker ps -a

# 启停与强杀
docker start web; docker stop web; docker restart web; docker kill web

# 强制删除运行中的容器
docker rm -f web

# 改名
docker rename web web2

# 把当前容器状态提交成镜像（快照式备份，别当常规手段）
docker commit web web:snapshot

# 导出容器文件系统（不含镜像层历史）
docker export web -o web.tar
```

`--restart` 三档：`no`（默认）、`on-failure[:次数]`、`always` / `unless-stopped`（后者手动 stop 后不会被拉起，生产推荐）。

### 5.3 观察与排障

```bash
#
# 实时跟日志，先看最近 100 行
docker logs -f --tail 100 web

# 只看最近 30 分钟的日志
docker logs --since 30m web

# CPU / 内存 / 网络快照（不滚动）
docker stats --no-stream

# 容器内进程列表
docker top web

# 一次性看状态、退出码、是否被 OOM
docker inspect web --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}'

# 查容器 IP
docker inspect web --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'

# 查端口映射关系
docker port web

# 容器可写层相对镜像改了哪些文件
docker diff web
```

### 5.4 进容器与传文件

```bash
#
# 进容器交互式 shell（镜像没有 bash 时用 sh）
docker exec -it web /bin/sh

# 以 root 身份进（镜像默认用户权限不够时）
docker exec -u root -it web bash

# 从容器拷文件到宿主
docker cp web:/etc/nginx/nginx.conf ./nginx.conf

# 从宿主拷文件进容器（改配置后记得 reload）
docker cp ./index.html web:/usr/share/nginx/html/
```

### 5.5 资源限制

```bash
#
# 限 CPU 1.5 核、内存 1g、进程数 200、句柄 65535、磁盘权重 300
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
#
# 列出网络
docker network ls

# 建自定义 bridge 网络（自带 DNS，容器名可互访）
docker network create --subnet 172.28.0.0/16 appnet

# 看网络详情（子网、网关、接了哪些容器）
docker network inspect appnet

# 起一个 redis 接到 appnet
docker run -d --name db --network appnet redis:7

# 同网络内直接用容器名访问，端口映射只给宿主要用时才加 -p
docker run -d --name api --network appnet -p 8080:8080 myapi:1.0

# 把已存在的容器接进网络
docker network connect appnet web
```

自定义 bridge 网络内可用**容器名**做 DNS，默认 bridge 不行。

### 5.7 存储卷

```bash
#
# 建卷
docker volume create pgdata

# 列出卷
docker volume ls

# 看卷的挂载点（数据实际在 /var/lib/docker/volumes/...）
docker volume inspect pgdata

# 用卷存数据库数据
docker run -d --name pg -v pgdata:/var/lib/postgresql/data postgres:16

# 删卷（有容器占用时删不掉）
docker volume rm pgdata

# 清理无用卷（确认没有要保留的数据再执行）
docker volume prune
```

bind mount 与 volume 的选择：配置文件、代码用 bind mount（`-v /host/path:/ctr/path`，改完生效快）；数据库数据用 volume（性能与权限更省心）。

### 5.8 Compose

```bash
#
# 后台起全部服务
docker compose up -d

# 看服务状态
docker compose ps

# 跟某个服务的日志
docker compose logs -f --tail 50 svc

# 进某个服务的容器
docker compose exec svc sh

# 重启单个服务
docker compose restart svc

# 停并删容器/网络（不动卷）
docker compose down

# 连卷一起删（数据会没，慎用）
docker compose down -v

# 更新镜像后重建
docker compose pull && docker compose up -d
```

### 5.9 服务与守护进程

```bash
#
# 看服务状态
systemctl status docker

# 重启（开了 live-restore，容器不跟着重启）
systemctl restart docker

# 看最近 100 行日志
journalctl -u docker -n 100 --no-pager

# 只看最近 10 分钟的错误
journalctl -u docker --since '10 min ago' | grep -i error

# 只校验配置文件的语法，不启动服务（改 daemon.json 前的好习惯）
dockerd --validate --config-file /etc/docker/daemon.json
```

## 六、日常运维实务

### 6.1 磁盘清理（按顺序做）

```bash
#
# 1. 先看占用分布，别上来就 prune
docker system df

# 2. 清已停止的容器
docker container prune

# 3. 清没有容器引用的镜像
docker image prune -a

# 4. 清无引用的卷（确认没有数据要留）
docker volume prune

# 5. 清构建缓存
docker builder prune

# 6. 一把梭（连卷一起删，慎用）
docker system prune -a --volumes
```

overlay2 占用大且 `system df` 显示正常时，多半是**已删容器/镜像的日志文件被进程占着**：

```bash
#
# 1. 看 overlay2 实际占了多少
du -sh /var/lib/docker/overlay2

# 2. 找 deleted 但空间没释放的文件（进程还开着句柄）
lsof +L1 | grep deleted | head

# 3. 重启 docker 释放（容器会重启，选低峰期）
systemctl restart docker
```

### 6.2 日志控制

全局在 daemon.json 里限（见第三节）。单容器临时改：

```bash
#
# 单容器限日志：单个文件 50m，最多 3 个
docker run -d --log-opt max-size=50m --log-opt max-file=3 nginx:1.25
```

已有容器要改，得重建容器（`docker run` 参数不能热改）。

### 6.3 备份与迁移

```bash
#
# 镜像级备份：导出成 tar 再传到目标机
docker save -o app-1.0.tar app:1.0 && scp app-1.0.tar root@target:/root/

# 容器级备份（含数据卷）：用临时 alpine 把卷打包到当前目录
docker run --rm -v pgdata:/data -v $(pwd):/backup alpine \
  tar czf /backup/pgdata-$(date +%F).tar.gz -C /data .
```

### 6.4 批量操作

```bash
#
# 停全部运行中的容器
docker ps -q | xargs -r docker stop

# 删全部容器（含停止的）
docker ps -aq | xargs -r docker rm -f

# 删全部镜像（被引用的会失败，可加 -f）
docker images -q | xargs -r docker rmi

# 只删已退出的容器
docker ps -a --filter 'status=exited' -q | xargs -r docker rm
```

### 6.5 时间与时区

容器默认 UTC。挂时区或设变量：

```bash
#
# 方式一：传 TZ 变量（多数镜像支持）
docker run -d -e TZ=Asia/Shanghai nginx:1.25

# 方式二：直接挂宿主的 localtime（只读）
docker run -d -v /etc/localtime:/etc/localtime:ro nginx:1.25

# 验证容器内时间
docker exec <容器名> date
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

排障时这几条命令按顺序敲，基本能定位到是哪一层：

```bash
#
# 1. 服务层：docker 本身是否活着
systemctl is-active docker

# 2. 配置层：daemon.json 能否被解析
dockerd --validate --config-file /etc/docker/daemon.json

# 3. 容器层：状态、退出码、是否 OOM
docker inspect <容器名> --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}'

# 4. 日志层：最近 50 行
journalctl -u docker -n 50 --no-pager
```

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

现场核对用：

```bash
#
# 看容器与端口映射
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'

# 看数据卷
docker volume ls

# 看网络
docker network ls
```

## 九、一条命令装完

上面的手工步骤已经脚本化：[Docker 部署脚本：在线 / 二进制 / 离线一键安装](./Docker部署脚本在线与离线安装.md)。`./install-docker.sh` 一条命令覆盖 dnf 源安装、静态包安装、断网离线安装三条路径，装完自动写 daemon.json 并验证。

```bash
#
# 1. 给执行权限
chmod +x install-docker.sh

# 2. 先 dry-run 看它准备做什么，不改任何东西
./install-docker.sh --dry-run

# 3. 确认无误后正式安装（默认 repo 模式）
./install-docker.sh
```

## 十、系统升级与升级后自检

升级本身不是问题，问题是**升级后老进程还在跑、老配置没人验**。2026-12-09 的教训：`dnf update` 把 nginx 从 1.24.0-15 升到 -20，新包不再编译 `http_stub_status_module`，而 `/etc/nginx/conf.d/nginx_status.conf` 里还写着 `stub_status`。升级当时 nginx 进程用的是老二进制，一切正常；直到重启才发现 `nginx.service` 起不来，连带 5100 镜像加速代理一起消失。

所以把"升级后自检"做成**自动触发**：任何 dnf / rpm 事务结束，自检脚本就跑一遍，当场把问题指出来，而不是等下一次重启。

### 10.1 升级流程：三步

```bash
# 1. 先看这次会动哪些包（只查不装），确认变更范围可接受
dnf check-update

# 2. 正式升级；只想打安全补丁就把 update 换成 update --security，变更面更小
dnf -y update

# 3. 升级结束约 10 秒后自检自动执行；想立刻看结果就手动触发一次
systemctl start post-update-check.service

# 看这次自检的完整报告
tail -30 /var/log/post-update-check.log

# 看历史上每次升级后自检的留存（journal 里也有）
journalctl -u post-update-check --no-pager | tail -40
```

有 `[FAIL]` 就逐条处理再复检；只有 `[WARN]` 里的"需要重启才生效"时，安排低峰期重启即可（重启前确认关机钩子在位：`systemctl is-active docker-containers-shutdown.service`）。

### 10.2 触发链路

```
dnf / rpm / microdnf 事务
        │  写 /var/lib/rpm/Packages.db
        ▼
post-update-check.path（PathChanged 监视）
        │  触发
        ▼
post-update-check.service（oneshot，先 sleep 8 等事务落盘）
        │
        ▼
/usr/local/sbin/post-update-check.sh
        │  6 项检查
        ▼
/var/log/post-update-check.log + journalctl -u post-update-check
```

为什么不用 dnf 插件：openEuler 的 dnf 4.16 只有 `pre_transaction` / `transaction` 钩子，**没有 `post_transaction`**。实测插件能被正确加载（`Loaded plugins:` 里能看到），但拿不到"事务执行完"的时机，等于没触发。path 单元与 dnf 版本无关，`rpm -i` 直接装包也会触发，更稳。

### 10.3 六项检查与处置

| 检查项 | 检查内容 | 出现 FAIL/WARN 怎么处理 |
| --- | --- | --- |
| 1. failed 单元 | `systemctl --failed` | `journalctl -u <单元> -n 50` 看原因；多半是二进制换了、老配置不兼容 |
| 2. nginx 配置 | `nginx -t` + 进程是否比安装时间新 | 配置报错就改配置；进程旧就 `systemctl restart nginx` |
| 3. 关键单元 | docker / containerd / nginx / sshd / 文档站 / 测速定时器 / 关机钩子 | 不是 active 就 `systemctl status` 看退出码 |
| 4. docker 运行时 | `docker info` + 容器退出情况 | daemon 挂了先验 `daemon.json` 语法；容器退出看 `docker logs` |
| 5. 镜像代理 | `127.0.0.1:5100/_health` | 代理挂了 docker 会回落直连，不容易发现，优先修 |
| 6. 是否需要重启 | `needs-restarting -r` | 内核/glibc/systemd 升级只有重启生效，选窗口重启 |

### 10.4 自检脚本

装在 `/usr/local/sbin/post-update-check.sh`，可直接手动执行，输出同时写 `/var/log/post-update-check.log`：

```bash
#!/usr/bin/env bash
# post-update-check.sh —— 系统升级后自检
#
# 为什么要它：dnf 升级会换掉二进制和默认配置，但正在跑的老进程不会重启。
# 2026-12-09 就踩过一次：nginx 从 1.24.0-15 升到 -20，新包没编译 http_stub_status_module，
# 而 /etc/nginx/conf.d/nginx_status.conf 里还写着 stub_status。
# 升级当时 nginx 进程跑的还是老二进制，一切正常，直到重启才暴露：
# 开机 nginx 起不来 → 5100 镜像加速代理一起消失。
#
# 规则：每次装/升/删包之后立刻跑这个脚本，别等下一次重启才发现。
# 触发方式：
#   · 自动：post-update-check.path 监视 rpm 数据库，任何 dnf/rpm 事务结束后自动触发
#   · 手动：bash /usr/local/sbin/post-update-check.sh
set -u

# 报告同时写文件与屏幕（systemd 触发时屏幕那部分进 journal）
LOG=/var/log/post-update-check.log

# 失败计数：任何一项 FAIL 都以非 0 退出，方便脚本/监控判断
FAIL=0
ok()   { printf '  [PASS] %s\n' "$*"; }
bad()  { printf '  [FAIL] %s\n' "$*"; FAIL=$((FAIL + 1)); }
warn() { printf '  [WARN] %s\n' "$*"; }
# 小节标题
sec()  { printf '%s\n' "$*"; }

HDR="==== post-update-check $(date '+%F %T') ===="
# 整个脚本的输出统一走 tee，既上屏又留档
exec > >(tee -a "$LOG") 2>&1
echo "$HDR"

# 1) 有没有单元处于 failed 状态 —— 升级后最常见的坑（二进制换了、老配置不兼容）
sec "1) failed 单元"
failed=$(systemctl --failed --no-legend --no-pager 2>/dev/null | awk '{print $1}')
if [ -z "$failed" ]; then
    ok "没有 failed 单元"
else
    for u in $failed; do bad "单元失败：$u（journalctl -u ${u} -n 50 看原因）"; done
fi

# 2) nginx 配置语法 —— 升级换了构建选项时，老配置里的指令可能直接不认识
sec "2) nginx 配置"
if command -v nginx >/dev/null 2>&1; then
    if out=$(nginx -t 2>&1); then
        ok "nginx -t 通过（$(nginx -v 2>&1 | sed 's#.*/##')）"
    else
        bad "nginx -t 失败：$(echo "$out" | tail -1)"
    fi
    # 正在跑的进程是不是新装的二进制：升级后没重启就会出现版本不一致
    # 两边都取 epoch 秒再比：systemctl 用 --timestamp=unix（返回 @1796800221），
    # rpm 用 %{INSTALLTIME} 原始值；不要用 %{INSTALLTIME:date}，那是本地化文本，date -d 解析不了中文
    running_ts=$(systemctl show nginx -p ExecMainStartTimestamp --timestamp=unix --value 2>/dev/null | tr -d '@')
    inst_ts=$(rpm -q --qf '%{INSTALLTIME}\n' nginx 2>/dev/null | head -1)
    if [ -n "${inst_ts:-}" ] && [ -n "${running_ts:-}" ]; then
        if [ "$running_ts" -lt "$inst_ts" ]; then
            warn "nginx 已升级但进程还是旧的（装于 $(date -d "@$inst_ts" '+%F %T')，起于 $(date -d "@$running_ts" '+%F %T')）→ systemctl restart nginx"
        else
            ok "nginx 进程比安装时间新，跑的是当前二进制"
        fi
    else
        warn "拿不到 nginx 安装/启动时间，跳过版本一致性检查"
    fi
else
    warn "没装 nginx，跳过"
fi

# 3) 关键单元是否活着 —— 覆盖那些"挂了但没人发现"的服务
sec "3) 关键单元状态"
for u in docker containerd nginx sshd \
         mkdocs-serve.service mkdocs-admin.service mkdocs-editor.service mkdocs-versions.service \
         registry-multi-probe.timer docker-containers-shutdown.service; do
    # 单元不存在就跳过（不同机器装的组件不一样）
    systemctl cat "$u" >/dev/null 2>&1 || { warn "$u 未安装，跳过"; continue; }
    if systemctl is-active --quiet "$u"; then
        ok "$u 处于 active"
    else
        bad "$u 不是 active（systemctl status $u 查看）"
    fi
done

# 4) docker 守护可用 + 容器是否都在
sec "4) docker 运行时"
if command -v docker >/dev/null 2>&1; then
    if docker info >/dev/null 2>&1; then
        ok "docker info 正常（服务端 $(docker version --format '{{.Server.Version}}' 2>/dev/null)）"
        # 有 restart 策略却退出的容器 = 启动失败，必须报出来
        down=$(docker ps -a --filter 'status=exited' --format '{{.Names}}' 2>/dev/null)
        total=$(docker ps -aq 2>/dev/null | wc -l)
        run=$(docker ps -q 2>/dev/null | wc -l)
        if [ -n "$down" ]; then
            warn "有已退出容器：$(echo "$down" | tr '\n' ' ')"
        else
            ok "容器 $run/$total 在运行，无异常退出"
        fi
    else
        bad "docker daemon 不可用（systemctl status docker；daemon.json 语法用 dockerd --validate 验）"
    fi
else
    warn "没装 docker，跳过"
fi

# 5) 镜像加速代理健康检查 —— 代理挂了 docker 会回落直连，不容易被发现
sec "5) 镜像代理"
if curl -fsS --max-time 3 http://127.0.0.1:5100/_health >/dev/null 2>&1; then
    ok "5100 代理健康：$(curl -s --max-time 3 http://127.0.0.1:5100/_health)"
else
    warn "5100 代理无响应（不影响拉取，但会退化成直连）"
fi

# 6) 是否需要重启 —— 内核/glibc/systemd 这类升级只有重启才真正生效
sec "6) 是否需要重启"
if command -v needs-restarting >/dev/null 2>&1; then
    if needs-restarting -r >/dev/null 2>&1; then
        ok "不需要重启"
    else
        warn "需要重启才生效（内核/glibc/systemd 已升级）→ 安排低峰期重启"
    fi
else
    warn "没装 needs-restarting（dnf-plugins-core），跳过"
fi

# 汇总：FAIL 数决定退出码
if [ "$FAIL" -eq 0 ]; then
    echo "结论：全部检查通过"
    exit 0
fi
echo "结论：$FAIL 项失败，需处理"
exit 1
```

### 10.5 两个 systemd 单元

```ini
[Unit]
# 由 post-update-check.path 触发：rpm 数据库一变就跑一次自检
# 单独 start 也能用（手动复检）：systemctl start post-update-check.service
Description=系统升级后自检（dnf/rpm 事务结束后执行）
After=network-online.target

[Service]
# oneshot：跑完即退出，不进常驻
Type=oneshot
# rpm 事务期间 Packages.db 会被多次写入，先等几秒让本次事务彻底提交完
ExecStartPre=/bin/sleep 8
# 自检脚本本身同时写 /var/log/post-update-check.log
ExecStart=/bin/bash /usr/local/sbin/post-update-check.sh
# 给足时间：脚本里逐项检查，正常 3 秒内跑完
TimeoutStartSec=180
```

```ini
[Unit]
# 监视 rpm 数据库：任何 dnf / rpm / microdnf 事务结束后，立刻触发一次升级后自检
# 为什么用 path 而不是 dnf 插件：dnf 4.16 没有 post_transaction 钩子，
# 而 path 单元与 dnf 版本无关，rpm 直接装包也能触发。
Description=监视 rpm 数据库变化，触发升级后自检

[Path]
# ndb 后端的主索引库（rpm --eval '%{_dbpath}' 是 /var/lib/rpm）
# 写完成即触发一次；连续多次写入会合并成一次，不会刷屏
PathChanged=/var/lib/rpm/Packages.db
# 触发后启动的服务
Unit=post-update-check.service

[Install]
WantedBy=multi-user.target
```

### 10.6 安装

```bash
# 1. 落地脚本与单元（三个文件内容见上两节）
install -m 0755 post-update-check.sh /usr/local/sbin/post-update-check.sh
install -m 0644 post-update-check.service /etc/systemd/system/
install -m 0644 post-update-check.path /etc/systemd/system/

# 2. 语法自检：脚本用 bash -n，单元用 systemd-analyze verify
bash -n /usr/local/sbin/post-update-check.sh
systemd-analyze verify /etc/systemd/system/post-update-check.path

# 3. 启用 path 单元（开机自启用 enable --now 一并完成），然后手动跑一次确认输出正常
systemctl daemon-reload
systemctl enable --now post-update-check.path
systemctl start post-update-check.service
tail -30 /var/log/post-update-check.log

# 4. 端到端验证：随便重装一个无害的包，看自检是否被自动触发
dnf -y reinstall tzdata
sleep 12 && journalctl -u post-update-check -n 20 --no-pager
```
