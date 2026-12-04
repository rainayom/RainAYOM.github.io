---
tags:
  - kylin
  - v10
  - jf2152
---

# 第42课 核心资源Pod-Service-Controller

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 探针 → Service 类型 → Deployment 滚动更新 → ConfigMap/Secret（第 42 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件10/11《Kubernetes云计算平台实战》（1.36.x）

## 一、原理篇：Pod 探针（健康检查三兄弟）

| 探针 | 问什么 | 失败后果 |
| --- | --- | --- |
| livenessProbe 存活 | 还活着吗 | 杀掉重建容器 |
| readinessProbe 就绪 | 能接客了吗 | 摘出 Service，不接流量 |
| startupProbe 启动 | 起完了吗（给慢应用宽限） | 成功前不跑另外两个探针 |

livenessProbe:   httpGet: path: /healthz   port: 8080   # 方式1: HTTP 返回 2xx/3xx 算健康   initialDelaySeconds: 10     # 启动后等10秒再开始探测   periodSeconds: 5            # 每5秒探一次   failureThreshold: 3         # 连败3次才判死(防抖) # 其他方式: tcpSocket(端口通即可) exec(命令返回0即健康)

## 二、原理篇：Service 三种类型

| 类型 | 暴露方式 | 场景 |
| --- | --- | --- |
| ClusterIP（默认） | 集群内部虚拟 IP | 内部服务互访（数据库/缓存） |
| NodePort | 每节点开 30000-32767 端口 | 临时对外/测试 |
| LoadBalancer | 云厂商 LB 自动绑定 | 云上正式对外 |

apiVersion: v1 kind: Service metadata: name: web-svc spec:   type: NodePort   selector: app: web          # 按标签找到后端 Pod（必须对上!）   ports:   - port: 80                  # Service 自身端口     targetPort: 8080          # Pod 容器端口     nodePort: 30080           # 节点对外端口(不填随机) kubectl get svc web-svc       # 看 PORT(S) 与 CLUSTER-IP

## 三、实战篇：Deployment 滚动更新与回滚

```bash
kubectl apply -f deploy.yaml                  # 声明 3 副本
kubectl scale deployment web --replicas=5     # 弹性扩到5

# 滚动更新：只改镜像即可
kubectl set image deployment/web nginx=nginx:1.30.6
kubectl rollout status deployment/web         # 盯进度
kubectl rollout history deployment/web        # 版本历史
kubectl rollout undo deployment/web           # 一键回滚上一版
```

- 滚动更新原理：新旧 ReplicaSet 并存，按 maxSurge/maxUnavailable 比例逐步替换，全程服务不断。发布出问题的救命稻草就是 rollout undo。

## 四、使用篇：ConfigMap 与 Secret（配置与敏感信息）

```bash
# ConfigMap：普通配置（如 nginx.conf）与镜像解耦
kubectl create configmap web-conf --from-file=nginx.conf
# 挂载使用: volumes: - configMap: name: web-conf

# Secret：密码/证书（base64 存储，RBAC 控制谁能读）
kubectl create secret generic db-pass --from-literal=password='Jfedu@123'
# 环境变量注入: env: - valueFrom: secretKeyRef: name: db-pass key: password
```

- 价值：改配置不用重打镜像——改 ConfigMap 重启 Pod 即可；密码不进代码仓库，安全与规范双达标。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 探针失败反复重启 | 健康检查路径/端口写错 | curl 进容器验证 path 返回码 |
| svc 无 endpoints | selector 与 Pod 标签不匹配 | get pods --show-labels 核对 |
| NodePort 访问不通 | 防火墙拦 30000-32767 | 放行端口段；get svc 确认 nodePort |
| 回滚没版本 | 第一次发布无历史 | revisionHistoryLimit 默认留10版 |

## 进阶篇：资源限额 / Job 定时任务 / initContainer

