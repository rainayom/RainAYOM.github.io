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