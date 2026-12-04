---
tags:
  - kylin
  - v10
  - jf2152
---

# 第28课 Docker平台安装部署

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 官方源安装 → 加速器 → 验证 → 二进制方式 → 排错（第 28 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件7《实战Docker企业虚拟化技术》

## 一、安装篇：麒麟 V10 用 docker-ce 官方源（推荐）

```bash
# 1) 卸载旧版（有的发行版自带 podman/docker 冲突包）
dnf remove -y docker docker-client podman runc 2>/dev/null

# 2) 装依赖与官方源（麒麟 V10 属 el8 系，Docker 仓走 centos 路径）
dnf install -y yum-utils
yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
# 国内连不上就换阿里镜像源：
# yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo

# 3) 安装（当前稳定版 Docker Engine 29.x；24+ 命令语法完全一致）
dnf install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 4) 启动+自启
systemctl enable --now docker
```

## 二、部署篇：镜像加速器（国内必配）

```bash
mkdir -p /etc/docker
cat > /etc/docker/daemon.json <<'EOF'
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://dockerproxy.net"
  ],
  "insecure-registries": ["192.168.7.50:5000"]
}
EOF
systemctl daemon-reload && systemctl restart docker
# registry-mirrors：拉镜像走加速站；insecure-registries：私有仓库走HTTP（第33课用）
```

```bash
# 5) 验证
docker version            # Client/Server 都要出现版本号
docker info               # 看 Registry Mirrors 是否生效
docker run hello-world    # 能打出 Hello from Docker! = 全链路通
```

## 三、使用篇：二进制部署（无网/受限环境）

```bash
wget https://download.docker.com/linux/static/stable/x86_64/docker-29.x.tgz
tar xzf docker-29.x.tgz
cp docker/* /usr/bin/
# 手写 systemd 单元或 nohup 启动 dockerd；适合不能配 yum 源的机房
```

## 四、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| hello-world 拉取超时 | 默认连 Docker Hub 被墙 | 配 registry-mirrors 后 restart |
| docker: command not found | 只装了 CLI 或没装全 | docker-ce + docker-ce-cli 都装 |
| Cannot connect to the daemon | dockerd 没起 | systemctl status docker；journalctl -u docker |
| 与 podman 冲突报错 | 同机装了 podman 拦端口/套接字 | dnf remove podman 后重装 docker |

## 五、选型篇：发行版与版本策略（动手前先搞清楚装什么）

“装 Docker”其实装的是一套软件组合，别只盯着一个包名。先看版本线，再看你手上的 Linux 是哪一族，选对装法。

| 版本线 | 全称 | 谁在用 | 说明 |
| --- | --- | --- | --- |
| CE（docker-ce） | 社区版 Engine | 绝大多数公司与教学 | 免费，按年.月发版（如 29.x），本课程用它 |
| EE | 企业版 | 有商业支持需求的大企业 | 付费支持，社区教学环境用不到 |
| Docker Desktop | Windows/Mac 桌面版 | 开发人员本机 | 带图形界面，底层仍是 Linux 虚拟机跑容器 |

- dnf install docker-ce 一条命令实际装进来：docker-ce（引擎 daemon）+ docker-ce-cli（命令行客户端）+ containerd.io（容器运行时）+ buildx/compose 两个插件，四五个包是一套，别拆开只装一半。

```bash
# 查看软件源里有哪些版本可选（排错或锁版本时用）
dnf list docker-ce --showduplicates | sort -r | head -10
# 输出形如：docker-ce.x86_64  3:29.x.x-1.el8  docker-ce-stable
# 指定版本安装：
dnf install -y docker-ce-29.x.x docker-ce-cli-29.x.x
```

- 发行版对号入座：麒麟 V10/麒麟 V10 系用 dnf + docker-ce 的 麒麟 V10 源（第 1~4 节的做法）；Ubuntu/Debian 系用 apt（下一节）；纯内网机器用离线 rpm 或二进制（再下一节）。

## 六、实装篇：Ubuntu/Debian 用 apt 安装（逐步解释）

Ubuntu 服务器在公司里也很常见，apt 装法步骤多一点，但每一步都知道为什么，就不慌。

