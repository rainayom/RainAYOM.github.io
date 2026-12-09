---
tags:
  - docker
  - 镜像加速
  - registry
  - nginx
  - openEuler
---

# Docker 镜像加速：单端口多仓库代理

在内网一台机器（192.168.7.130）上用 **一个 nginx、一个端口 5100** 代理 docker.io / gcr.io / ghcr.io / quay.io / registry.k8s.io 五个仓库：按 URL 前缀识别仓库，每 5 分钟按实测耗时自动重排上游源，并做本地磁盘缓存。docker.io 对 `docker pull` 完全透明，其余仓库用 `dpull` 拉取，拉完自动打回原始镜像名。

第 5 节是四个脚本的全文（与线上运行版本一致），代码块内 `#` 开头的行就是逐行解释，直接照抄即可复现整套服务。

## 1. 要解决的四个问题

| 问题 | 现实约束 | 本方案做法 |
| --- | --- | --- |
| `docker pull` 想无感加速 | 客户端 `registry-mirrors` **只对 docker.io 生效**，gcr/ghcr/quay/k8s 无法被透明重定向 | docker.io 走根路径 `/v2/...`；其余仓库把仓库名编进路径 `/v2/gcr.io/...`，由 `dpull` 拼出来 |
| 多个仓库共用入口 | 一仓库一端口，端口越开越多，加仓库要改配置再重载 | 单端口 5100 + 正则前缀分流，加仓库只加一行 `mirrors.conf` |
| 加速源时快时慢甚至挂掉 | 硬编码单一源，源挂了全站都拉不动 | `probe.py` 每 5 分钟实测各源真实 manifest，按耗时重排，顺序变了才重建配置 |
| 内网重复拉取浪费带宽 | 多台机器反复拉同一镜像 | nginx `proxy_cache`：blob 缓存 30 天、manifest 缓存 5 分钟 |

对使用者的差别只有一处：

```bash
# docker.io：命令完全不变，docker 自动走 5100（registry-mirrors 生效）
docker pull nginx:alpine

# 其他仓库：用 dpull 代替 docker pull，它负责把仓库名编进路径，并在拉完后把镜像改回原名
dpull gcr.io/distroless/static-debian12:nonroot
```

## 2. 请求怎么走

```
docker pull nginx:alpine
   └─► 127.0.0.1:5100 /v2/library/nginx/manifests/alpine      根路径 = docker.io

dpull gcr.io/distroless/static-debian12:nonroot
   └─► 127.0.0.1:5100 /v2/gcr.io/distroless/static-debian12/manifests/nonroot
                        └─ 回源时剥掉 /v2/gcr.io 前缀

                    nginx :5100
                        │  按前缀匹配 location → 取该仓库第 1 个源 → 查缓存 → 未命中才回源
                        ▼
   dockerproxy.net   gcr.nju.edu.cn   ghcr.dockerproxy.net   quay.nju.edu.cn   k8s.nju.edu.cn
```

每个仓库的**第一个源就是当前最快的源**，由 `probe.py` 测速后重排 `mirrors.conf` 得到。nginx 侧不做 `error_page` 故障切换——那样会把上游 404 的错误体当成功响应缓存下来，客户端拿到 `{}`。

## 3. 文件与运行对象

| 文件（`/srv/registry-multi/`） | 作用 |
| --- | --- |
| `mirrors.conf` | 仓库 → 候选源列表（逗号分隔，靠前优先）+ 测速路径，`probe.py` 会就地重排 |
| `gen.py` | 读 `mirrors.conf` 生成 `/etc/nginx/conf.d/registry-multi.conf`，`nginx -t` 通过才 reload |
| `probe.py` | 逐源探测真实 manifest（6s 超时），按可用性 + 耗时重排，顺序变了才调 `gen.py` |
| `dpull` | 客户端脚本：识别仓库、拼前缀、拉取后自动改回原始镜像名 |

运行时对象：

