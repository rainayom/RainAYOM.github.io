---
tags:
  - openEuler
  - yum
  - dnf
  - 内网源
  - nginx
---

# openEuler 24.03 LTS-SP3 内网 yum 源：服务端一键建源 + 客户端一键切换

在内网一台机器（192.168.7.130）上用 **nginx 静态服务 + reposync + createrepo_c** 建 openEuler 24.03 LTS-SP3 的本地 yum 源，局域网机器一条命令切过来，之后 `dnf install` 全走内网，不再看外网脸色。

两个脚本配套，都已在 7.130 上跑通：

| 脚本 | 跑在哪 | 干的事 | 一句话用法 |
| --- | --- | --- | --- |
| `yum-repo-server.sh` | 源服务器（7.130） | 建目录、配 nginx、同步 rpm、生成 repodata、看状态 | `./yum-repo-server.sh init` 然后 `sync` |
| `yum-repo-client.sh` | 任意内网机器 | 备份现有 repo、写入内网源、清缓存重建、失败自动回滚 | `./yum-repo-client.sh`（交互菜单） |

两者共用同一套目录约定，**目录结构与官方源同构**，所以客户端换源时只改主机前缀，路径一个字都不用动。

## 1. 要解决的问题

| 现实情况 | 直接后果 | 本方案做法 |
| --- | --- | --- |
| 一批机器装同一套软件，每次 `dnf install` 都出网 | 慢、且外网一断就装不了 | 内网源放在局域网，千兆内网拉包，2.6M 的包秒下 |
| 官方源 repo.openeuler.org 在国内速度不稳 | 实测 3～4 MB/s，3.4 GB 要十几分钟 | 同步时用 `--upstream` 临时切到阿里云镜像，实测约 10 MB/s |
| 每台机器手工改 `.repo` 文件 | 写错一个斜杠就 404；改坏了没源可用 | 客户端脚本自动备份 + 探活 + 失败回滚 |
| 不同仓库（OS / everything / EPOL）体积差十倍 | 一把梭全同步直接撑爆磁盘 | 默认只同步 OS，其余按需 `--repos` 追加 |

## 2. 环境基线（实测）

| 项 | 值 |
| --- | --- |
| 系统 | openEuler 24.03 (LTS-SP3)，`openEuler-release-24.03LTS_SP3-57.oe2403sp3` |
| 架构 | x86_64 |
| dnf | 4.16.2 |
| nginx | 1.24.0-20.oe2403sp3 |
| createrepo_c | 1.0.1-3.oe2403sp3（脚本 `init` 时缺则自动装） |
| 磁盘 | `/` 63G，源同步后占用 17G，可用 43G |
| 端口 | 8081（80 被 docker-proxy 占用，5100 是镜像代理） |
| 访问地址 | `http://192.168.7.130:8081/openeuler/24.03-LTS-SP3/OS/x86_64/` |

## 3. 容量规划：先算账再同步

三个仓库的体积差距很大，同步前必须对一下磁盘：

| 仓库 | 包数 | 体积 | 建议 |
| --- | --- | --- | --- |
| OS | 2462 | 3.4 GB（含 8.1 MB repodata） | **默认同步**，装机与日常运维够用 |
| EPOL | 8338 | 16.7 GB | 要用 docker/nginx 等额外包时再追加 |
| everything | 30704 | 23.3 GB | 一般不需要，实验室/开发环境才考虑 |
| 三者合计 | — | ≈ 43 GB | 需要 ≥ 50 GB 空闲，或挂独立数据盘 |

本机 43G 可用刚好卡在临界线上，所以只同步了 OS。要全量就把 `REPO_ROOT` 指到 `/home`（31G 空闲）或新加的盘，再 `RELEASE=` 之外什么都不用改。

## 4. 目录与 URL 约定

仓库根 `/srv/yum-repo`，往下与官方源一一对应：

```
/srv/yum-repo/openeuler/24.03-LTS-SP3/
├── OS/x86_64/          2462 个 rpm + repodata
├── everything/x86_64/  按需
└── EPOL/x86_64/        按需

对应 URL
http://192.168.7.130:8081/openeuler/24.03-LTS-SP3/OS/x86_64/
https://repo.openeuler.org/openEuler-24.03-LTS-SP3/OS/x86_64/   ← 官方，只差前面一段
```

这么排的好处：客户端脚本里三套源（内网 / 官方 / 阿里云）共用同一个路径模板 `$base/<仓库>/$ARCH/`，切换只替换 `$base`，不会出现「内网能装、换回官方就 404」这种路径对不上的问题。

