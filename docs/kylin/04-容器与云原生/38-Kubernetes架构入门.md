---
tags:
  - kylin
  - v10
  - jf2152
---

# 第38课 Kubernetes架构入门

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 为什么编排 → 整体架构 → 组件分工 → Pod 概念（第 38 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件10/11《Kubernetes云计算平台实战》（1.36.x）

## 一、概念篇：为什么有了 Docker 还要 K8s（编排的意义）

| 只有 Docker | 加上 K8s | 类比 |
| --- | --- | --- |
| 容器挂了要人重启 | 自动重启、自动迁移到健康节点 | 自愈 |
| 业务翻倍要手动扩 | 一条命令/自动伸缩副本 | 弹性 |
| 容器 IP 漂忽不定 | Service 稳定入口+负载均衡 | 服务发现 |
| 发版靠人肉 save/搬镜像 | 滚动更新/一键回滚 | 发布自动化 |

- 一句话：Docker 管“单机跑容器”，K8s 管“成百上千台机器上的容器集群”——编排（Orchestration）。本课程以 1.36.x 版本为准。

## 二、原理篇：集群架构与组件分工

![Kubernetes架构入门](../images/38/image1.png)

图：控制平面与工作节点

| 控制平面组件 | 职责 | 类比 |
| --- | --- | --- |
| kube-apiserver | 唯一入口，认证鉴权+读写 etcd | 公司总前台 |
| etcd | 分布式 KV 库，存整个集群状态 | 档案室 |
| kube-scheduler | 决定 Pod 放哪个节点（资源/亲和性） | 排班调度员 |
| controller-manager | 控制器集合，让实际状态逼近期望状态 | 各车间主任 |

| Node 节点组件 | 职责 |
| --- | --- |
| kubelet | 节点管家：按 API 指令拉起/监控本机 Pod |
| kube-proxy | 实现 Service 的转发规则（iptables/IPVS） |
| 容器运行时 | containerd 等，真正跑容器（docker 已退出 K8s 直接对接） |

- 声明式 API 一句话：你不指挥“怎么干”（命令式），只声明“要什么状态”（3 个副本），控制器永不停歇地把现实扳向期望——这是 K8s 一切机制的灵魂。

## 三、概念篇：Pod——最小调度单位

- Pod = 一组共享网络/存储的容器（通常 1 个主容器+边车）。为什么不直接调度容器？因为 K8s 把“一个应用实例”整体看待：同 Pod 容器共享 IP、可共用卷、同生共死。

- K8s 与 Docker Swarm 对比：Swarm 轻量够用但生态停滞；K8s 复杂却是事实标准（企业/云厂商全押注）。学 K8s 就是学就业市场的通用语。

## 进阶篇：请求全链路 / 声明式 vs 命令式 / 核心资源地图

### 一条 kubectl 命令的完整旅程（理解组件如何协作）

```bash
kubectl apply -f web.yaml
  → ① kubectl 把 YAML 提交到 API Server（HTTPS+证书认证）
  → ② API Server 校验+鉴权 → 写入 etcd（期望状态落库）
  → ③ Deployment 控制器发现“要3个副本”→ 创建 ReplicaSet → 生成 Pod 记录
  → ④ Scheduler 给每个 Pod 挑节点（过滤资源不足的→打分）→ 绑定节点
  → ⑤ 对应节点的 kubelet 看到分给自己的 Pod → 调运行时拉镜像起容器
  → ⑥ kube-proxy 在所有节点下发 Service 转发规则
# 全程没人“执行命令”，全是控制器监听 etcd 变化自动扳正——这就是控制循环
```

| 命令式 vs 声明式 | 例子 | 特点 |
| --- | --- | --- |
| 命令式 | docker run ...（直接干） | 快，但状态无法追溯、无法自动恢复 |
| 声明式 | YAML 声明期望 + 控制器对齐 | 可回滚可审计，挂了自动重建 |

### 核心资源地图（后面课程的导航图）

