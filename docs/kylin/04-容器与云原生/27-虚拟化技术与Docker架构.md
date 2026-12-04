---
tags:
  - kylin
  - v10
  - jf2152
---

# 第27课 虚拟化技术与Docker架构

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 虚拟化概念 → 容器 vs 虚拟机 → 引擎架构 → 三大概念（第 27 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件7《实战Docker企业虚拟化技术》

## 一、概念篇：虚拟化——把一台变多台

- 虚拟化 = 在一台物理机上用软件“切”出多台互相隔离的机器。没有它：一台服务器只跑一个应用，利用率 10%，电费白烧。

| 虚拟化层级 | 代表 | 类比 |
| --- | --- | --- |
| 硬件级（完全虚拟化） | VMware/KVM | 整套房子出租：带独立厨卫（完整OS），重但隔离强 |
| 操作系统级（容器） | Docker/LXC/Podman | 合租单间：共用厨卫（宿主内核），轻但够用 |
| 应用级 | Java JVM/.NET CLR | 一个房间里摆多张床：程序级隔离 |

## 二、原理篇：容器 vs 虚拟机（必考对比）

| 对比 | 虚拟机 | 容器 |
| --- | --- | --- |
| 内核 | 每个 VM 一个完整内核 | 共用宿主机内核 |
| 体积 | 几十 GB（带OS） | 几十 MB（只带应用+依赖） |
| 启动 | 分钟级 | 秒级 |
| 隔离性 | 强（硬件级） | 相对弱（进程级，共享内核） |
| 类比 | 整租的房子 | 合租的单间 |

- 容器本质 = 被 namespace（六种隔离：PID/网络/挂载/IPC/UTS/用户）圈起来 + 被 cgroups（第 32 课详讲资源限额）管住的普通进程——所以它秒起秒停。

## 三、原理篇：Docker 引擎架构

![虚拟化技术与Docker架构](../images/27/image1.png)

图：docker 命令的处理链路

- 服务端守护进程 dockerd 负责接收 docker 命令，把容器生命周期外包给 containerd，真正创建容器进程的是 runc。镜像的分层存储交给存储驱动（overlay2）与镜像仓库对接。

| 三大概念 | 是什么 | 类比 |
| --- | --- | --- |
| 镜像 Image | 只读模板（应用+依赖打包） | 安装光盘 |
| 容器 Container | 镜像跑起来的实例（可写层） | 装好的系统/运行中的程序 |
| 仓库 Registry | 存镜像的服务器 | 应用商店（Docker Hub/自建 Harbor） |

## 四、使用篇：为什么要学 Docker

| 痛点 | Docker 解法 | 场景 |
| --- | --- | --- |
| 环境不一致（在我机器上是好的） | 镜像把环境和代码一起打包 | 开发/测试/生产统一镜像 |
| 部署慢 | 秒级起容器 | 弹性扩容、CI/CD |
| 资源浪费 | 同机塞几十个容器 | 微服务落地 |

## 五、演进篇：虚拟化技术发展史（四代同堂）

学 Docker 之前先看历史。企业对“一台物理机跑多个业务、互相不干扰”的追求，推动技术一代一代往前走。看懂这条演进线，面试时讲 Docker 的价值就有底气。

| 时代 | 代表技术 | 隔离粒度 | 启动速度 | 资源开销 | 典型场景 |
| --- | --- | --- | --- | --- | --- |
| 物理机时代 | 一台机器只跑一个应用 | 无隔离 | - | 利用率常低于 10% | 早期机房、大型机 |
| 虚拟机时代 | VMware/KVM/Xen | 完整 OS 级 | 分钟级 | 每个 VM 内存数 GB 起步 | 云厂商卖云主机 |
| 容器时代 | Docker/LXC/Podman | 进程级（共享内核） | 秒级 | 只算应用本身的开销 | 微服务、CI/CD |
| Serverless 时代 | 函数计算/Knative | 函数粒度 | 毫秒级弹性 | 按调用计费、不用不花钱 | 事件驱动的短任务 |