- 配置生成物 `/etc/nginx/conf.d/registry-multi.conf`：**不要手改**，改 `gen.py` 模板或 `mirrors.conf`
- 缓存目录 `/var/cache/nginx/registry-multi`：keys_zone 200m、上限 20G、blob 30 天、manifest 5 分钟
- 日志 `/var/log/nginx/registry-multi.log`（访问）、`/var/log/registry-multi/probe.log`（测速）
- 定时器 `registry-multi-probe.timer`：开机 60s 后首次，之后每 5 分钟
- Docker 侧 `/etc/docker/daemon.json`：`registry-mirrors: ["http://127.0.0.1:5100"]`

## 4. 部署

```bash
# 1. 建工作目录与日志目录
mkdir -p /srv/registry-multi /var/log/registry-multi

# 2. 把第 5 节的四个文件按同名存进 /srv/registry-multi/，然后赋可执行权限
chmod +x /srv/registry-multi/gen.py /srv/registry-multi/probe.py /srv/registry-multi/dpull

# 3. 把客户端脚本装进 PATH，任意目录都能直接敲 dpull（install 会一次设好 0755 与属主）
install -m 0755 /srv/registry-multi/dpull /usr/local/bin/dpull

# 4. 生成 nginx 配置：内部先执行 nginx -t 校验，通过才 reload，校验失败不会打挂线上
python3 /srv/registry-multi/gen.py

# 5. 启用测速定时器（开机 60s 首次，之后每 5 分钟重排一次源顺序）
systemctl daemon-reload
systemctl enable --now registry-multi-probe.timer
```

定时器单元文件（`/etc/systemd/system/registry-multi-probe.service` 与 `.timer`，见 5.5 节）已随服务提供；新机器部署时先按 5.5 节落地这两个文件，再执行上面的第 5 步。

让 Docker 走本地代理：

```bash
# registry-mirrors：docker.io 的拉取全部转到本地代理
# insecure-registries：代理是明文 HTTP，必须显式放行，否则 docker 只接受 HTTPS
cat >/etc/docker/daemon.json <<'EOF'
{
  "registry-mirrors": ["http://127.0.0.1:5100"],
  "insecure-registries": ["127.0.0.1:5100"],
  "max-concurrent-downloads": 12,
  "max-concurrent-uploads": 5,
  "live-restore": true,
  "storage-driver": "overlay2",
  "data-root": "/var/lib/docker",
  "exec-opts": ["native.cgroupdriver=cgroupfs"],
  "log-driver": "json-file",
  "log-opts": {"max-size": "100m", "max-file": "3"},
  "default-ulimits": {"nofile": {"Name": "nofile", "Hard": 65535, "Soft": 65535}}
}
EOF

# 重启 docker 让 daemon.json 生效（改 live-restore 类参数才需要重启，日常改 mirror 也要）
systemctl restart docker

# 备份一份，回滚时直接覆盖回来
mkdir -p /root/backups && cp -a /etc/docker/daemon.json /root/backups/daemon.json.$(date +%Y%m%d)
```

验证：

```bash
# 健康检查：返回端口与生效的仓库数量，说明 nginx 侧配置已加载
curl -s http://127.0.0.1:5100/_health
# 期望输出：{"port":5100,"registries":5}

# 端口是否在监听
ss -ltnp | grep 5100

# docker 侧是否认到了 mirror（输出里应出现 http://127.0.0.1:5100）
docker info | grep -A3 -i "registry mirrors"
```

## 5. 脚本全文

以下四个脚本就是线上运行版本，`#` 开头（Python 里还有函数内注释）的每一段都是解释。

### 5.1 mirrors.conf —— 仓库、候选源与测速路径

格式 `仓库|源1,源2,源3|测速路径`，行内第一个源即当前优先级最高的源；`probe.py` 测速后会就地重排顺序，注释行原样保留。