| 资源 | 一句话 | 哪课细讲 |
| --- | --- | --- |
| Pod | 最小调度单位 | 第 41/42 课 |
| Deployment | 无状态应用管家（副本/滚动更新） | 第 42 课 |
| Service | 稳定访问入口 | 第 42 课 |
| Namespace | 资源隔离分组 | 第 41 课 |
| ConfigMap/Secret | 配置与敏感信息 | 第 42 课 |
| CronJob | 定时任务 | 第 42 课进阶 |

## 四、演进篇：容器编排的十年江湖（为什么最后是 K8s 赢了）

### 单机 Docker 的七个天花板（编排要解决的痛点清单）

Docker 只回答了两个问题：环境怎么打包（镜像）、容器怎么跑（docker run）。但真实业务是几十个微服务跑在几十台机器上，单机 Docker 的天花板马上就到：

| 单机 Docker 的痛 | 具体表现 | K8s 的解药 |
| --- | --- | --- |
| 容器死了没人管 | 半夜进程崩了，用户先发现 | kubelet 自动重启+Deployment 重建 |
| 机器挂了服务断 | 宿主机宕机，容器不会自己搬家 | 控制器检测到节点失联，Pod 迁到健康节点 |
| 扩容靠人肉 | 业务高峰一台台敲 docker run | 一条 scale 命令/HPA 自动伸缩副本 |
| IP 变来变去 | 容器重启 IP 就换，前端找不到后端 | Service 稳定虚拟 IP + DNS 服务发现 |
| 负载不均 | 有的机器挤爆、有的空转 | Scheduler 按资源打分分配 Pod |
| 发布提心吊胆 | 整批替换，坏了回不去 | 滚动更新+一键回滚 |
| 多机网络孤岛 | 跨主机容器互通要自己搭 | CNI 插件统一组网 |

- 记忆抓手：编排 = 调度（放哪）+ 自愈（挂了兜底）+ 服务发现（怎么找到）+ 弹性（随流量伸缩）四件事，所有编排器都在卷这四件。

### 编排器竞争史（2013-2018 三国杀）

K8s 不是唯一的编排器，2015 年前后曾有三家正面竞争，最终 K8s 一统江湖。了解这段历史，面试聊“为什么选 K8s”才有底气：

| 编排器 | 出身与原理 | 结局 |
| --- | --- | --- |
| Docker Swarm | Docker 官方出品，一条命令组集群，学习成本最低 | 2021 停止主线开发，生态停滞 |
| Apache Mesos | 数据中心级资源池（先于 K8s 思想），Marathon 做调度 | 被 K8s 蚕食，Twitter 等大厂已迁走 |
| HashiCorp Nomad | 轻量通用调度器，也能跑虚拟机/二进制 | 小众存活，仅限 HashiCorp 生态用户 |
| Kubernetes | Google 十五年 Borg 内部经验开源化，2014 年发布 | 事实标准：云厂商/企业/招聘全押注 |

- K8s 赢的核心原因：①声明式 API + 控制器模型的架构天花板高；② Google 亲自带货；③ 2015 年捐给中立基金会 CNCF，所有厂商敢一起共建。

### 版本怎么选（课堂与生产都说得清）

| 场景 | 建议 | 理由 |
| --- | --- | --- |
| 课堂实验 | 跟课件一致的 1.36.x | 命令输出与笔记一一对应，少踩版本差异坑 |
| 企业生产 | 次新版（N-1 稳定版） | 新特性已沉淀、社区补丁充分 |
| 升级原则 | 逐个小版本升级，先测环境 | 跨大版本直升风险高，证书/接口废弃要过桥 |

### CNCF 生态地图（Landscape 不用背，认得这几个就够）

CNCF（云原生计算基金会）旗下有上千个项目，全背是坑。学员只需认识下面这张“常用毕业项目”表——它们几乎会出现在每一个生产集群里：