- 演进主线一句话：隔离的粒度越来越细、启动越来越快、闲置资源浪费越来越少。

- 注意：容器不是来“取代”虚拟机的。公有云的真实结构是套娃：物理机上开虚拟机（隔离和计费单位），虚拟机里再跑容器（部署单位），各管一层。

类比记忆：物理机=自建房一家独住；虚拟机=整栋楼分套出租；容器=一套房里合租单间；Serverless=钟点房，住一小时付一小时的钱。

## 六、原理篇：Hypervisor 一型二型与 KVM/QEMU/Libvirt

### Hypervisor 的一型与二型

Hypervisor（虚拟机监视器，也叫 VMM）是“站在物理机和虚拟机中间分房子”的那一层软件，按它安装在哪里分成两种类型：

| 类型 | 安装位置 | 代表产品 | 性能 | 常见场景 |
| --- | --- | --- | --- | --- |
| 一型（裸金属型） | 直接装在硬件上，没有宿主 OS | VMware ESXi、KVM、Xen、Hyper-V | 高（少一层转发） | 生产机房、公有云底层 |
| 二型（宿主型） | 先装 Windows/Linux，再装虚拟化软件 | VMware Workstation、VirtualBox | 较低 | 个人电脑做实验、讲师演示 |

- 你现在在笔记本上用 VMware Workstation 开 麒麟 V10 虚拟机做实验，用的就是二型；公司机房里宿主机装 ESXi，那就是一型。面试常问“KVM 是几型？”——KVM 是 Linux 内核模块，直接跑在硬件上，属于一型。

### KVM、QEMU、Libvirt 三者关系（面试常问）

- ① KVM：Linux 内核模块（加载后出现 /dev/kvm），把 Linux 内核变成一型 Hypervisor，负责 CPU 和内存的硬件加速虚拟化。

- ② QEMU：用户态模拟器，负责模拟网卡、磁盘、显卡等整机设备；纯 QEMU 是全软件模拟、非常慢，配上 KVM 加速后就接近物理机性能，合称 KVM/QEMU。

- ③ Libvirt：统一管理接口（virsh 命令行、virt-manager 图形界面、XML 配置文件），把 KVM/QEMU/存储/网络统一管起来，OpenStack 底层调用的也是它。

| 组件 | 角色 | 类比 |
| --- | --- | --- |
| KVM | 内核模块，提供 CPU/内存虚拟化加速 | 汽车发动机 |
| QEMU | 模拟整机设备，跑起 VM 进程 | 车身、方向盘、仪表盘 |
| Libvirt | 统一管理入口（virsh/virt-manager） | 车钥匙 + 中控台 |

```bash
# KVM 宿主机上的常用验证命令
lsmod | grep kvm                     # 看到 kvm_intel/kvm_amd = 内核模块已加载
egrep -c '(vmx|svm)' /proc/cpuinfo   # 结果大于 0 = CPU 开了虚拟化支持
virsh list --all                     # Libvirt 管理的所有虚拟机
```

- 和 Docker 的关系：容器根本不需要 Hypervisor——它共享宿主内核，只靠内核的 namespace 和 cgroups 做隔离与限额，这正是它比虚拟机轻快的根本原因。

## 七、原理篇：容器本质深挖——六种 namespace 逐个讲

前面说“容器 = 被 namespace 圈起来 + 被 cgroups 管住的普通进程”。这一节把六种 namespace 每一种讲透：隔离什么、容器里能看到什么现象、用什么命令验证。

#### 1. PID namespace：进程编号隔离

- 隔离效果：容器里有自己独立的一套进程编号，从 1 开始数。1 号进程就是镜像的启动命令（比如 nginx），容器内 ps 看不到宿主机上的任何进程。

- 重要推论：1 号进程退出，容器就停止。所以“容器里必须有一个常驻前台进程”，这就是第 29 课 docker run 必须理解的第一件事。