```bash
# 1) 卸载可能冲突的旧包
apt remove -y docker docker-engine docker.io containerd runc 2>/dev/null

# 2) 装基础工具，准备 apt 的 https 源支持
apt update
apt install -y ca-certificates curl gnupg

# 3) 导入 Docker 官方 GPG 密钥（apt 靠它验包裹有没有被篡改）
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc

# 4) 添加 docker 仓库（国内把域名换成 mirrors.aliyun.com 即可）
echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/docker.asc] \
  https://download.docker.com/linux/ubuntu noble stable" > /etc/apt/sources.list.d/docker.list

# 5) 刷新索引并安装四件套
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
```

- noble 是 Ubuntu 24.04 的代号，按你的系统换成 jammy(22.04)/focal(20.04)；代号错了 apt update 会报 404。

## 七、实战篇：离线 rpm 安装（无外网机房必备）

生产机房经常与外网隔离，yum/apt 源全不通。两种离线方案：rpm 包安装（保留 systemd 服务，推荐）和第 3 节的二进制 tgz（最通用但要手写服务）。

```bash
# ① 在有网的同版本机器上把主包和全部依赖拉下来
mkdir docker-pkgs && cd docker-pkgs
dnf download --resolve --alldeps docker-ce docker-ce-cli containerd.io
# ② 整个目录拷到内网机器（U盘/scp 都行）
scp -r docker-pkgs root@192.168.7.50:/root/

# ③ 内网机器上本地安装（--alldeps 拉齐了依赖，直接一把装）
cd /root/docker-pkgs
dnf install -y ./*.rpm
systemctl enable --now docker && docker version
```

| 离线方式 | 优点 | 缺点 | 适用 |
| --- | --- | --- | --- |
| rpm 包离线装 | 自带 systemd 服务/开机自启，与在线装无差别 | 要下载依赖，包较多 | 生产内网首选 |
| 二进制 tgz | 一个压缩包走天下，不挑发行版 | 要手写 systemd 单元，升级靠重解压 | 极端受限环境 |

## 八、进阶篇：daemon.json 全参数精讲

/etc/docker/daemon.json 是 dockerd 的配置文件（JSON 格式），加速器、私仓白名单、日志限制、数据目录全在这里配。改完必须 systemctl restart docker 才生效。逐个认识最常用的参数：

| 参数 | 作用 | 示例值 |
| --- | --- | --- |
| registry-mirrors | 拉镜像的加速站列表，按顺序尝试 | https://docker.m.daocloud.io |
| insecure-registries | 允许走 HTTP/自签证书的私仓地址 | 192.168.7.50:5000 |
| data-root | 镜像和容器数据存放目录（默认 /var/lib/docker） | /data/docker |
| log-driver / log-opts | 容器日志驱动与大小限制 | json-file / max-size=50m |
| live-restore | dockerd 重启时保持容器运行 | true |
| bip | 自定义 docker0 网桥网段（防与公司网段冲突） | 172.17.0.1/16 |
| dns | 容器默认使用的 DNS | 223.5.5.5 |
| max-concurrent-downloads | 同时下载层数，提速拉镜像 | 10 |

#### registry-mirrors：加速器为什么能加速

- 原理：docker pull 默认连 Docker Hub（国外）。配了 mirrors 后，daemon 先去加速站要镜像，加速站没有才回源。配多个就是“逐个试”，第一个拉不到自动换下一个。

```bash
# 配置后验证：docker info 输出里必须能看到 Registry Mirrors 一节
docker info 2>/dev/null | grep -A3 "Registry Mirrors"
# 没看到 = 配置文件写坏了（JSON 逗号/引号错误）或没 restart
```

#### insecure-registries：私仓报 x509 的解药

- docker 对所有仓库默认强制 HTTPS。你自建的私有仓库（第 33 课 Harbor、第 30 课 registry）如果走 HTTP，docker 就报 x509 证书错误。把仓库地址写进 insecure-registries 白名单，就是对它“网开一面”。

- 注意写法：带端口就写全 192.168.7.50:5000，不带端口就是 443/80；客户端和服务端机器都要配（每台要 push/pull 的机器都在白名单里）。

#### live-restore：生产环境建议开启

- 开了它，dockerd 重启/升级时正在跑的容器照常运行。底层就是第 27 课讲的架构：容器进程的爹是 containerd-shim，不是 dockerd。

