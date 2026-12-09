---
tags:
  - docker
  - 离线部署
  - 脚本
  - openEuler
  - 运维手册
---

# Docker 部署脚本：在线 / 二进制 / 离线一键安装

把手册里的装法（dnf 源、静态包、离线包）压成一个可执行脚本 `install-docker.sh`：一条命令装完，自动写 `daemon.json`（默认接本机 5100 加速）、自动建 systemd 单元、自动验证。支持完全断网的机器。全文代码块的 `#` 行都是解释，命令照抄即可，脚本完整源码在第七节。

原理与手工步骤见 [Docker 部署与运维手册](./Docker部署与运维手册.md)；镜像加速的原理见 [Docker 镜像加速：单端口多仓库代理](./Docker镜像加速单端口多仓库代理.md)。

## 一、快速上手

| 场景 | 命令 |
| --- | --- |
| 能上网的 openEuler / RHEL 系 | `./install-docker.sh` |
| 能上网，但不想加 yum 源 | `./install-docker.sh --mode binary` |
| 完全断网，带了 rpm 或静态包 | `./install-docker.sh --mode offline --pkg-dir /opt/docker-offline` |
| 先看它要干什么，不动手 | `./install-docker.sh --dry-run` |
| 只装不启动（容器/CI 里） | `./install-docker.sh --no-start --skip-verify` |
| 卸掉 | `./install-docker.sh --uninstall`（加 `--purge` 连数据一起删） |

```bash
#
# 1. 给执行权限
chmod +x install-docker.sh

# 2. 先看帮助，确认参数
./install-docker.sh --help

# 3. 预演：只打印将要执行的命令，不做任何修改
./install-docker.sh --dry-run

# 4. 正式安装（默认 repo 模式：写阿里云 el9 源 + dnf 安装）
./install-docker.sh
```

脚本自带 root 检查、架构识别（x86_64 / aarch64）、幂等判断：已装过会先报出当前版本，给 5 秒反悔时间。

## 二、参数

| 参数 | 说明 | 默认 |
| --- | --- | --- |
| `--mode repo\|binary\|offline` | 安装方式 | `repo` |
| `--pkg-dir DIR` | 离线包目录，含 `docker-*.tgz` 或 `*.rpm` | 无 |
| `--version VER` | 版本号（binary / offline 用） | `29.10.1` |
| `--mirror-url URL` | 写入 `registry-mirrors`，填 `none` 不写 | `http://127.0.0.1:5100` |
| `--data-root DIR` | 数据目录 | `/var/lib/docker` |
| `--repo-base URL` | 自定义 dnf 源基址（内网镜像站） | 阿里云 el9 |
| `--compose` | 顺带装 compose 插件 | 不装 |
| `--no-start` | 只装不启动 | 启动 |
| `--dry-run` | 只打印命令，不做任何修改 | 关闭 |
| `--skip-verify` | 装完不跑验证（无 systemd 的容器/CI） | 关闭 |
| `--uninstall` / `--purge` | 卸载 / 卸载并删数据 | 关闭 |

```bash
#
# 常用组合：内网自建源 + 自定义数据盘 + 装 compose
./install-docker.sh --repo-base https://mirrors.corp.local/docker-ce/linux/centos/9/x86_64/stable/ \
                    --data-root /data/docker --compose

# 不接本地代理，改用公网加速站（mirror-url 填 none 表示不写 registry-mirrors）
./install-docker.sh --mirror-url none

# 指定版本装二进制（静态包路径，避免 yum 源）
./install-docker.sh --mode binary --version 29.10.1
```

## 三、准备离线包

### 3.1 推荐：rpm 包（同版本同架构）

在**和离线机同版本同架构**的联网机器上：

```bash
#
# 1. 装 dnf 的 download 插件
dnf -y install dnf-plugins-core

# 2. 建目录并进入
mkdir -p /tmp/docker-offline && cd /tmp/docker-offline

# 3. 下载整套包与全部依赖（--resolve 解依赖，--alldeps 连已装的也带上）
dnf download --resolve --alldeps --destdir /tmp/docker-offline \
  docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 4. 打包，方便拷到离线机
tar czf docker-offline-29.10.1.tar.gz -C /tmp/docker-offline .
```

