---
tags:
  - docker
  - portainer
  - 管理平台
---

# Portainer 可视化管理台（中文版）

## 地址：

[http://192.168.7.130:9000](http://192.168.7.130:9000)

上一章的容器都是命令行的，`docker ps`、`docker logs` 敲起来不直观。这一章在宿主机上装一个 Web 管理台 Portainer，用浏览器就能启停容器、看日志、进控制台、管镜像和网络。

**装的是社区汉化版**：官方 `portainer/portainer-cehttp://192.168.7.130:9000` 前端确实没有多语言，但社区维护者 `6053537` 长期维护了一版汉化镜像，安装页、左侧菜单、向导、按钮都是中文。本章按这一版落地，界面语言、验证输出都是本机实测。

| 项目 | 值 |
| --- | --- |
| 访问地址 | `http://192.168.7.130:9000` 或 `https://192.168.7.130:9443` |
| 账号 / 密码 | `admin` / `Portainer@123` |
| 镜像 | `6053537/portainer-ce:2.45.2`（社区汉化版） |
| 界面语言 | 简体中文 |
| 数据目录 | 卷 `portainer_data_zh` → `/data` |
| 已纳管 | 本机 Docker（自动发现 `oe-node1`） |

## 1 端口规划

宿主机上 8000 已经被 MkDocs 预览占用，9000 和 9443 空着，正好给 Portainer：

| 端口 | 用途 | 说明 |
| --- | --- | --- |
| 9000 | HTTP 管理界面 | 内网直接用，最省事 |
| 9443 | HTTPS 管理界面 | 自签证书，浏览器会提示不安全 |
| 8000 | **不要用** | MkDocs 预览已占用，映射上去会冲突 |

## 2 部署中文版

镜像标签先定下来，别用 `latest`：

| 标签 | 状态 | 用不用 |
| --- | --- | --- |
| `2.45.2` | 2026-10-11 推送，版本号最高 | **用这个** |
| `2.45.1` | 2026-09-24 | 备用 |
| `2.39.4` | 2026-07-05 | 老实例留在这一支也可以 |
| `latest` | 2026-06-05 推送，停在更早的构建 | **不要用**，比 2.45.2 旧 |
| `2.19.4` | 2024-03-30，镜像说明里的旧文案 | 不要用 |

!!! note "镜像说明里的版本号别信"
    这个镜像的说明文字还写着"已更新到 2.19.4"，那是模板没改。以标签列表里的版本号为准，现在最高是 `2.45.2`。

```bash
# 1) 拉镜像（走 daemon.json 里的加速站；拉不动时用显式加速前缀）
docker pull 6053537/portainer-ce:2.45.2
# 备用：docker pull docker.xuanyuan.run/6053537/portainer-ce:2.45.2
# 备用：docker pull m.daocloud.io/6053537/portainer-ce:2.45.2

# 2) 独立数据卷：中文版 2.45.2 与官方 2.45.4 库结构不完全对齐，别混用旧卷
docker volume create portainer_data_zh

# 3) 启动
docker run -d --name portainer --restart=always \
  -p 9000:9000 -p 9443:9443 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v portainer_data_zh:/data \
  6053537/portainer-ce:2.45.2
```

| 参数 | 作用 |
| --- | --- |
| `6053537/portainer-ce:2.45.2` | 社区汉化镜像，固定版本号 |
| `-v /var/run/docker.sock:...` | Portainer 通过 Docker 套接字管理本机，**这是它的权限来源，等于 root** |
| `-v portainer_data_zh:/data` | 持久化配置库，升级镜像不用重新初始化 |
| `--restart=always` | 开机自启，宿主机重启后管理台自动回来 |
| `-p 9000 / 9443` | HTTP / HTTPS 两个入口 |

验证：

```bash
docker ps --filter name=portainer --format '{{.Names}} {{.Image}} {{.Status}} {{.Ports}}'
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:9000/
curl -s http://127.0.0.1:9000/api/system/status
```

```text
portainer 6053537/portainer-ce:2.45.2 Up 15 seconds 0.0.0.0:9000->9000/tcp, 0.0.0.0:9443->9443/tcp
200
{"Version":"2.45.2","InstanceID":"abf70252-..."}
```

打开 `http://192.168.7.130:9000`，第一眼就是中文："登录您的账户 / 欢迎回来！请输入您的账号信息"。

## 3 首次初始化（2.45 的新门槛）

2.45 起启动时会在日志里打印一个**一次性 setup token**，没有它连"创建管理员"的接口都调不通。中文版同样是这个流程：

```bash
# 1) 从日志里取 token
docker logs portainer 2>&1 | grep setup_token
```

```text
==========================
setup_token=c39149d2e6c6a342dc0657b2a2c615c11b56d290fe31268896b0378603456fce
Paste it into the setup screen, or send it in the X-Setup-Token header.
==========================
```

- **浏览器方式**：打开 `http://192.168.7.130:9000`，中文初始化页会要这个 token，粘进去再设管理员；
- **命令行方式**（本机就是这么建的，中文日志、英文接口都能用）：

```bash
TOKEN=$(docker logs portainer 2>&1 | grep -o 'setup_token=[a-f0-9]*' | tail -1 | cut -d= -f2)
curl -s -X POST http://127.0.0.1:9000/api/users/admin/init \
  -H 'Content-Type: application/json' -H "X-Setup-Token: $TOKEN" \
  -d '{"Username":"admin","Password":"Portainer@123"}'
```

```text
{"Id":1,"Username":"admin",...,"Role":1}
```

再验一次能登录：

```bash
curl -s -X POST http://127.0.0.1:9000/api/auth \
  -H 'Content-Type: application/json' \
  -d '{"Username":"admin","Password":"Portainer@123"}' -o /tmp/login.json -w '%{http_code}\n'
```

```text
200
```

!!! warning "密码至少 12 位"
    Portainer 默认密码策略要求 ≥12 位，`admin/1` 这种会直接被拒。本文用 `Portainer@123`（13 位），记得保存。

!!! tip "不想折腾 token"
    启动时加 `--no-setup-token` 参数可以关掉这个机制，回到"打开页面直接建管理员"的老流程。内网实验环境可以这么做，暴露在公网时别关。

初始化完成后 token 立即失效，日志里那行也就不用管了。

## 4 中文版怎么来的、汉化到什么程度

### 4.1 官方版 vs 汉化版

| 对比项 | 官方 `portainer/portainer-ce` | 汉化 `6053537/portainer-ce` |
| --- | --- | --- |
| 界面语言 | 只有英文（2.45 前端无 i18n，也没有语言切换项） | 简体中文，无需浏览器翻译 |
| 版本节奏 | 最新 2.45.4 | 跟着上游打到 2.45.2，略慢一拍 |
| 汉化范围 | — | 登录/初始化页、左侧菜单、向导、按钮、提示语；容器详情里少数长文案仍是英文 |
| 维护方 | Portainer 官方 | 社区个人维护，**非官方产物** |
| 安全边界 | 一样挂 `docker.sock`，等于宿主机 root | 同左，且要多信任一个第三方构建 |

结论：**内网实验、自用学习直接用汉化版，体验最好**；要对外或合规要求高，退回官方英文版 + 浏览器整页翻译，别把社区镜像放在暴露面。

### 4.2 汉化版与官方版共存 / 回滚

两个版本的数据卷不要共用（2.45.2 与 2.45.4 的库结构不完全一致，降级读库有失败风险）。想并存就换端口：

```bash
# 官方英文版放 9100，中文版继续占 9000
docker run -d --name portainer-en --restart=always \
  -p 9100:9000 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v portainer_data_en:/data \
  portainer/portainer-ce:2.45.4
```

要回滚到官方版：`docker rm -f portainer`，然后用原来那份 `portainer_data` 卷重新起官方镜像即可（卷保留着，账号和配置都在）。

### 4.3 不想用第三方镜像时的替代方案

1. **Chrome / Edge 整页翻译**：打开 `http://192.168.7.130:9000`，右键 → 翻译成中文，勾选"始终翻译此站点"；
2. **换 1Panel**：国产面板，原生中文，功能覆盖 Docker 管理，另占一个端口，可与 Portainer 并存。

```bash
curl -sSL https://resource.fit2cloud.com/1panel/package/quick_start.sh -o quick_start.sh
bash quick_start.sh        # 按提示设置端口（如 10086）与账号
```

## 5 常用操作速查

### 5.1 看容器

左侧 **首页 → 环境 → 本地**（或直接进 `oe-node1` 所在环境）→ **容器**，能看到 `oe-node1`（自制镜像）、`portainer` 自己。

- 点容器名 → 详情：端口、环境变量、挂载、网络；
- 顶部按钮：**启动 / 停止 / 重启 / 终止 / 复制 / 删除**；
- **日志**：实时日志，可调行数、下载；
- **控制台**：等于 `docker exec -it bash`，浏览器里直接敲命令；
- **统计**：CPU / 内存 / 网络曲线，排查"谁在吃资源"最快。

### 5.2 看镜像

**镜像** → 列出 `openeuler-ssh:latest`、`openeuler/openeuler:24.03-lts`、`6053537/portainer-ce` 等。

- **拉取镜像**：填 `nginx:1.30.8` 直接拉，走的是 daemon.json 里的加速站；
- **构建新镜像**：上传 Dockerfile 或直接粘贴，等于网页版 `docker build`；
- **导入**：上传 `.tar`，等于 `docker load`；
- **导出**：下载镜像 tar，方便离线分发到没有外网的机器。

### 5.3 用 Stacks 部署 compose

**应用交付 → 工作流 / Stacks → 添加 stack**，把 `docker-compose.yml` 粘进去，点部署即可。等价于命令行 `docker compose up -d`，但改配置、看状态、一键删都更直观。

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

**平台管理 → 环境管理 → 添加环境 → Docker 独立环境**，按页面提示在目标机上执行一段命令（装 Portainer Agent 或开放 2375/2376），就能一台 Portainer 管多台机器。生产建议走 Agent + TLS，不要裸开 2375。

## 6 用 Portainer 管上一章那台"虚拟机"

1. **容器** 里点 `oe-node1`；
2. **控制台** → 连接 → 选 `/bin/bash`，直接在里面 `systemctl status sshd`、`dnf install`，效果和 SSH 进去一样；
3. **日志** 看 systemd 启动过程，容器起不来时第一现场就在这；
4. **复制** 可以把 `oe-node1` 复制成 `oe-node2`，端口改成 2223，两台节点一分钟就出来了；
5. **统计** 看资源，配合 `docker update --cpus/--memory` 限流。

## 7 安全建议

- **别把 9000 暴露到公网**。Portainer 挂着 docker.sock，等于宿主机 root；
- 汉化版是**第三方构建**，跑之前先看镜像 tag / digest 是否稳定，介意就换回官方版；
- 内网用也建议改默认口令，并给每个使用者建独立账号（**平台管理 → 用户管理**），别共用 admin；
- 需要远程访问就走 SSH 隧道：
  ```bash
  ssh -L 9000:127.0.0.1:9000 root@192.168.7.130
  # 然后本机浏览器打开 http://127.0.0.1:9000
  ```
- HTTPS 入口 9443 是自签证书，正式环境换成可信证书；
- 定期备份数据卷：`docker volume inspect portainer_data_zh` 找到 Mountpoint，打包 `_data` 目录即可。

## 8 常见问题

**Q1：打开 9000 一片空白 / 一直转圈**
先 `docker logs portainer --tail 30`。若是 `setup_token` 提示，说明还没初始化，按第 3 节做；若报数据库损坏，删掉卷重来（配置会丢）。

**Q2：登录提示密码错误**
确认用的是初始化时设的密码（本文 `Portainer@123`）。忘了就删容器和卷重建：
```bash
docker rm -f portainer && docker volume rm portainer_data_zh
```

**Q3：界面里看不到 oe-node1**
Portainer 管的是**它所在宿主机**的 Docker。容器在别的机器上，需要在 环境管理 里把对方加进来。

**Q4：端口 8000 为什么不能用**
本机 MkDocs 预览占着 8000。换 9000/9443 即可，不必停文档站。

**Q5：拉 `6053537/portainer-ce` 超时**
国内直连 Docker Hub 容易失败。加显式加速前缀：`docker.xuanyuan.run/6053537/portainer-ce:2.45.2` 或 `m.daocloud.io/6053537/portainer-ce:2.45.2`，拉完记得 `docker tag` 回原名，或直接在 `docker run` 里用带前缀的名字。

**Q6：中文版会不会少功能**
不会。它就是官方 2.45.2 换了前端文案，接口、数据模型与上游一致；只有"关于"页版本号落后官方半个小版本，属于正常。