| 项目 | 干什么 | 在集群里的位置 |
| --- | --- | --- |
| Kubernetes | 编排大脑 | 整个集群本体 |
| etcd | 分布式 KV 存储 | 控制平面的“数据库” |
| containerd | 容器运行时 | 每个节点上跑容器 |
| Prometheus | 指标监控+告警 | 采集节点/Pod 的 CPU 内存 QPS |
| Grafana | 监控大盘 | 把 Prometheus 数据画成图表 |
| Envoy / Istio | 服务网格（七层流量治理） | 微服务灰度/熔断/加密的进阶方案 |
| CoreDNS | 集群内部 DNS | Service 名字 → ClusterIP 的解析 |
| Helm（孵化） | K8s 的包管理器 | 一条命令装一套中间件（类似 yum） |

- 生态判断口诀：监控找 Prometheus 系、网关找 Ingress/Envoy 系、打包找 Helm 系——先记住“家族”，面试聊生态不露怯。

## 五、深挖篇：kube-apiserver 与 etcd（控制平面的心脏）

### kube-apiserver：唯一的门（所有读写都从它过）

apiserver 是集群里唯一能读写 etcd 的组件，监听 6443 端口。kubectl、Dashboard、节点上的 kubelet、各控制器——所有人干活都得先“进这扇门”，过四道关卡：

```bash
# 一条请求在 apiserver 内部的流水线（面试常问）
kubectl delete pod web-abc
  ① 认证 Authentication：你是谁？（客户端证书 / token / ServiceAccount）
  ② 鉴权 Authorization：你能不能干这件事？（RBAC：角色->权限）
  ③ 准入 AdmissionControl：允许但要不要改/拦？（配额、默认值注入、安全策略）
  ④ 写入 etcd：状态变更持久化，再通过 watch 推送给订阅者
# 四步全过才生效——所以排错时先确认自己“在哪一关被拦”：
#   认证失败报 Unauthorized；鉴权失败报 Forbidden（看 Role 绑定）
```

| apiserver 四道关卡 | 检查什么 | 被拦时的典型报错 |
| --- | --- | --- |
| 认证 Authentication | 身份是否可识别（证书/Token） | Unauthorized / 401 |
| 鉴权 Authorization | 有没有权限做这个动作（RBAC） | Forbidden / 403 |
| 准入 Admission | 是否符合集群策略（配额/默认值） | admission webhook denied 等 |
| 落库 etcd | 校验字段合法后持久化 | validation 报字段错误 |

- apiserver 本身无状态、可水平起多副本挂负载均衡——这就是生产高可用集群的基石。它挂了集群变“只读甚至全停”，但已运行的 Pod 不受影响（kubelet 继续管容器）。

### etcd：集群唯一的“真相库”

etcd 是分布式键值数据库，用 Raft 协议保证强一致，K8s 把你声明的每个 Deployment、每个 Pod 的记录全存在里面。一旦 etcd 数据没了，集群等于失忆——所以 etcd 备份是运维红线：

| etcd 关键点 | 说明 | 对学员的意义 |
| --- | --- | --- |
| 谁连它 | 只有 kube-apiserver 直连（其他组件一律不许） | 排错时别想着绕过 apiserver 查 etcd |
| 强一致 Raft | 写入需要多数派确认才返回成功 | 生产至少 3 台（奇数台），坏 1 台不丢数据 |
| watch 机制 | 数据一变，实时推送给订阅的控制器 | 控制循环的“消息源”就是它 |
| 端口 2379/2380 | 2379 客户端读写，2380 节点间同步 | 备份/恢复命令要指定证书访问 |
| 数据要备份 | 快照 snapshot save + 异地存放 | 第 43 课有实操 |

## 六、深挖篇：Scheduler 与 Controller Manager（大脑的两个半球）

### kube-scheduler：只决策、不干活的调度员

scheduler 做的事只有一件：给每个还没分节点的 Pod 挑个最合适的节点。它两阶段打分，选完只把结果“写回”API Server（绑定），真正起容器的是 kubelet：

| 调度两阶段 | 做什么 | 举例 |
| --- | --- | --- |
| ① 过滤 Filtering | 淘汰不合格节点：内存不够/端口冲突/污点不兼容/亲和性不满足 | Pod 要 4G，只有 2G 的节点直接出局 |
| ② 打分 Scoring | 给合格节点打分择优：剩余资源/镜像是否已缓存/分散度 | 俩节点都够用，选资源更富余的那个 |
| ③ 绑定 Bind | 把“Pod→节点”的决定写回 apiserver | kubelet 监听到绑定事件，开始拉镜像 |