实测 size：**171 个 rpm / 178 MB**。

复制到离线机后：

```bash
#
# 1. 解到固定目录
mkdir -p /opt/docker-offline
tar xzf docker-offline-29.10.1.tar.gz -C /opt/docker-offline

# 2. 用离线模式安装（禁用所有远端源，只吃本地 rpm）
./install-docker.sh --mode offline --pkg-dir /opt/docker-offline
```

### 3.2 便携：静态包（跨版本更稳）

```bash
#
# 1. 下载官方静态包（约 75 MB，单文件）
curl -fL -O https://download.docker.com/linux/static/stable/x86_64/docker-29.10.1.tgz

# 2. 校验（官方目录里有同名 .sha256）
sha256sum docker-29.10.1.tgz

# 3. 放到离线目录，交给脚本处理（自动识别 tgz 走二进制分支）
mkdir -p /opt/docker-offline-bin && cp docker-29.10.1.tgz /opt/docker-offline-bin/
./install-docker.sh --mode offline --pkg-dir /opt/docker-offline-bin
```

## 四、脚本干了什么

| 阶段 | repo 模式 | binary / offline 静态包 |
| --- | --- | --- |
| 依赖 | 写 `/etc/yum.repos.d/docker-ce.repo` | 无需系统包 |
| 安装 | `dnf install docker-ce cli containerd.io buildx [compose]` | 解压 `docker/` 到 `/usr/local/bin` |
| 服务 | 用包自带 unit | 生成 `containerd.service` + `docker.service` |
| 配置 | 合并写 `daemon.json`（保留原有键，先备份） | 同左 |
| 验证 | `docker version/info` + hello-world | 同左（离线自动跳过拉镜像） |

`daemon.json` 合并逻辑用 python3 做，保留原有键值，只覆盖 `registry-mirrors` / `insecure-registries` / `data-root`，其余按需补默认值（overlay2、日志 100m×3、live-restore、cgroupfs、并发下载 12）。

## 五、实测记录

在 192.168.7.130 上用 `--network none` 的容器做真断网验证：

| 用例 | 结果 |
| --- | --- |
| rpm 离线包（openeuler 24.03-lts-sp3 容器） | 171 个 rpm 全装，`docker-ce-29.10.1` / `containerd.io-2.4.2` / `compose 5.8.1` 就位，`docker --version` 正常，`daemon.json` 正确生成 |
| 静态包离线（同一容器，76 MB tgz） | 8 个二进制落到 `/usr/local/bin`，两个 unit 写盘，`docker --version` 29.10.1 |
| 三种模式 `--dry-run` | 命令逐条打印，无任何写操作 |
| `--uninstall --dry-run` | 正确识别安装方式（rpm / binary 分支） |

想自己复跑这套验证：

```bash
#
# 1. 准备一个同版本的干净容器，并断网（--network none）
docker run --rm --network none \
  -v /root/scripts:/s:ro -v /tmp/docker-offline:/pkg:ro \
  openeuler/openeuler:24.03-lts-sp3 \
  bash -c 'bash /s/install-docker.sh --mode offline --pkg-dir /pkg --no-start --mirror-url none --skip-verify'

# 2. 看结果：四个包是否装上、docker 版本是否可用
docker run --rm -v /root/scripts:/s:ro -v /root/scripts:/pkg:ro openeuler/openeuler:24.03-lts-sp3 \
  bash -c 'rpm -q docker-ce containerd.io; docker --version'
```

## 六、踩过的坑

- **离线 rpm 必须同 OS 版本**。用 LTS-SP3 的包在 24.03-LTS 上装，dnf 会报 `would result in removing protected packages: python3-dnf`，因为要连带降级基础包。跨版本请改用静态包。
- **阿里云静态镜像版本滞后**，目前只到 `docker-29.7.2`，要 29.10.1 得走 `download.docker.com`（偶尔 reset，脚本 `--retry 5 --retry-all-errors` 兜）。
- **离线 rpm 要加 `--nogpgcheck`**，否则缺 Docker 官方 GPG key 会直接失败（脚本里已内置）。
- **最小化/容器环境没有 systemd、groupadd、find**，脚本对这三处都做了降级：跳过服务操作、跳过建组、用 glob 代替 `find`。真机不受影响。
- **已装 docker 的机器直接跑会覆盖**，脚本只给 5 秒提示，不阻止——批量重装前先 `--dry-run` 看一遍。