### Pod 资源 requests 与 limits（防一台吃光全节点）

resources:   requests:              # 调度依据：节点至少要有这么多才肯放     cpu: 250m            # 0.25 核（1000m=1核）     memory: 256Mi   limits:                # 硬顶：CPU 超了被限流，内存超了直接 OOMKill     cpu: 500m     memory: 512Mi

- 没配 limits 的 Pod 是“无上限选手”——一台失控能拖死整个节点。生产规范：所有容器必须带 requests/limits（可用 LimitRange 强制默认值）。

### Job 与 CronJob：跑完就退出的一次性任务

kind: Job        # 一次性任务：备份/数据迁移，跑完 Pod 自动完成 kind: CronJob    # 定时任务（相当于 K8s 内置 crontab） spec:   schedule: "30 23 * * *"          # 每天23:30   jobTemplate:     spec:       template:         spec:           containers:           - name: backup             image: mysql:8.4             command: ["sh","-c","mysqldump -h db jfedu | gzip > /bak/jfedu.sql.gz"] kubectl get cronjob; kubectl create job --from=cronjob/db-bak test-run  # 手动触发一次

### initContainer：正式容器前的“施工队”

initContainers: - name: wait-db   image: busybox   command: ['sh','-c','until nc -z db 3306; do sleep 2; done'] # 所有 init 容器按顺序成功跑完后主容器才启动—— # 常用：等数据库就绪、下载配置、改目录权限，天然解决启动顺序依赖

## 七、原理篇：Pod 生命周期深挖（一个 Pod 的一生）

Pod 不是“起了就完”，它有完整的生命周期状态机。看懂状态机，各种奇怪状态（Pending、CrashLoopBackOff）就有了坐标。下面这张表建议贴在工位上——排错时先对号入座：

| 阶段 | 发生什么 | 常见停留原因 |
| --- | --- | --- |
| Pending | 已被 K8s 接受，还没跑起来 | 调度不出去（资源/污点）或镜像拉取中 |
| ContainerCreating | 镜像已拉到，正在创建容器与网络 | CNI 慢/卷挂载慢 |
| Running | 容器进程运行中（不代表业务健康） | 探针未通过时也不影响 Running |
| Succeeded/Failed | Job 类任务正常退出/异常退出 | 一次性任务的终点 |
| CrashLoopBackOff | 起了崩、崩了起，指数退避重试 | 应用自身错误/配置错/端口占 |
| Evicted / OOMKilled | 被节点驱逐 / 内存超 limits 被杀 | 资源压力/限额设小了 |

```bash
# 一个 Pod 启动时的事件时间线（describe pod 的 Events 自下而上读）：
Successfully assigned prod/web-abc to k8s-node1     # 调度完成
Pulling image "nginx:1.29"                           # 开始拉镜像
Successfully pulled image "nginx:1.29"               # 拉取完成
Created container web                                 # 容器已创建
Started container web                                 # 容器已启动
Started container wait-db                             # init 容器先跑完
# 读 Events 技巧：倒着读，最后一条=当前卡在哪一步
```

- Pod 内部时序：调度 → 拉镜像 → init 容器逐个跑完 → 启动主容器+sidecar → 探针开始工作 → 就绪后加入 Service。每一步失败都会反映成一种“状态词”，状态词就是排错的索引。

- restartPolicy 只有两个来源能改：YAML 里 restartPolicy: Always（默认）/OnFailure/Never。注意 kubelet 只负责容器级重启；节点级迁移靠控制器重建——两级自愈别混为一谈。

## 八、模式篇：initContainer 与 sidecar（两个最常用模式）

| 模式 | 时机与角色 | 典型用途 |
| --- | --- | --- |
| initContainer | 主容器之前按顺序跑完即退出 | 等依赖、准备数据、下配置、改权限 |
| sidecar 边车 | 与主容器同生共死常驻 | 日志收集、代理、监控 agent |
| 对比 | init 是“施工队”，sidecar 是“室友” | 前者干完走人，后者全程陪伴 |

