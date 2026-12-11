# Docker / docker compose 部署

把「运维知识库」整套（MkDocs 站点 + 管理面板 + 网页编辑器 + 多版本站点 + 每 5 分钟自动发布）收进**一个镜像 + 一个容器**，宿主机的 systemd 单元全部由容器内进程替代。

## 一、文件放哪

把这几个文件放到**仓库根目录**（和 `mkdocs.yml`、`docs/`、`server/` 同级）：

```
仓库根/
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .dockerignore
├── docker/
│   ├── entrypoint.sh
│   ├── supervisord.conf
│   ├── autopush-loop.sh
│   └── bin/
│       ├── systemctl      # 容器内的 systemd 兼容层
│       └── journalctl
├── mkdocs.yml
├── docs/
├── server/
└── ...
```

## 二、启动

```bash
cp .env.example .env          # 改端口 / 面板口令 / 推送间隔
docker compose up -d --build  # 首次构建：装 mkdocs 依赖 + 编译编辑器前端
docker compose logs -f kb     # 看启动日志
```

端口（容器内固定，宿主机在 `.env` 里改）：

| 端口 | 服务 | 说明 |
|---|---|---|
| 8000 | `mkdocs serve` | 实时站点，改 `docs/` 立刻刷新 |
| 8001 | `mike serve` | 多版本站点（需仓库里有 `gh-pages` 分支） |
| 8080 | 网页编辑器 | md-editor-v3，前端在镜像内已编译好 |
| 8090 | 管理面板 | HTTP Basic，账号口令见下 |

面板口令：`.env` 的 `ADMIN_USER` / `ADMIN_PASS` 首次启动写入 `backup/admin/admin.token`（首行 `user:pass`）。不填 `ADMIN_PASS` 会随机生成，启动日志里会打印一次。

## 三、容器里跑了什么

| supervisor 程序 | 替代的 systemd 单元 | 作用 |
|---|---|---|
| `admin` | `mkdocs-admin.service` | 面板 :8090，纯标准库 |
| `site` | `mkdocs-serve.service` | :8000 |
| `editor` | `mkdocs-editor.service` | :8080 |
| `versions` | `mkdocs-versions.service` | :8001 |
| `autopush` | `mkdocs-autopush.timer`（每 300s） | 常规自动提交 + 发布 |
| `autopush-hourly` | `mkdocs-autopush-hourly.timer`（每 3600s） | 连 `server/` 一起提交 |

面板的「服务状态」「最近发布」「下次触发」读的是 `docker/bin/systemctl` 这个兼容层：`show / list-units / list-unit-files / list-timers / start` 被映射到 supervisor 状态与 `autopush.sh`，`journalctl -u mkdocs-autopush*` 映射到 `/var/log/kb/autopush.log`。所以面板功能不用改代码。

## 四、卷与权限

默认（Mode A）整仓挂载：

- `./:/srv/mkdocs/repo` —— 代码和 `.git` 都用宿主机的，面板的 git 状态、`mike list`、自动推送都作用于真实仓库
- `./backup:/srv/mkdocs/backup` —— 备份包、回收站、采集清单、扩展令牌
- `./secrets:/opt/secrets:ro` —— GitHub 部署密钥，文件名必须是 **`github_deploy2`**（面板里硬编码了这个路径），权限 `600`；启动时复制成容器内 root 所有的 `~/.ssh` 与 `/root/.ssh`（ssh 对文件所有者很严格，直接挂载会报 `Bad owner or permissions`）

`backup/`、`secrets/`、`.env` 都在仓库根，容器启动时会自动写进 `.git/info/exclude`（只影响本机仓库，不改 `.gitignore`），不会被 autopush 提交上去。

容器默认以 root 跑，挂载目录里新文件会变 root 属主。想保留宿主属主：`.env` 里设 `KB_UID` / `KB_GID`，并取消 compose 里 `user:` 那行注释（前提是镜像内目录已授权，通常需要 `chown -R` 一次挂载点）。

只跑只读站点（不需要 git 推送）时，把 compose 的 volumes 换成注释里的 **Mode B**：镜像自带代码，仅覆盖 `docs` 和 `backup`。

## 五、GitHub 推送

`autopush.sh` 用 `git@github.com:rainayom/RainAYOM.github.io.git`，靠 SSH 密钥推送：

```bash
mkdir -p secrets && cp ~/.ssh/id_ed25519 secrets/github_deploy2
chmod 600 secrets/github_deploy2
docker compose restart kb
```

启动日志出现「已加载 GitHub 部署密钥」即可在面板点「一键发布」。没有密钥时容器照常跑，只是推送/建版本会失败（面板会显示失败原因）。

## 六、常改的开关（`.env`）

| 变量 | 默认 | 说明 |
|---|---|---|
| `KB_ADMIN_PORT` 等 | 8090/8000/8080/8001 | 宿主机端口 |
| `AUTOPUSH_INTERVAL` | 300 | 自动检查推送的间隔（秒） |
| `AUTOPUSH_VERSION` | 1.7 | 发布到 mike 的版本号；留空则取最近 git tag |
| `AUTOPUSH_ALIAS` | latest | mike 别名 |
| `PIP_INDEX_URL` / `NPM_REGISTRY` / `APT_MIRROR` | 清华 / npmmirror / 空 | 国内构建加速 |

## 七、常用命令

```bash
docker compose ps                 # 状态
docker compose exec kb supervisorctl status          # 五个进程
docker compose exec kb systemctl list-units --type=service --type=timer --all --no-legend
docker compose exec kb tail -f /var/log/kb/autopush.log
docker compose exec kb bash -lc 'cd /srv/mkdocs/repo && git status --short'
docker compose down              # 停（数据都在宿主机卷里，不会丢）
docker compose up -d --build     # 改完代码重建
```

## 八、已知差异（相对裸机 systemd 部署）

1. **主机资源**：面板的 CPU/内存读的是容器 cgroup 与 `/proc`，数值反映容器而非整机。
2. **SMB 上传/下载**（`kb-smb` 助手）依赖宿主机 `sudo` 与 SMB 挂载，容器内不可用，面板会提示「缺少 /usr/local/sbin/kb-smb」。需要的话把它作为同网络容器或单独保留在宿主机。
3. **失败单元告警**：容器里只有 `mkdocs-*` 六个虚拟单元，`smb.service`、`nginx.service` 显示 `not-found`。
4. **时区**：镜像内置 `Asia/Shanghai`，`autopush.log` 与面板时间一致。

## 九、镜像里有什么

- 基础 `python:3.12-slim`，Python 依赖按 `requirements.lock.txt` 锁定安装
- 前端阶段 `node:20-alpine` 编译 `editor/`，产物放 `/srv/mkdocs/editor-app/dist`
- 运行时含 `git`、`openssh-client`、`supervisor`、`curl`、`sudo`、`tzdata`
- 代码在 `/srv/mkdocs/repo`（Mode A 下被宿主机挂载覆盖）

镜像 tagged `${KB_IMAGE}`，默认 `kb-site:1.7.1`，跟着 `VERSION` 文件走。