nginx 侧只有一个静态站点，`root` 指向 `/srv/yum-repo`，`autoindex on` 方便浏览器点开核对文件，日志在 `/var/log/nginx/yum-repo.{log,err}`。

## 5. 服务端：一键建源 `yum-repo-server.sh`

### 5.1 四个动作

| 动作 | 作用 | 什么时候用 |
| --- | --- | --- |
| `init` | 装 createrepo_c、建三个仓库目录、写 nginx 配置并 reload、打一次状态 | 新机器第一次 |
| `sync [--repos OS,EPOL] [--upstream URL]` | reposync 下 rpm → createrepo_c 生成 repodata → 打状态 | 首次同步、日常增量 |
| `iso <路径>` | loop 挂载安装 ISO，只拷 `OS/Packages/*.rpm` 建源 | 完全不能出网时 |
| `status` | 每个仓库的包数/体积/repodata 是否 OK + 本机 HTTP 探测 | 随时 |

### 5.2 常用命令

```bash
# 一次性准备：目录 + createrepo_c + nginx 站点（8081），可重复执行
./yum-repo-server.sh init

# 默认只同步 OS，用阿里云镜像（国内快，实测约 10 MB/s）
./yum-repo-server.sh sync --upstream https://mirrors.aliyun.com/openeuler

# 追加 EPOL（+16.7 GB，先确认磁盘）
./yum-repo-server.sh sync --repos OS,EPOL --upstream https://mirrors.aliyun.com/openeuler

# 完全离线：拿 DVD ISO 建源（只能覆盖 ISO 自带的包）
./yum-repo-server.sh iso /root/openEuler-24.03-LTS-SP3-x86_64-dvd.iso

# 看现状
./yum-repo-server.sh status
```

环境变量可覆盖：`REPO_ROOT`（仓库根，默认 `/srv/yum-repo`）、`PORT`（默认 8081）、`RELEASE`（默认从 `/etc/openEuler-release` 提取）、`UPSTREAM`（默认官方源）。

### 5.3 脚本全文