#### 两套拿来即用的组合模板

```bash
# 模板一：教学/实验机（够用就好）
{
  "registry-mirrors": ["https://docker.m.daocloud.io"],
  "insecure-registries": ["192.168.7.50:5000"],
  "log-driver": "json-file",
  "log-opts": { "max-size": "20m", "max-file": "2" }
}

# 模板二：生产服务器（数据盘+防重启抖动+日志收紧）
{
  "data-root": "/data/docker",
  "live-restore": true,
  "log-driver": "json-file",
  "log-opts": { "max-size": "50m", "max-file": "3" },
  "max-concurrent-downloads": 10,
  "registry-mirrors": ["https://docker.m.daocloud.io"]
}
# 记住三连：写完 -> python3 -m json.tool 校验 -> systemctl restart docker
```

## 九、运维篇：systemd 管理 Docker（日常命令）

```bash
systemctl start docker        # 启动
systemctl stop docker         # 停止（容器也会停）
systemctl restart docker      # 重启（改 daemon.json 后用）
systemctl status docker       # 看状态：active (running) 才正常
systemctl enable docker       # 开机自启
systemctl enable --now docker # 自启+立刻启动，一步到位
journalctl -u docker -n 50    # 看 docker 最近 50 行日志（排错神器）
journalctl -u docker -f       # 实时滚动看日志（等价 tail -f）
```

| 你想做什么 | 命令 | 说明 |
| --- | --- | --- |
| 改完 daemon.json 生效 | systemctl restart docker | 只改 daemon.json 不需要 daemon-reload |
| 改了 systemd 单元文件 | systemctl daemon-reload 再 restart | daemon-reload 是刷新 unit 文件本身 |
| 看启动为什么失败 | journalctl -u docker --no-pager -n 50 | 报错的关键行往往在最后几行 |
| 确认开机自启已生效 | systemctl is-enabled docker | 返回 enabled 即可 |

## 十、排错篇：安装排错大全（现象→定位→解决）

#### 通用排查三板斧

```bash
# 第一斧：看服务状态，红色 failed 就是没起来
systemctl status docker
# 第二斧：看日志找具体报错（重点是最后几行）
journalctl -u docker --no-pager -n 50
# 第三斧：前台跑 dockerd 看实时报错（能直接看到崩溃原因）
dockerd --debug
```

#### daemon.json 写坏 JSON 的典型报错

```bash
# 现象：restart 后 docker 起不来，日志报 unable to configure...
# 原因：JSON 有多余逗号/少了引号——JSON 不允许注释和尾逗号！
# 用 python 快速校验 JSON 是否合法：
python3 -m json.tool /etc/docker/daemon.json
# 输出格式化内容 = 合法；报错行号 = 改哪里
```

#### 磁盘迁移实操：把 data-root 从系统盘搬到数据盘

```bash
# 场景：/var/lib/docker 把系统盘撑爆，要整体搬到 /data 盘
systemctl stop docker
mkdir -p /data/docker
rsync -aP /var/lib/docker/ /data/docker/     # 保留权限的完整拷贝
# 修改配置指向新目录
vim /etc/docker/daemon.json
#   { "data-root": "/data/docker", ... }
systemctl start docker
docker info | grep "Docker Root Dir"         # 应显示 /data/docker
docker images                                 # 镜像都在 = 迁移成功
# 观察几天没问题，再删除旧目录释放空间
```

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| dockerd 起不来，日志报 parse error | daemon.json JSON 格式错误 | python3 -m json.tool 校验后改正 |
| 启动报 overlay2/cgroup 相关错误 | 内核太老不支持 | 升级内核或换新版发行版（麒麟 V10 9 无此问题） |
| docker info 报 WARNING: bridge-nf-call-iptables | 内核参数没开 | sysctl -w net.bridge.bridge-nf-call-iptables=1 并写入 /etc/sysctl.conf |
| 系统盘被 /var/lib/docker 撑爆 | 镜像/容器堆积 | 按上节迁移 data-root；日常用 docker system df 查占用 |
| 重启机器后容器没自动起来 | 没设开机自启/容器没配 --restart | enable --now docker；run 时加 --restart always |