```bash
docker run -d --name n1 nginx
docker exec n1 ps -ef    # 容器内看：只有 1 号 nginx 和它的 worker，没有宿主进程
docker top n1            # 从宿主机视角看：其实是宿主上几个普通进程
```

#### 2. NET namespace：网络栈隔离

- 隔离效果：每套网络栈独立——独立的网卡、IP、路由表、iptables、端口空间。所以容器 A 和容器 B 都能监听自己的 80 端口，互不冲突。

- 实现方式：Docker 用 veth pair（一对虚拟网线）一端插在容器里（eth0），另一端插在宿主的 docker0 网桥上，容器流量从网桥出去。

```bash
docker exec n1 ip addr    # 容器里看到 lo + eth0
ip addr | grep veth       # 宿主机上能看到对应的 veth 网线另一头
```

#### 3. MNT namespace：挂载点（文件系统视图）隔离

- 隔离效果：容器有自己独立的挂载表，看到的根目录 / 是镜像展开后的目录，不是宿主机真正的 /。这是“容器里像一台独立机器”的最大功臣。

- 技术鼻祖是 chroot（1982 年就有的“监狱”机制）：把某个目录伪装成根目录，进程跑进去就出不来。容器在 chroot 思想上加上了 mount namespace，做得更彻底。

#### 4. UTS namespace：主机名隔离

- 隔离效果：容器可以有自己的 hostname，改了也不影响宿主机。

```bash
docker exec n1 hostname       # 容器自己的主机名（默认是容器 ID 短位）
docker run -d --hostname web --name n2 nginx
docker exec n2 hostname       # web —— 不再是随机串
```

#### 5. IPC namespace：进程间通信隔离

- 隔离效果：共享内存、信号量、消息队列互相看不见。容器 A 想用共享内存偷看容器 B 的数据？门都没有。

#### 6. USER namespace：用户映射隔离

- 隔离效果：容器内的 root 可以映射成宿主机上的一个普通用户，容器内“为所欲为”到了宿主机上也只是个凡人，大幅降低逃逸危害。Docker 默认不开，生产加固时会用 --userns-remap 开启。

| Namespace | 一句话记忆 | 容器里的现象 | 验证命令 |
| --- | --- | --- | --- |
| PID | 进程号各数各的 | 1 号=启动命令；看不到宿主进程 | docker exec n1 ps -ef |
| NET | 网卡 IP 端口独立 | 独立 eth0，端口随便复用 | docker exec n1 ip addr |
| MNT | 根目录是镜像给的 | 看不到宿主 / 的真实内容 | docker exec n1 ls / |
| UTS | 主机名独立 | hostname 可自定 | docker exec n1 hostname |
| IPC | 共享内存隔离 | 信号量/共享内存互不可见 | docker exec n1 ipcs |
| USER | root 可降级映射 | 容器内 root 不等于宿主 root | docker info \| grep -i userns |

#### 另一半秘密：cgroups 负责限额

- namespace 解决“看不见彼此”（隔离视图），cgroups 解决“不许抢资源”（限额）。没有 cgroups，一个容器就能把宿主 CPU 和内存吃光。

```bash
# 实操：限制容器最多用 1 核 CPU、512MB 内存、最多 100 个进程
docker run -d --name limited --cpus 1 -m 512m --pids-limit 100 nginx
docker inspect limited --format '{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}'
# 本质：docker 帮你写进了宿主的 cgroup 文件（/sys/fs/cgroup/ 下对应容器目录）
```

一句话总结：namespace 管“看不见”，cgroups 管“抢不过”。两个机制合起来，普通进程就被包装成了“容器”。详细资源限额实战在第 32 课展开。

## 八、原理篇：Docker 架构组件详解（调用链）

![虚拟化技术与Docker架构](../images/27/image1.png)

图：docker 命令的处理链路

一条 docker run 命令敲下去，背后是一条清晰的“派活链”。把链上每个组件认全，是排查问题（比如 dockerd 卡死但容器还活着）的基础。