```bash
#!/usr/bin/env bash
# yum-repo-server.sh —— 在内网服务器上构建 openEuler 24.03 LTS-SP3 的 yum 源
#
# 三种建源方式，按现场条件选：
#   sync   有外网：从 repo.openeuler.org 同步指定仓库，再本地生成元数据（推荐）
#   iso    完全离线：直接拿安装 ISO 里的 RPM 建源（只能覆盖 ISO 自带的包）
#   serve  只重载 nginx / 检查状态，不下载任何东西
#
# 用法：
#   ./yum-repo-server.sh init                     # 建目录、装 createrepo_c、配 nginx（8081）
#   ./yum-repo-server.sh sync                     # 默认同步 OS（约 3.4 GB / 4814 个包）
#   ./yum-repo-server.sh sync --repos OS,EPOL     # 追加 EPOL（+16.7 GB）
#   ./yum-repo-server.sh sync --repos OS,everything,EPOL   # 全量（+43 GB，注意磁盘）
#   ./yum-repo-server.sh iso /root/openEuler-24.03-LTS-SP3-x86_64-dvd.iso
#   ./yum-repo-server.sh status                   # 看体积、包数、HTTP 是否可访问
#
# 可覆盖的环境变量：
#   REPO_ROOT=/srv/yum-repo      # 仓库根目录（客户端 URL 的第一段）
#   PORT=8081                    # nginx 监听端口（80 已被业务占用）
#   RELEASE=24.03-LTS-SP3        # 版本目录名，一般不用改
#   UPSTREAM=https://repo.openeuler.org   # 同步来源，可换成国内镜像
set -euo pipefail

# ---------- 基本参数 ----------
REPO_ROOT="${REPO_ROOT:-/srv/yum-repo}"
PORT="${PORT:-8081}"
UPSTREAM="${UPSTREAM:-https://repo.openeuler.org}"
# 架构：openEuler 的仓库路径就是 $basearch
ARCH="$(uname -m)"

# 版本号从 /etc/openEuler-release 里抠出来，例如 "openEuler release 24.03 (LTS-SP3)"
# 转成仓库目录用的 24.03-LTS-SP3
detect_release() {
    local raw
    raw=$(sed -n 's/^openEuler release \([0-9.]*\).*(\(LTS[^)]*\)).*/\1-\2/p' /etc/openEuler-release 2>/dev/null)
    # 拿不到就退回硬编码，保证脚本在别的发行版上也能跑（只用于目录命名）
    echo "${raw:-24.03-LTS-SP3}"
}
RELEASE="${RELEASE:-$(detect_release)}"

# 仓库根路径：$REPO_ROOT/openeuler/<版本>/<仓库名>/<架构>
# 刻意与官方源同构（openEuler-<版本>/<仓库>/<架构>），客户端换源时路径不用改
BASE_DIR="$REPO_ROOT/openeuler/$RELEASE"
# nginx 站点配置
NGINX_CONF="/etc/nginx/conf.d/yum-repo.conf"
# 默认同步哪些仓库：只同步 OS 最省空间，其余按需追加
DEFAULT_REPOS="OS"

log()  { printf '[%s] %s\n' "$(date '+%H:%M:%S')" "$*"; }
die()  { printf '[错误] %s\n' "$*" >&2; exit 1; }

# ---------- init：一次性准备 ----------
do_init() {
    log "版本 $RELEASE / 架构 $ARCH / 根目录 $BASE_DIR"

    # createrepo_c 用来生成 repodata；没装就先装（需要能访问任意可用源）
    if ! command -v createrepo_c >/dev/null 2>&1; then
        log "安装 createrepo_c"
        dnf -y install createrepo_c >/dev/null || die "createrepo_c 安装失败，请先配好可用源"
    fi

    # 三类仓库目录一次性建好，后面 sync 只往里填包
    for r in OS everything EPOL; do
        mkdir -p "$BASE_DIR/$r/$ARCH"
    done

    # nginx 站点：只做静态文件服务，autoindex 方便浏览器核对目录
    cat > "$NGINX_CONF" <<EOF
# 内网 yum 源（由 yum-repo-server.sh 生成）
# 仓库根：$REPO_ROOT，客户端 baseurl 形如
#   http://<本机IP>:$PORT/openeuler/$RELEASE/OS/$ARCH/
server {
    listen $PORT;
    server_name _;

    # 仓库根目录，autoindex 打开方便用浏览器点开确认文件
    root $REPO_ROOT;
    autoindex on;
    autoindex_exact_size off;

    # repodata 里的 xml 是压缩包，别让浏览器猜编码
    charset utf-8;

    access_log /var/log/nginx/yum-repo.log;
    error_log  /var/log/nginx/yum-repo.err;

    location / {
        try_files \$uri \$uri/ =404;
    }
}
EOF

    # 先测配置再 reload，配置写错不会把 nginx 打挂
    nginx -t >/dev/null 2>&1 || die "nginx 配置校验失败：nginx -t 看详情"
    systemctl reload nginx
    log "nginx 已加载 $NGINX_CONF，端口 $PORT"

    do_status
}

# ---------- sync：从上游同步 ----------
do_sync() {
    local repos="$DEFAULT_REPOS"
    # 解析参数：可临时换上游镜像
    while [ $# -gt 0 ]; do
        case "$1" in
            --repos) repos="$2"; shift 2 ;;
            --upstream) UPSTREAM="${2%/}"; shift 2 ;;
            *) die "未知参数：$1" ;;
        esac
    done

    mkdir -p "$BASE_DIR"
    # 逐个仓库同步：reposync 只下 rpm，元数据由 createrepo_c 本地生成
    IFS=',' read -ra list <<< "$repos"
    for r in "${list[@]}"; do
        local dest="$BASE_DIR/$r/$ARCH"
        mkdir -p "$dest"
        # 关键：reposync 默认按 /etc/yum.repos.d 里现成的 baseurl 下载，
        # 这里用 --setopt=<repoid>.baseurl=... 把源临时指到 $UPSTREAM，
        # 这样换镜像（官方/阿里云/华为云）不需要改系统 repo 配置
        local url="$UPSTREAM/openEuler-$RELEASE/$r/$ARCH/"
        log "同步 $r ← $url"
        dnf -y reposync \
            --repoid="$r" \
            --setopt="$r.baseurl=$url" \
            --download-path="$dest" \
            --norepopath \
            --delete \
            2>&1 | tail -3

        # 生成/更新元数据；--database 让老版本 yum 也能用
        log "生成 $r 的 repodata"
        createrepo_c --update --database "$dest" >/dev/null
        log "$r 完成：$(find "$dest" -name '*.rpm' | wc -l) 个包，$(du -sh "$dest" | cut -f1)"
    done

    do_status
}

# ---------- iso：从安装 ISO 建源 ----------
do_iso() {
    local iso="${1:-}"
    [ -n "$iso" ] || die "用法：$0 iso /path/to/xxx.iso"
    [ -f "$iso" ] || die "找不到 ISO：$iso"

    # 临时挂载点，用完就卸
    local mnt
    mnt=$(mktemp -d /tmp/yumiso.XXXXXX)
    # 出错/中断时保证卸载，避免残留挂载点
    trap 'umount "$mnt" 2>/dev/null || true; rmdir "$mnt" 2>/dev/null || true' EXIT

    mount -o loop,ro "$iso" "$mnt" || die "挂载失败：$iso"
    # openEuler 的 ISO 结构是 /OS/Packages 与 /OS/repodata
    [ -d "$mnt/OS/Packages" ] || die "ISO 里没有 OS/Packages，确认是 openEuler DVD"

    mkdir -p "$BASE_DIR/OS/$ARCH"
    # 只拷 rpm，repodata 本地重新生成（官方 repodata 与新目录结构可能对不上）
    log "拷贝 ISO 里的 rpm（$(ls "$mnt"/OS/Packages/*.rpm | wc -l) 个）"
    cp -a "$mnt"/OS/Packages/*.rpm "$BASE_DIR/OS/$ARCH/"

    # 把 GPG 公钥一起放到仓库根，客户端可直接用 http 拉取
    cp -a "$mnt"/RPM-GPG-KEY-openEuler "$REPO_ROOT/" 2>/dev/null || true

    log "生成 repodata"
    createrepo_c --update --database "$BASE_DIR/OS/$ARCH" >/dev/null

    umount "$mnt"
    do_status
}

# ---------- status：看现状 ----------
do_status() {
    echo
    log "仓库现状（$BASE_DIR）"
    if [ -d "$BASE_DIR" ]; then
        local r d n size
        for r in OS everything EPOL; do
            d="$BASE_DIR/$r/$ARCH"
            [ -d "$d" ] || continue
            n=$(find "$d" -name '*.rpm' 2>/dev/null | wc -l)
            size=$(du -sh "$d" 2>/dev/null | cut -f1)
            printf '  %-14s %6s 个包  %8s  %s\n' "$r/$ARCH" "$n" "$size" \
                "$([ -f "$d/repodata/repomd.xml" ] && echo 'repodata OK' || echo '缺 repodata')"
        done
    else
        echo "  还没有任何仓库目录"
    fi

    # 本机探测一次 HTTP，确认 nginx 真的能出文件（-L 跟随重定向）
    if command -v curl >/dev/null 2>&1; then
        local code
        code=$(curl -sL -o /dev/null -w '%{http_code}' --max-time 5 \
            "http://127.0.0.1:$PORT/openeuler/$RELEASE/OS/$ARCH/repodata/repomd.xml" 2>/dev/null || true)
        echo "  HTTP 探测：http://127.0.0.1:$PORT/.../OS/repodata/repomd.xml → ${code:-000}"
    fi
    echo
    echo "客户端应使用：http://<本机IP>:$PORT/openeuler/$RELEASE/OS/$ARCH/"
}

case "${1:-}" in
    init)   shift; do_init "$@" ;;
    sync)   shift; do_sync "$@" ;;
    iso)    shift; do_iso "$@" ;;
    status) shift; do_status "$@" ;;
    *)      sed -n '3,20p' "$0" ;;
esac

```

