---
tags:
  - kylin
  - v10
  - jf2152
---

# 第29课 Docker命令实战

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 镜像命令 → 容器生命周期 → 进入与查看 → 导入导出（第 29 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件7《实战Docker企业虚拟化技术》

## 一、实战篇：镜像命令

```bash
docker pull openeuler/openeuler:latest   # 拉镜像（仓库:标签）
docker images                            # 本地镜像列表
docker tag 镜像ID myrepo/jfedu-ssh:v1    # 打标签（推仓库前必做）
docker rmi myrepo/jfedu-ssh:v1           # 删镜像
docker search nginx                      # 搜 Hub

# 导出/导入（离线搬家两种方式，别混用）
docker save -o nginx.tar nginx:latest        # save: 按镜像导，保留分层
docker load -i nginx.tar                     # load: 成对使用
docker export 容器ID -o rootfs.tar           # export: 按容器导（丢历史层）
docker import rootfs.tar jfedu/rootfs:v1     # import: 成对使用
```

| save/load vs export/import | 按什么导 | 适用 |
| --- | --- | --- |
| save / load | 镜像（含全部历史层） | 镜像备份/迁移（首选） |
| export / import | 容器的最终文件系统（扁平化） | 把改好的容器变成精简镜像 |

## 二、实战篇：容器生命周期（逐参数拆解）

```bash
docker run -d --name web1 -p 8080:80 -v /data/web:/usr/share/nginx/html --restart always nginx:latest
# -d 后台运行(否则占住终端)      --name 起名(不指定随机名)
# -p 宿主端口:容器端口            -v 宿主目录:容器目录(数据卷,防删容器丢数据)
# --restart always 宿主机重启后容器自动拉起

docker ps                    # 看运行中的容器
docker ps -a                 # 全部容器(含停止的)   STATUS: Up/Exited
docker stop web1 / start web1 / restart web1
docker rm web1               # 删容器(运行中需先 stop 或加 -f)
docker rm -f $(docker ps -aq)  # 清空所有容器(实验清场用,生产慎用!)
```

## 三、使用篇：进入容器与四查

```bash
docker exec -it web1 bash    # 进入容器开个 bash（-it 交互+终端）
exit                          # 退出(容器后台继续跑)

docker logs -f web1          # 容器日志(-f 跟踪,等价宿主机 tail -f)
docker inspect web1          # 元数据全家福(IP/挂载/网络/启动命令)
docker stats                 # 实时 CPU/内存占用(top 的容器版)
docker top web1              # 容器内进程列表
```

- 查容器 IP 的常用组合：docker inspect -f '{{.NetworkSettings.IPAddress}}' web1。写进脚本比人眼翻 JSON 快。

## 四、实战篇：commit 把改好的容器固化成镜像

```bash
# 场景：给 openeuler 容器装好 sshd，固化成新镜像（详细制作见第30课 Dockerfile）
docker run -it --name tmp openeuler/openeuler:latest bash
  (容器内) dnf install -y openssh-server; exit
docker commit tmp jfedu/openeuler-ssh:v1    # 把容器当前状态拍成镜像
docker images | grep jfedu
```

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| run 完 ps 里没有 | -d 没加或进程立即退出（前台没进程） | 加 -d；容器要有个常驻前台进程 |
| 端口映射失败 | 宿主端口被占 | ss -lntp 查端口，换一个宿主端口 |
| 容器重启就丢数据 | 数据写在容器 RW 层 | 重要数据一律 -v 挂卷 |
| exec 进去没有 bash | 精简镜像没有 bash | 用 sh（如 alpine 系镜像） |

## 六、镜像篇：镜像管理命令字典（逐命令+回显解读）

第 1 节给了最小可用集，这里把镜像命令补成完整字典。重点不是背命令，而是学会“读回显”——机器的每一行输出都在告诉你发生了什么。

#### docker search：搜索镜像，回显五列怎么读

```bash
docker search nginx
# NAME        DESCRIPTION        STARS   OFFICIAL   AUTOMATED
# nginx       Official build...  20000   [OK]
# bitnami/nginx  Bitnami ang...   200                
```