```bash
# 一个 Pod 一直 Pending？先看调度失败的真实原因：
kubectl describe pod web-abc | grep -A3 Events
#   FailedScheduling: 0/3 nodes are available: 3 Insufficient memory
#   ↑ 这行会明确告诉你：3 个节点全部因为内存不够被过滤掉
# 处理三板斧：扩节点 / 减 requests / 删掉没用的 Pod 腾资源
```

### kube-controller-manager：几十个“车间主任”的集合

controller-manager 里跑着几十个控制器，每个控制器只盯一种资源的期望与实际差距，然后自动修正（这个循环叫 Reconcile 调谐）。认识最常用的五个：

| 控制器 | 盯什么 | 自动做什么 |
| --- | --- | --- |
| Deployment 控制器 | 副本数/版本是否与声明一致 | 创建 ReplicaSet、驱动滚动更新 |
| ReplicaSet 控制器 | Pod 数量对不对 | 少了就建新 Pod，多了删多余 |
| Node 控制器 | 节点心跳是否超时 | 失联超时标记 NotReady、驱逐其上的 Pod |
| Endpoint(Slice) 控制器 | Service 后端 Pod 变化 | 动态维护“Service→Pod IP”名单 |
| Job 控制器 | 任务是否跑完 | 失败重试、跑完收尾 |

- 一句话记住控制循环：观察（读实际状态）→ 比对（与期望状态算差值）→ 行动（增删改资源）→ 再观察，永不停歇。K8s 所有“自动化”都来自这个朴素循环。

## 七、深挖篇：Node 节点三大组件（干活的一线）

### kubelet：节点大管家（每台 Node 必跑）

- 核心职责：监听“分到自己节点”的 Pod → 调容器运行时拉镜像/起容器 → 持续执行探针 → 上报节点与 Pod 状态给 apiserver。容器崩了它负责重启（restartPolicy）。

- 静态 Pod：kubelet 还会扫描 /etc/kubernetes/manifests 目录，把里面的 YAML 直接拉起——控制平面组件（apiserver/etcd/scheduler）就是以静态 Pod 形式存在的，kubeadm 部署的集群改这里就能改控制面。

```bash
# kubeadm 集群的控制平面 = 静态 Pod（master 上看）：
ls /etc/kubernetes/manifests
#   etcd.yaml  kube-apiserver.yaml  kube-controller-manager.yaml  kube-scheduler.yaml
crictl ps | grep -E 'apiserver|etcd|scheduler'
#   ↑ 控制平面组件不是装在系统里的服务，而是 kubelet 管的容器！
```

### kube-proxy：Service 规则的“施工队”

kube-proxy 不转发流量本身，它在每个节点上把 Service 的访问规则写进内核（iptables 或 IPVS）。任何流量想访问 Service，都由内核按这些规则转发到真实 Pod：

| 模式 | 原理 | 优缺点 |
| --- | --- | --- |
| iptables（默认） | 逐条匹配内核规则链，线性查找 | 简单可靠；Service 一多规则爆炸、性能下降 |
| IPVS（推荐） | 内核哈希表+真实负载均衡算法（rr/lc/sh） | 千级 Service 依旧快；需加载 ip_vs 模块 |
| userspace（远古） | 走用户态代理进程转发 | 已淘汰，知道即可 |

### 容器运行时：containerd（真正搬砖的）

- K8s 1.24 起移除 dockershim，运行时标准是 CRI 接口，containerd 成为主流（它本就是 Docker 内核拆出来的工业件）。kubelet 通过 CRI 调 containerd 拉镜像、创建容器。

- pause 基础容器：每个 Pod 里有个不干活的 pause 容器，它持有 Pod 的网络命名空间（IP/端口），其他容器加入共享——这就是“同 Pod 共享 IP”的实现机关，面试高频考点。

## 八、地图篇：核心资源生活类比（一张表建立全局感）

