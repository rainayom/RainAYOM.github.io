---
tags:
  - kylin
  - v10
  - jf2152
---

# 第39课 Kubeadm部署K8s集群

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 环境准备 → 组件安装 → init → join → 验证 → 排错（第 39 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件10/11《Kubernetes云计算平台实战》（1.36.x）

## 一、实战篇：环境准备（三台机器 1.36.x）

```bash
# 所有节点执行（128 master / 129 130 node）
hostnamectl set-hostname k8s-master   # 各自对应名字
cat >> /etc/hosts <<EOF
192.168.7.50 k8s-master
192.168.7.51 k8s-node1
192.168.7.52 k8s-node2
EOF
swapoff -a && sed -ri 's/.*swap.*/#&/' /etc/fstab   # 关swap(永久)
setenforce 0 && sed -i 's/^SELINUX=enforcing/SELINUX=disabled/' /etc/selinux/config
systemctl disable --now firewalld

# 内核模块与参数
cat > /etc/modules-load.d/k8s.conf <<EOF
overlay br_netfilter
EOF
modprobe overlay && modprobe br_netfilter
cat > /etc/sysctl.d/k8s.conf <<EOF
net.bridge.bridge-nf-call-iptables  = 1
net.ipv4.ip_forward                 = 1
EOF
sysctl --system
```

## 二、安装篇：containerd + kubeadm

```bash
# containerd 运行时（注意 cgroup 驱动必须与 kubelet 一致用 systemd）
dnf install -y containerd
containerd config default > /etc/containerd/config.toml
sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
sed -i 's#sandbox_image = .*#sandbox_image = "registry.aliyuncs.com/google_containers/pause:3.10"#' /etc/containerd/config.toml
systemctl enable --now containerd

# kubeadm 全家桶（阿里云 k8s 源）
cat > /etc/yum.repos.d/kubernetes.repo <<EOF
[kubernetes]
baseurl=https://mirrors.aliyun.com/kubernetes-new/core/stable/v1.36/rpm/
enabled=1
gpgcheck=0
EOF
dnf install -y kubelet kubeadm kubectl
systemctl enable kubelet    # init 后才会真正跑起来
```

## 三、实战篇：init 初始化与 join（只在 master）

```bash
kubeadm init \
  --image-repository registry.aliyuncs.com/google_containers \
  --kubernetes-version v1.36.0 \
  --pod-network-cidr=10.244.0.0/16 \
  --service-cidr=10.96.0.0/12

# 成功输出两件套：
mkdir -p $HOME/.kube && cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
kubeadm join 192.168.7.50:6443 --token xxx --discovery-token-ca-cert-hash sha256:yyy
#   ↑ 这条 join 命令复制保存，两个 node 上原样执行
# init 前再检查两件小事：三台机器统一时区（timedatectl set-timezone Asia/Shanghai）、
#   统一 DNS 可用——多机协作出错时，八成是“机器之间没对齐”这类低级差异

# 装网络插件（Flannel 最简单）
kubectl apply -f https://raw.githubusercontent.com/flannel-io/flannel/master/Documentation/kube-flannel.yml
kubectl get nodes    # 全部 STATUS=Ready 才算部署完成
```

### init 成功输出逐段解读（看懂它才算会部署）

Your Kubernetes control-plane has initialized successfully!   → 第一段：控制平面初始化成功（apiserver/etcd 已以静态 Pod 跑起） To start using your cluster, you need to run: ... export ...   → 第二段：教你配置 kubectl 凭证（复制执行那两条 mkdir/cp 命令） Then you can join any number of worker nodes by running: kubeadm join ...   → 第三段：工作节点入群命令——立刻复制保存，丢了可再生成 You should now deploy a pod network to the cluster. ...   → 第四段：提示装 CNI——不装节点永远 NotReady

| 输出段 | 要做的动作 | 漏做的后果 |
| --- | --- | --- |
| 初始化成功 | 无（纯确认信息） | - |
| kubeconfig 两行 | 原样复制执行 | kubectl 报 localhost:8080 connection refused |
| join 命令 | 保存备用，两台 node 执行 | token 24h 过期需重新生成 |
| CNI 提示 | apply Flannel/Calico | 节点 NotReady、Pod 无网络 |