| 列名 | 含义 | 选择建议 |
| --- | --- | --- |
| NAME | 镜像名（拉取时用的名字） | 名字带 / 的是个人/组织发布的 |
| STARS | 收藏星数，人气指标 | 越多越主流 |
| OFFICIAL | [OK] 表示官方出品 | 优先选官方，安全可靠 |
| AUTOMATED | 自动构建的镜像 | 辅助参考，新版已弱化此列 |

#### docker pull：拉镜像，回显是六层“拼图”

```bash
docker pull nginx:1.27
# 1.27: Pulling from library/nginx      ← 开始拉（library 是官方命名空间）
# a480a496ba95: Pull complete           ← 这一层下载解压完成
# f3ace1fa8fe9: Downloading  23.4MB/45MB ← 这一层正在下载（进度实时刷新）
# Digest: sha256:09369...               ← 镜像内容摘要（校验完整性）
# Status: Downloaded newer image        ← 结束语
# 再拉一次会看到 Layer already exists —— 本地已有该层，秒完成
```

- 回显里的每行“xxx: Pull complete”对应第 27 课讲的一个只读层。这正是分层复用的直观证据：换个小版本号再拉，大部分层直接跳过。

#### docker history 与 docker inspect：透视镜像内部

```bash
docker history nginx:1.27          # 从新到旧列出每一层的构建命令和体积
# 一眼看出谁最肥：通常是 yum/apt 安装那一层几十上百 MB
docker inspect nginx:1.27          # 元数据全家福（JSON），重点看：
docker inspect -f '{{.Config.Cmd}}' nginx:1.27        # 默认启动命令
docker inspect -f '{{.Config.ExposedPorts}}' nginx:1.27  # 声明的端口
docker inspect -f '{{.RootFS.Layers}}' nginx:1.27     # 各层的摘要串
```

| inspect 常用字段 | 内容 | 什么时候查它 |
| --- | --- | --- |
| .Config.Cmd / .Entrypoint | 默认启动命令 | 容器起不来/秒退时查它 |
| .Config.ExposedPorts | 镜像声明监听的端口 | 决定 -p 怎么写 |
| .RootFS.Layers | 层摘要列表 | 理解分层结构 |
| .GraphDriver.Data.MergedDir | 容器可写层在宿主的位置 | 排查磁盘占用 |

#### docker images 列表怎么读与悬空镜像

```bash
docker images
# REPOSITORY   TAG    IMAGE ID      CREATED      SIZE
# nginx        1.27   39286ab8a5e1  3 weeks ago  188MB
# <none>       <none> 5f2a4b0c9d1e  2 days ago   210MB   ← 悬空镜像
docker rmi $(docker images -f dangling=true -q)   # 批量清悬空镜像
```

- 悬空镜像（<none>）怎么来的：同名同 tag 重新 build/pull 后，旧镜像的标签被顶掉。它们不占多少额外空间（共享未变层），但会让列表很乱，定期清一下是好习惯。

## 七、生命周期篇：容器状态机全景图

![Docker命令实战](../images/29/image1.png)

图：容器生命周期主链路

把容器的“生老病死”画成状态机，所有命令都能挂到状态转移上，再也不会记混：

| 状态 | 怎么进入 | 怎么离开 | ps 里显示 |
| --- | --- | --- | --- |
| Created（已创建未启动） | docker create | docker start | Created |
| Running（运行中） | run / start / unpause | stop / kill / pause | Up xx seconds |
| Paused（暂停，进程冻结） | docker pause | docker unpause | Up (Paused) |
| Stopped（已停止） | stop / kill / 容器内 1 号退出 | start（复用）或 rm（销毁） | Exited (0/137) |
| Deleted（已删除） | docker rm | -（不可逆，可写层即丢） | 查无此容器 |

