# 容器部署手册（Docker / docker compose）

把整套「运维知识库」——MkDocs 站点、多版本站点、网页编辑器、管理面板、每 5 分钟自动发布——收进**一个镜像、一个容器、五个进程**。宿主机只需要 Docker，不需要 Python、Node、systemd 单元。

- 适用：想一条命令搬走整套环境、或在没有 Python/Node 的机器（含 Windows + Docker Desktop、群晖、树莓派 64 位）上跑
- 不适用：需要用面板的 SMB 文件共享（依赖宿主机 sudo + 挂载，见第八节）

---

## 一、前置条件

| 项目 | 要求 |
|---|---|
| Docker | 20.10 以上，含 `docker compose`（v2）插件 |
| 磁盘 | 镜像约 420 MB，另加 `docs/` 体积 |
| 端口 | 8000 / 8001 / 8080 / 8090（可在 `.env` 改宿主机侧） |
| 架构 | x86_64；arm64 需重编 `python:3.12-slim` 与 `node:20-alpine`（都官方支持） |

Docker 未安装的机器可直接用仓库里的脚本：`sudo bash deploy/install-docker.sh --help`（支持在线 / 二进制 / 完全离线三种模式）。

---

## 二、文件清单

放仓库根目录，和 `mkdocs.yml`、`docs/`、`server/` 同级：

```
仓库根/
├── Dockerfile               多阶段构建：node 编前端 → python 跑服务
├── docker-compose.yml       单服务、四端口、三卷
├── .env.example             端口 / 口令 / 推送间隔
├── .dockerignore            构建上下文瘦身
├── README-docker.md         本手册
└── docker/
    ├── build.sh             构建 / 启动 / 验收脚本
    ├── entrypoint.sh        启动前准备（git、SSH 密钥、面板口令）
    ├── supervisord.conf     五个进程
    ├── autopush-loop.sh     每 N 分钟自动提交 + 发布
    └── bin/
        ├── systemctl        systemd 兼容层（给面板读状态、触发发布）
        └── journalctl       日志兼容层
```

---

## 三、三步启动

```bash
cp .env.example .env                                  # 改端口/口令/推送间隔
mkdir -p secrets && cp ~/.ssh/id_ed25519 secrets/github_deploy2 && chmod 600 secrets/github_deploy2
./docker/build.sh                                     # 构建 + 启动 + 等健康 + 打印地址
```

产物示例：

```
==> 构建镜像 kb-site:1.7.1（首次约 3-6 分钟：装 mkdocs 依赖 + 编译编辑器前端）
  ✓ 镜像就绪：kb-site:1.7.1 421MB
==> 构建并启动
==> 等待容器健康（最多 180s）
  ✓ 容器健康
==> 容器内进程
admin   RUNNING   site RUNNING   editor RUNNING   versions RUNNING   autopush RUNNING   autopush-hourly RUNNING

  站点       http://192.168.7.130:8000
  多版本     http://192.168.7.130:8001
  编辑器     http://192.168.7.130:8080
  管理面板   http://192.168.7.130:8090   （用户 admin）
```

---

## 四、构建脚本

`docker/build.sh` 是唯一入口，内部都是 `docker compose` 的薄封装：

| 命令 | 作用 |
|---|---|
| `./docker/build.sh` 或 `up` | 构建并启动，等到 `healthy` 再打印地址（默认动作） |
| `build` | 只构建镜像，不动容器 |
| `rebuild` | `--no-cache` 重建，依赖大版本变动时用 |
| `restart` | 重启容器，重读 `.env` |
| `verify` | 验收：四个端口 + `/api/ver` + `/api/status` + 进程状态 |
| `status` | 容器状态、五个进程、健康与启动时间 |
| `logs [n]` | 跟踪日志（默认最后 80 行） |
| `shell` | 进容器 bash |
| `down` | 停并移除容器（`docs/`、`backup/`、`secrets/` 保留） |
| `clean` | 连镜像一起清掉 |

脚本会先做四项前置检查：docker / compose 是否存在、是否在仓库根、`.env` 是否就绪（没有就从示例复制）、四个端口是否被占（被占只告警不中断，方便先停旧服务再起容器）。

验收输出样例：

```
==> 端口验收
  ✓ 站点  200  http://127.0.0.1:8000/
  ✓ 多版本  200  http://127.0.0.1:8001/
  ✓ 编辑器  200  http://127.0.0.1:8080/
  ✓ 面板  200  http://127.0.0.1:8090/
==> 接口验收
  ✓ /api/ver  {"ok": true, "ver": "1.7.1", "ext_ver": "1.7.1", "paused": false}
  ✓ /api/status 有响应（服务/文档/mike 数据齐全）
==> 进程验收
admin RUNNING / autopush RUNNING / autopush-hourly RUNNING / editor RUNNING / site RUNNING / versions RUNNING
  ✓ 全部通过
```