## 七、脚本源码（完整内容）

下面就是 `install-docker.sh` 的全部内容，可直接复制保存为文件（记得 `chmod +x`）。注释以 `#` 开头，说明每一步在做什么。

```bash
#!/usr/bin/env bash
# =============================================================================
# install-docker.sh —— Docker 一键部署脚本（在线 / 二进制 / 完全离线）
#
# 适用：openEuler 24.03、Kylin V10、CentOS 7/Rocky 8+、Anolis 8（systemd + dnf/yum）
# 用法：./install-docker.sh --help
#
# 三种模式
#   repo     在线：写 docker-ce 源（默认阿里云 el9），dnf 安装
#   binary   在线：下载官方静态包，解压到 /usr/local/bin，手写 systemd 单元
#   offline  离线：从 --pkg-dir 取本地 rpm 或静态 tgz，全程不联网
#
# 示例
#   ./install-docker.sh                                  # 在线 repo 装，默认加速 127.0.0.1:5100
#   ./install-docker.sh --mode binary --version 29.10.1  # 静态包安装
#   ./install-docker.sh --mode offline --pkg-dir /opt/docker-offline
#   ./install-docker.sh --mirror-url none --data-root /data/docker --compose
#   ./install-docker.sh --dry-run                        # 只打印，不执行
#   ./install-docker.sh --uninstall [--purge]
# =============================================================================
set -Eeuo pipefail

VERSION_DEFAULT="29.10.1"
REPO_BASE_DEFAULT="https://mirrors.aliyun.com/docker-ce/linux/centos/9/x86_64/stable/"
STATIC_BASE_DEFAULT="https://download.docker.com/linux/static/stable"
STATIC_FALLBACK="https://mirrors.aliyun.com/docker-ce/linux/static/stable"
MIRROR_DEFAULT="http://127.0.0.1:5100"

MODE="repo"
PKG_DIR=""
VER="$VERSION_DEFAULT"
MIRROR_URL="$MIRROR_DEFAULT"
DATA_ROOT="/var/lib/docker"
REPO_BASE="$REPO_BASE_DEFAULT"
STATIC_BASE="$STATIC_BASE_DEFAULT"
WITH_COMPOSE=0
DO_START=1
DRY=0
DO_UNINSTALL=0
PURGE=0
SKIP_VERIFY=0

C_R=$'\033[31m'; C_G=$'\033[32m'; C_Y=$'\033[33m'; C_B=$'\033[36m'; C_0=$'\033[0m'
log()  { printf '%s[%s]%s %s\n' "$C_G" "$(date +%H:%M:%S)" "$C_0" "$*"; }
warn() { printf '%s[警告]%s %s\n' "$C_Y" "$C_0" "$*" >&2; }
die()  { printf '%s[错误]%s %s\n' "$C_R" "$C_0" "$*" >&2; exit 1; }
step() { printf '\n%s==> %s%s\n' "$C_B" "$*" "$C_0"; }

usage() {
  cat <<'EOF'
install-docker.sh —— Docker 一键部署脚本（在线 / 二进制 / 完全离线）

用法：./install-docker.sh [选项]

模式
  --mode repo        在线：写 docker-ce 源（默认阿里云 el9）并 dnf 安装（默认）
  --mode binary      在线：下载官方静态包解压到 /usr/local/bin，手写 systemd 单元
  --mode offline     离线：从 --pkg-dir 取本地 rpm 或静态 tgz，全程不联网

选项
  --pkg-dir DIR      离线包目录：含 docker-*.tgz，或一堆 *.rpm
  --version VER      版本号（binary/offline 用，默认 29.10.1）
  --mirror-url URL   registry-mirrors，默认 http://127.0.0.1:5100；填 none 不写
  --data-root DIR    数据目录，默认 /var/lib/docker
  --repo-base URL    自定义 dnf 源基址（内网镜像站用）
  --compose          额外安装 compose 插件
  --no-start         只安装，不启动服务
  --dry-run          只打印将要执行的命令，不做任何修改
  --skip-verify      装完不跑验证（容器/CI 里没有 systemd 时用）
  --uninstall        卸载（先探测当初怎么装的）
  --purge            卸载时连数据目录一起删（数据会没）
  -h, --help         本帮助
EOF
}

# ------------------------------- 参数解析 ------------------------------------
while [ $# -gt 0 ]; do
  case "$1" in
    --mode)       MODE="${2:?--mode 需要参数}"; shift 2 ;;
    --pkg-dir)    PKG_DIR="${2:?--pkg-dir 需要参数}"; shift 2 ;;
    --version)    VER="${2:?--version 需要参数}"; shift 2 ;;
    --mirror-url) MIRROR_URL="${2:?--mirror-url 需要参数}"; shift 2 ;;
    --data-root)  DATA_ROOT="${2:?--data-root 需要参数}"; shift 2 ;;
    --repo-base)  REPO_BASE="${2:?--repo-base 需要参数}"; shift 2 ;;
    --compose)    WITH_COMPOSE=1; shift ;;
    --no-start)   DO_START=0; shift ;;
    --dry-run)    DRY=1; shift ;;
    --skip-verify) SKIP_VERIFY=1; shift ;;
    --uninstall)  DO_UNINSTALL=1; shift ;;
    --purge)      PURGE=1; shift ;;
    -h|--help)    usage; exit 0 ;;
    *)            die "未知参数：$1（--help 看用法）" ;;
  esac
done

case "$MODE" in repo|binary|offline) ;; *) die "--mode 只能是 repo / binary / offline" ;; esac
[ "$MODE" = offline ] && [ -z "$PKG_DIR" ] && die "offline 模式必须给 --pkg-dir"

# ------------------------------- 基础环境 ------------------------------------
run() {
  if [ "$DRY" = 1 ]; then printf '  %s[dry-run]%s %s\n' "$C_Y" "$C_0" "$*"; return 0; fi
  "$@"
}
run_sh() {
  if [ "$DRY" = 1 ]; then printf '  %s[dry-run]%s %s\n' "$C_Y" "$C_0" "$*"; return 0; fi
  bash -c "$*"
}

need_root() { [ "$(id -u)" -eq 0 ] || die "请用 root 运行（sudo -i 或 sudo $0 ...）"; }

# 没有 systemd 时（容器/CI）只跳过服务操作，不中断
SC=1
svc() {
  if [ "$SC" = 1 ]; then run systemctl "$@"
  else warn "没有 systemctl，跳过：systemctl $*"; fi
}

detect_env() {
  ARCH_RAW="$(uname -m)"
  case "$ARCH_RAW" in
    x86_64|amd64) ARCH_STATIC="x86_64"; ARCH_RPM="x86_64"; GOARCH="amd64" ;;
    aarch64|arm64) ARCH_STATIC="aarch64"; ARCH_RPM="aarch64"; GOARCH="arm64" ;;
    *) die "不支持的架构：$ARCH_RAW" ;;
  esac
  PKG_MGR=""
  command -v dnf >/dev/null 2>&1 && PKG_MGR="dnf"
  [ -z "$PKG_MGR" ] && command -v yum >/dev/null 2>&1 && PKG_MGR="yum"
  [ "$MODE" != offline ] && [ -z "$PKG_MGR" ] && die "找不到 dnf/yum"
  command -v systemctl >/dev/null 2>&1 || { SC=0; warn "没有 systemctl，脚本按容器环境继续（服务不会自动启动）"; }
  log "系统：$(. /etc/os-release 2>/dev/null && echo "$PRETTY_NAME")  架构：$ARCH_RAW  包管理：${PKG_MGR:-无}"
}

installed_kind() {
  if [ -x /usr/bin/dockerd ]; then echo rpm; return; fi
  if [ -x /usr/local/bin/dockerd ]; then echo binary; return; fi
  echo none
}

# ------------------------------- 写 daemon.json -------------------------------
write_daemon_json() {
  step "写入 /etc/docker/daemon.json"
  run mkdir -p /etc/docker
  if [ -f /etc/docker/daemon.json ] && [ "$DRY" = 0 ]; then
    cp -a /etc/docker/daemon.json "/etc/docker/daemon.json.bak.$(date +%Y%m%d%H%M%S)"
    log "已备份原 daemon.json"
  fi
  if [ "$DRY" = 1 ]; then
    printf '  %s[dry-run]%s 合并写入 mirror=%s data-root=%s\n' "$C_Y" "$C_0" "$MIRROR_URL" "$DATA_ROOT"
    return 0
  fi
  command -v python3 >/dev/null 2>&1 || die "缺少 python3，无法安全合并 daemon.json（dnf -y install python3）"
  DK_MIRROR="$MIRROR_URL" DK_DATA="$DATA_ROOT" python3 - <<'PY'
import json, os
p = "/etc/docker/daemon.json"
cfg = {}
if os.path.exists(p):
    try:
        cfg = json.load(open(p, encoding="utf-8"))
    except Exception:
        cfg = {}
mirror = os.environ.get("DK_MIRROR", "").strip()
if mirror and mirror.lower() != "none":
    cfg["registry-mirrors"] = [mirror]
    cfg["insecure-registries"] = [mirror.replace("http://", "").replace("https://", "")]
cfg.setdefault("storage-driver", "overlay2")
if os.environ.get("DK_DATA"):
    cfg["data-root"] = os.environ["DK_DATA"]
cfg.setdefault("log-driver", "json-file")
cfg.setdefault("log-opts", {"max-size": "100m", "max-file": "3"})
cfg.setdefault("live-restore", True)
cfg.setdefault("default-ulimits", {"nofile": {"Name": "nofile", "Hard": 65535, "Soft": 65535}})
cfg.setdefault("max-concurrent-downloads", 12)
cfg.setdefault("max-concurrent-uploads", 5)
cfg.setdefault("exec-opts", ["native.cgroupdriver=cgroupfs"])
json.dump(cfg, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("  daemon.json 已写入")
PY
  python3 -m json.tool /etc/docker/daemon.json >/dev/null || die "daemon.json 校验失败"
}

# ------------------------------- 模式一：repo --------------------------------
install_repo() {
  step "在线安装（docker-ce 源）"
  local repo_file=/etc/yum.repos.d/docker-ce.repo
  if [ -f "$repo_file" ] && grep -q 'docker-ce-stable' "$repo_file"; then
    log "已存在 docker-ce 源，沿用"
  else
    if [ "$DRY" = 0 ]; then
      cat >"$repo_file" <<EOF
[docker-ce-stable]
name=Docker CE Stable
baseurl=${REPO_BASE}
enabled=1
gpgcheck=1
gpgkey=https://mirrors.aliyun.com/docker-ce/linux/centos/gpg
EOF
      log "已写入 $repo_file"
    else
      run_sh "写 $repo_file（baseurl=$REPO_BASE）"
    fi
  fi
  run "$PKG_MGR" clean all || true
  run "$PKG_MGR" -y makecache
  local pkgs="docker-ce docker-ce-cli containerd.io docker-buildx-plugin"
  [ "$WITH_COMPOSE" = 1 ] && pkgs="$pkgs docker-compose-plugin"
  run "$PKG_MGR" -y install $pkgs
  write_daemon_json
  if [ "$DO_START" = 1 ]; then svc enable --now docker; fi
}

# --------------------------- systemd 单元（二进制） --------------------------
write_units() {
  step "写入 systemd 单元"
  run mkdir -p /etc/systemd/system
  if [ ! -f /etc/systemd/system/containerd.service ]; then
    if [ "$DRY" = 0 ]; then
      cat >/etc/systemd/system/containerd.service <<'EOF'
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
EOF
    else
      run_sh "写 /etc/systemd/system/containerd.service"
    fi
  else
    log "containerd.service 已存在，跳过"
  fi

  if [ ! -f /etc/systemd/system/docker.service ]; then
    if [ "$DRY" = 0 ]; then
      cat >/etc/systemd/system/docker.service <<'EOF'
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
EOF
    else
      run_sh "写 /etc/systemd/system/docker.service"
    fi
  else
    log "docker.service 已存在，跳过"
  fi
  svc daemon-reload
}

# ------------------------- 模式二：二进制静态包 -------------------------------
install_binary() {
  step "二进制静态包安装（docker-${VER}）"
  local tgz="docker-${VER}.tgz" tmp
  tmp="$(mktemp -d /tmp/docker-install.XXXXXX)"

  local got=""
  if [ -n "$PKG_DIR" ] && [ -f "$PKG_DIR/$tgz" ]; then
    got="$PKG_DIR/$tgz"; log "使用本地包：$got"
  else
    local url="${STATIC_BASE}/${ARCH_STATIC}/${tgz}"
    log "下载 $url"
    if ! run curl -fL --retry 5 --retry-all-errors --connect-timeout 10 -o "$tmp/$tgz" "$url" 2>/dev/null; then
      warn "官方源失败，改用阿里云静态镜像（该镜像版本滞后，可能没有 ${VER}）"
      run curl -fL --retry 3 --retry-all-errors --connect-timeout 10 -o "$tmp/$tgz" "${STATIC_FALLBACK}/${ARCH_STATIC}/${tgz}" \
        || die "静态包下载失败：$tgz 在两个源都取不到。阿里云镜像只到 29.7.x，可换 --version 29.7.2，或在能联网的机器上下好再用 --pkg-dir 离线安装"
    fi
    got="$tmp/$tgz"
  fi

  if [ -f "${got}.sha256" ]; then
    ( cd "$(dirname "$got")" && sha256sum -c "$(basename "$got").sha256" ) || die "sha256 校验失败"
    log "sha256 校验通过"
  fi

  run tar -C "$tmp" -xzf "$got"
  if [ "$DRY" = 0 ] && [ ! -d "$tmp/docker" ]; then die "包里没有 docker/ 目录，包损坏？"; fi
  run install -m 0755 "$tmp"/docker/* /usr/local/bin/
  if command -v groupadd >/dev/null 2>&1; then
    run_sh "getent group docker >/dev/null 2>&1 || groupadd docker"
  else
    warn "系统里没有 groupadd，跳过 docker 组创建（不影响 root 使用）"
  fi

  write_units
  write_daemon_json
  if [ "$WITH_COMPOSE" = 1 ]; then
    step "安装 compose 插件"
    run mkdir -p /usr/local/lib/docker/cli-plugins
    if [ "$DRY" = 0 ]; then
      curl -fL --retry 3 -o /usr/local/lib/docker/cli-plugins/docker-compose \
        "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-${ARCH_STATIC}" \
        || warn "compose 下载失败，可稍后手动放进 /usr/local/lib/docker/cli-plugins/"
      chmod +x /usr/local/lib/docker/cli-plugins/docker-compose 2>/dev/null || true
    else
      run_sh "下载 docker-compose 到 /usr/local/lib/docker/cli-plugins 并 chmod +x"
    fi
  fi
  if [ "$DO_START" = 1 ]; then
    svc enable --now containerd
    svc enable --now docker
  fi
  if [ "$DRY" = 0 ]; then rm -rf "$tmp"; fi
}

# ------------------------------ 模式三：离线 ---------------------------------
install_offline() {
  step "离线安装（$PKG_DIR）"
  [ -d "$PKG_DIR" ] || die "目录不存在：$PKG_DIR"
  local tgz
  tgz="$(ls -1 "$PKG_DIR"/docker-*.tgz 2>/dev/null | sort -V | tail -1 || true)"
  if [ -n "$tgz" ]; then
    log "发现静态包 $(basename "$tgz")，走二进制安装"
    VER="$(basename "$tgz" .tgz | sed 's/^docker-//')"
    install_binary
    return 0
  fi

  shopt -s nullglob
  local rpms=("$PKG_DIR"/*.rpm)
  shopt -u nullglob
  [ "${#rpms[@]}" -gt 0 ] || die "$PKG_DIR 里既没有 docker-*.tgz，也没有 *.rpm"

  log "发现 ${#rpms[@]} 个 rpm，直接用本地文件安装（禁用所有远端源）"
  run "$PKG_MGR" -y --disablerepo='*' --nogpgcheck install "${rpms[@]}"
  write_daemon_json
  if [ "$DO_START" = 1 ]; then svc enable --now docker; fi
}

# -------------------------------- 验证 --------------------------------------
verify() {
  step "验证"
  if [ "$DRY" = 1 ]; then
    printf '  %s[dry-run]%s docker version / docker info / 容器自检\n' "$C_Y" "$C_0"; return 0
  fi
  sleep 2
  docker version --format '  客户端 {{.Client.Version}}  服务端 {{.Server.Version}}' || die "docker 命令不可用"
  docker info 2>/dev/null | grep -E 'Storage Driver|Cgroup Driver|Docker Root Dir|Registry Mirrors' -A1 | sed 's/^/  /' || true
  local net_ok=1
  if [ "$MODE" = offline ]; then
    net_ok=0
    warn "离线模式：跳过 hello-world 拉取（镜像不在本地，属正常）"
  fi
  if [ "$net_ok" = 1 ]; then
    if docker run --rm hello-world >/dev/null 2>&1; then log "hello-world 运行正常"
    else warn "hello-world 未通过（镜像源不通时属正常，docker 本身可能没问题）"; fi
  fi
  log "完成。常用：systemctl status docker / journalctl -u docker -n 50"
}

# ------------------------------- 卸载 ---------------------------------------
do_uninstall() {
  step "卸载"
  local kind; kind="$(installed_kind)"
  log "检测到安装方式：$kind"
  svc disable --now docker 2>/dev/null || true
  case "$kind" in
    rpm)
      run "$PKG_MGR" -y remove docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin || true ;;
    binary)
      svc disable --now containerd 2>/dev/null || true
      run rm -f /etc/systemd/system/docker.service /etc/systemd/system/containerd.service
      svc daemon-reload || true
      run rm -f /usr/local/bin/dockerd /usr/local/bin/docker /usr/local/bin/containerd \
                /usr/local/bin/containerd-shim-runc-v2 /usr/local/bin/ctr /usr/local/bin/runc \
                /usr/local/bin/docker-proxy /usr/local/bin/docker-init ;;
    *) warn "没检测到 docker" ;;
  esac
  run rm -rf /etc/docker
  if [ "$PURGE" = 1 ]; then
    warn "删除数据目录 $DATA_ROOT 与 /var/lib/containerd（不可恢复）"
    run rm -rf "$DATA_ROOT" /var/lib/containerd
  else
    log "保留数据目录 $DATA_ROOT（要一起删加 --purge）"
  fi
  log "卸载完成"
}

# -------------------------------- 主流程 ------------------------------------
main() {
  need_root
  detect_env
  [ "$DO_UNINSTALL" = 1 ] && { do_uninstall; return; }

  local kind; kind="$(installed_kind)"
  if [ "$kind" != none ]; then
    warn "本机已安装 docker（方式：$kind，版本：$(dockerd --version 2>/dev/null | awk '{print $3}' | tr -d ',')）"
    warn "继续会覆盖安装。按 Ctrl+C 取消，或 5 秒后继续……"
    [ "$DRY" = 0 ] && sleep 5
  fi

  case "$MODE" in
    repo)    install_repo ;;
    binary)  install_binary ;;
    offline) install_offline ;;
  esac

  if [ "$SKIP_VERIFY" = 1 ]; then
    log "已跳过验证（--skip-verify）"
    return 0
  fi
  verify
}

main "$@"
```

## 八、脚本位置

| 位置 | 用途 |
| --- | --- |
| `/srv/mkdocs/repo/deploy/install-docker.sh` | 仓库内正本，随代码一起版本化 |
| `/root/scripts/install-docker.sh` | 192.168.7.130 上的现成可用副本 |
| 本站下载：[install-docker.sh](./install-docker.sh) | 直接右键另存 |

```bash
#
# 从仓库正本复制一份到当前目录并赋予执行权限
cp /srv/mkdocs/repo/deploy/install-docker.sh .
chmod +x install-docker.sh

# 校验语法（不改任何系统状态）
bash -n install-docker.sh && echo SYNTAX_OK
```