```text
# mirrors.conf —— 仓库 → 候选源 → 测速路径
# 格式：仓库|源1,源2,源3|测速路径
#   · 源的先后顺序就是优先级，每 5 分钟由 probe.py 按实测耗时重排（顺序变了才会重建 nginx 配置）
#   · 测速路径必须是该仓库里真实存在的 manifest，否则该仓库所有源都会被判死
#   · 新增仓库：加一行 → 跑一次 probe.py 即可，nginx 配置会自动重建
#   · 以 # 开头的行是注释，probe.py 重写配置时会原样保留

# docker.io：官方 Hub，走根路径 /v2/，供 docker 的 registry-mirrors 透明使用
docker.io|dockerproxy.net,docker.1panel.live|/v2/library/alpine/manifests/3.19

# gcr.io：Google Container Registry，用 dpull 拉取
gcr.io|gcr.nju.edu.cn,gcr.dockerproxy.net,gcr.io|/v2/distroless/static-debian12/manifests/nonroot

# ghcr.io：GitHub Container Registry，用 dpull 拉取
ghcr.io|ghcr.dockerproxy.net,ghcr.nju.edu.cn,ghcr.io|/v2/containerd/nerdctl/manifests/v1.7.6

# quay.io：Red Hat Quay，用 dpull 拉取
quay.io|quay.nju.edu.cn,quay.io,quay.dockerproxy.net|/v2/prometheus/prometheus/manifests/v2.51.0

# registry.k8s.io：Kubernetes 官方镜像仓库，用 dpull 拉取
registry.k8s.io|k8s.nju.edu.cn,registry.k8s.io,k8s.dockerproxy.net|/v2/pause/manifests/3.9
```

### 5.2 gen.py —— 由 mirrors.conf 生成 nginx 配置

职责单一：读配置 → 生成 upstream 与 location → 落盘 → `nginx -t` → reload。缓存策略、前缀剥离正则、docker.io 的负向断言都在这一个文件里。