```bash
# sidecar 经典案例：nginx 主容器 + 日志收集边车
spec:
  containers:
  - name: app
    image: nginx
    volumeMounts: [{ name: logs, mountPath: /var/log/nginx }]
  - name: log-shipper            # 边车：共享同一个 logs 卷
    image: busybox
    command: ['sh','-c','tail -F /var/log/nginx/access.log']
    volumeMounts: [{ name: logs, mountPath: /var/log/nginx }]
  volumes: [{ name: logs, emptyDir: {} }]
# 要点：两个容器通过共享卷“隔空协作”——这就是 Pod 存在的意义
```

## 九、深挖篇：探针逐字段与配置错误后果演练

| 字段 | 含义 | 给错会怎样 |
| --- | --- | --- |
| initialDelaySeconds | 启动后等多久再探测 | 太小：应用没起好就被判死反复重启 |
| periodSeconds | 探测间隔 | 太小：探测风暴；太大：故障发现慢 |
| timeoutSeconds | 单次探测超时 | 太小：慢接口被误判失败 |
| failureThreshold | 连续失败几次才判死 | 太小：抖动误杀；太大：故障窗口拉长 |
| successThreshold | 恢复后连续成功几次算就绪 | 一般 1，别乱调 |

```bash
# 三种探测方式一次看全：
livenessProbe:
  httpGet: { path: /healthz, port: 8080 }   # HTTP：2xx/3xx 算活
readinessProbe:
  tcpSocket: { port: 8080 }                  # TCP：端口能连算就绪
startupProbe:
  exec:                                      # 命令：退出码 0 算成功
    command: ['cat', '/tmp/ready']
  failureThreshold: 30
  periodSeconds: 10                          # 最多给 5 分钟启动宽限

# 故障演练（亲手做一遍）：故意写错路径
#   livenessProbe 探 /healthz 但应用没有此接口 → 404 → 容器被反复杀 → CrashLoopBackOff
#   readinessProbe 探错端口 → 探测失败 → Pod 从 Service 摘除 → 访问 503
```

- 配置心法：liveness 宁可宽松（误杀代价大），readiness 可以严格（摘流量代价小）；慢启动应用必配 startupProbe，把 liveness/readiness 的等待压力交给它。

## 十、深挖篇：滚动更新演算（maxSurge 与 maxUnavailable 算给你看）

滚动更新的节奏由两个参数控制：maxSurge（超出期望副本数最多几个）与 maxUnavailable（最多允许几个不可用）。算一遍就懂：

| 参数 | 默认值 | 含义（replicas=10 时） |
| --- | --- | --- |
| maxSurge | 25% | 最多可临时到 12~13 个 Pod（多备着） |
| maxUnavailable | 25% | 同时最多 2~3 个 Pod 处于不可用 |
| 节奏 | - | 起 3 新 → 等 ready → 杀 3 旧 → 循环，直至全换 |

strategy:   type: RollingUpdate   rollingUpdate:     maxSurge: 1              # 每轮最多多起 1 个（资源紧张就调小）     maxUnavailable: 0        # 一个都不许缺（在线业务必配 0，代价是要多占资源） # maxUnavailable: 0 + maxSurge: 1 = 最稳但最慢最占资源的更新方式 # 反之两者都放开 = 更新快但服务容量有波动——按业务容忍度取舍

- 新 Pod 必须 ready 才算数：滚动更新以 readinessProbe 为节拍器——没配就绪探针的 Deployment，新 Pod 一 Running 就被算成功，坏版本照样上线。

## 十一、深挖篇：回滚机制与版本管理