---

## 五、容器里跑什么

| supervisor 程序 | 端口 | 替代的 systemd 单元 |
|---|---|---|
| `admin` | 8090 | `mkdocs-admin.service` |
| `site` | 8000 | `mkdocs-serve.service` |
| `editor` | 8080 | `mkdocs-editor.service` |
| `versions` | 8001 | `mkdocs-versions.service` |
| `autopush` | — | `mkdocs-autopush.timer`（300s，常规） |
| `autopush-hourly` | — | `mkdocs-autopush-hourly.timer`（3600s，含 `server/`） |

面板的「服务状态」「最近发布」「下次触发」「一键发布」都读 systemd。容器里没有 systemd，所以 `docker/bin/systemctl` 做了一层映射：

- `show / list-units / list-unit-files` → 读 `supervisorctl status`
- `list-timers` → 读 `/var/log/kb/autopush.last` + `AUTOPUSH_INTERVAL` 推算下次触发
- `start mkdocs-autopush-hourly.service` → 同步跑一遍 `autopush.sh`
- `journalctl -u mkdocs-autopush*` → tail `/var/log/kb/autopush.log`

面板里的状态因此和裸机一致：常驻服务显示 `active`，两个 oneshot 显示「待触发」，`smb.service` / `nginx.service` 显示 `not-found`。

---

## 六、卷与数据

默认（Mode A）整仓挂载：

| 宿主机 | 容器内 | 内容 |
|---|---|---|
| `./` | `/srv/mkdocs/repo` | 代码 + `.git`，面板里的 git 状态、`mike list`、自动推送都作用于真实仓库 |
| `./backup` | `/srv/mkdocs/backup` | 面板整库备份包、回收站、采集清单、扩展令牌、`admin.token` |
| `./secrets` | `/opt/secrets`（只读） | GitHub 部署密钥，启动时复制成 root 所有 |

`backup/`、`secrets/`、`.env` 已在 `.gitignore` 与容器的 `.git/info/exclude` 里，不会被 autopush 提交。

只想跑只读站点（不要 git 推送）时，把 compose 的 volumes 换成注释里的 **Mode B**：镜像自带代码，仅覆盖 `docs` 和 `backup`。

容器默认以 root 运行，挂载目录里新建文件会是 root 属主。要保留宿主属主：`.env` 设 `KB_UID` / `KB_GID`，取消 compose 里 `user:` 那行注释，并对挂载点 `chown -R` 一次。

---

## 七、GitHub 推送

`autopush.sh` 用 `git@github.com:rainayom/RainAYOM.github.io.git`，靠 SSH 部署密钥：

```bash
mkdir -p secrets
cp ~/.ssh/id_ed25519 secrets/github_deploy2
chmod 600 secrets/github_deploy2
./docker/build.sh restart
```

启动日志出现 `[kb] 已加载 GitHub 部署密钥` 即可。面板「一键发布」走 `sudo -n systemctl`，而 sudo 会把 `HOME` 重置成 `/root`，所以容器启动时会把同一套密钥和 `safe.directory` 配置复制到 `/root` 下——这一步不做，发布会报 `dubious ownership` 或 `Host key verification failed`。

没有密钥时容器照常运行，只是推送 / `mike deploy` 会失败并出现在面板日志里。

---

## 八、从裸机 systemd 迁移到容器

同一台机器上两种部署不要同时抢端口。迁移顺序：

```bash
# 1. 停掉旧服务与定时器（保留 enable 状态，回滚时直接 start）
sudo systemctl stop mkdocs-serve mkdocs-versions mkdocs-editor mkdocs-admin
sudo systemctl stop mkdocs-autopush.timer mkdocs-autopush-hourly.timer

# 2. 把容器文件放进仓库根，准备配置
cd /srv/mkdocs/repo
cp .env.example .env            # 端口沿用 8000/8001/8080/8090
mkdir -p secrets backup
cp /var/lib/mkdocs/.ssh/github_deploy2 secrets/ && chmod 600 secrets/github_deploy2

# 3. 起容器并验收
./docker/build.sh
./docker/build.sh verify

# 4. 确认无误后再禁用旧单元，避免开机又拉起来
sudo systemctl disable mkdocs-serve mkdocs-versions mkdocs-editor mkdocs-admin
sudo systemctl disable mkdocs-autopush.timer mkdocs-autopush-hourly.timer
```

回滚（两分钟）：