| 组件 | 职责 | 类比 |
| --- | --- | --- |
| docker（CLI） | 命令行客户端，把命令翻译成 REST API 请求 | 前台接待员 |
| dockerd（daemon） | 总管家：镜像管理、网络、卷、API、构建全归它 | 酒店经理 |
| containerd | 专职容器生命周期（按 OCI 标准启停容器） | 客房部主管 |
| containerd-shim | 每个容器一个“垫片”进程，当容器的亲爹，管 stdio 和存活上报 | 每间房的楼层服务员 |
| runc | 真正动手创建容器（设置 namespace/cgroups 后自己退出） | 把客人送进房间就走的开门人 |
| overlay2 | 存储驱动，负责镜像分层叠放和容器可写层 | 仓库管理员 |

#### 一条 docker run 的完整链路

```bash
# 你敲下：docker run -d nginx
# ① docker CLI 把命令翻译成 REST 请求，发往 /var/run/docker.sock
# ② dockerd 收到请求：检查/拉取镜像、创建网络端口映射、写好配置
# ③ dockerd 通过 gRPC 把“起容器”外包给 containerd
# ④ containerd 给这个容器生成一个 containerd-shim（垫片）
# ⑤ shim 调 runc：runc 设置好 namespace/cgroups，拉起进程后自己退出
# ⑥ shim 留下来当容器进程的父进程，收容 stdout/stderr、上报状态
```

#### 为什么 dockerd 要把活外包给 containerd（面试加分点）

- 历史上 dockerd 又管镜像又管容器，一重启全部容器跟着遭殃。后来拆分：containerd 独立成项目，容器进程挂在 shim 名下而不是 dockerd 名下，dockerd 升级/重启时已运行的容器岿然不动（配合 live-restore）。

- containerd 后来还进了 CNCF，成了 Kubernetes 的底层运行时——你学 K8s 时还会再见到它。

- OCI 标准：Docker 公司把镜像格式和运行时规范捐给了开放容器标准组织，runc 是运行时规范的参考实现。所以同一个镜像，Podman、containerd 也能跑——这是容器生态繁荣的基石。

## 九、对比篇：Docker vs 虚拟机六大维度（必背）

| 维度 | 虚拟机 | 容器 | 一句话结论 |
| --- | --- | --- | --- |
| 内核 | 每个 VM 一套完整内核 | 共享宿主机内核 | 容器轻的根源 |
| 启动速度 | 分钟级（要引导整个 OS） | 秒级（只是起个进程） | 容器秒起秒停 |
| 体积 | 几十 GB（带完整系统） | 几十 MB（应用+依赖） | 同机可塞几十个容器 |
| 性能损耗 | 有（虚拟化层转发） | 接近物理机 | 容器性能几乎无损 |
| 隔离强度 | 硬件级，强 | 进程级，共享内核，相对弱 | 高安全场景仍用 VM |
| 典型用途 | 不同操作系统需求、强隔离 | 应用部署、微服务、CI/CD | 两者常配合套娃使用 |

面试标准答法：“容器不是轻量级虚拟机，而是被内核 namespace/cgroups 隔离和限额的进程；虚拟机有独立内核、隔离强但重；两者互补不互斥。”

## 十、视野篇：容器多了为什么需要 Kubernetes

单机玩 docker run 很爽，但公司业务是几十台上百台机器、成百上千个容器。手工管理立刻崩盘，这就是容器编排系统 Kubernetes（K8s）存在的意义。

| 需求 | 手工 docker 的做法 | K8s 的做法 |
| --- | --- | --- |
| 多机部署 | 挨台机器 ssh 上去敲命令 | 声明式描述，集群统一调度 |
| 容器挂了 | 靠人发现、人重启 | 自动检测，自动拉起（自愈） |
| 流量变大 | 手工多起几个容器再配负载均衡 | 一条命令弹性扩缩容 |
| 服务互访 | 手工记录各容器 IP | 服务名自动发现 + 内置负载均衡 |
| 版本升级 | 停旧的起新的，手忙脚乱 | 滚动更新，出问题一键回滚 |