后面课程会逐个实战这些资源。现在先用生活类比把它们串成一张地图——以后看到任何资源名，先想它对应现实里的什么角色：

| 资源 | 生活类比 | 一句话职责 | 关键词 |
| --- | --- | --- | --- |
| Pod | 一个员工工位 | 最小调度单位，内容器同 IP 同生死 | 共享网络/存储 |
| ReplicaSet | 考勤机 | 盯着 Pod 数量恒定，少了补多了裁 | 保副本数 |
| Deployment | 部门经理 | 管版本发布/回滚，RS 的上级 | 滚动更新 |
| Service | 前台总机 | 稳定入口，按标签转发给后端 Pod | ClusterIP/负载均衡 |
| Ingress | 公司大门+导视牌 | 按域名/路径把外部流量分给各 Service | 七层路由 |
| Namespace | 部门/楼层 | 资源隔离分组，不同部门互不打扰 | 资源配额边界 |
| ConfigMap | 员工手册 | 普通配置文件，与镜像解耦 | 挂载/环境变量 |
| Secret | 保险柜 | 密码/证书等敏感信息（base64 编码） | imagePullSecrets |
| PV / PVC | 仓库与租仓合同 | 持久化存储：PV 是仓库，PVC 是申请单 | 存储抽象 |
| StatefulSet | 固定座位员工 | 有身份有序号的部署（数据库类） | 稳定域名/顺序启停 |

## 九、思想篇：声明式 API 再深一层（K8s 的灵魂）

| 维度 | 命令式（docker run / create） | 声明式（apply + 控制器） |
| --- | --- | --- |
| 你写什么 | 怎么做：一步步执行动作 | 要什么：YAML 描述最终状态 |
| 系统记什么 | 什么都不记，做完即忘 | 期望状态存进 etcd，永久留档 |
| 出错怎么办 | 人工介入修复 | 控制循环自动把现实扳向期望 |
| 换人接手 | 只好看历史命令猜 | YAML 就在 Git 里，一目了然 |
| 批量与审计 | 难 | 天然支持 GitOps、变更可回溯 |

```bash
# 声明式的直观体验：手滑删掉一个 Pod 会发生什么？
kubectl delete pod web-abc
#  → ReplicaSet 控制器发现实际 2 个 < 期望 3 个
#  → 立刻新建一个 Pod 补上（新 IP，Service 自动跟上）
# 你没有“重建”任何东西——是控制器替你完成了自愈。
# 同理：手动改容器参数会被扳回 YAML 声明的样子（防止配置漂移）
```

- 面试金句：K8s 不执行命令，它维护状态。期望状态（spec）与实际状态（status）分离，由控制器循环 Reconcile 缩小两者差距——这是它能自愈、能滚动的根因。

## 十、架构篇：生产集群形态与规模参考

| 形态 | 组成 | 适用 |
| --- | --- | --- |
| 单 Master | 1 控制平面 + N 工作节点 | 学习/测试/极小业务（控制面挂=全停运维） |
| 三 Master 高可用 | 3 控制平面 + LB 均衡 6443 + N 工作节点 | 生产标准形态（坏 1 台照常运维） |
| 托管版（ACK/EKS/GKE） | 云厂商管控制面，你只管节点 | 企业不想运维 etcd/证书时的省心选择 |

```bash
# 三 Master 高可用的流量走向（理解 HA 的关键就是“API Server 前面挂 LB”）
kubectl / kubelet ──> LB(VIP:6443) ──> master1/master2/master3 的 apiserver
etcd：3 节点强一致（Raft 多数派），坏 1 台可读写，坏 2 台只读
# 经验数字（面试够用）：
#   单集群上限参考 5000 节点 / 15 万 Pod（官方压测口径）
#   中小企业常见规模：3~50 节点，三 Master 起步
```

| 组件 | 最低配置建议 | 说明 |
| --- | --- | --- |
| Master（控制平面） | 2C 4G 起 | apiserver/etcd 是吃内存大户 |
| Node（工作节点） | 4C 8G 起 | 按业务 Pod 密度往上加 |
| etcd 磁盘 | SSD 强烈建议 | etcd 写入延迟敏感，机械盘会拖垮集群 |