## 十一、进阶篇：namespace 六兄弟 / Docker vs Podman / 非root运行

### 六种 namespace：容器隔离的六扇门

| Namespace | 隔离什么 | 效果 |
| --- | --- | --- |
| PID | 进程编号 | 容器里只看到自己的 1 号进程 |
| NET | 网络栈 | 独立网卡/IP/端口，互不冲突 |
| MNT | 挂载点 | 容器有自己的文件系统视图 |
| UTS | 主机名 | 容器可以有自己的 hostname |
| IPC | 进程通信 | 信号量/共享内存互不干扰 |
| USER | 用户映射 | 容器内 root 映射为宿主普通用户（更安全） |

- 配合 cgroups 限额（第 32 课）就是容器全部秘密：namespace 负责“看不见彼此”，cgroups 负责“不许抢资源”。

### Docker vs Podman vs containerd（面试常问）

| 对比 | Docker | Podman | containerd |
| --- | --- | --- | --- |
| 架构 | 常驻守护进程 dockerd | 无守护进程（daemonless） | K8s 底层运行时 |
| root 权限 | 默认 root 运行 | 原生支持 rootless | 由 kubelet 调用 |
| 生态 | 最普及、命令标准 | RHEL 系默认，命令兼容 docker | 被 K8s 直接对接 |
| 选型 | 学习/常规业务 | 红帽系/安全要求高 | K8s 节点必备 |

### 让普通用户也能跑 docker（docker 组）

```bash
groupadd docker && usermod -aG docker zhangsan   # 加入 docker 组
# 重新登录后 docker ps 不再报 permission denied
# ⚠️ 安全提醒：docker 组≈root 等价权限（可挂载宿主根目录进容器）
# 只授权给可信运维，生产机不给开发随意加组
```

## 十二、加固篇：装完不是终点，生产上线前检查清单

实验环境 docker run 能跑就行；生产环境装完必须过一遍加固清单，每一项都对应真实事故教训：

| 检查项 | 怎么做 | 不做的后果 |
| --- | --- | --- |
| 日志限制 | daemon.json 配 log-opts max-size/max-file | 日志撑爆磁盘，整台机器卡死 |
| live-restore | daemon.json 配 true | dockerd 升级时全量容器跟着重启 |
| 数据目录 | 大容量数据盘上配 data-root | 系统盘被镜像填满，SSH 都登不上 |
| docker 组管控 | 只加可信运维，不给开发 | docker 组=root，越权风险 |
| 容器自启策略 | 关键服务 run 时加 --restart unless-stopped | 机房断电恢复后服务没人拉起 |
| 防火墙放行 | 只放行业务端口，管理端口限内网 | 2375 等端口暴露公网被植入挖矿容器 |

- 特别警告：如果开启过 dockerd 的 -H tcp://0.0.0.0:2375 远程 API 又没加 TLS 认证，等于把 root 钥匙挂在网上——历史上大量挖矿事件就是这么来的。远程管理一律走 TLS 或 SSH 隧道。

## 十三、升级与卸载（数据安全是底线）

```bash
# 升级到新版本：数据都在 data-root 里，升级引擎不动数据
dnf update -y docker-ce docker-ce-cli containerd.io
systemctl restart docker && docker version   # 确认新版本生效

# 完全卸载（先想清楚！镜像容器卷全在里面）
systemctl stop docker
dnf remove -y docker-ce docker-ce-cli containerd.io
# 卸载软件不会删数据，要彻底清理才删目录：
rm -rf /var/lib/docker          # ⚠️ 执行前确认里面没有要留的数据
```

| 动作 | 影响范围 | 备注 |
| --- | --- | --- |
| dnf update 升级 | 只换引擎程序 | 已有镜像/容器/卷保留 |
| dnf remove 卸载 | 只删程序文件 | 数据目录保留，可重装恢复 |
| rm -rf /var/lib/docker | 镜像+容器+卷全没了 | 执行前必须备份（或先 docker save 导出） |

## 十四、报错篇：安装过程报错回显逐行解读

安装报错不可怕，报错信息的最后几行就是答案。收集课堂上最常见的三类回显，照着读：