```python
#!/usr/bin/env python3
"""根据 mirrors.conf 生成单端口 nginx 配置：/v2/<registry>/... 前缀路由 + 本地缓存。

设计要点
- 单端口（默认 5100），一个 server 块覆盖全部仓库，加仓库不用开新端口。
- 源的选择交给 probe.py（定时测速后重写 mirrors.conf 顺序），nginx 只取每行第一个源，
  因此不在 nginx 里做 error_page 故障切换 —— 避免把上游 404 错误页当成成功响应缓存。
- docker.io 走根路径 /v2/...，供 docker 的 registry-mirrors 使用；
  其余仓库必须以 /v2/<repo>/ 前缀访问（由 dpull 拼路径）。
"""
import os
import subprocess
import sys
from datetime import datetime

# 监听端口：可用 PORT 环境变量覆盖，默认 5100
PORT = int(os.environ.get("PORT", "5100"))
# 输入：仓库|源1,源2|测速路径，由 probe.py 按测速结果重排顺序
MIRRORS = "/srv/registry-multi/mirrors.conf"
# 输出：nginx 站点配置，文件名建议带 registry-multi 前缀便于识别
CONF = "/etc/nginx/conf.d/registry-multi.conf"
# 缓存落盘目录，nginx 需要对该目录有写权限
CACHE = "/var/cache/nginx/registry-multi"

# 每个（仓库, 源）生成一个 upstream：单独设置 Host/SNI 才能正确回源到该源
UPSTREAM_TPL = """upstream u_{key} {{
    server {host}:443 max_fails=2 fail_timeout=15s;
    keepalive 8;
}}"""

# 回源代理参数：全部走 HTTPS，SNI 用源自己的域名，不校验证书（镜像站多为自签/多域名共用）
PROXY = """        proxy_pass https://u_{key};
        proxy_http_version 1.1;
        proxy_set_header Host {host};
        proxy_set_header Connection "";
        proxy_ssl_server_name on;
        proxy_ssl_name {host};
        proxy_ssl_verify off;
        proxy_connect_timeout 4s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
        proxy_buffering on;
        proxy_buffer_size 16k;
        proxy_buffers 16 128k;
        proxy_busy_buffers_size 512k;
        proxy_temp_file_write_size 1m;
        proxy_max_temp_file_size 8192m;
        proxy_request_buffering off;
        client_max_body_size 0;
        chunked_transfer_encoding on;"""

# 缓存策略：blob 缓存 30 天，manifest 只缓存 5 分钟（tag 可能被覆盖）
CACHE_TPL = """        proxy_cache regmulti;
        proxy_cache_key "$server_port$request_uri";
        proxy_cache_lock on;
        proxy_cache_lock_timeout 30s;
        proxy_cache_background_update on;
        proxy_cache_use_stale error timeout updating http_429 http_500 http_502 http_503 http_504;
        proxy_ignore_headers Set-Cookie Vary Cache-Control Expires;
        proxy_cache_valid 200 206 {ttl};
        proxy_cache_valid 404 1m;
        add_header X-Cache-Status $upstream_cache_status always;"""


def read_conf():
    """读 mirrors.conf：跳过空行与 # 注释行，返回 [(仓库, [源...]), ...]"""
    rows = []
    with open(MIRRORS, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # 空行和注释直接跳过，允许在配置里写说明
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            reg = parts[0].strip()
            # 第二段是逗号分隔的候选源，顺序即优先级
            hosts = [h.strip() for h in parts[1].split(",") if h.strip()] if len(parts) > 1 else []
            if reg and hosts:
                rows.append((reg, hosts))
    return rows


def main():
    rows = read_conf()
    if not rows:
        sys.exit("mirrors.conf 为空")
    # 缓存目录不存在时 nginx 起不来，先建好
    os.makedirs(CACHE, exist_ok=True)

    # 配置文件头：写入生成时间，方便判断是否需要重建
    L = ["# 由 gen.py 生成于 %s —— 单端口 %d，/v2/<registry>/ 前缀路由"
         % (datetime.now().strftime("%F %T"), PORT)]
    # 缓存区：keys_zone 200m 存 key，max_size 20g 限制磁盘，inactive 30 天不访问就清
    L.append("proxy_cache_path %s levels=1:2 keys_zone=regmulti:200m max_size=20g "
             "inactive=30d use_temp_path=off;" % CACHE)
    L.append("")

    # 每个 (仓库,源) 一个 upstream，便于分别设置 Host / SNI
    for reg, hosts in rows:
        for h in hosts:
            # key 只用于 upstream 命名，把点换成下划线避免非法字符
            key = "%s_%d" % (reg.replace(".", "_"), hosts.index(h) + 1)
            L.append(UPSTREAM_TPL.format(key=key, host=h))
        L.append("")

    # server 主体：/v2/ 与 /v2 固定返回 {}（docker 用它们探活），/_health 给运维看
    L += ["server {", "    listen %d;" % PORT, "    server_name _;",
          "    access_log /var/log/nginx/registry-multi.log;",
          "    location = /v2/ { default_type application/json; return 200 '{}'; }",
          "    location = /v2  { default_type application/json; return 200 '{}'; }",
          "    location = /_health { default_type application/json; "
          "return 200 '{\"port\":%d,\"registries\":%d}'; }" % (PORT, len(rows)),
          ""]

    def emit_location(loc_re, rewrite_from, rewrite_to, key, host, ttl):
        """生成一个 location：正则匹配 → 去掉仓库前缀 → 转发到指定源 → 套缓存策略"""
        L.append("    location ~ %s {" % loc_re)
        if rewrite_to:
            # 必须带捕获组 (.*)，否则 $1 为空，路径会被截成 /v2/（踩过的坑）
            L.append("        rewrite ^%s/(.*)$ %s/$1 break;" % (rewrite_from, rewrite_to))
        L.append(PROXY.format(key=key, host=host))
        L.append(CACHE_TPL.format(ttl=ttl))
        L.append("    }")
        L.append("")

    # 非 docker.io：/v2/<reg>/... -> 去掉前缀后回源到该仓库
    for reg, hosts in rows:
        if reg == "docker.io":
            continue
        # 正则里点要转义，否则 gcr.io 会匹配到 gcrXio
        esc = reg.replace(".", r"\.")
        # 只用第一个源：顺序由 probe.py 测速维护
        key = "%s_1" % reg.replace(".", "_")
        L.append("    # %s（首个源由 probe.py 测速决定）-> %s" % (reg, hosts[0]))
        # blob（层）内容不会变，缓存 30 天；其余（manifest 等）只缓存 5 分钟
        emit_location(r"^/v2/%s/(.*blobs/.*)$" % esc, "/v2/%s" % esc, "/v2", key, hosts[0], "30d")
        emit_location(r"^/v2/%s/(.*)$" % esc, "/v2/%s" % esc, "/v2", key, hosts[0], "5m")

    # docker.io：根路径，排除带仓库前缀的请求（那些属于上面的 location）
    d = next(((reg, hosts) for reg, hosts in rows if reg == "docker.io"), None)
    if d:
        hosts = d[1]
        key = "docker_io_1"
        # 负向断言：/v2/ 后面不能紧跟已知仓库名，否则请求会被抢走
        known = "|".join(reg.replace(".", r"\.") for reg, _ in rows if reg != "docker.io")
        neg = "(?!%s/)" % known if known else ""
        L.append("    # docker.io（无前缀，registry-mirrors 用）-> %s" % hosts[0])
        emit_location(r"^/v2/%s(.*blobs/.*)$" % neg, "/v2", "/v2", key, hosts[0], "30d")
        emit_location(r"^/v2/%s(.*)$" % neg, "/v2", "/v2", key, hosts[0], "5m")

    L.append("}")

    # 落盘
    with open(CONF, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("已生成 %s（%d 个仓库，端口 %d）" % (CONF, len(rows), PORT))

    # 先 nginx -t 校验，不通过就不 reload，避免把线上打挂
    r = subprocess.run(["nginx", "-t"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        sys.exit("nginx 配置校验失败")
    # reload 是平滑重载，不断已有连接
    subprocess.run(["systemctl", "reload", "nginx"], check=False)
    print("nginx 已重载")


if __name__ == "__main__":
    main()
```