## 十一、预习篇：K8s 资源类别全景（先混个脸熟）

K8s 里一切皆“资源/对象”。不用背，先按五大类建立框架，后面课程遇到哪个讲哪个。课堂上用 kubectl api-resources 能列出当前集群支持的全部资源类型：

| 类别 | 代表资源 | 解决什么 |
| --- | --- | --- |
| 工作负载类 | Pod / Deployment / StatefulSet / DaemonSet / Job / CronJob | 应用怎么跑、跑几份、怎么更新 |
| 发现与负载均衡 | Service / Ingress / EndpointSlice | 流量怎么进来、怎么转发 |
| 配置与存储 | ConfigMap / Secret / PV / PVC / StorageClass | 配置、敏感信息、数据持久化 |
| 集群管理 | Namespace / Node / ResourceQuota / LimitRange | 隔离、节点、资源限额 |
| 安全类 | ServiceAccount / Role / RoleBinding | 谁能访问什么（RBAC 权限） |

```bash
# 列出集群支持的所有资源类型（预习神器）
kubectl api-resources            # NAME/SHORTNAMES/APIVERSION/KIND
kubectl explain pod.spec         # 查字段说明书，写 YAML 忘字段时用
# 短名速记：po=Pod  deploy=Deployment  svc=Service  ns=Namespace  no=Node
```

- DaemonSet 补一句：每个节点固定跑一个（日志采集、网络插件就是这种形态），第 42 课对照实战。

## 十二、澄清篇：新手五大误解（提前排雷）

| 误解 | 真相 | 纠正建议 |
| --- | --- | --- |
| “K8s 是 Docker 的升级版” | 不是。K8s 是编排层，Docker/containerd 是运行时层，分工不同 | 记住分层：编排层（K8s）→ CRI（接口）→ 运行时（containerd）→ 容器 |
| “会 docker 就会 K8s” | 模型完全不同：命令式 vs 声明式，单机 vs 集群 | 学 K8s 先换脑子：想“声明状态”，别想“敲命令” |
| “Pod 就是一个容器” | Pod 是容器组合的最小单位，可以 1 个也可以多个（边车） | 把 Pod 理解为“逻辑主机”，容器才是进程 |
| “Service IP 能 ping 通就正常” | ClusterIP 是虚拟 IP，由 iptables/IPVS 规则实现，ping 通否看实现 | 测 Service 用 curl 访问端口，别迷信 ping |
| “YAML 背不下来学不了” | 没人背 YAML，官方文档+explain+dry-run 生成再改 | 掌握五段式结构，字段随用随查 |
| “生产就用单 Master 省事” | 单控制面挂了就无法运维（不能发布/自愈） | 生产至少 3 Master + LB，或直接用云托管控制面 |
| “集群组件越多越高级” | 按需选件：监控/Prometheus、网关/Ingress、打包/Helm | 先跑通核心链路，再按业务逐步加生态件 |

- 再澄清一个高频疑问：为什么 kubeadm 部署后 master 不跑业务 Pod？——因为有污点（taint）把业务 Pod 挡住了，第 40 课污点专题会讲怎么放行。

## 十三、实验篇：本课验证命令（课后在实验集群跑一遍）

```bash
# ① 看控制平面组件（都是静态 Pod，跑在 master 上）
kubectl get pods -n kube-system
#   kube-apiserver-master1 / etcd-master1 / scheduler / controller-manager

# ② 看每个节点的 kubelet / kube-proxy 版本与状态
kubectl get nodes -o wide
kubectl get pods -n kube-system -l k8s-app=kube-proxy -o wide

# ③ 感受控制循环：删一个系统 Pod 看它被自动重建
kubectl get pods -n kube-system | grep coredns
kubectl delete pod <coredns的Pod名> -n kube-system
kubectl get pods -n kube-system -w      # 观察： Terminating → Pending → Running
#   ↑ 新 Pod 名字变了、IP 变了，但服务没断——这就是声明式自愈
```

