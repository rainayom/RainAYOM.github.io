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