### 5.3 probe.py —— 每 5 分钟测速并重排源

对每个仓库的每个候选源发一次 HEAD 式 manifest 探测（带完整 `Accept`），按「可用性 → 耗时 → 原顺序」重排；顺序真的变了才调 `gen.py`，避免无意义的频繁 reload。

```python
#!/usr/bin/env python3
"""多源测速排序：对 mirrors.conf 里每个仓库的每个候选源做一次真实 manifest 探测，
按可用性 + 响应耗时重排候选顺序，然后调用 gen.py 重建 nginx 配置。

mirrors.conf 格式： 仓库|源1,源2,源3|测速路径
"""
import os
import subprocess
import sys
import time
from datetime import datetime

# 输入配置（本脚本会就地重排顺序）
MIRRORS = "/srv/registry-multi/mirrors.conf"
# 顺序有变化时调用它重建 nginx 配置
GEN = "/srv/registry-multi/gen.py"
# 追加式日志，便于事后追查某个时间点选了哪个源
LOG = "/var/log/registry-multi/probe.log"
# 单源探测超时（秒），超时即判为不可用
TIMEOUT = 6

# 探测 manifest 必须带完整 Accept：不带给会返回 404 MANIFEST_UNKNOWN，好源被误判为坏源
ACCEPT = ("application/vnd.oci.image.index.v1+json,"
          "application/vnd.docker.distribution.manifest.list.v2+json,"
          "application/vnd.oci.image.manifest.v1+json,"
          "application/vnd.docker.distribution.manifest.v2+json")
# 这些状态码都算可用：200 正常、206 断点、302/307 跟随跳转
OK_CODES = {"200", "206", "302", "307"}


def log(msg):
    """同时写 stdout 与日志文件（systemd 定时任务里只有日志能留证据）"""
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    line = "[%s] %s" % (datetime.now().strftime("%F %T"), msg)
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def probe(host, path):
    """返回 (耗时秒, 状态码)；不可用记 (999.0, code)，排序时自然排到最后"""
    t0 = time.time()
    try:
        # 只取状态码，不下载内容；-m 限单次请求总时长
        r = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-m", str(TIMEOUT),
             "-H", "Accept: " + ACCEPT,
             "-w", "%{http_code}",
             "https://%s%s" % (host, path)],
            capture_output=True, text=True, timeout=TIMEOUT + 3)
        code = (r.stdout or "").strip() or "000"
    except Exception:
        # curl 崩了/超时，统一记 000
        code = "000"
    cost = round(time.time() - t0, 3)
    if code not in OK_CODES:
        return 999.0, code
    return cost, code


def main():
    rows, changed = [], False
    with open(MIRRORS, encoding="utf-8") as f:
        lines = f.readlines()

    for raw in lines:
        line = raw.strip()
        # 空行/注释原样保留，不参与测速
        if not line or line.startswith("#"):
            rows.append(raw.rstrip("\n"))
            continue
        parts = line.split("|")
        # 行格式不完整（少于三段）也原样保留，避免把配置写坏
        if len(parts) < 3:
            rows.append(line)
            continue
        reg, hosts_s, path = parts[0].strip(), parts[1], parts[2].strip()
        hosts = [h.strip() for h in hosts_s.split(",") if h.strip()]
        scored = []
        for i, h in enumerate(hosts):
            cost, code = probe(h, path)
            # i 作为第二排序键：耗时相同时保持原有顺序，避免每次抖动
            scored.append((cost, i, h, code))
            log("%-16s %-28s %s %.2fs" % (reg, h, code, cost if cost < 999 else 0))
        # 按 耗时 → 原顺序 排序，第一个即最快可用源
        scored.sort(key=lambda x: (x[0], x[1]))
        new_hosts = [s[2] for s in scored]
        if new_hosts != hosts:
            changed = True
        # 就地重写该行（源顺序变了）
        rows.append("%s|%s|%s" % (reg, ",".join(new_hosts), path))
        best = scored[0]
        log("→ %s 选定 %s（%.2fs）" % (reg, best[2], best[0] if best[0] < 999 else -1))

    with open(MIRRORS, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")

    # 只有顺序真变了才重建配置，避免每 5 分钟无意义地 reload nginx
    if changed:
        log("源顺序有变化，重建 nginx 配置")
        r = subprocess.run([sys.executable, GEN], capture_output=True, text=True)
        if r.returncode != 0:
            log("gen.py 失败: " + (r.stderr or r.stdout))
    else:
        log("源顺序无变化，跳过重建")


if __name__ == "__main__":
    main()
```