- 记忆锚点：Docker 解决“单个容器怎么跑”，K8s 解决“一大群容器怎么管”。第 27 课把 Docker 内功打牢，后面的编排课才能学得动。

## 十一、存储篇：镜像分层与 overlay2（拉得快、存得省的秘密）

第 27 课的架构图里有个不起眼的角色“overlay2 存储驱动”，它管着镜像怎么存、容器怎么写。理解分层，你就明白为什么拉镜像那么快、为什么一百个容器共用一个镜像也不费磁盘。

| 层的类型 | 由谁产生 | 可写吗 | 举例 |
| --- | --- | --- | --- |
| 只读层（多层叠加） | Dockerfile 每条指令生成一层 | 只读 | 基础系统层 + 依赖层 + 应用层 |
| 可写层（RW 层） | docker run 创建容器时生成 | 可写，容器独有 | 运行中产生的日志、临时文件 |
| init 层 | docker 自动生成 | 只读 | 放 /etc/hosts、resolv.conf 等注入配置 |

- 叠加规则：从上往下找文件，找到即用；写文件时先把下层文件“抄”到可写层再改——这就是写时复制（Copy-on-Write），下层永远不被改动，所以能被所有容器安全共享。

```bash
# 看一个镜像每一层装了什么、各多大
docker history nginx:latest
# 看容器可写层实际落在宿主的哪个目录
docker inspect web1 --format '{{.GraphDriver.Data.MergedDir}}'
# 结论：容器删了可写层就没了——再强调一次，重要数据必须 -v 挂卷
```

- 三个推论记住：① 拉镜像快，因为很多层本地已有直接跳过（看 pull 输出里的 Layer already exists）；② 多容器同镜像不重复占磁盘，共享只读层；③ 镜像层数越少、每层垃圾越少，镜像越瘦（第 30 课 Dockerfile 优化的理论基础）。

## 十二、场景篇：企业里 Docker 到底用在哪

技术学了要用得上才记得牢。下面这些场景，你入职后大概率天天见：

| 场景 | 没有容器时的做法 | 用容器后的做法 |
| --- | --- | --- |
| 开发/测试/生产环境一致 | 文档装环境，装三天还版本不齐 | 同一条镜像三个环境跑，环境差异归零 |
| CI/CD 流水线 | Jenkins 装一堆构建工具，互相打架 | 每次构建起一个干净容器，用完即毁 |
| 快速搭中间件实验环境 | MySQL/Redis 裸装半小时还要卸干净 | docker run 几秒一个，删了重来无残留 |
| 微服务架构 | 一台机器抢端口、抢资源 | 每个服务一个容器，独立端口独立扩容 |
| 离线交付 | 现场装系统装环境一天起步 | U 盘带镜像包，load 进去就跑 |

总结第 27 课：虚拟化演进史看趋势，Hypervisor/KVM 明白容器和 VM 的分界，namespace+cgroups 是容器本质，引擎调用链是排错地图，overlay2 分层是镜像原理的地基。带着这五件套进入第 28 课动手安装。

## 十三、动手篇：不用 Docker 也能亲手摸到 namespace

容器不神秘，内核的 namespace 工具 Linux 早就自带。下面用 unshare 命令在宿主机上直接开一个“迷你容器”，亲眼验证隔离的存在（麒麟 V10 上直接可跑）：

```bash
# ① 开一个新的 PID+挂载 namespace 并进去
unshare --pid --fork --mount-proc bash
ps -ef
# 输出里只有两条：1 号是 bash，2 号是 ps —— 整个世界只有你自己
# 这就是容器里 1 号进程的由来，和 docker run 进去看到的一模一样

# ② 开一个新 UTS namespace 改主机名，宿主机不受影响
unshare -u bash
hostname mini-container
hostname        # mini-container；exit 退回宿主机后 hostname 还是原样
```