### 5.4 实测过程

`init`：

```
[15:20:16] 版本 24.03-LTS-SP3 / 架构 x86_64 / 根目录 /srv/yum-repo/openeuler/24.03-LTS-SP3
[15:20:16] nginx 已加载 /etc/nginx/conf.d/yum-repo.conf，端口 8081
  OS/x86_64           0 个包      4.0K  缺 repodata
  everything/x86_64   0 个包      4.0K  缺 repodata
  EPOL/x86_64         0 个包      4.0K  缺 repodata
```

`sync`（首次全量）：

| 阶段 | 数据 |
| --- | --- |
| 官方源 repo.openeuler.org | 3～4 MB/s，1.6 GB 用了约 8 分钟，太慢 |
| 阿里云 mirrors.aliyun.com | 约 10 MB/s，剩余 1.8 GB 用了约 4.5 分钟 |
| 结果 | 2462 个包 / 3.4 GB / repodata 8.1 MB |
| 增量（无新包） | **5 秒**（reposync 只对元数据，`--delete` 清掉上游已删的包） |

`status`：

```
[15:35:34] 仓库现状（/srv/yum-repo/openeuler/24.03-LTS-SP3）
  OS/x86_64        2462 个包      3.4G  repodata OK
  HTTP 探测：http://127.0.0.1:8081/.../OS/repodata/repomd.xml → 200
客户端应使用：http://<本机IP>:8081/openeuler/24.03-LTS-SP3/OS/x86_64/
```

