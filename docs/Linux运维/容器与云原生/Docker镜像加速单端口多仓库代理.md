---
tags:
  - docker
  - 镜像加速
  - registry
  - nginx
  - openEuler
---

# Docker 镜像加速：单端口多仓库代理

一台内网机器（192.168.7.130）上原本用 5000–5004 五个端口各代理一个仓库，改造成**一个端口 + 一个服务**：按路径前缀识别仓库、定时测速挑源、本地缓存加速。docker.io 透明可用，gcr/ghcr/quay/registry.k8s.io 用 `dpull` 拉取。下面每个代码块的 `#` 行都是解释，照抄命令即可。

## 为什么要这么改

| 方案 | 端口 | 问题 |
| --- | --- | --- |
| 五端口代理 | 5000–5004 | 端口占用多、加仓库要改 deploy.sh 再重载、源死了不会自动换 |
| 单端口 + 测速 | 5100 | 一个端口覆盖全部仓库，源按实测耗时自动排序，缓存统一 |

关键约束：**Docker 客户端的 `registry-mirrors` 只对 docker.io 生效**，gcr/ghcr/quay/k8s 无法透明重定向。所以非 docker.io 仓库把仓库名编进路径（`/v2/gcr.io/...`），客户端用 `dpull` 拼路径拉取，拉完自动打回原名。

## 整体结构

```
docker pull nginx:alpine ─────────────► 127.0.0.1:5100 /v2/...
                                          │
dpull gcr.io/xxx ─────────────────────► 127.0.0.1:5100 /v2/gcr.io/xxx
                                          │
                                nginx（单端口 5100，按前缀分流）
                                          │
                   ┌──────────────────────┼──────────────────────┐
             gcr.nju.edu.cn      ghcr.dockerproxy.net     k8s.nju.edu.cn …
                    每行第一个源 = probe.py 测速后选出的最快可用源
```

## 文件清单

全部在 `/srv/registry-multi/`：

| 文件 | 作用 |
| --- | --- |
| `mirrors.conf` | 仓库 → 候选源列表（逗号分隔，靠前优先）+ 测速路径 |
| `gen.py` | 读 mirrors.conf 生成 `/etc/nginx/conf.d/registry-multi.conf`，`nginx -t` 后 reload |
| `probe.py` | 逐源探测真实 manifest（6s 超时），按可用性 + 耗时重排，顺序变了才重建配置 |
| `dpull` | 客户端脚本：识别仓库、拼前缀、拉取后自动打回原始镜像名 |
| `README.md` | 本手册的服务器端副本 |

运行时对象：

- 配置生成物：`/etc/nginx/conf.d/registry-multi.conf`（**不要手改**，改 `gen.py` 或 `mirrors.conf`）
- 缓存目录：`/var/cache/nginx/registry-multi`（keys_zone 200m、上限 20G、blob 30 天、manifest 5 分钟）
- 日志：`/var/log/nginx/registry-multi.log`、`/var/log/registry-multi/probe.log`
- 定时器：`registry-multi-probe.timer`（开机 60s 后首次，之后每 5 分钟）
- Docker 配置：`/etc/docker/daemon.json` 中 `registry-mirrors: ["http://127.0.0.1:5100"]`

## 部署步骤

```bash
#
# 1. 建目录、给脚本执行权限、把 dpull 装到 PATH
mkdir -p /srv/registry-multi /var/log/registry-multi
chmod +x /srv/registry-multi/*.py
install -m 0755 /srv/registry-multi/dpull /usr/local/bin/dpull

# 2. 生成 nginx 配置（内部会先 nginx -t 校验，通过才 reload）
python3 /srv/registry-multi/gen.py

# 3. 启用测速定时器（开机 60s 首次，之后每 5 分钟重排源）
systemctl daemon-reload
systemctl enable --now registry-multi-probe.timer

# 4. 让 docker 指向本地代理：registry-mirrors 管 docker.io，insecure 放行明文 HTTP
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

# 5. 重启 docker 使配置生效
systemctl restart docker
```

验活：

```bash
#
# 健康检查：返回端口与已生效的仓库数量即正常
curl -s http://127.0.0.1:5100/_health
# 期望输出： {"port":5100,"registries":5}

# 看 nginx 是否监听 5100
ss -ltnp | grep 5100
```

## 使用方法

**docker.io 镜像** —— 不用改任何命令，docker 自动走 mirror：

```bash
#
# 走 5100 代理拉取，命令与平时完全一样
docker pull nginx:alpine
docker pull alpine:3.19
```

**其他仓库** —— 用 `dpull`：

```bash
#
# 非 docker.io 仓库必须走 dpull，它会自动加仓库前缀
dpull gcr.io/distroless/static-debian12:nonroot
dpull registry.k8s.io/pause:3.9
dpull ghcr.io/containerd/nerdctl:v1.7.6
dpull quay.io/prometheus/busybox:latest

# 带 digest 的镜像同样支持
dpull gcr.io/distroless/static@sha256:xxxx

# 透传 docker pull 参数，比如指定平台
dpull --platform linux/amd64 registry.k8s.io/pause:3.9
```

`dpull` 只改拉取路径，拉完 `docker tag` 回原名并删掉临时标签，`docker images` 里看到的就是原始镜像名，compose 与 k8s 清单不用改。

## 实测数据

7.130 上实测（首次 / 缓存命中）：

| 镜像 | 仓库 | 首次 | 二次 |
| --- | --- | --- | --- |
| alpine:3.19 | docker.io | 7.5s | — |
| distroless/static-debian12:nonroot | gcr.io | 2.7s | 0.7s |
| pause:3.9 | registry.k8s.io | 1.0s | — |
| nerdctl:v1.7.6 | ghcr.io | 1.7s | — |
| prometheus/busybox | quay.io | 2.2s | — |