### 5.4 dpull —— 客户端拉取脚本

`docker pull` 无法指定"这个镜像属于哪个仓库"，`dpull` 就补这一层：识别仓库、拆分 tag 与 digest、拼 `/v2/<仓库>/...` 路径、拉完 `docker tag` 回原名。

```bash
#!/usr/bin/env bash
# dpull —— 自动识别镜像仓库，经本地单端口代理拉取，拉完自动打回原始镜像名
# 用法: dpull nginx:alpine / dpull gcr.io/distroless/static:nonroot
# 为什么要它：docker 的 registry-mirrors 只对 docker.io 生效，非 docker.io 仓库
#              必须把仓库名编进路径（/v2/gcr.io/...）才能被代理识别。
set -euo pipefail

# 代理地址，可用环境变量覆盖（比如代理装在别的机器上）
PROXY="${REGISTRY_PROXY:-127.0.0.1:5100}"

# 至少给一个镜像名
[ $# -ge 1 ] || { echo "用法: dpull [docker pull 的参数...] <镜像>"; exit 1; }

# 最后一个参数是镜像名，前面的都原样透传给 docker pull（如 --platform）
IMG="${!#}"
if [ $# -gt 1 ]; then ARGS=("${@:1:$#-1}"); else ARGS=(); fi

# 1. 识别仓库：第一段含 . 或 : 或 localhost 才算仓库地址，否则是 docker.io 的官方镜像
reg="docker.io"; rest="$IMG"
first="${IMG%%/*}"
if [[ "$IMG" == */* ]] && [[ "$first" == *.* || "$first" == *:* || "$first" == localhost ]]; then
    reg="$first"; rest="${IMG#*/}"
fi
# docker 的别名统一成 docker.io
[ "$reg" = "index.docker.io" ] && reg="docker.io"

# 2. 拆 digest 与 tag：两者不能同时存在
digest=""
if [[ "$rest" == *"@"* ]]; then
    digest="@${rest#*@}"
    rest="${rest%%@*}"
fi
tag="latest"
if [[ "$rest" == *:* ]]; then
    tag="${rest##*:}"; rest="${rest%:*}"
fi

# 3. 拼路径：docker.io 官方镜像要补 library/ 前缀，其他仓库直接把仓库名当路径前缀
if [ "$reg" = "docker.io" ]; then
    if [[ "$rest" != */* ]]; then path="library/$rest"; else path="$rest"; fi
    PREFIX=""
else
    path="$rest"
    PREFIX="$reg/"
fi

# 4. 目标地址：代理端口 + 仓库前缀 + 镜像路径（tag 与 digest 二选一）
SRC="$PROXY/${PREFIX}${path}:$tag"
[ -n "$digest" ] && SRC="$PROXY/${PREFIX}${path}$digest"

echo "→ 仓库 $reg  源 $SRC"

# 5. 拉取（走本地代理，命中缓存时非常快）
docker pull "${ARGS[@]}" "$SRC"

# 6. 打回原始镜像名并删临时标签：docker images 里看到的就是原始名，compose/清单不用改
docker tag "$SRC" "$IMG" 2>/dev/null || true
docker rmi "$SRC" >/dev/null 2>&1 || true
echo "✔ 已就绪：$IMG"
```

