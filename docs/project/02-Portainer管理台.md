---
tags:
  - docker
  - portainer
  - 管理平台
---

# Portainer 可视化管理台

上一章的容器都是命令行的，`docker ps`、`docker logs` 敲起来不直观。这一章在宿主机上装一个 Web 管理台 Portainer，用浏览器就能启停容器、看日志、进控制台、管镜像和网络。

| 项目 | 值 |
| --- | --- |
| 访问地址 | `http://192.168.7.130:9000` 或 `https://192.168.7.130:9443` |
| 账号 / 密码 | `admin` / `Portainer@123` |
| 版本 | portainer-ce 2.45.4 |
| 数据目录 | 卷 `portainer_data` → `/data` |
| 已纳管 | 本机 Docker（自动发现 `oe-node1`） |

## 1 端口规划

宿主机上 8000 已经被 MkDocs 预览占用，9000 和 9443 空着，正好给 Portainer：

| 端口 | 用途 | 说明 |
| --- | --- | --- |
| 9000 | HTTP 管理界面 | 内网直接用，最省事 |
| 9443 | HTTPS 管理界面 | 自签证书，浏览器会提示不安全 |
| 8000 | **不要用** | MkDocs 预览已占用，映射上去会冲突 |

## 2 部署

```bash
# 1) 数据卷：保存账号、环境、设置，容器删了也不丢
docker volume create portainer_data

# 2) 启动
docker run -d --name portainer --restart=always \
  -p 9000:9000 -p 9443:9443 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v portainer_data:/data \
  portainer/portainer-ce:latest
```

| 参数 | 作用 |
| --- | --- |
| `-v /var/run/docker.sock:...` | Portainer 通过 Docker 套接字管理本机，**这是它的权限来源，等于 root** |
| `-v portainer_data:/data` | 持久化配置库，升级镜像不用重新初始化 |
| `--restart=always` | 开机自启，宿主机重启后管理台自动回来 |
| `-p 9000 / 9443` | HTTP / HTTPS 两个入口 |

验证：

```bash
docker ps --filter name=portainer --format '{{.Names}} {{.Status}} {{.Ports}}'
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:9000/
curl -sk -o /dev/null -w '%{http_code}\n' https://127.0.0.1:9443/
curl -sk https://127.0.0.1:9443/api/system/status
```

```text
portainer  Up 15 seconds  0.0.0.0:9000->9000/tcp, 0.0.0.0:9443->9443/tcp
200
200
{"Version":"2.45.4","InstanceID":"228a88aa-..."}
```

## 3 首次初始化（2.45 的新门槛）

新版 Portainer 启动时会在日志里打印一个**一次性 setup token**，没有它连"创建管理员"的接口都调不通。第一次必须这么做：

```bash
# 1) 从日志里取 token
docker logs portainer 2>&1 | grep setup_token
```

```text
==========================
setup_token=7e53ccbe8c32ebbbb87177df310944da91dafa130277c1dcba490715fb012fa6
Paste it into the setup screen, or send it in the X-Setup-Token header.
==========================
```

- **浏览器方式**：打开 `http://192.168.7.130:9000`，把 token 粘进初始化页面，然后设置管理员账号；
- **命令行方式**（本机就是这么建的）：

```bash
TOKEN=$(docker logs portainer 2>&1 | grep -o 'setup_token=[a-f0-9]*' | tail -1 | cut -d= -f2)
curl -sk -X POST https://127.0.0.1:9443/api/users/admin/init \
  -H 'Content-Type: application/json' -H "X-Setup-Token: $TOKEN" \
  -d '{"Username":"admin","Password":"Portainer@123"}'
```

!!! warning "密码至少 12 位"
    Portainer 默认密码策略要求 ≥12 位，`admin/1` 这种会直接被拒。本文用 `Portainer@123`（13 位），记得保存。

!!! tip "不想折腾 token"
    启动时加 `--no-setup-token` 参数可以关掉这个机制，回到"打开页面直接建管理员"的老流程。内网实验环境可以这么做，暴露在公网时别关。

初始化完成后 token 立即失效，日志里那行也就不用管了。

## 4 关于中文界面

**Portainer CE 官方镜像目前只有英文**（2.45 版本里没有语言切换项，前端也没有多语言包）。想要"看得懂"，两条路：

### 4.1 浏览器整页翻译（推荐，零成本）

1. 用 **Chrome / Edge** 打开 `http://192.168.7.130:9000`；
2. 页面右上角点翻译图标，或右键 → **翻译成中文**；
3. 勾选"始终翻译此站点"，以后打开自动英文转中文。

菜单对应关系先记住，翻译不准时按这个认：

| 英文 | 中文 | 干什么 |
| --- | --- | --- |
| Containers | 容器 | 启停、日志、控制台、资源监控 |
| Images | 镜像 | 拉取、删除、构建 |
| Volumes | 数据卷 | 持久化目录管理 |
| Networks | 网络 | 网桥、自定义网络 |
| Stacks | 编排 | 粘贴 docker-compose.yml 一键部署 |
| Environments | 环境 | 纳管多台 Docker 主机 |