| 实验动作 | 对应容器的机制 | 你能观察到的现象 |
| --- | --- | --- |
| unshare --pid 进新空间 | PID namespace | ps 只看到自己，进程号从 1 数起 |
| unshare -u 改主机名 | UTS namespace | 主机名改了，退出去宿主机毫发无损 |
| chroot /tmp/jail bash | MNT namespace 的鼻祖 | 把 /tmp/jail 当成根目录，出不去 |
| echo $$ > /sys/fs/cgroup/.../tasks | cgroups 限额 | 把进程塞进限制组，CPU 就被管住了 |

这个实验的结论要刻进脑子：Docker 没有发明新内核机制，它只是把 Linux 早就有的 namespace/cgroups/chroot 打包成了“一键可用”的产品。理解了这一点，容器的一切行为都能解释。

## 十四、名词篇：容器圈术语速查表（听懂黑话）

| 术语 | 是什么 | 类比 |
| --- | --- | --- |
| Docker Hub | Docker 官方公共镜像仓库网站 | 全球共用的大商场 |
| Registry | 存镜像的服务端软件统称 | 商场背后的仓库 |
| Repository | 仓库里同名镜像的集合（如 nginx） | 商场的某个专柜 |
| Tag | 同一镜像的版本标记（nginx:1.27） | 专柜里的商品型号 |
| Layer | 镜像的一个只读分层 | 安装包里的一张叠片 |
| Volume | 跨容器生命周期保存数据的卷 | 自带的小金库 |
| Compose | 用一个 YAML 一键起一组容器 | 团购套餐 |
| Swarm/K8s | 把一堆机器组成集群跑容器的编排系统 | 连锁店总部管理系统 |

- 易混点澄清：Repository 是“镜像名”，Registry 是“存镜像的服务器”，Hub 只是 Docker 官方那个最出名的 Registry。第 33 课自建 Harbor，就是自己开一家“私有商场”。

## 十五、误解澄清篇：新手最常踩的五个认知坑

| 误解 | 真相 | 正确姿势 |
| --- | --- | --- |
| “容器就是迷你虚拟机” | 容器只是被隔离限权的普通进程，共享宿主内核 | 按进程思维排错：1 号进程死了容器就死 |
| “容器里的数据是安全的” | 数据写在可写层，rm 容器即蒸发 | 重要数据一律 -v 挂卷（第 29 课） |
| “latest 标签=最新版本” | latest 只是默认标签，可被任何版本顶替 | 生产拉镜像一律写明确版本号 |
| “容器内 root 等于宿主 root” | 默认 docker 下是的（有逃逸风险） | 敏感场景用 --userns-remap 映射降权 |
| “镜像越小越好是玄学” | 镜像小=传输快/攻击面小/启动快 | 选 alpine/slim 基础镜像，多段构建（第 30 课） |

- 还有一个高频疑问：“容器里装的东西重启后还在吗？”——在。重启（stop/start）保留可写层；只有 rm 掉重建才会回到镜像初始状态。记住：stop 重来还在，rm 重来全新。

第 27 课收官自测：能不看笔记回答下面五个问题就算过关——虚拟化和容器的区别？六种 namespace 各管什么？一条 docker run 在引擎里怎么流转？镜像为什么分层？容器数据为什么不能放容器里？

| 快问快答（遮住右列自测） | 标准答案要点 |
| --- | --- |
| 容器为什么秒级启动？ | 不用引导内核，只是创建一组 namespace 并拉起一个进程 |
| 容器里 kill 1 号进程会怎样？ | 1 号退出=容器停止（PID namespace 的规则） |
| dockerd 重启容器为什么还在跑？ | 容器父进程是 shim 不是 dockerd，架构解耦的成果 |
| 两个容器能同时监听 80 端口吗？ | 能，各自独立的 NET namespace；映射到宿主需不同 -p |
| 镜像分层最大的好处？ | 层可共享复用：拉取快、存储省、构建缓存也靠它 |
| namespace 和 cgroups 一句话分工？ | namespace 管看不见（隔离），cgroups 管抢不过（限额） |
| chroot 和容器什么关系？ | chroot 是文件系统隔离的鼻祖，MNT namespace 是它的现代化加强版 |
| Podman 和 Docker 最大架构差异？ | Podman 无守护进程（daemonless），fork-exec 模型更安全 |