### 5.5 定时器单元

```ini
# /etc/systemd/system/registry-multi-probe.service
# oneshot：跑完即退出，配合 timer 周期性触发，不常驻进程
[Unit]
Description=Registry 多源测速排序（生成 nginx 配置）
After=network-online.target nginx.service

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /srv/registry-multi/probe.py
```

```ini
# /etc/systemd/system/registry-multi-probe.timer
# OnBootSec：开机 60s 后跑第一次，让网络与 nginx 先就绪
# OnUnitActiveSec：此后每 5 分钟一次
# AccuracySec：允许 30s 抖动，减少同时唤醒
[Unit]
Description=每 5 分钟测速一次镜像源

[Timer]
OnBootSec=60s
OnUnitActiveSec=5min
AccuracySec=30s

[Install]
WantedBy=timers.target
```

## 6. 使用方法

**docker.io：命令不用改**

```bash
# 自动经 5100 代理拉取，行为与平时完全一致
docker pull nginx:alpine
docker pull alpine:3.19
```

**其他仓库：用 dpull**

```bash
# 四个非 docker.io 仓库的常见镜像
dpull gcr.io/distroless/static-debian12:nonroot
dpull registry.k8s.io/pause:3.9
dpull ghcr.io/containerd/nerdctl:v1.7.6
dpull quay.io/prometheus/busybox:latest

# 带 digest 的引用同样支持（tag 与 digest 二者取一）
dpull gcr.io/distroless/static@sha256:xxxx

# 其余参数原样透传给 docker pull，比如指定平台
dpull --platform linux/amd64 registry.k8s.io/pause:3.9
```

`dpull` 只改拉取路径：拉完 `docker tag` 回原名、删掉临时标签，`docker images` 里看到的就是原始镜像名，compose 与 k8s 清单都不用改。

```bash
# 确认镜像名已恢复成原始引用（不带 127.0.0.1:5100 前缀）
docker images | grep distroless
```

## 7. 实测数据

7.130 上实测（首次走源站，二次命中本地缓存）：

| 镜像 | 仓库 | 首次 | 二次 |
| --- | --- | --- | --- |
| alpine:3.19 | docker.io | 7.5s | — |
| distroless/static-debian12:nonroot | gcr.io | 2.7s | 0.7s |
| pause:3.9 | registry.k8s.io | 1.0s | — |
| nerdctl:v1.7.6 | ghcr.io | 1.7s | — |
| prometheus/busybox | quay.io | 2.2s | — |

缓存是否命中，看响应头的 `X-Cache-Status`：

```bash
# 第一次请求某个 blob，应为 MISS（同时开始写缓存）
curl -sI -o /dev/null -D - http://127.0.0.1:5100/v2/registry.k8s.io/pause/blobs/sha256:xxx | grep -i x-cache
# 输出：x-cache-status: MISS

# 再请求同一路径，应变成 HIT，说明本地缓存生效
curl -sI -o /dev/null -D - http://127.0.0.1:5100/v2/registry.k8s.io/pause/blobs/sha256:xxx | grep -i x-cache
# 输出：x-cache-status: HIT
```

## 8. 换源与新增仓库

```bash
# 手动触发一次测速重排（顺序有变化才会重建 nginx 配置并 reload）
python3 /srv/registry-multi/probe.py

# 只想重建配置不做测速
python3 /srv/registry-multi/gen.py
```