缓存状态确认（同一 blob 请求两次）：

```bash
#
# 第一次请求某个 blob，响应头里应是 X-Cache-Status: MISS
curl -sI -o /dev/null -D - http://127.0.0.1:5100/v2/registry.k8s.io/pause/blobs/sha256:xxx | grep -i x-cache
# 输出：x-cache-status: MISS

# 再请求一次同一路径，应变成 HIT，说明缓存生效
curl -sI -o /dev/null -D - http://127.0.0.1:5100/v2/registry.k8s.io/pause/blobs/sha256:xxx | grep -i x-cache
# 输出：x-cache-status: HIT
```

## 源的选择与换源

`mirrors.conf` 一行一个仓库，格式 `仓库|源1,源2,源3|测速路径`：

```
docker.io|dockerproxy.net,docker.1panel.live|/v2/library/alpine/manifests/3.19
gcr.io|gcr.nju.edu.cn,gcr.dockerproxy.net,gcr.io|/v2/distroless/static-debian12/manifests/nonroot
ghcr.io|ghcr.dockerproxy.net,ghcr.nju.edu.cn,ghcr.io|/v2/containerd/nerdctl/manifests/v1.7.6
quay.io|quay.nju.edu.cn,quay.io,quay.dockerproxy.net|/v2/prometheus/prometheus/manifests/v2.51.0
registry.k8s.io|k8s.nju.edu.cn,registry.k8s.io,k8s.dockerproxy.net|/v2/pause/manifests/3.9
```

- 测速路径必须填该仓库中**真实存在**的 manifest，否则所有源都会被判死。
- 每 5 分钟自动重排；也可手动触发：`python3 /srv/registry-multi/probe.py`。
- 新增仓库：加一行 → 跑一次 `probe.py` 即可，nginx 配置会自动重建。
- 只想重建配置不测速：`python3 /srv/registry-multi/gen.py`。

```bash
#
# 加一个仓库：追加一行（仓库|候选源|测速路径）后触发重排
echo 'docker.elastic.co|docker.elastic.co|/v2/elasticsearch/elasticsearch/manifests/8.13.0' >> /srv/registry-multi/mirrors.conf

# 手动测速并重排（顺序变化才会重建 nginx 配置并 reload）
python3 /srv/registry-multi/probe.py

# 只看配置是否重建成功（不测速）
python3 /srv/registry-multi/gen.py
nginx -t
```

## 排错

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `Error response from daemon: denied` | 请求路径没带仓库前缀，被当 docker.io 处理 | 非 docker.io 镜像用 `dpull`，别用 `docker pull` |
| `unsupported manifest media type` | 源对该镜像返回错误 JSON，被当成 manifest | 该源无此镜像，换源 |
| `unauthorized` / 401 | 源要求 token，匿名代理不可用 | 从 `mirrors.conf` 移除该源 |
| 拉取变慢 | 首个源质量下降 | 看 `probe.log` 看各源耗时，必要时 `probe.py` 手动重排 |

常用命令：

```bash
#
# 看当前给某仓库选的是哪个源（每行第一个源就是当前最快的）
grep '^gcr.io' /srv/registry-multi/mirrors.conf

# 手动测某个源（必须带 Accept，否则 OCI index 会返回 404 被误判为坏源）
curl -s -o /dev/null -m 10 -w '%{http_code} %{time_total}\n' \
  -H 'Accept: application/vnd.oci.image.index.v1+json' \
  https://gcr.nju.edu.cn/v2/distroless/static-debian12/manifests/nonroot

# 清缓存（换源后想立刻生效时可以清）
rm -rf /var/cache/nginx/registry-multi/*

# 看测速日志，确认每次重排的结果
tail -20 /var/log/registry-multi/probe.log

# 看 nginx 侧访问日志，确认请求打到哪个上游
tail -20 /var/log/nginx/registry-multi.log
```

**踩坑记录**（实施时真实遇到，改 `gen.py` 时注意）：

1. `rewrite ^/v2/gcr\.io/.*$ /v2/$1` 里的正则**没有捕获组**，`$1` 恒为空，所有非 docker.io 请求都被截成 `/v2/`。正确写法 `rewrite ^/v2/gcr\.io/(.*)$ /v2/$1 break;`。
2. `proxy_intercept_errors` + `error_page` 级联会把上游 404 错误体当成功响应缓存，客户端拿到 `{}`。已去掉 nginx 层故障切换，改由测速排序决定源。
3. 测速的 curl 不带 `Accept` 头时，OCI index 会返回 `404 MANIFEST_UNKNOWN`，好源被误判为坏源，`probe.py` 里必须带完整 Accept。

## 回滚

旧五端口方案文件仍在 `/root/scripts/registry-proxy-shell/`：

```bash
#
# 1. 停掉测速定时器
systemctl disable --now registry-multi-probe.timer

# 2. 删掉单端口生成的 nginx 配置
rm -f /etc/nginx/conf.d/registry-multi.conf

# 3. daemon.json 里把 registry-mirrors 改回 http://127.0.0.1:5000（改完重启 docker）
systemctl restart docker

# 4. 装回旧五端口方案
cd /root/scripts/registry-proxy-shell && ./deploy.sh install
```

daemon.json 备份在 `/root/backups/daemon.json.*`，需要时直接覆盖回来：

```bash
#
# 列出可用备份
ls -lt /root/backups/daemon.json.*

# 换回指定备份并重启
cp -a /root/backups/daemon.json.20261209 /etc/docker/daemon.json
systemctl restart docker
```