## 6. 客户端：一键切换 `yum-repo-client.sh`

### 6.1 三个动作

| 动作 | 作用 |
| --- | --- |
| `list` | 列出可用源（内网 / 官方 / 阿里云）并逐个探活，只读不改 |
| `use <序号\|名称> [--baseurl URL]` | 备份现有 repo → 写 `inhouse.repo` → `dnf clean all` + `makecache`，失败自动回滚 |
| `rollback` | 恢复到最近一次切换前的 repo 配置 |
| `test` | 只做 `makecache`，验证当前源是否可用 |

无参数直接跑会进交互菜单：列清单 → 输入序号 → 确认 → 切换。全局选项：`--reposdir DIR`（默认 `/etc/yum.repos.d`）、`--baseurl URL`、`--keep PATTERN`（默认 `docker-ce`，切换时保留不动）、`--yes`。

### 6.2 实测输出

```bash
# 先看有哪些源、通不通（只读，不改配置）
./yum-repo-client.sh list
```
```
序号 名称     地址                                                 状态
1    inhouse  192.168.7.130:8081/openeuler/24.03-LTS-SP3          HTTP 200
2    official repo.openeuler.org/openEuler-24.03-LTS-SP3         HTTP 200
3    aliyun   mirrors.aliyun.com/openeuler/openEuler-24.03-LTS-SP3 HTTP 200
```

```bash
# 切到内网源（1 = inhouse），-y 不询问
./yum-repo-client.sh use 1 -y
```
```
[15:32:39] 跳过 everything（...无 repodata，HTTP 404）
[15:32:39] 跳过 EPOL（...无 repodata，HTTP 404）
[15:32:39] 已写入 /etc/yum.repos.d/inhouse.repo，启用仓库： OS
[15:32:39] 清理缓存并重建元数据（dnf makecache）
[15:32:41] 源可用，可以 dnf install 了
```

生成的文件长这样（`gpgcheck` 用系统自带的 openEuler 公钥，不联网也能验签）：

```ini
[OS]
name=openEuler-24.03-LTS-SP3-OS
baseurl=http://192.168.7.130:8081/openeuler/24.03-LTS-SP3/OS/x86_64/
enabled=1
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-openEuler
metadata_expire=6h
```

切换后真实拉包验证（`docker-ce.repo` 被 `--keep` 保留，没被搬走）：

```bash
# 只下载不安装，确认包确实来自内网
dnf --setopt=reposdir=/etc/yum.repos.d -y install --downloadonly --destdir=/tmp/dl zsh
# → zsh-5.9-4.oe2403sp3.x86_64.rpm  2.6M  用时 1 秒内
```

切坏了随时回：

```bash
./yum-repo-client.sh rollback
# → 已恢复 /etc/yum.repos.d.bak.20261209-153239 里的 repo 配置
```

### 6.3 脚本全文