```bash
# create 与 run 的区别：run = create + start
docker create --name c1 nginx:1.27      # 只创建不启动（预配置用）
docker start c1                         # 再启动

# pause/unpause：冻结进程但不结束（SIGSTOP/SIGCONT），省 CPU 不省内存
docker pause c1 && docker unpause c1

# stop 与 kill 的区别：
docker stop c1                # 先发 SIGTERM 给 10 秒善后，超时才 SIGKILL
docker stop -t 30 c1          # 给 30 秒（数据库容器收尾慢时用）
docker kill c1                # 直接 SIGKILL，立即死（STATUS 显示 Exited (137)）
```

读 Exited 的退出码：Exited (0) 是正常退出；Exited (137) = 被 SIGKILL（128+9），常见于 stop 超时或 OOM 杀进程；Exited (1) 是进程自己报错退出。面试和排错都用得上。

## 八、实战篇：run 参数字典（逐个拆解）

docker run 的参数就是容器的“出生配置单”。把高频参数列全，每个都配一句人话解释：

| 参数 | 作用 | 示例 | 不写会怎样 |
| --- | --- | --- | --- |
| -d | 后台运行 | -d | 占住终端，Ctrl+C 容器跟着死 |
| --name | 容器起名 | --name web1 | 随机名（如 angry_bell） |
| -p | 端口映射 宿主:容器 | -p 8080:80 | 外部访问不到 |
| -v | 挂载数据卷 | -v /data/web:/usr/share/nginx/html | 删容器数据全丢 |
| -e | 注入环境变量 | -e MYSQL_ROOT_PASSWORD=123 | 镜像里必填变量会启动失败 |
| --restart | 重启策略 | --restart always | 机器重启后容器不自动恢复 |
| --network | 指定网络 | --network appnet | 进默认 bridge，无名字解析 |
| -it | 交互+终端 | -it ... bash | 没法敲命令 |
| --rm | 退出即自动删除 | 一次性测试容器 | Exited 容器越积越多 |
| -m / --cpus | 内存/CPU 限额 | -m 512m --cpus 1 | 容器可吃光宿主资源 |

```bash
# 组合案例 1：起 MySQL（-e 必填密码 + -v 保数据 + 限额）
docker run -d --name mysql \
  -e MYSQL_ROOT_PASSWORD='Root@123' \
  -v dbdata:/var/lib/mysql \
  -m 1g --cpus 2 --restart unless-stopped \
  mysql:8.4

# 组合案例 2：一次性工具容器（--rm 用完即焚）
docker run --rm -it openeuler/openeuler:latest bash
  exit    # 容器自动删除，不留 Exited 尸体
```

#### --restart 四种策略对比

| 策略 | 行为 | 用在哪 |
| --- | --- | --- |
| no（默认） | 永不自动重启 | 一次性任务 |
| always | 任何退出都重启，含开机自启 | 必须常驻的服务 |
| unless-stopped | 类似 always，但手动 stop 后自启也不拉 | 生产推荐：手动停是有意的 |
| on-failure[:N] | 仅非 0 退出才重启，可限次数 | 偶发崩溃的进程 |

## 九、网络篇：端口映射的多种写法与案例

-p 8080:80                    # 宿主 8080 → 容器 80（最常用） -p 10.0.0.5:8080:80           # 只绑定宿主指定 IP（多网卡服务器） -p 8080:80/udp                # 指定协议（DNS/游戏等 UDP 服务） -p 80:80 -p 443:443           # 多端口映射，写多组 -p -p 8081-8083:8081-8083        # 端口范围映射 -P                            # 大写 P：随机高级端口映射镜像声明的所有端口 --network host                # 不要映射！容器直接用宿主网络栈

| 写法 | 效果 | 适用场景 |
| --- | --- | --- |
| -p 8080:80 | 固定映射，好记好配 | 绝大多数业务 |
| -P 随机映射 | 端口自动分配（docker port 查看） | 避免端口冲突的临时服务 |
| --network host | 无 NAT 转发，性能最好 | 高性能场景；代价是无端口隔离 |

```bash
docker run -d --name web2 -P nginx:1.27
docker port web2              # 查自动分配的端口：80/tcp -> 0.0.0.0:32768
ss -lntp | grep 32768         # 宿主机上确认端口真的在听
```