```bash
# 版本管理三连
kubectl rollout history deployment web              # 看有哪些版本
kubectl rollout history deployment web --revision=3 # 看第3版改了什么
kubectl rollout undo deployment web --to-revision=2 # 回到指定版本

# 给版本写“更新说明”（强烈建议养成习惯）：
kubectl annotate deployment web \
  kubernetes.io/change-cause='升级 nginx 到 1.29' --overwrite
kubectl rollout history deployment web   # CHANGE-CAUSE 列就有说明了

# revisionHistoryLimit: 10   # 默认留 10 个旧 ReplicaSet 备回滚
```

| 回滚疑问 | 答案 |
| --- | --- |
| 回滚是回退镜像吗 | 是把整个 Pod 模板退回旧版（镜像+环境变量+配置全套） |
| 能回滚几次 | revisionHistoryLimit 保留几版就能回几版 |
| 回滚会中断服务吗 | 不会，回滚本身就是一次滚动更新 |
| 为什么没历史 | 第一次发布没有旧版；或 limit 设了 0 |

## 十二、深挖篇：Service 四类型与 ExternalName

| 类型 | 流量入口 | 典型场景 |
| --- | --- | --- |
| ClusterIP | 集群内虚拟 IP | 内部互访（默认） |
| NodePort | 每节点 30000-32767 端口 | 测试临时对外 |
| LoadBalancer | 云厂商 LB 公网 IP | 云上正式对外 |
| ExternalName | DNS CNAME 别名 | 把外部服务“伪装”成集群内服务 |

```bash
# ExternalName 案例：代码里访问 mysql.jfedu.svc，实际指到外部 RDS
kind: Service
spec:
  type: ExternalName
  externalName: mydb.mysql.rds.aliyuncs.com
# 好处：迁移数据库时只改这个 Service，业务代码一行不动

# 会话粘性（同一客户端始终打同一 Pod）：
spec:
  sessionAffinity: ClientIP      # 默认 None；有状态会话才需要
```

- NodePort 的真相：每节点都开洞，配 LB 或轮询 DNS 才可用；生产更推荐 Ingress 统一七层入口，NodePort 只做兜底与调试。

- Headless Service 补一句（StatefulSet 的搭档）：spec.clusterIP: None 时不分配 ClusterIP，DNS 直接解析出各 Pod IP——数据库主从互相点名就用它。

## 十三、实战篇：Ingress 七层路由（域名级流量分发）

NodePort 是“四层开洞”，域名、路径、HTTPS 这些七层需求交给 Ingress——它就是集群的统一大门（Nginx/网关形态），把外部流量按规则分发给各 Service：

apiVersion: networking.k8s.io/v1 kind: Ingress metadata: { name: jfedu-ing }  spec:   ingressClassName: nginx        # 使用的 Ingress 控制器   rules:   - host: www.jfedu.com          # 按域名分流     http:       paths:       - path: /         pathType: Prefix         backend: { service: { name: web-svc, port: { number: 80 } } }       - path: /api         pathType: Prefix         backend: { service: { name: api-svc, port: { number: 8080 } } } # 前提：装了 Ingress-nginx 控制器（本质是集群里的 nginx） # 本地测试：curl -H 'Host: www.jfedu.com' <节点IP>   （控制器默认 NodePort 80）

| 问题 | 答案 |
| --- | --- |
| Ingress 和 Service 冲突吗 | 不冲突：Ingress 七层按域名/路径分发给 Service，Service 再转 Pod |
| HTTPS 怎么配 | 创建 tls 类型的 Secret 存证书，spec.tls 引用 |
| 没装控制器会怎样 | Ingress 资源创建了也无人执行，等于没配 |

## 十四、深挖篇：ConfigMap/Secret 挂载三种方式与热更新

配置进容器的路有三条，热更新能力天差地别——选错方式，“改了配置不生效”就会成为你与同事的日常话题：

| 方式 | YAML 关键字 | 配置改动生效方式 |
| --- | --- | --- |
| 环境变量注入 | env.valueFrom.configMapKeyRef | 不热更——需重启 Pod |
| 单文件挂载 | items + subPath | subPath 不热更——需重启 |
| 整目录挂载 | volumes.configMap | 自动热更新（约1分钟内） |

