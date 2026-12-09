---
tags:
  - docker
  - 容器
  - openEuler
  - 运维手册
  - compose
---

# Docker 部署与运维手册（openEuler 24.03）

以 192.168.7.130 的实际环境为基线整理：从装 Docker、配 daemon.json、接镜像加速，到日常增删查改与排障，全部给可复制的命令。镜像加速的完整原理与多源测速机制见 [Docker 镜像加速：单端口多仓库代理](./Docker镜像加速单端口多仓库代理.md)，本文只给结论和用法。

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

### 2.1 配置源

openEuler 24.03 没有官方 docker-ce 源，直接用 CentOS/RHEL 9 的 el9 包，阿里云镜像站即可：

```bash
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

### 2.2 安装与启动

```bash
dnf -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

systemctl enable --now docker
systemctl status docker --no-pager

docker version        # 客户端 + 服务端都要有输出
docker compose version
```

不需要 `--setopt` 装 docker.io 包，也不要用 openEuler 自带的 podman-docker 混装。

### 2.3 验证四件事

```bash
docker info | grep -E 'Server Version|Storage Driver|Docker Root Dir|Cgroup Driver'
docker run --rm hello-world
docker run --rm -d --name t nginx:alpine && curl -sI http://127.0.0.1 | head -1 && docker rm -f t
systemctl is-enabled docker
```

### 2.4 卸载

```bash
systemctl disable --now docker
dnf -y remove docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
rm -rf /var/lib/docker /var/lib/containerd /etc/docker
```

## 三、daemon.json

7.130 上 `/etc/docker/daemon.json` 的完整内容：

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
| `registry-mirrors` | docker.io 镜像走本地代理 | **只对 docker.io 生效**，gcr/ghcr/quay/k8s 无效 |
| `insecure-registries` | 允许 http 访问 5100 | 代理是明文 http，必须放行 |
| `log-opts` | 单容器日志上限 100m × 3 | 不设会写爆磁盘 |
| `data-root` | 数据目录 | 改之前先停容器，否则丢数据 |
| `live-restore` | 重启 docker 不杀容器 | 容器不重启，但网络与端口映射仍需重启容器才恢复 |
| `default-ulimits` | 默认文件句柄 65535 | 高并发服务必配 |
| `max-concurrent-downloads` | 单镜像并发拉层数 12 | 内网代理场景提速明显 |
| `exec-opts` | cgroupfs 驱动 | 与 k8s 的 systemd 驱动不一致时集群会有告警，单机无所谓 |

改完必须：

```bash
python3 -m json.tool /etc/docker/daemon.json >/dev/null && echo JSON OK
systemctl restart docker
docker info | grep -A2 'Registry Mirrors'
```

**坑**：daemon.json 一个字符写错，docker 直接起不来，`journalctl -u docker -n 30` 只能看到 `unable to configure the Docker daemon`。养成先 `json.tool` 校验再重启的习惯。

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