高频坑：容器内服务监听 127.0.0.1 时，端口映射后外部照样访问不到——容器里必须监听 0.0.0.0。应用配置文件里 bind 地址这一行，是端口映射排错的第一嫌疑。

## 十、连接篇：exec vs attach（进容器的两种方式）

| 对比 | docker exec | docker attach |
| --- | --- | --- |
| 本质 | 在容器里新开一个进程（如 bash） | 把你的终端接到容器 1 号进程上 |
| exit 之后容器 | 继续运行（1 号没受影响） | 往往直接把容器退出（你杀掉了 1 号） |
| 输出 | 只看到新进程的输出 | 能看到 1 号进程的全部历史+实时日志 |
| 使用建议 | 日常进容器排查看文件，用它 | 几乎只在想“盯”主进程输出时用 |

```bash
docker exec -it web1 bash          # 标准进入姿势（精简镜像换 sh）
docker exec web1 cat /etc/os-release   # 不进去，直接执行单条命令（脚本常用）
docker attach web1                 # 小心！退出用 Ctrl+P 然后 Ctrl+Q 脱离
                                   # 直接 exit 等于让 1 号进程退出=容器停止
```

- 记忆法：exec 是“派人进去”，attach 是“附身”。附身的人一走，躯壳就倒。课程与生产一律推荐 exec，attach 只做了解。

## 十一、查看篇：日志与资源查看命令字典

```bash
docker logs web1                   # 全量日志
docker logs -f web1                # 实时跟踪（= tail -f）
docker logs --tail 100 web1        # 只看最后 100 行
docker logs --since 10m web1       # 只看最近 10 分钟
docker logs -t web1                # 带时间戳（对问题定位很有用）

docker stats                       # 所有容器实时 CPU/内存/IO（动态刷新）
docker stats --no-stream          # 只刷一次（写进脚本用）
docker top web1                    # 容器内进程列表（宿主视角）
docker events                      # 宿主上实时看容器事件流（start/stop/die）
```

| 命令 | 回答的问题 | 类比 |
| --- | --- | --- |
| logs | 应用输出了什么？报了什么错？ | tail -f 应用日志 |
| stats | 每个容器吃多少 CPU/内存？ | top 命令的容器版 |
| top | 容器里跑了哪些进程？ | ps 的容器版 |
| inspect | 这个容器的完整配置是什么？ | 配置档案袋 |
| events | 刚刚容器发生了什么事件？ | 监控摄像回放 |

## 十二、文件篇：容器与宿主互传文件（docker cp）

```bash
# 从容器拷出来：把 nginx 默认首页抓到宿主机改
docker cp web1:/usr/share/nginx/html/index.html ./index.html
vim index.html                     # 宿主机上随便改

# 从宿主机拷进去：改完再塞回去，刷新浏览器即生效
docker cp ./index.html web1:/usr/share/nginx/html/index.html

# 拷整个目录同样支持：
docker cp web1:/etc/nginx ./nginx-conf
```

| 传文件方式 | 命令 | 适合 |
| --- | --- | --- |
| docker cp | 一次性拷进拷出 | 抓配置、塞文件、救急 |
| bind mount | -v /host:/ctr 实时同步 | 开发时挂代码，宿主改容器即生效 |
| named volume | -v volname:/ctr | 数据库等持久化数据 |

- 注意：docker cp 是“拷贝快照”，拷完两边各自独立；-v 挂卷是“实时同步同一份”。要长期共享用 -v，要一次性取用用 cp。

## 十三、清理篇：prune 清理体系与磁盘治理

Docker 用久了磁盘悄悄涨，全是镜像层、停止容器、废弃卷堆出来的。官方给了一套 prune（大扫除）命令：

| 命令 | 清理对象 | 危险等级 |
| --- | --- | --- |
| docker container prune | 所有停止的容器 | 低（停止容器多半没用了） |
| docker image prune | 悬空镜像（<none>） | 低 |
| docker image prune -a | 所有没被容器使用的镜像 | 中（下次 pull 要重新下载） |
| docker network prune | 未使用的自定义网络 | 低 |
| docker builder prune | 构建缓存 | 中（build 变慢） |
| docker volume prune | 未被容器引用的卷 | 极高！卷里是数据，删了救不回来 |