| 实验动作 | 观察点 | 对应本课知识 |
| --- | --- | --- |
| delete 一个 coredns Pod | 自动重建、新名字新 IP | 控制器循环/自愈 |
| 看 kube-system 的 Pod 列表 | 控制平面组件全是 Pod 形态 | 静态 Pod 机制 |
| kubectl get nodes -o wide | VERSION/OS/CONTAINER-RUNTIME 列 | Node 三大组件 |
| kubectl api-resources | 资源类型五大类 | 资源全景地图 |

## 十四、面试篇：架构高频 14 问（先背关键词）

| 面试题 | 参考答案要点 |
| --- | --- |
| K8s 和 Docker 的关系？ | Docker 解决单机打包运行；K8s 做跨机集群的调度/自愈/伸缩/服务发现，用 containerd 作运行时 |
| 控制平面四大组件职责？ | apiserver 唯一入口；etcd 存状态；scheduler 决定 Pod 放哪；controller-manager 让实际逼近期望 |
| 为什么所有组件都连 apiserver 而不直接连 etcd？ | 统一认证鉴权/准入/并发控制/审计；etcd 只有一个写入方，避免竞争 |
| etcd 为什么要 3 台？ | Raft 强一致需要多数派（2n+1），3 台容错 1 台，5 台容错 2 台 |
| scheduler 两阶段调度？ | 先过滤（淘汰不满足资源的节点）再打分（择优绑定） |
| kubelet 干什么？ | 监听本节点 Pod、调运行时起容器、执行探针、上报状态；还管静态 Pod |
| Pod 为什么不直接叫容器？ | Pod 是一组共享网络/存储的容器组合，把“一个应用实例”整体调度 |
| pause 容器的作用？ | 持有 Pod 网络命名空间，其他容器加入共享，实现同 Pod 同 IP |
| 声明式和命令式区别？ | 声明式只描述期望状态，控制器持续对齐；可自愈、可回滚、可审计 |
| 控制循环（Reconcile）是什么？ | 观察实际状态→与期望比对→行动修正，循环往复 |
| apiserver 挂了业务还能跑吗？ | 已运行的 Pod 不受影响，但不能发布/伸缩/自愈 |
| kube-proxy 两种模式？ | iptables（线性规则，量多变慢）与 IPVS（哈希表+LB 算法，大规模推荐） |
| 生产高可用怎么排？ | 3 Master + LB 挂 6443；etcd 奇数台；可考虑云托管控制面 |
| K8s 编排四大能力？ | 自愈、弹性伸缩、服务发现与负载均衡、滚动更新与回滚 |
| 组件间怎么感知彼此变化？ | watch etcd 事件机制：apiserver 推送变更，控制器/调度器/kubelet 各自监听各自关心的资源 |
| 为什么控制器不盯着 Pod 本身？ | 控制器只盯 etcd 里的记录，kubelet 才管容器实体——分层解耦，状态单一可信 |

## 十五、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 编排四能力 | 自愈/弹性/服务发现/滚动发布 |
| 控制平面 | API Server 门 + etcd 库 + Scheduler 调度 + Controller 扳正 |
| Node 三件 | kubelet 管家 / kube-proxy 转发 / 运行时跑容器 |
| Pod | 最小调度单位，内容器同 IP 同生死 |
| apiserver 流水线 | 认证→鉴权→准入→写 etcd，四关全过才生效 |
| 调度两阶段 | 先过滤淘汰，再打分择优 |
| 静态 Pod | /etc/kubernetes/manifests 由 kubelet 直接拉起，控制平面住这里 |
| CNCF 常用件 | Prometheus 监控 / CoreDNS 解析 / Helm 包管理 |

口诀：大门 apiserver，真相存 etcd，调度找 scheduler，扳正靠 controller；节点 kubelet 管家忙，proxy 转发运行时扛；声明式要三副本，控制器日夜保平安。apiserver 四关卡记牢：认证鉴权准入再落库；scheduler 两步走：先过滤、再打分；pause 容器握网络，同 Pod 同 IP 靠它托。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