## 四、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| init 卡在 preflight | swap 没关/内存<2G/端口占用 | kubeadm reset 后逐项过 |
| join 报 cgroup driver 不匹配 | containerd 与 kubelet 驱动不一致 | 都改成 systemd，reset 重来 |
| 节点一直 NotReady | CNI 没装/镜像拉不下来 | kubectl get pods -n kube-flannel 看；配镜像源 |
| token 过期 join 失败 | 默认 24h 有效 | master 上 kubeadm token create --print-join-command |

## 进阶篇：三种部署方式 / reset 重建 / 证书续期

### K8s 三种部署方式对比（面试+选型）

| 方式 | 特点 | 适用 |
| --- | --- | --- |
| minikube | 单机沙盒，一键起 | 个人学习体验 |
| kubeadm（本课） | 官方标准工具，命令行集群 | 学习+中小生产（主流） |
| 二进制手工部署 | 逐组件 systemd 配置 | 深度理解原理/特殊定制 |

### kubeadm reset 干净重来（部署翻车后悔药）

```bash
kubeadm reset -f            # 清集群配置
rm -rf $HOME/.kube          # 清 kubeconfig（master）
dnf remove -y kubeadm kubectl kubelet && dnf install -y kubelet kubeadm kubectl
systemctl restart containerd && kubeadm init ...   # 重新 init
```

### 证书过期续期（一年后集群连不上的元凶）

```bash
kubeadm certs check-expiration        # 查证书有效期（默认1年）
kubeadm certs renew all               # 全部续期
systemctl restart kubelet             # 重启生效
# 到期症状：kubectl 报 x509: certificate has expired
```

## 六、原理篇：kubeadm init 到底帮你干了什么（六步拆解）

kubeadm 不是把 K8s 装成系统服务，而是“用 K8s 跑 K8s”——控制平面组件全部以静态 Pod 形式跑起来。init 的每一步都对应一个产物目录，理解了它，部署排错才有据可依：