```bash
docker system df                    # 先看总账：镜像/容器/卷/缓存各占多少
docker system df -v                 # 明细版：每个对象占多少
docker container prune -f           # -f 免确认（脚本里用）
docker image prune -a -f            # 大扫除：删掉所有未使用镜像
# ⚠️ docker volume prune 永远不要在生产随手执行！
# 一条大扫除（不含卷）：docker system prune -a
```

磁盘治理三步口诀：先 df 看总账，再 prune 分项清，卷（volume）永远最后看、看清再动。日志撑爆磁盘的另一个入口在第 29 课进阶篇的 log-opts 限制。

## 十四、串联篇：把一个网站从零跑起来的完整操作流

前面十几个命令是散装的零件，这一节把它们按真实工作顺序串成一条线。跟着敲一遍，比背十遍命令都管用（新机器可直接复现）：

```bash
# ① 拉镜像（确认网络与加速器都正常）
docker pull nginx:1.27
# ② 准备数据目录，塞一个自己的首页（数据放宿主，容器随便删）
mkdir -p /data/web && echo '<h1>JF2152 Docker 实战</h1>' > /data/web/index.html
# ③ 一条 run 带全出生配置：后台+命名+端口+卷+自启策略
docker run -d --name web1 -p 8080:80 \
  -v /data/web:/usr/share/nginx/html \
  --restart unless-stopped nginx:1.27
# ④ 验证三连
docker ps --filter name=web1        # Up 状态？端口映射对吗？
curl 127.0.0.1:8080                 # 宿主机先测：应该返回我们的首页
docker logs --tail 5 web1           # 应用日志有没有报错
# ⑤ 进容器做一次体检
docker exec -it web1 bash
  ls /usr/share/nginx/html          # 卷挂上了吗？能看到宿主写的 index.html
  nginx -t                          # 配置文件语法检查
  exit
# ⑥ 日常运维动作演练
docker stats --no-stream web1      # 资源占用一眼
docker restart web1                # 重启不丢数据（卷在宿主）
docker cp web1:/etc/nginx/nginx.conf ./   # 把配置抓出来研究
# ⑦ 下线（数据在 /data/web，容器删了也不心疼）
docker rm -f web1
```

| 步骤 | 命令 | 踩坑点 |
| --- | --- | --- |
| 拉镜像 | pull | 拉不动=加速器没配（回第28课） |
| 起容器 | run -d -p -v | 端口被占；忘了 -d 卡住终端 |
| 验证 | ps / curl / logs | curl 不通先查应用监听 0.0.0.0 |
| 运维 | stats / restart / cp | 改 nginx.conf 后要 restart 容器才生效 |
| 下线 | rm -f | 确认数据在卷里，删容器才安全 |

## 十五、进阶篇：日志限制 / 数据卷两种 / 自定义网络

### 容器日志限制（不配它，磁盘早晚被日志撑爆）

```bash
# daemon.json 全局默认（对新容器生效）：
{
  "log-driver": "json-file",
  "log-opts": { "max-size": "50m", "max-file": "3" }
}
# 单容器：docker run --log-opt max-size=50m --log-opt max-file=3 ...
# 50m×3=每容器最多 150M；存量容器要 recreate 才生效
```

### 两种数据卷：bind mount vs named volume

| 对比 | bind mount（-v /host:/ctr） | named volume（-v volname:/ctr） |
| --- | --- | --- |
| 位置 | 宿主任意目录 | Docker 管理区 /var/lib/docker/volumes |
| 适合 | 配置文件、开发挂代码 | 数据库数据、纯数据持久化 |
| 权限 | 依赖宿主目录权限/SELinux | Docker 自动处理，更省心 |
| 备份 | 直接拷目录 | docker volume 系列或临时容器打包 |

```bash
docker volume create dbdata && docker volume ls && docker volume inspect dbdata
docker run -d -v dbdata:/var/lib/mysql mysql:8.4      # 数据库用 named volume
docker cp web1:/etc/nginx/nginx.conf ./nginx.conf     # 容器文件拷出来
```