```bash
#!/usr/bin/env bash
# yum-repo-client.sh —— 一键切换 yum 源（内网源 / 官方源 / 云镜像 / 回滚）
#
# 做的事只有三件：备份现有 repo → 写入新的 repo → 清缓存并重建（makecache）。
# 切完能直接 dnf install；切坏了用 rollback 一条命令回到切换前的状态。
#
# 用法：
#   ./yum-repo-client.sh                  # 交互式菜单，选一项即可
#   ./yum-repo-client.sh list             # 只看有哪些源，不动配置
#   ./yum-repo-client.sh use 1            # 直接选第 1 项（内网源）
#   ./yum-repo-client.sh use inhouse --baseurl http://192.168.7.130:8081/openeuler/24.03-LTS-SP3
#   ./yum-repo-client.sh rollback         # 恢复到上一次切换前的 repo 配置
#   ./yum-repo-client.sh test             # 只做 makecache 验证当前源是否可用
#
# 常用选项：
#   --reposdir DIR   仓库配置目录，默认 /etc/yum.repos.d（测试时可指向临时目录）
#   --yes            不询问，直接执行
#   --keep PATTERN   切换时保留哪些 repo 文件不备份，默认 docker-ce（业务依赖别掐断）
set -euo pipefail

# ---------- 默认值 ----------
REPOSDIR=/etc/yum.repos.d
ASSUME_YES=0
KEEP_PATTERN="docker-ce"
# 默认内网源地址：与本机 yum-repo-server.sh 生成的目录结构对应
INHOUSE_BASE="http://192.168.7.130:8081/openeuler/24.03-LTS-SP3"
# 版本号用于拼官方源地址
RELEASE="24.03-LTS-SP3"
ARCH="$(uname -m)"

# 备份目录前缀（$REPOSDIR.bak.<时间戳>，rollback 取最新的那个）在参数解析后赋值
BACKUP_PREFIX=""
# 本次切换新写了哪些 repo 文件，回滚时只删这些，不动 --keep 保留的
MANIFEST=""

log() { printf '[%s] %s\n' "$(date '+%H:%M:%S')" "$*"; }
die() { printf '[错误] %s\n' "$*" >&2; exit 1; }

# ---------- 源清单 ----------
# 每项：名称|说明|baseurl 前缀
sources() {
    cat <<EOF
inhouse|内网源（局域网 yum 服务器，最快，离线也能用）|$INHOUSE_BASE
official|openEuler 官方源（需要能出网）|https://repo.openeuler.org/openEuler-$RELEASE
aliyun|阿里云镜像（需要能出网，国内速度快）|https://mirrors.aliyun.com/openeuler/openEuler-$RELEASE
EOF
}

# 打印带序号的清单，同时输出每一项的探活结果
do_list() {
    printf '%-4s %-10s %-38s %s\n' "序号" "名称" "地址" "状态"
    local i=0
    while IFS='|' read -r name desc base; do
        i=$((i + 1))
        local code="未知"
        # 有 curl 就探一下 OS 仓库的 repomd.xml，能拿到 200 说明源可用
        if command -v curl >/dev/null 2>&1; then
            code=$(curl -sL -o /dev/null -m 5 -w '%{http_code}' "$base/OS/$ARCH/repodata/repomd.xml" || echo 000)
        fi
        printf '%-4s %-10s %-38s %s\n' "$i" "$name" "${base#*://}" "HTTP $code"
    done < <(sources)
    echo
    echo "说明：内网源地址可用 --baseurl 覆盖；$REPOSDIR 下现有 repo："
    ls -1 "$REPOSDIR"/*.repo 2>/dev/null | xargs -r -n1 basename | sed 's/^/  /' || echo "  （空）"
}

# ---------- 备份 ----------
backup_now() {
    local stamp dir
    stamp=$(date '+%Y%m%d-%H%M%S')
    dir="$BACKUP_PREFIX.$stamp"
    mkdir -p "$dir"
    local n=0
    # 逐个搬走 .repo 文件；命中保留规则的（默认 docker-ce）跳过
    for f in "$REPOSDIR"/*.repo; do
        [ -e "$f" ] || continue
        case "$(basename "$f")" in
            *"$KEEP_PATTERN"*) log "保留 $(basename "$f")（命中 --keep $KEEP_PATTERN）"; continue ;;
        esac
        mv "$f" "$dir/"
        n=$((n + 1))
    done
    log "已备份 $n 个 repo 文件到 $dir"
    echo "$dir"
}

# ---------- 写目标源 ----------
# 参数：baseurl 前缀
write_repo() {
    local base="$1"
    local f="$REPOSDIR/inhouse.repo"
    # 记一笔「这次新写了哪个文件」；回滚时只删它，不动 docker-ce 这些保留文件
    [ -n "$MANIFEST" ] && echo "$f" >> "$MANIFEST"
    # 清空重写，避免上一次切换残留的仓库段落混进来
    : > "$f"

    # 内网环境可能只同步了 OS（省空间），所以先探每个仓库的 repodata，缺的就不写进去
    local sections=""
    local r
    for r in OS everything EPOL; do
        if command -v curl >/dev/null 2>&1; then
            local code
            code=$(curl -sL -o /dev/null -m 5 -w '%{http_code}' "$base/$r/$ARCH/repodata/repomd.xml" || echo 000)
            [ "$code" = "200" ] || { log "跳过 $r（$base/$r 无 repodata，HTTP $code）"; continue; }
        fi
        sections="$sections $r"
        cat >> "$f" <<EOF
[$r]
name=openEuler-$RELEASE-$r
baseurl=$base/$r/$ARCH/
enabled=1
# gpgcheck=1：包必须带 openEuler 官方签名；密钥用系统自带的那份，不联网也能校验
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-openEuler
# 元数据只在手动 makecache 时刷新，避免每次 install 都去要 repomd.xml
metadata_expire=6h
EOF
        echo >> "$f"
    done

    [ -n "$sections" ] || die "选的源一个仓库都不可用（检查 baseurl / 网络 / 服务端是否已建源）"
    log "已写入 $f，启用仓库：$sections"
}

# ---------- 收尾：清缓存 + 重建 ----------
refresh() {
    log "清理缓存并重建元数据（dnf makecache）"
    if ! dnf -q --setopt=reposdir="$REPOSDIR" clean all >/dev/null 2>&1; then
        log "dnf clean all 有告警，继续"
    fi
    if dnf -q --setopt=reposdir="$REPOSDIR" makecache; then
        log "源可用，可以 dnf install 了"
    else
        return 1
    fi
}

# ---------- 切换主流程 ----------
do_use() {
    local pick="${1:-}"
    [ -n "$pick" ] || die "用法：$0 use <序号|名称> [--baseurl URL]"

    # 允许用序号选
    if [[ "$pick" =~ ^[0-9]+$ ]]; then
        local name
        name=$(sources | sed -n "${pick}p" | cut -d'|' -f1)
        [ -n "$name" ] || die "序号 $pick 不存在，先跑 $0 list"
        pick="$name"
    fi

    # 取该源的 baseurl；--baseurl 参数优先级最高（已在全局解析）
    local base
    base=$(sources | awk -F'|' -v n="$pick" '$1==n{print $3}')
    [ -n "$base" ] || die "没有名为 $pick 的源，先跑 $0 list"
    [ -n "${OVERRIDE_BASEURL:-}" ] && base="$OVERRIDE_BASEURL"

    if [ "$ASSUME_YES" -eq 0 ]; then
        echo "即将把 $REPOSDIR 切换到：$pick"
        echo "  baseurl = $base"
        read -r -p "确认继续？[y/N] " ans
        [[ "$ans" =~ ^[Yy]$ ]] || { echo "已取消"; exit 0; }
    fi

    local bak
    # 只取最后一行，避免把 log 输出当成目录名（log 也走 stdout）
    bak=$(backup_now | tail -n 1)
    # write_repo 会把新写的文件名追加到这个清单里
    MANIFEST="$bak/.created"
    if ! write_repo "$base" || ! refresh; then
        # 失败自动回滚，别把机器留在没源可用的状态
        log "切换失败，自动回滚"
        rollback_from "$bak"
        die "已回滚到切换前状态，请检查网络或服务端"
    fi
    log "完成。切回原状：$0 rollback"
}

# ---------- 回滚 ----------
rollback_from() {
    local dir="$1"
    [ -d "$dir" ] || return 1
    # 只删「本次切换新写入」的 repo 文件；原有文件和 --keep 保留的都不动
    if [ -f "$dir/.created" ]; then
        while read -r f; do
            [ -n "$f" ] && rm -f "$f"
        done < "$dir/.created"
    fi
    mv "$dir"/*.repo "$REPOSDIR"/ 2>/dev/null || true
    rm -rf "$dir"
    dnf -q --setopt=reposdir="$REPOSDIR" clean all >/dev/null 2>&1 || true
    dnf -q --setopt=reposdir="$REPOSDIR" makecache >/dev/null 2>&1 || true
    log "已恢复 $dir 里的 repo 配置"
}

do_rollback() {
    # 取最新的备份目录
    local latest
    latest=$(ls -1d "$BACKUP_PREFIX".* 2>/dev/null | sort | tail -1)
    [ -n "$latest" ] || die "没有找到备份目录（$BACKUP_PREFIX.*）"
    rollback_from "$latest"
    log "当前 repo：$(ls -1 "$REPOSDIR"/*.repo 2>/dev/null | xargs -r -n1 basename | tr '\n' ' ')"
}

# ---------- 参数解析 ----------
ACTION=""
ARGS=()
while [ $# -gt 0 ]; do
    case "$1" in
        --reposdir) REPOSDIR="$2"; shift 2 ;;
        --baseurl)  OVERRIDE_BASEURL="$2"; shift 2 ;;
        --keep)     KEEP_PATTERN="$2"; shift 2 ;;
        --yes|-y)   ASSUME_YES=1; shift ;;
        -h|--help)  sed -n '3,25p' "$0"; exit 0 ;;
        list|use|rollback|test) ACTION="$1"; shift ;;
        *) ARGS+=("$1"); shift ;;
    esac
done
# 没给动作就进交互菜单
[ -n "$ACTION" ] || ACTION="menu"

# 内网源地址允许用参数覆盖后重新生效
[ -n "${OVERRIDE_BASEURL:-}" ] && INHOUSE_BASE="$OVERRIDE_BASEURL"

# 备份目录跟着 reposdir 走：测试指向 /tmp 时不会污染 /etc 下的备份
BACKUP_PREFIX="$REPOSDIR.bak"

case "$ACTION" in
    list)     do_list ;;
    use)      do_use "${ARGS[0]:-}" ;;
    rollback) do_rollback ;;
    test)     refresh ;;
    menu)
        # 交互式：列清单 → 输入序号 → 执行
        do_list
        echo
        read -r -p "选择要切换的源（1-3，q 退出）：" sel
        [ "$sel" = "q" ] && exit 0
        do_use "$sel"
        ;;
esac

```