新增一个仓库，只需追加一行再触发重排：

```bash
# 追加格式：仓库|候选源(逗号分隔)|该仓库真实存在的测速 manifest
echo 'docker.elastic.co|docker.elastic.co|/v2/elasticsearch/elasticsearch/manifests/8.13.0' >> /srv/registry-multi/mirrors.conf

# 触发测速：新仓库的源会被实测一次，配置随之重建
python3 /srv/registry-multi/probe.py

# 看该仓库当前选中的是哪个源
grep '^docker.elastic.co' /srv/registry-multi/mirrors.conf
```

两条注意：

- 测速路径必须是该仓库里**真实存在**的 manifest，否则这个仓库的所有源都会被判死。
- 换源后想立刻生效，可先清缓存再拉：`rm -rf /var/cache/nginx/registry-multi/*`。

## 9. 排错

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `Error response from daemon: denied` | 请求没带仓库前缀，被当成 docker.io 处理 | 非 docker.io 镜像用 `dpull`，别直接 `docker pull` |
| `unsupported manifest media type` | 源返回了错误 JSON，被当成 manifest | 该源没有这个镜像，换源 |
| `unauthorized` / `401` | 源要求 token，匿名代理不可用 | 从 `mirrors.conf` 移除该源 |
| 拉取变慢 | 首选源质量下降 | 看 `probe.log` 各源耗时，必要时手动跑一次 `probe.py` |
| 改了 `mirrors.conf` 不生效 | 只改了文件，没重建配置 | 跑 `gen.py`（或等定时器） |

常用排查命令：

```bash
# 当前给某仓库选的是哪个源（行内第一个即最快）
grep '^gcr.io' /srv/registry-multi/mirrors.conf

# 手动测单个源：必须带 Accept，否则 OCI index 返回 404 被误判为坏源
curl -s -o /dev/null -m 10 -w '%{http_code} %{time_total}\n' \
  -H 'Accept: application/vnd.oci.image.index.v1+json' \
  https://gcr.nju.edu.cn/v2/distroless/static-debian12/manifests/nonroot

# 测速日志：每轮各源耗时与最终选定的源
tail -20 /var/log/registry-multi/probe.log

# nginx 侧访问日志：请求打到了哪个 location、缓存命中与否
tail -20 /var/log/nginx/registry-multi.log

# 配置校验；reload 前建议先跑一次
nginx -t
```

改 `gen.py` 时容易踩的三个坑：

1. `rewrite ^/v2/gcr\.io/.*$ /v2/$1` 里的正则**没有捕获组**，`$1` 恒为空，请求会被截成 `/v2/`。正确写法是 `rewrite ^/v2/gcr\.io/(.*)$ /v2/$1 break;`。
2. `proxy_intercept_errors` 配 `error_page` 做级联会把上游 404 的错误体当成功响应缓存，客户端拿到 `{}`；本方案去掉了 nginx 层故障切换，改由测速排序决定源。
3. 测速的 `curl` 不带 `Accept` 头时，OCI index 会返回 `404 MANIFEST_UNKNOWN`，好源被误判成坏源；`probe.py` 里必须带完整 Accept。

## 10. 卸载与恢复

```bash
# 1. 停用并禁用测速定时器
systemctl disable --now registry-multi-probe.timer

# 2. 删掉单端口生成的 nginx 配置，reload 让配置生效
rm -f /etc/nginx/conf.d/registry-multi.conf
nginx -t && systemctl reload nginx

# 3. 清掉本地缓存，别留着占 20G 磁盘
rm -rf /var/cache/nginx/registry-multi/*

# 4. daemon.json 恢复成备份（或直接把 registry-mirrors 改回公网加速站）
ls -lt /root/backups/daemon.json.*
cp -a /root/backups/daemon.json.20261209 /etc/docker/daemon.json
systemctl restart docker

# 5. 移除客户端脚本与工作目录
rm -f /usr/local/bin/dpull
rm -rf /srv/registry-multi
```

如果只是想暂时不用代理、保留部署，把 `daemon.json` 的 `registry-mirrors` 换成公网加速站（如 `https://docker.m.daocloud.io`）再重启 docker 即可，nginx 服务留着不影响。