```bash
# 报错一：dnf 装的时候报 GPG 校验失败
#   GPG key ... is not installed / public key not installed
# 解读：软件源验签的公钥没导入。处理：
rpm --import https://download.docker.com/linux/centos/gpg

# 报错二：apt/apt update 报 404
#   404 Not Found ... ubuntu/dists/noble ...
# 解读：仓库地址里的发行版代号(noble)和系统对不上。处理：
lsb_release -cs                 # 查系统真实代号，替换仓库地址里的代号

# 报错三：docker 命令能敲但报 Cannot connect to the Docker daemon
# 解读：CLI 正常、daemon 没起来（服务没启动/启动失败两回事）
systemctl status docker         # inactive = 没启动；failed = 启动失败看日志
```

| 报错关键词 | 指向的问题 | 第一反应 |
| --- | --- | --- |
| GPG / public key | 软件源验签公钥缺失 | rpm --import 导入官方 gpg |
| 404 / No more mirrors | 源地址错或网络不通 | 核对代号/换镜像站/curl 测试连通 |
| Cannot connect to daemon | dockerd 没运行 | status + journalctl -u docker |
| x509: certificate | 访问了 HTTPS 校验不过的仓库 | insecure-registries 白名单 |
| permission denied ... sock | 当前用户无权访问 docker.sock | 加 docker 组后重新登录 |

## 十五、面试题篇（本课题目精讲）

- Q1 daemon.json 修改后如何生效？要 daemon-reload 吗？——systemctl restart docker 即可；daemon-reload 只在改了 systemd 单元文件（如 docker.service）时才需要，两者管的东西不同。

- Q2 registry-mirrors 和 insecure-registries 的区别？——mirrors 是拉公共镜像时优先访问的加速站（仍是 HTTPS 信任仓库）；insecure-registries 是对自建 HTTP 仓库解除证书校验的白名单，一个提速、一个放行，互不替代。

- Q3 Docker 的数据默认存在哪里？怎么迁移？——/var/lib/docker（即默认 data-root）；迁移：stop → rsync 拷走 → daemon.json 改 data-root → start → docker info 验证。

- Q4 live-restore 是什么，为什么生产要开？——dockerd 重启/升级时容器保持运行不中断；因为容器进程挂在 containerd-shim 下而非 dockerd 下，开 live-restore 可充分利用这个架构解耦能力。

- Q5 把开发加进 docker 组有什么风险？——docker 组权限约等于 root：可以 docker run -v /:/host 挂载宿主根目录进容器拿到全盘控制权。生产机上 docker 组只能给可信运维。

- Q6 离线环境装 Docker 有哪些方式？——① 同版本机器 dnf download --resolve 拉全依赖 rpm 包到内网 dnf install ./*.rpm；② 官方 static tgz 解压进 /usr/bin 手写 systemd 服务。生产首选 rpm 方式。

- Q7 docker info 应该重点看哪些字段？——Server 版本（确认 daemon 在线）、Storage Driver（应为 overlay2）、Cgroup 版本、Registry Mirrors（加速器生效）、Docker Root Dir（数据目录位置）。

- Q8 升级 Docker 会丢数据吗？——不会。dnf update 只替换引擎程序，镜像/容器/卷都在 data-root 目录里不受影响；升级后 restart docker 即可，数据目录永远不要随手删。

- Q9 为什么不同机器装同一个 docker-ce 版本，行为也可能不一样？——daemon.json 配置、内核版本、cgroup 驱动、防火墙规则都可能不同；排环境问题时先 diff 两台机器的 daemon.json 和 docker info 输出。

- Q10 新机器装 Docker 的完整步骤如何口述给同事？——卸旧包 → 配 docker-ce 源 → dnf 装四件套 → enable --now → 写 daemon.json（加速器+日志限制）→ restart → version/info/hello-world 三连验证。八步说全就是满分答案。

## 十六、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 安装三件 | docker-ce + containerd.io + compose 插件 |
| 加速器 | /etc/docker/daemon.json，restart 生效 |
| 验证三连 | version → info → run hello-world |
| 离线方案 | 官方 static tgz 解压进 /usr/bin |

口诀：官方源装三件套，daemon.json 加速器；version info hello-world，三连验证才算好；拉不动就是镜像墙，先配 mirrors 再开跑。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