## 7. 日常维护

**每天凌晨增量同步**（无新包时 5 秒结束，有更新只下增量）：

```bash
# 写进 root 的 crontab：每天 3:20 同步 OS，输出追加到日志
20 3 * * * /root/scripts/yum-repo-server.sh sync --upstream https://mirrors.aliyun.com/openeuler >> /root/scripts/sync.log 2>&1
```

不想用 cron 就换成 systemd timer（内容等价，好处是 `systemctl status` 能看上一次结果）：

```ini
# /etc/systemd/system/yum-sync.service
[Unit]
Description=Sync openEuler OS repo
[Service]
Type=oneshot
ExecStart=/root/scripts/yum-repo-server.sh sync --upstream https://mirrors.aliyun.com/openeuler

# /etc/systemd/system/yum-sync.timer
[Unit]
Description=Daily yum repo sync
[Timer]
OnCalendar=*-*-* 03:20:00
Persistent=true
[Install]
WantedBy=timers.target
```

```bash
# 启用：先 daemon-reload，再开 timer（不是 service）
systemctl daemon-reload && systemctl enable --now yum-sync.timer
```

**加仓库**：确认磁盘后 `sync --repos OS,EPOL`，客户端不用改——`use` 会自己探每个仓库的 repodata，能通的才写进配置。