## 十六、面试题篇（本课题目精讲）

- Q1 容器和虚拟机的本质区别是什么？——虚拟机带完整内核、硬件级隔离、重；容器共享宿主内核，靠 namespace 隔离视图、cgroups 限资源，本质是进程，所以秒级启动、体积小、隔离相对弱。

- Q2 讲一下 Docker 的架构和 docker run 的处理链路？——CLI 发 REST 请求到 dockerd，dockerd 处理镜像/网络/卷后把容器生命周期交给 containerd，containerd 起 shim，shim 调 runc 完成真正的容器创建后退出，shim 留守管理。

- Q3 容器里的 1 号进程是什么？它退出会怎样？——1 号进程就是镜像的启动命令；它一退出容器就停止，所以容器必须有个常驻前台进程（如 nginx、tail -f）。

- Q4 namespace 和 cgroups 各解决什么问题？——namespace 解决隔离（看不见彼此：PID/NET/MNT/UTS/IPC/USER 六种）；cgroups 解决限额（抢不过：CPU/内存/磁盘 IO/进程数）。

- Q5 dockerd 重启，正在运行的容器会停吗？——默认 live-restore 开启或新版默认配置下不会；因为容器进程的父进程是 containerd-shim 而不是 dockerd，这正是 daemon/containerd 拆分架构的价值。

- Q6 为什么说 KVM 是一型 Hypervisor？——KVM 是 Linux 内核模块，直接运行在硬件之上把 Linux 变成 Hypervisor，没有额外宿主虚拟化软件层；QEMU 只负责用户态设备模拟。

- Q7 为什么容器内必须有个常驻前台进程？举例说明怎么把后台程序改造成适合容器跑。——容器生命周期绑定 1 号进程；做法有直接前台运行（nginx 不 daemon off 即前台）、或用 tail -f / sleep infinity 托底，但更规范的是让应用自己前台运行。

- Q8 镜像的 latest 标签有什么坑？——latest 只是默认 tag，重新 build/push 后会被顶替，且与“最新版本”无强制绑定；生产部署清单里禁用裸 latest，一律用明确版本号锁定。

- Q9 容器逃逸是什么？为什么说共享内核的容器隔离弱于虚拟机？——容器与宿主共用内核，一旦内核漏洞被利用，进程可能越出 namespace 拿到宿主权限，称逃逸；虚拟机有独立内核这道硬墙，逃逸难度高得多。防护靠及时升级内核、少用 --privileged、开 USER namespace 映射。

- Q10 0 基础学容器，第一步该练什么？——先练“一条龙”：pull 拉镜像 → run 带全参数起容器 → exec 进去看 → logs/stats 观察 → rm 删掉再来。把生命周期走顺，再回头深挖原理事半功倍。

- Q11 面试官问“你理解的云原生是什么”，怎么答不失分？——从容器说起：容器解决交付标准化，K8s 解决编排调度，再加上 DevOps 与微服务方法论；能讲清“容器是云原生的地基”这一层就够了，别背名词堆砌。

- Q9 多个容器共用一个镜像，磁盘会翻倍吗？——不会。只读层全员共享，每个容器只独占自己的可写层；这也是 overlay2 写时复制机制的直接收益。

- Q10 Podman 为什么说比 Docker 默认更安全？——daemonless 架构：没有常驻 root 守护进程，天然支持 rootless 运行，进程间无共享的超级权限后台；命令与 Docker 兼容，可直接 alias 替换。

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 虚拟化三层 | 整机出租 VM / 合租单间容器 / 床位 JVM |
| 容器本质 | namespace 隔离 + cgroups 限资源的进程 |
| 引擎链路 | CLI → dockerd → containerd → runc |
| 三概念 | 镜像=光盘 容器=运行实例 仓库=商店 |

口诀：VM 整租容器合租，内核共享秒起停；CLI 命令 daemon 收，containerd runc 链上走；镜像光盘容器跑，仓库商店天下有。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