| init 步骤 | 做了什么 | 产物/位置 |
| --- | --- | --- |
| ① 预检 preflight | 查 swap/端口/内存/cgroup 驱动，不满足直接停 | 报错信息里写明缺哪项 |
| ② 生成 PKI 证书 | CA 根证书 + 各组件证书（默认有效期 1 年） | /etc/kubernetes/pki/ |
| ③ 写控制平面配置 | apiserver/etcd/scheduler/controller-manager 的静态 Pod 清单 | /etc/kubernetes/manifests/*.yaml |
| ④ 生成 kubeconfig | 各组件连 apiserver 的凭证文件 | /etc/kubernetes/*.conf |
| ⑤ 引导令牌 bootstrap | 生成 node join 用的 token 与 CA 哈希 | kubeadm token list 可查 |
| ⑥ 部署 addon | CoreDNS + kube-proxy 自身 | kube-system 命名空间 |

```bash
# init 成功后 master 上值得看的三个地方：
ls /etc/kubernetes/pki/              # 证书全家桶：ca.crt/ca.key/apiserver.crt ...
ls /etc/kubernetes/manifests/        # 四个控制平面静态 Pod 的 YAML
kubeadm token list                   # bootstrap token（默认 24h 过期）
crictl ps | grep -E 'apiserver|etcd|scheduler|controller'
#   ↑ 控制平面已作为容器运行——kubelet 在幕后管理它们
```

- 为什么 kubeadm 这么设计？控制平面组件用静态 Pod 统一交给 kubelet 管理，重启自拉起、配置改文件即生效，与业务 Pod 同一套运行时——这就是“K8s 吃自己的狗粮”。

## 七、前置清单逐项深挖（每一条都对应一个真实翻车现场）

| 检查项 | 为什么必须做 | 不做会怎样 |
| --- | --- | --- |
| hostname 三台唯一 | 节点注册以主机名标识 | 节点名冲突，join 后列表错乱 |
| /etc/hosts 全量映射 | 组件间按主机名互连 | 解析失败，join 报 connection refused |
| 关闭 swap | kubelet 设计要求内存全权管理 | init 预检直接失败；或 Node 异常 |
| 禁用 SELinux | 容器访问宿主文件被安全模块拦截 | Pod 挂载路径报 Permission denied |
| 关闭 firewalld | 节点间 6443/2379/BGP 等大量端口互访 | join 超时、CNI 隧道不通 |
| 时间同步 chrony | 证书校验、日志排序依赖时钟一致 | 证书报 not yet valid，etcd 抖动 |
| 加载 overlay/br_netfilter | 容器叠加文件系统+网桥流量过 iptables | Pod 跨节点不通 |
| ip_forward=1 | 允许内核转发容器流量 | 节点间 Pod 互相 ping 不通 |

```bash
# 时间同步（三台都做，chrony 指向同一 NTP 源）
dnf install -y chrony && systemctl enable --now chronyd
chronyc sources -v          # 看时间源；三台时间差应 <1 秒

# cgroup 驱动统一验证（本课最大坑）：
#   containerd: /etc/containerd/config.toml 里 SystemdCgroup = true
#   kubelet:    /var/lib/kubelet/config.yaml 里 cgroupDriver: systemd
#   kubeadm init 会按 containerd 的驱动自动生成 kubelet 配置——
#   所以先改好 containerd 再 init，顺序错了就要重置重来
```

## 八、逐参数精讲：init 与 join 的每个开关

| init 参数 | 含义 | 不填的默认行为 |
| --- | --- | --- |
| --image-repository | 控制平面镜像从哪拉 | 默认 k8s 官方仓库，国内拉不动（卡死主因） |
| --kubernetes-version | 指定部署版本 | 联网探测最新版，慢且可能与本地源不一致 |
| --pod-network-cidr | Pod 网段（与 CNI 配置一致！） | Flannel 默认 10.244.0.0/16；写错则 Pod IP 分配混乱 |
| --service-cidr | Service 虚拟 IP 网段 | 默认 10.96.0.0/12，别与 Pod 网段/物理网重叠 |
| --apiserver-advertise-address | apiserver 对外宣告地址 | 多网卡机器必填，否则可能绑错网卡 |

```bash
# join 的安全性设计（面试考点）：两把钥匙
kubeadm join 192.168.7.50:6443 \
  --token abcdef.0123456789abcdef \
  --discovery-token-ca-cert-hash sha256:xxxx
#  --token             钥匙1：证明“我有资格申请入群”（24h 有效）
#  --discovery-...hash 钥匙2：验证对面真是真 master（防中间人假冒）

# token 常用管理命令（master 上）：
kubeadm token list                          # 看现有 token 及剩余时间
kubeadm token create --print-join-command   # 生成新 token + 完整 join 命令
# join 卡住想重来：node 上 kubeadm reset 后重新 join
```

## 九、选型篇：Flannel vs Calico（部署前先定 CNI）

init 的 --pod-network-cidr 必须与 CNI 的网段设定一致，所以 CNI 选型要在部署前定好。两家主流方案对比如下：

| 对比维度 | Flannel | Calico |
| --- | --- | --- |
| 数据面原理 | VXLAN 隧道封装跨节点流量 | BGP 路由直通（可开 IPIP 兜底） |
| 性能 | 封包有开销，够用 | 纯路由接近物理网性能 |
| NetworkPolicy | 不支持 | 原生支持（生产硬需求） |
| 复杂度 | 一个 YAML 装完，几乎零配置 | 需要理解 BGP/IPIP 概念 |
| 典型场景 | 教学、PoC、小集群 | 生产主流选型 |
| 云上注意 | VXLAN 通用性好 | VPC 隔离三层不通时需切 IPIP 模式 |

```bash
# 教学环境用 Flannel（与 --pod-network-cidr=10.244.0.0/16 配套）：
kubectl apply -f kube-flannel.yml
kubectl get pods -n kube-flannel -o wide   # 每个节点一个 flannel Pod
# 装完后节点才转 Ready——CNI 是 Ready 的前提，不是可选项

# 查看集群实际生效的 Pod 网段（核对与 init 参数一致）：
kubectl cluster-info dump | grep -m1 cluster-cidr
```

## 十、排错大全：部署期高频十连（现象→根因→动作）

| 现象 | 根因 | 动作 |
| --- | --- | --- |
| init 卡 preflight 报 swap | swap 没关干净 | swapoff -a + 注释 fstab 后重跑 |
| init 拉镜像超时 | 默认官方仓库不通 | 带 --image-repository 阿里云镜像源 |
| join 报 cgroup driver mismatch | containerd 与 kubelet 驱动不一致 | 统一 systemd，reset 后重来 |
| 节点永远 NotReady | CNI 未装或镜像没拉下来 | get pods -n kube-flannel 看状态 |
| join 报 token invalid/expired | token 过 24h 或抄错 | master 上 token create --print-join-command |
| join 报 clock skew / not yet valid | 节点间时间或时区不一致 | chronyd 同步 + 统一 Asia/Shanghai 时区 |
| join 报 connection refused :6443 | hosts 没配/防火墙拦 6443 | 查 hosts 与 firewalld，telnet 验证 |
| Pod 一直 ContainerCreating | pause 沙箱镜像拉不下来 | 改 containerd sandbox_image 国内源 |
| kubelet 起不来反反复复 | swap 又开了/驱动不一致 | journalctl -u kubelet -n 50 逐条对 |
| 证书报 x509 not yet valid | 节点间时间不同步 | chrony 同步后重来 |
| init 报端口 10250/2379 占用 | 残留旧进程或重复 init | kubeadm reset -f 清干净再 init |

```bash
# NotReady 定位树（按序排查，命中即停）：
1) 节点上 systemctl status kubelet        # 活着吗？
2) journalctl -u kubelet -n 50            # 报什么错？
3) kubectl get pods -n kube-flannel       # CNI 起来没？
4) crictl ps | grep pause                 # 沙箱镜像在不在？
5) kubectl describe node <节点名>          # Conditions 与 Events 说明一切
```

## 十一、进阶篇：离线部署思路与彻底重置清单

### 离线（无外网）环境的部署思路

```bash
# 内网机器不能上网时的三板斧：
# ① 软件包：在有网的机器 dnf install --downloadonly --downloaddir=./pkg \
#    kubelet kubeadm kubectl containerd，拷进内网 dnf install ./pkg/*.rpm
# ② 镜像：有网机器 kubeadm config images pull --image-repository ... 后
#    docker save 导出 → 内网 docker load / crictl 导入
# ③ CNI YAML：kube-flannel.yml 提前下载拷入，镜像同样 save/load
# 经验：离线部署=提前把“包+镜像+清单”三样备齐，部署动作本身不变
```

### 彻底重置清单（比 reset -f 多三步才叫干净）

```bash
kubeadm reset -f                    # kubeadm 自己的清理
rm -rf /etc/cni/net.d               # 清 CNI 残留配置
rm -rf $HOME/.kube                  # 清 kubectl 凭证（master）
iptables -F && iptables -t nat -F   # 清 proxy 残留规则（可选但建议）
systemctl restart containerd kubelet
# 之后按本课流程重新 init；node 节点 reset 后可直接重新 join
```

## 十二、验收篇：部署完必做的体检五连（别拿 NotReady 交付）

```bash
# ① 节点全 Ready
kubectl get nodes
#   STATUS 列三个节点都 Ready 才算过第一关

# ② 系统组件全 Running
kubectl get pods -A
#   kube-system：apiserver/etcd/scheduler/proxy/coredns 全 Running
#   kube-flannel：每个节点一个 flannel Pod 全 Running

# ③ CoreDNS 解析正常（起个测试 Pod）
kubectl run dns --rm -it --image=busybox -- nslookup kubernetes.default
#   能解析出 10.96.0.1（kube-apiserver 的 Service IP）即 DNS 正常

# ④ 调度正常：跑个 nginx 看能否分到 node
kubectl run web --image=nginx && kubectl get pod web -o wide
#   NODE 列出现在 node1/node2（master 因污点不接业务 Pod 属正常）

# ⑤ 清理测试资源
kubectl delete pod web
```

| 体检项 | 命令 | 健康标准 |
| --- | --- | --- |
| 节点状态 | kubectl get nodes | 全部 Ready |
| 控制平面 | kubectl get pods -n kube-system | apiserver/etcd/scheduler/cm 全 Running |
| CNI | kubectl get pods -n kube-flannel | 节点数 = Pod 数，全 Running |
| DNS | nslookup kubernetes.default | 返回 10.96.0.1 |
| 调度验证 | kubectl run 后看 -o wide 的 NODE 列 | 能调度到 node 节点 |

- 验收意义：交付一个“看起来能跑”的集群和“验证过能跑”的集群是两回事——五连全绿再交差，省掉事后无数半夜排障。

- 再补三个交付前的好习惯：① kubectl get cs 或直接看 kube-system Pod 判断控制面健康；② 把 join 命令、证书位置、网段规划写进交付文档；③ 教室环境做完拍快照，搞坏了随时回滚重演。

## 十三、差异篇：虚拟机/云主机部署的额外注意点

课堂三台虚拟机和公司云主机两类环境，各有专属的坑。提前知道，部署一次成功率大幅提升：

| 环境 | 额外注意点 | 处理办法 |
| --- | --- | --- |
| VMware/VirtualBox 虚拟机 | NAT 模式下节点间走虚拟网段，重启后 IP 可能漂移 | 统一用静态 IP 或 DHCP 保留；hosts 与实际 IP 核对 |
| 克隆虚拟机批量建节点 | 机器码/MAC/IP 全相同，kubelet 证书冲突 | 克隆后先改 hostname、清 /etc/machine-id 再重启 |
| 云主机（ECS 等） | 云厂商的安全组默认拦大量端口 | 放行 6443/2379/10250/30000-32767 及 VXLAN/BGP 端口 |
| 云主机多网卡 | apiserver 可能宣告内网心跳地址 | init 加 --apiserver-advertise-address 指定业务网卡 |
| 内存只有 1G 的实验机 | init 预检直接失败 | kubeadm 预检要 2G 内存；加内存或忽略告警需 --ignore-preflight-errors |

```bash
# 克隆机改造三连（很多人 join 一直失败就栽在这里）：
hostnamectl set-hostname k8s-node2
rm -f /etc/machine-id && systemd-machine-id-setup   # 重生成机器码
rm -f /var/lib/kubelet/pki/*                        # 清克隆带来的旧 kubelet 证书
reboot
# 经验：克隆出来的节点“身份脏”，join 前先洗身份
```

- 云上选型建议：如果是生产且业务全在云上，可直接评估云厂商托管 K8s（控制面托管、免证书运维），自建 kubeadm 更适合学习与混合场景。

## 十四、面试篇：部署与原理 12 问

| 面试题 | 参考答案要点 |
| --- | --- |
| kubeadm 与二进制部署的区别？ | kubeadm 把控制平面跑成静态 Pod、证书/凭证自动生成；二进制手工配 systemd 逐组件，更透明但繁琐 |
| init 的产物有哪些？ | /etc/kubernetes/pki 证书、manifests 静态 Pod 清单、kubeconfig、join 命令 |
| 控制平面怎么运行的？ | 以静态 Pod 形式由 kubelet 管理，配置在 /etc/kubernetes/manifests |
| join 的两个安全参数？ | --token 入群资格 + --discovery-token-ca-cert-hash 验证真 master |
| token 过期怎么办？ | kubeadm token create --print-join-command 重新生成 |
| 为什么必须关 swap？ | kubelet 要独占内存管理做调度与驱逐，swap 干扰其判断（历史上默认拒绝启动） |
| cgroup 驱动不一致的后果？ | kubelet 与运行时对容器资源统计口径不同，Pod 创建失败/节点异常，报 cgroup driver mismatch |
| 节点 NotReady 最常见原因？ | CNI 网络插件未就绪（容器网络依赖它） |
| pod-network-cidr 与 CNI 什么关系？ | init 声明的 Pod 网段要和 CNI 分配网段一致，否则 IP 管理错乱 |
| Flannel 和 Calico 怎么选？ | Flannel 简单稳定适合教学小集群；Calico 路由直通性能好且支持 NetworkPolicy，生产首选 |
| 证书多久过期？怎么续？ | 默认 1 年；kubeadm certs renew all + 重启 kubelet |
| kubeadm reset 就干净了吗？ | 不够：还要清 /etc/cni/net.d、$HOME/.kube、iptables 规则 |
| init 报 preflight 失败一般查什么？ | 按报错逐项过：swap/内存/端口占用/cgroup 驱动/容器运行时是否运行 |
| 离线环境怎么部署 K8s？ | 备齐三样：rpm 包 downloadonly 导入、镜像 save/load 搬运、YAML 清单本地化，部署步骤本身不变 |
| 为什么建议先改 containerd 配置再 init？ | init 会按运行时的 cgroup 驱动生成 kubelet 配置，顺序反了就要重置重来 |

## 十四、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 准备四关 | hosts/swap/SELinux/内核参数 |
| 驱动一致 | containerd 与 kubelet 都用 systemd cgroup |
| init 产物 | kubeconfig + join 命令（保存！） |
| Ready 前提 | CNI 网络插件必须装 |
| init 六步 | 预检→证书→静态Pod→kubeconfig→token→addon |
| join 两钥匙 | token 入群资格 + CA 哈希防伪 |
| 验收五连 | 节点Ready/组件Running/DNS解析/调度验证/清理 |

口诀：swap 内核先过关，containerd 驱动 systemd；init 带 pod 网段，join 命令抄两遍；装完 CNI 才 Ready，reset 重来不心慌。克隆节点先洗身份，云上安全组放端口；部署完做验收五连，全绿才敢交差。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