**清理**：`reposync --delete` 已负责删掉上游下架的包；跨版本升级（比如 SP3 → SP4）时，旧版本目录整份删掉即可，脚本按版本分目录，不互相干扰。

## 8. 完全离线：用 ISO 建源

```bash
# 上传 ISO 到 /root，然后一条命令挂载→拷 rpm→生成元数据→卸载
./yum-repo-server.sh iso /root/openEuler-24.03-LTS-SP3-x86_64-dvd.iso
```

限制说清楚：ISO 里只有 OS 仓库那份包（约 2000 个），**没有 EPOL / everything**，所以装了内网源之后想装 EPOL 里的包仍然要出网补同步，或者换用 everything ISO。脚本用 `trap` 保证异常中断也会卸载，不会留挂载点。

## 9. 排错

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 客户端 `use` 报「一个仓库都不可用」 | 服务端还没 `sync`，repodata 不存在 | 服务端 `status` 看 repodata 是否 OK，先 `sync` |
| `curl` 探活 200，`dnf` 却 404 | baseurl 少写/多写一层 `x86_64` | 路径必须是 `/<版本>/<仓库>/<架构>/`，用 `status` 打出来的地址照抄 |
| `nginx -t` 通过但访问 403 | 仓库根目录权限不足（nginx 用户读不到） | `chmod -R a+rX /srv/yum-repo`；开了 SELinux 就 `chcon -R -t httpd_sys_content_t /srv/yum-repo` |
| 8081 起不来 | 端口被占用 | `ss -lntp \| grep 8081`，换 `PORT=8082 ./yum-repo-server.sh init` |
| `dnf` 报 GPG 验签失败 | 客户端没有 openEuler 公钥 | `rpm --import /etc/pki/rpm-gpg/RPM-GPG-KEY-openEuler`，或让服务端把 `RPM-GPG-KEY-openEuler` 放仓库根用 http 拉 |
| `makecache` 很慢 | 客户端还留着外网源 | 确认 `/etc/yum.repos.d` 下只剩 `inhouse.repo`（`--keep` 保留的除外） |
| 备份目录越来越多 | 每次 `use` 都会建一个 | `rm -rf /etc/yum.repos.d.bak.2026*`，只留最近一个即可 |

## 10. 回滚与卸载

```bash
# 客户端退回原配置（取最近一次备份）
./yum-repo-client.sh rollback

# 服务端下线：先停站点再删数据，避免别人正在装包
rm -f /etc/nginx/conf.d/yum-repo.conf && nginx -t && systemctl reload nginx
rm -rf /srv/yum-repo
```

三个仓库全部同步过之后，源服务器上会多占约 43 GB，下线前确认没有机器还在用它（`grep -c 'inhouse.repo' /var/log/nginx/yum-repo.log` 看最近有没有人在拉）。