### 自定义网络：容器互访的正确姿势

```bash
docker network create appnet
docker run -d --name mysql --network appnet mysql:8.4
docker run -d --name app  --network appnet myapp:latest
# 同一自定义网络内可直接用容器名互访：app 连 mysql:3306 即可
# （默认 bridge 不支持名字解析；--link 已淘汰，别再学）
```

## 十六、面试题篇（本课题目精讲）

| 高频小坑速查（考你一眼定位） | 原因 | 解法 |
| --- | --- | --- |
| 容器里 date 和宿主差 8 小时 | 镜像默认 UTC 时区 | -v /etc/localtime:/etc/localtime:ro 或 -e TZ=Asia/Shanghai |
| ps -a 里一堆 Exited (0) | 前台进程跑完就退，属正常 | 一次性任务用 --rm；服务类检查启动命令 |
| docker logs 没任何输出 | 应用日志写到了文件而非 stdout | 改应用配置输出到控制台，或 exec 进容器看文件 |
| 容器内无法解析域名 | 容器 DNS 配置问题 | run 时加 --dns 223.5.5.5 或 daemon.json 配 dns |
| exec 进去没有补全/命令极少 | 精简镜像本来就瘦 | alpine 系用 sh，缺什么 apk add 什么 |
| rm 容器重建后数据还在？ | 数据挂了 -v 卷在宿主 | 这正是好习惯；没挂卷的数据已随容器蒸发 |

- Q1 docker create 和 docker run 的区别？——run = create + start 一步到位；create 只生成容器配置不启动，适合先批量准备好再择机启动的场景。

- Q2 stop 和 kill 的区别？——stop 先发 SIGTERM 给 10 秒优雅善后，超时才 SIGKILL；kill 直接 SIGKILL。容器 Exited (137) 通常就是被 SIGKILL 的痕迹。

- Q3 exec 和 attach 的区别？——exec 在容器里新开进程，exit 不影响容器；attach 接到 1 号进程上，exit 可能把容器带停。日常一律用 exec。

- Q4 容器端口映射后外部访问不通，怎么排查？——① ss -lntp 确认宿主端口在听；② docker port 看映射关系；③ curl 容器 IP:端口 验证服务本身；④ 检查应用是否监听 0.0.0.0 而不是 127.0.0.1。

- Q5 docker cp 和 -v 挂卷的区别？——cp 是一次性拷贝快照，两边独立；-v 是持续挂载同一目录，实时同步。长期共享用卷，一次性取放用 cp。

- Q6 如何批量清理停止的容器？——docker container prune；连同镜像/网络/构建缓存的大扫除是 docker system prune（加 -a 连未使用镜像一起清）；volume prune 因涉及数据必须人工确认。

- Q7 save/load 和 export/import 到底选哪个搬数据？——迁移镜像（含历史层和标签）用 save/load；想把改好的容器扁平化成一个精简新镜像用 export/import。日常备份迁移一律首选 save/load。

- Q8 docker run 忘了加 -p，容器起了但访问不到，除了删掉重来还能补救吗？——run 的网络参数不能事后改；要么 docker rm 后带正确参数重建（数据在卷里无损失），要么临时用 --network host 方案规避。这也说明 run 前先想清楚参数的必要性。

- Q9 写运维脚本时最常用的三个容器命令组合是什么？——docker ps -q 列运行容器 ID（配合 rm/stop 批量操作）、docker inspect -f 取单一字段（取 IP/状态）、docker stats --no-stream 采一次资源数据。会取单字段比翻 JSON 快十倍。

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| run 七参数 | -d 后台 --name -p 端口 -v 卷 --restart |
| 生命周期 | run 起 / stop 关 / start 再启 / rm 销毁 |
| 四查 | logs -f / inspect / stats / top |
| 数据保命 | -v 卷 > commit > export |

口诀：run 七参定乾坤，ps -a 看生死；exec -it 进去逛，logs inspect stats 查；save load 搬镜像，export import 拍快照；数据不丢靠 -v。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