```bash
# 整目录挂载（热更新）案例：
volumes:
- name: conf
  configMap: { name: web-conf }
containers:
- name: web
  volumeMounts: [{ name: conf, mountPath: /etc/nginx/conf.d }]
# 改 CM 后等一会儿新配置进容器；nginx 这类应用还需 nginx -s reload 重读
# Secret 同理：secretKeyRef 注入环境变量，secret 卷挂载文件（权限 400 更稳）
```

## 十五、深挖篇：QoS 三等级（K8s 心里的亲疏远近）

| 等级 | 判定条件 | 资源紧张时 |
| --- | --- | --- |
| Guaranteed | requests == limits 且 CPU/内存都设 | 最亲儿子，最后被驱逐 |
| Burstable | requests < limits 或部分设置 | 中间层，按用量排序驱逐 |
| BestEffort | 什么都不设 | 最先被驱逐，自生自灭 |

- 生产铁律：核心服务配成 Guaranteed（requests=limits）；至少设 requests 让调度器心里有数；BestEffort 只适合临时测试——QoS 等级直接决定节点压力下谁先“被优化”。

- HPA 预告：requests 配好之后，自动伸缩（HPA）才有依据——它盯着 CPU/内存的“实际用量 ÷ requests”百分比来加减速。所以 requests 不是可选项，是弹性体系的地基。

- 配额口算题（面试常出）：节点 8C16G，已有 Pod 共占用 requests 5C10G，新 Pod 要 4C8G 能调度进来吗？——CPU 5+4=9>8 不够，调度器判 Insufficient cpu，Pod 卡 Pending。

## 十六、面试篇：核心资源 14 问

| 面试题 | 参考答案要点 |
| --- | --- |
| Pod 生命周期阶段？ | Pending→ContainerCreating→Running→Succeeded/Failed；异常有 CrashLoopBackOff/Evicted |
| 三个探针区别？ | liveness 失败杀容器；readiness 失败摘流量；startup 成功前不跑前两个 |
| 探针三种方式？ | httpGet（状态码）/tcpSocket（端口通）/exec（退出码0） |
| Deployment 与 RS 关系？ | Deployment 管 RS（版本），RS 管 Pod（数量） |
| 滚动更新原理？ | 新旧 RS 并存，按 maxSurge/maxUnavailable 节奏逐步替换，以 readiness 为节拍 |
| maxUnavailable=0 的意义？ | 更新全程服务容量不减，代价是临时多占资源 |
| 回滚机制？ | rollout undo 回退到旧 ReplicaSet；history 看版本，change-cause 记说明 |
| Service 找 Pod 的原理？ | selector 匹配 labels → endpoints 维护名单 → kube-proxy 写转发规则 |
| NodePort 范围？ | 30000-32767，每节点都开；生产建议 Ingress |
| Ingress 是什么？ | 七层路由规则：按域名/路径把外部流量分给不同 Service，需控制器执行 |
| ConfigMap 热更新？ | 整目录挂载可热更，env/subPath 需重启 |
| Secret 与 ConfigMap 区别？ | Secret 存敏感数据（base64/加密增强），RBAC 控读权限 |
| QoS 三等级？ | Guaranteed/Burstable/BestEffort，驱逐顺序从后往前 |
| OOMKilled 是什么？ | 内存超 limits 被内核杀；调大 limits 或排查内存泄漏 |
| StatefulSet 与 Deployment 最大区别？ | StatefulSet 有稳定名字/域名与顺序性，适配主从类有状态应用 |
| Service 与 Ingress 分工？ | Service 四层稳定入口+负载均衡；Ingress 七层按域名路径统一分发 |
| init 容器与 sidecar 区别？ | init 主容器前跑完即退（施工队）；sidecar 与主容器常驻共存（室友） |
| Pod 稳定访问怎么做？ | 有状态用 StatefulSet+Headless Service 拿稳定域名；无状态靠 Service/Ingress |