### 4.2 想要原生中文：换 1Panel（可选）

如果不想靠翻译，可以再装一个国产面板，原生中文、功能覆盖 Docker 管理：

```bash
curl -sSL https://resource.fit2cloud.com/1panel/package/quick_start.sh -o quick_start.sh
bash quick_start.sh        # 按提示设置端口（如 10086）与账号
```

它会另占一个端口，不和 Portainer、MkDocs 冲突，两者可以并存。本章的截图与步骤仍以 Portainer 为准。

## 5 常用操作速查

### 5.1 看容器

左侧 **Containers** → 列表里能看到 `oe-node1`（自制镜像）、`portainer` 自己。

- 点容器名 → 详情：端口、环境变量、挂载、网络；
- 顶部按钮：**Start / Stop / Restart / Kill / Duplicate / Remove**；
- **Logs**：实时日志，可调行数、下载；
- **Console**：等于 `docker exec -it bash`，浏览器里直接敲命令；
- **Stats**：CPU / 内存 / 网络曲线，排查"谁在吃资源"最快。

### 5.2 看镜像

**Images** → 列出 `openeuler-ssh:latest`、`openeuler/openeuler:24.03-lts` 等。

- **Pull image**：填 `nginx:1.30.8` 直接拉，走的是 daemon.json 里的加速站；
- **Build a new image**：上传 Dockerfile 或直接粘贴，等于网页版 `docker build`；
- **Import**：上传 `.tar`，等于 `docker load`；
- **Export**：下载镜像 tar，方便离线分发到没有外网的机器。

### 5.3 用 Stacks 部署 compose

**Stacks → Add stack**，把 `docker-compose.yml` 粘进去，点 **Deploy the stack** 即可。等价于命令行 `docker compose up -d`，但改配置、看状态、一键删都更直观。

示例（起两台实验机）：

```yaml
services:
  oe-node2:
    image: openeuler-ssh:latest
    hostname: oe-node2
    privileged: true
    volumes:
      - /sys/fs/cgroup:/sys/fs/cgroup:rw
    tmpfs:
      - /run
      - /run/lock
    ports:
      - "2223:22"
    restart: unless-stopped

  oe-node3:
    image: openeuler-ssh:latest
    hostname: oe-node3
    privileged: true
    volumes:
      - /sys/fs/cgroup:/sys/fs/cgroup:rw
    tmpfs:
      - /run
      - /run/lock
    ports:
      - "2224:22"
    restart: unless-stopped
```

### 5.4 多台宿主机的纳管

**Environments → Add environment → Docker Standalone**，按页面提示在目标机上执行一段命令（装 Portainer Agent 或开放 2375/2376），就能一台 Portainer 管多台机器。生产建议走 Agent + TLS，不要裸开 2375。

## 6 用 Portainer 管上一章那台"虚拟机"

1. **Containers** 里点 `oe-node1`；
2. **Console** → Connect → 选 `/bin/bash`，直接在里面 `systemctl status sshd`、`dnf install`，效果和 SSH 进去一样；
3. **Logs** 看 systemd 启动过程，容器起不来时第一现场就在这；
4. **Duplicate** 可以把 `oe-node1` 复制成 `oe-node2`，端口改成 2223，两台节点一分钟就出来了；
5. **Stats** 看资源，配合 `docker update --cpus/--memory` 限流。

## 7 安全建议

- **别把 9000 暴露到公网**。Portainer 挂着 docker.sock，等于宿主机 root；
- 内网用也建议改默认口令，并给每个使用者建独立账号（**Administration → Users**），别共用 admin；
- 需要远程访问就走 SSH 隧道：
  ```bash
  ssh -L 9000:127.0.0.1:9000 root@192.168.7.130
  # 然后本机浏览器打开 http://127.0.0.1:9000
  ```
- HTTPS 入口 9443 是自签证书，正式环境换成可信证书；
- 定期 `docker volume inspect portainer_data` 备份数据卷，或直接备份 `/var/lib/docker/volumes/portainer_data/_data`。

## 8 常见问题

**Q1：打开 9000 一片空白 / 一直转圈**
先 `docker logs portainer --tail 30`。若是 `setup_token` 提示，说明还没初始化，按第 3 节做；若报数据库损坏，删掉卷重来（配置会丢）。

**Q2：登录提示密码错误**
确认用的是初始化时设的密码（本文 `Portainer@123`）。忘了就删容器和卷重建：
```bash
docker rm -f portainer && docker volume rm portainer_data
```

**Q3：界面里看不到 oe-node1**
Portainer 管的是**它所在宿主机**的 Docker。容器在别的机器上，需要在 Environments 里把对方加进来。

**Q4：端口 8000 为什么不能用**
本机 MkDocs 预览占着 8000。换 9000/9443 即可，不必停文档站。

**Q5：能不能直接用外网访问**
技术上可以，安全上不建议。要开就加反向代理 + HTTPS + 强口令 + IP 白名单，并且只在需要时开。
