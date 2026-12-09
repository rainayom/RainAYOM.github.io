---
tags:
  - docker
  - 离线部署
  - 脚本
  - openEuler
  - 运维手册
---

# Docker 部署脚本：在线 / 二进制 / 离线一键安装

把手册里的三种装法（dnf 源、静态包、源码）压成一个可执行脚本 `install-docker.sh`：一条命令装完，自动写 `daemon.json`（默认接本机 5100 加速）、自动建 systemd 单元、自动验证。支持完全断网的机器。

原理与手工步骤见 [Docker 部署与运维手册](./Docker部署与运维手册.md)，本文只讲脚本怎么用、怎么准备离线包、踩过哪些坑。

## 一、快速上手

| 场景 | 命令 |
| --- | --- |
| 能上网的 openEuler / RHEL 系 | `./install-docker.sh` |
| 能上网，但不想加 yum 源 | `./install-docker.sh --mode binary` |
| 完全断网，带了 rpm 包 | `./install-docker.sh --mode offline --pkg-dir /opt/docker-offline` |
| 完全断网，带了静态包 | `./install-docker.sh --mode offline --pkg-dir /opt/docker-offline` |
| 先看它要干什么，不动手 | `./install-docker.sh --dry-run` |
| 卸掉 | `./install-docker.sh --uninstall`（加 `--purge` 连数据一起删） |

脚本自带 root 检查、架构识别（x86_64 / aarch64）、幂等判断：已装过会提示当前版本并给 5 秒反悔时间。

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

## 三、准备离线包

### 3.1 推荐：rpm 包（同版本同架构）

在**和离线机同版本同架构**的联网机器上：

```bash
dnf -y install dnf-plugins-core
mkdir -p /tmp/docker-offline && cd /tmp/docker-offline
dnf download --resolve --alldeps --destdir /tmp/docker-offline \
  docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
tar czf docker-offline-29.10.1.tar.gz -C /tmp/docker-offline .
```

实测 size：**171 个 rpm / 178 MB**。

复制到离线机后：

```bash
mkdir -p /opt/docker-offline
tar xzf docker-offline-29.10.1.tar.gz -C /opt/docker-offline
./install-docker.sh --mode offline --pkg-dir /opt/docker-offline
```

### 3.2 便携：静态包（跨版本更稳）

```bash
curl -fL -O https://download.docker.com/linux/static/stable/x86_64/docker-29.10.1.tgz
```

约 75 MB，单文件，不依赖 glibc 之外的系统包版本，拷过去直接 `--mode offline --pkg-dir <目录>` 即可。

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

## 六、踩过的坑

- **离线 rpm 必须同 OS 版本**。用 LTS-SP3 的包在 24.03-LTS 上装，dnf 会报 `would result in removing protected packages: python3-dnf`，因为要连带降级基础包。跨版本请改用静态包。
- **阿里云静态镜像版本滞后**，目前只到 `docker-29.7.2`，要 29.10.1 得走 `download.docker.com`（偶尔 reset，脚本 `--retry 5 --retry-all-errors` 兜）。
- **离线 rpm 要加 `--nogpgcheck`**，否则缺 Docker 官方 GPG key 会直接失败。
- **最小化/容器环境没有 systemd、groupadd、find**，脚本对这三处都做了降级：跳过服务操作、跳过建组、用 glob 代替 `find`。真机不受影响。
- **已装 docker 的机器直接跑会覆盖**，脚本只给 5 秒提示，不阻止——批量重装前先 `--dry-run` 看一遍。

## 七、脚本位置

| 位置 | 用途 |
| --- | --- |
| `/srv/mkdocs/repo/deploy/install-docker.sh` | 仓库内正本，随代码一起版本化 |
| `/root/scripts/install-docker.sh` | 192.168.7.130 上的现成可用副本 |
| 本站下载：[install-docker.sh](./install-docker.sh) | 直接右键另存 |

用法速查：

```bash
chmod +x install-docker.sh
./install-docker.sh --help
```