## 附录A：另外两个控制器速览（StatefulSet 与 DaemonSet）

| 控制器 | 形态 | 典型对象 |
| --- | --- | --- |
| Deployment | 无身份、可任意增删替换 | Web/API 类无状态服务 |
| StatefulSet | 有固定名字（web-0/1/2）与稳定域名，顺序启停 | MySQL 主从、Kafka、ES 集群 |
| DaemonSet | 每节点固定一个 | 日志采集、监控 agent、CNI |

```bash
# StatefulSet 的两大杀手锏（Deployment 给不了的）：
serviceName: db-svc-headless       # 配合 Headless Service
#   Pod 稳定域名：mysql-0.db-svc.prod.svc.cluster.local
#   重建后名字/域名不变——主从复制靠固定身份寻主
podManagementPolicy: OrderedReady   # 顺序创建（0 好了才建 1）

# DaemonSet：数一数就知道
kubectl get ds -A                  # 每个节点一个采集器
```

- 选型口诀：无状态找 Deployment，要身份找 StatefulSet，要“每节点一份”找 DaemonSet，跑完就走用 Job——四选一想清楚需求就选对了。

## 附录B：本课动手任务单（六连任务）

```bash
# 任务1：完整跑通“Deployment+Service+探针”三件套
kubectl apply -f deploy.yaml    # 带 readiness 探针的 3 副本
kubectl get endpoints web-svc   # 3 个 Pod 就绪后端点=3

# 任务2：故障演练——探针路径写错，观察 CrashLoopBackOff
#   改 liveness 路径为 /wrong 再 apply，watch 重启次数涨

# 任务3：滚动更新节奏观察
kubectl set image deploy/web nginx=nginx:1.30.6
kubectl get pods -w    # 看新旧 Pod 此消彼长

# 任务4：回滚
kubectl rollout undo deploy/web && kubectl rollout history deploy/web

# 任务5：ConfigMap 热更新观察（整目录挂载）
kubectl edit configmap web-conf   # 改内容，1 分钟内进容器 exec 查看

# 任务6：QoS 验证
kubectl get pods -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass
```

| 任务 | 核心观察点 | 预期结论 |
| --- | --- | --- |
| 三件套 | endpoints 数量 | 就绪探针决定入网 |
| 探针演练 | 重启次数 | liveness 误杀现象 |
| 滚动更新 | 新旧交替顺序 | 先起新再杀旧 |
| 回滚 | 镜像版本变化 | undo 即旧 RS 扩容 |
| CM 热更 | 容器内文件变化 | 整目录挂载自动同步 |
| QoS | qosClass 列 | 三种等级一目了然 |

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 探针 | liveness 杀 readiness 摘 startup 宽限 |
| Service | ClusterIP 内部 / NodePort 节点开洞 / LB 云上 |
| 发布 | set image 滚动更新，rollout undo 救场 |
| 配置 | ConfigMap 普通配置，Secret 密码 |
| 生命周期 | Pending→Running→Succeeded/Failed，异常看 Events |
| 滚动节奏 | maxSurge 多备几个，maxUnavailable 允许缺几个 |
| QoS | Guaranteed 亲儿子 / Burstable 中间 / BestEffort 先牺牲 |
| 控制器四选 | 无状态 Deployment / 有身份 StatefulSet / 每节点 DaemonSet / 一次性 Job |

口诀：探针三兄弟管生死，svc 标签选中 Pod；NodePort 三万出头开，滚动更新 undo 回；配置进 cm 密码进 secret，改配置不再造镜像。生命周期看 Events，maxSurge 管多 maxUnavailable 管缺；QoS 定驱逐顺序，控制器按需求四选一。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