```bash
./docker/build.sh down
sudo systemctl start mkdocs-serve mkdocs-versions mkdocs-editor mkdocs-admin
sudo systemctl start mkdocs-autopush.timer mkdocs-autopush-hourly.timer
```

注意 `docs/`、`backup/` 是共享的，容器和旧服务读写的是同一份数据，所以来回切不会丢文档。

---

## 九、常改的开关（`.env`）

| 变量 | 默认 | 说明 |
|---|---|---|
| `KB_SITE_PORT` / `KB_VERSIONS_PORT` / `KB_EDITOR_PORT` / `KB_ADMIN_PORT` | 8000 / 8001 / 8080 / 8090 | 宿主机端口，容器内固定不变 |
| `ADMIN_USER` / `ADMIN_PASS` | `admin` / 空 | 面板 HTTP Basic；首次启动写入 `backup/admin/admin.token`，留空则随机生成并打印在启动日志 |
| `AUTOPUSH_INTERVAL` | 300 | 自动检查推送的间隔（秒） |
| `AUTOPUSH_ENABLED` | 1 | 置 0 关掉两个自动推送循环（只本地看文档时用） |
| `AUTOPUSH_VERSION` / `AUTOPUSH_ALIAS` | 1.7 / latest | `mike deploy` 的版本与别名；版本留空则取最近 git tag |
| `PIP_INDEX_URL` / `NPM_REGISTRY` / `APT_MIRROR` | 清华 / npmmirror / 空 | 内网或海外构建时替换源 |

---

## 十、常见问题

**端口被占，容器起不来**
`./docker/build.sh up` 会提前告警。先 `ss -ltnp | grep -E '8000|8090'` 找到旧进程；若是旧 systemd 服务，按第八节停掉。

**健康检查一直是 `starting`**
`./docker/build.sh logs` 看 `site` 段。多数是 `mkdocs.yml` 里的 `hooks/` 路径不存在，或 `docs/` 为空。

**面板打得开，但「一键发布」报 128 / 权限错误**
`secrets/github_deploy2` 不存在或权限不是 600。补上后 `restart` 即可。

**`mike serve`（8001）起不来**
容器里没有 `gh-pages` 分支时 `mike serve` 会退出。跑一次 `./docker/build.sh shell` 后 `cd /srv/mkdocs/repo && mike deploy --update-aliases 1.7 latest && git push origin gh-pages`，或直接忽略——它不影响其它四个服务。

**想换成 nginx 反代 + HTTPS**
容器只暴露 HTTP，前面挂一层即可（示例片段）：

```nginx
location / { proxy_pass http://127.0.0.1:8000; proxy_set_header Host $host; }
location /panel/ { proxy_pass http://127.0.0.1:8090/; proxy_set_header Host $host; }
location /edit/  { proxy_pass http://127.0.0.1:8080/; proxy_set_header Host $host; }
```

**构建卡在 pip / npm**
国内机器 `.env` 里确认 `PIP_INDEX_URL`、`NPM_REGISTRY` 生效；完全离线环境可先在能联网的机器 `docker save` 镜像再 `docker load`。

---

## 十一、已知差异（相对裸机 systemd）

1. **主机资源**：面板的 CPU / 内存读容器 cgroup 与 `/proc`，数值反映容器而非整机；`uptime` 是宿主机值。
2. **SMB 上传 / 下载**：`kb-smb` 依赖宿主机 sudo 与 SMB 挂载，容器内不可用，面板会提示「缺少 /usr/local/sbin/kb-smb」。需要时把 SMB 相关操作留在宿主机。
3. **失败单元告警**：容器里只有 `mkdocs-*` 六个虚拟单元，`smb.service`、`nginx.service` 恒为 `not-found`。
4. **时区**：镜像内置 `Asia/Shanghai`，日志与面板时间一致；换时区改 `.env` 的 `TZ`。
5. **日志**：容器内 `autopush.log` 随容器重建而清空；要长期留存就把它软链到 `backup/` 卷下（或改 `AUTOPUSH_LOG`）。

---

## 十二、镜像构成

- 基础 `python:3.12-slim`，Python 依赖按 `requirements.lock.txt` 锁定（mkdocs 1.6.1 / material 9.8.2 / mike 2.2.0）
- 前端阶段 `node:20-alpine` 编译 `editor/`，产物放 `/srv/mkdocs/editor-app/dist`
- 运行时含 `git`、`openssh-client`、`supervisor`、`curl`、`sudo`、`tzdata`
- 代码在 `/srv/mkdocs/repo`（Mode A 下被宿主机挂载覆盖）
- 镜像 tag 由 `KB_IMAGE` 控制，默认跟随 `VERSION` 文件