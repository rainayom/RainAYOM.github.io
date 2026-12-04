---
tags:
  - kylin
  - v10
  - jf2152
---

# 第34课 Firewalld防火墙实战

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— netfilter 原理 → 区域 → 服务与端口 → 富规则与转发（第 34 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件8《Firewalld防火墙企业实战》

## 一、概念篇：netfilter 与 firewalld 的关系

- netfilter 是内核里真正的包过滤系统（干活的）；firewalld 是它上面的人性化管理工具（发号施令的），底层最终翻译成 nftables/iptables 规则。类比：netfilter 是门卫，firewalld 是给门卫写值班手册的保安队长。

## 二、原理篇：区域 zone（按“熟人程度”分类管理）

| 常用区域 | 信任度 | 默认放行 |
| --- | --- | --- |
| trusted | 完全信任 | 所有流量 |
| public（默认） | 只信任明确放行的 | ssh/dhcpv6-client |
| internal / external | 内网/外网路由场景 | 按预设 |
| block / drop | 拒绝/静默丢弃 | 几乎全拒 |

```bash
firewall-cmd --get-zones          # 列出全部区域
firewall-cmd --get-default-zone   # 看默认区域（public）
firewall-cmd --get-active-zones   # 看当前网卡落在哪个区域
```

## 三、实战篇：服务与端口管理（runtime 与 permanent 双轨）

```bash
# 放行/移除（立即生效，重启丢失）
firewall-cmd --add-service=http
firewall-cmd --add-port=8080/tcp
firewall-cmd --remove-port=8080/tcp

# 永久生效（写进配置，需 reload 才生效）
firewall-cmd --permanent --add-port=8080/tcp
firewall-cmd --reload

# 查询
firewall-cmd --list-all                 # 当前区域全部规则
firewall-cmd --list-ports
firewall-cmd --permanent --list-ports

# 熟练套路：改完 permanent 立即 reload，一步到位
firewall-cmd --permanent --add-port=3306/tcp && firewall-cmd --reload
```

- runtime/永久双轨是 firewalld 与老 iptables 最大不同：可以“先临时试、好用再存档”。验证端口通不通用另一台机器：nc -zv IP 端口 或 telnet。

## 四、实战篇：富规则与端口转发

```bash
# 富规则：只允许 192.168.7.0/24 访问 3306（细粒度控制）
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  source address=192.168.7.0/24 port port=3306 protocol=tcp accept'
firewall-cmd --reload

# 端口转发：本机 8080 转到 80（对外只开高位端口）
firewall-cmd --permanent --add-forward-port=port=8080:proto=tcp:toport=80
# 跨机转发：toaddr=192.168.7.52（需开启内核转发 net.ipv4.ip_forward=1）
```

## 五、使用篇：日常命令速查

| 需求 | 命令 |
| --- | --- |
| 开机能拦 | systemctl enable --now firewalld |
| 放行网站 | --permanent --add-service=http && --reload |
| 放行自定义端口 | --permanent --add-port=端口/tcp && --reload |
| 只放某网段 | --add-rich-rule=... source address=... accept |
| 回滚 | --remove-port/--remove-service（带 --permanent 重做） |

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 服务明明起了外部连不上 | 端口没放行/SELinux | firewall-cmd --list-ports；getenforce |
| reload 后规则全没了 | 只改了 runtime 没加 --permanent | 补 --permanent 再 reload |
| 加了 --permanent 立刻测不通 | permanent 不即时生效 | firewall-cmd --reload |
| ssh 被自己拦了 | 改了默认区域没放 ssh | 控制台登录恢复：--add-service=ssh |

## 进阶篇：IP 伪装 NAT / 自定义区域 / 应急模式

### IP 伪装（内网机器借公网 IP 上网）

```bash
# 场景：这台机器有公网 IP，内网机器(192.168.7.0/24)借它出网
firewall-cmd --permanent --add-masquerade
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  source address=192.168.7.0/24 masquerade'
firewall-cmd --reload
sysctl -w net.ipv4.ip_forward=1      # 必须开内核转发
# 内网机器网关指向它即可上网——软路由的原理
```

### 自定义区域与应急模式

```bash
# 自建业务区域：web 机器一套规则，db 机器一套规则，分而治之
firewall-cmd --permanent --new-zone=webzone
firewall-cmd --permanent --zone=webzone --add-service=http
firewall-cmd --permanent --zone=webzone --add-service=https
firewall-cmd --permanent --zone=webzone --add-interface=ens33
firewall-cmd --reload && firewall-cmd --zone=webzone --list-all

# 应急模式：一键拒绝所有进出（被入侵时用，切回正常 --panic-off）
firewall-cmd --panic-on
```

| 服务端口 vs 富规则选择 | 场景 |
| --- | --- |
| --add-port/--add-service | 全网段放行（简单场景） |
| rich rule source+port | 限定来源 IP 的细粒度放行（生产主流） |
| direct 接口 | 直接写 nft/iptables 规则（万不得已才用） |

## 七、对比篇：iptables 与 firewalld 的历史渊源

学 firewalld 之前必须认识它的前辈 iptables：从 Linux 2.4 内核时代（约 2001 年）起，管理 netfilter 的工具就是 iptables，规则一条条串成链、从上往下逐条匹配，功能强大但语法晦涩，写复杂规则跟背咒语一样。麒麟 V10 7 开始默认换成 firewalld，麒麟 V10 8/9 底层又进一步换成了 nftables——但外壳怎么换，内核里真正干活的包过滤框架 netfilter 从来没变，变的只是“指挥它的方式”。

| 对比维度 | iptables | firewalld |
| --- | --- | --- |
| 规则生效方式 | 改一条要整表重载，容易影响已有连接 | runtime/永久双轨，动态加规则不断服 |
| 规则组织 | 链式顺序匹配，顺序全靠人工把握 | 按区域 zone 分组，按信任程度分治 |
| 配置存放 | 内存为主，需 iptables-save 落盘 | XML 配置文件（/etc/firewalld/zones/） |
| 典型场景 | 老系统 麒麟 V106、网关路由类设备 | 麒麟 V107+ 日常服务器管理 |
| 学习曲线 | 陡（表、链、匹配顺序概念多） | 缓（命令语义直白，所见即所得） |

- 面试高频问法：“iptables 和 firewalld 是什么关系？”——firewalld 不是取代 netfilter，它底层仍然调用 netfilter；在 麒麟 V107 上它把规则翻译成 iptables，在 麒麟 V108/9 上翻译成 nftables。另外 iptables.service 与 firewalld 是互斥服务，一台机器只能启用其中一个，同时开会互相覆盖规则。

```bash
# 看穿外壳：firewalld 配完规则后，底层长什么样
iptables -L -n | head        # 麒麟 V107：能看到 INPUT_direct 等 firewalld 自动建的链
nft list ruleset | head      # 麒麟 V108/9：规则被翻译成 nftables
# 结论：firewalld 只是“翻译官”，真正放行/拦截包的还是内核 netfilter
```

## 八、原理深化：区域→服务→端口三层模型逐层讲

firewalld 的规则体系可以想象成一栋大楼的保安制度：区域（zone）是“整个小区的门禁政策”，决定对这群人多信任；服务（service）是物业打包好的“通行套餐”，一个套餐对应一组端口；端口（port）是最细的“具体门牌号”，套餐没覆盖到的就用它单独放行。三层从粗到细，日常配防火墙就是在这三层里选一个合适的层级下手：能用套餐就用套餐，没有套餐再单开端口，需要对来源区别对待才上富规则。

#### 第 1 层：区域 zone——先分清“这是谁家的流量”

- 一个网卡（或一个来源网段）同一时刻只能绑一个区域；数据包进来先判断它属于哪个区域，再套用该区域的规则。网卡没绑定区域时，走默认区域 public。修改网卡归属用 --change-interface 或 --add-interface。

```bash
firewall-cmd --get-active-zones
# 输出示例：
# public
#   interfaces: ens33        <- ens33 网卡上的流量都按 public 区域的规则处理

# 把内网心跳网卡绑到信任度更高的 internal 区域
firewall-cmd --permanent --zone=internal --add-interface=ens37
firewall-cmd --reload
```

#### 第 2 层：服务 service——官方预置的端口套餐

```bash
firewall-cmd --get-services           # 列出全部预置服务（一百多个）
firewall-cmd --info-service=http      # 看某个服务的定义
# 输出：ports: 80/tcp —— 所谓 http 服务，本质就是放行 80/tcp

# 自定义服务（把公司业务 9000/tcp 做成套餐，规范化管理）
firewall-cmd --permanent --new-service=bizapp
firewall-cmd --permanent --service=bizapp --add-port=9000/tcp
firewall-cmd --permanent --zone=public --add-service=bizapp
firewall-cmd --reload
```

| 常用预置服务 | 对应端口 | 说明 |
| --- | --- | --- |
| ssh | 22/tcp | 远程管理，动它之前先确认备用通道 |
| http / https | 80 / 443 tcp | 网站服务最常用的一对 |
| mysql | 3306/tcp | 数据库，生产建议富规则限定内网段 |
| dhcpv6-client | UDP 546 | public 默认自带，IPv6 获取地址用 |
| cockpit | 9090/tcp | Web 管理台，不需要的服务应移除 |

#### 第 3 层：端口 port——最直接的放行方式

- 程序监听了非标准端口（Tomcat 8080、Redis 6379、Node 3000 等）时没有现成套餐，就用 --add-port=端口/协议 直接放行，协议只能写 tcp 或 udp。简单直接，但必须在策略文档里登记“这个口是哪个业务开的”，否则半年后没人敢动它。

## 九、命令字典：firewall-cmd 核心参数逐个讲

| 参数 | 含义与注意事项 |
| --- | --- |
| --get-zones / --get-default-zone | 列出所有区域 / 查看默认区域；改默认用 --set-default-zone=区域名 |
| --list-all | 查看当前区域全部规则，接手陌生服务器的第一命令 |
| --list-ports / --list-services | 只看端口列表 / 服务列表，快速确认某个口开没开 |
| --add-service=名 | 放行预置服务；不加 --permanent 则重启丢失 |
| --add-port=端口/协议 | 放行指定端口，如 8080/tcp、53/udp |
| --permanent | 写入永久配置；不加它 = 只改内存，reload 后就没了 |
| --reload | 把永久配置加载到运行时；已建立的连接不会被切断 |
| --complete-reload | 强制重载并断开所有连接（等于拔网线重插，慎用） |
| --add-rich-rule='...' | 添加富规则，做来源限定的细粒度控制 |
| --add-forward-port=port=A:proto=tcp:toport=B | 本机端口转发，跨机再加 :toaddr=目标IP |
| --add-masquerade | 开启 IP 伪装（内网机器借本机 IP 出网的 NAT） |
| --remove-service / --remove-port | 与 add 一一对应；--permanent 场景删完同样要 reload |
| --query-port=8080/tcp | 查询某条规则是否存在，返回 yes/no，适合写巡检脚本 |
| --runtime-to-permanent | 把当前 runtime 规则整体存为永久配置（先试后存的收尾） |

```bash
# “先试后存”标准工作流：临时验证 -> 确认没问题 -> 落盘永久
firewall-cmd --add-port=8080/tcp        # ① runtime 先开，业务立即可用
curl http://127.0.0.1:8080/            # ② 验证业务正常
firewall-cmd --runtime-to-permanent    # ③ 确认无误，整体存档
firewall-cmd --permanent --list-ports  # ④ 复核已保存
```

## 十、富规则语法解剖与五个真实案例

富规则（rich rule）是 firewalld 的“精装修”：普通 --add-port 是毛坯房对所有人生效，富规则可以限定“谁能来、走哪个门、来了要不要留监控记录”。语法骨架逐段看：

rule [family=ipv4|ipv6]      [source address=IP/网段]            # 从哪来      [destination address=IP]            # 到哪去（多网卡场景用）      [service name=名 | port port=号 protocol=tcp|udp]   # 走哪个门      [log [level=等级] [limit rate=N/minute]]            # 留不留记录      [accept | reject | drop]            # 怎么处置

| 语法要素 | 说明 |
| --- | --- |
| family | 限定 IPv4/IPv6；用到 source address 时一般要写 |
| source address | 来源限定，支持单个 IP 或 CIDR 网段，是最常用条件 |
| port / service | 目标端口或预置服务，二者选其一 |
| log + limit | 记录日志并限频，防止攻击把日志盘写爆 |
| accept / reject / drop | 放行 / 明确拒绝（回包告知对方）/ 静默丢弃（对方感觉服务不存在） |

```bash
# 案例1：只允许运维网段访问 SSH，其余来源全部拒绝（防爆破天花板）
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  source address=10.0.0.0/24 service name=ssh accept'
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  service name=ssh drop'

# 案例2：数据库 3306 只对公司办公网段开放
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  source address=192.168.8.0/22 port port=3306 protocol=tcp accept'

# 案例3：谁扫 6379(Redis) 就记日志并限频，然后丢弃
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  port port=6379 protocol=tcp log level=warning limit rate=5/minute drop'

# 案例4：封禁某个正在爆破的 IP 的一切访问
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  source address=45.83.66.10 drop'

# 案例5：对外只开 443，但给内网网段保留 80 调试通道
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 \
  source address=192.168.7.0/24 port port=80 protocol=tcp accept'

firewall-cmd --reload && firewall-cmd --list-rich-rules   # 查看已配富规则
```

- 匹配顺序记忆：firewalld 处理富规则时先看 drop/reject 再看 accept，所以案例1 里两条规则先后顺序不影响结果，但两条都必须配上——只配 accept 不配 drop，等于没限定来源。删除富规则把 add 换成 --remove-rich-rule、规则内容原样重写一遍即可。

## 十一、NAT 实战：端口转发与 IP 伪装完整案例

### 案例 A：本机端口转发（对外 80 → 本机 8080）

场景：安全规范要求对外只暴露高位端口，但用户习惯不带端口号访问。方案：防火墙把进来的流量换个端口递给本机服务，用户无感知。

```bash
firewall-cmd --permanent --add-forward-port=port=80:proto=tcp:toport=8080
firewall-cmd --reload
# 访问 http://服务器IP 会自动进到 8080 的服务
# 撤销：--remove-forward-port=port=80:proto=tcp:toport=8080
```

### 案例 B：跨机转发 + IP 伪装（把内网 Web 映射到公网）

场景：Web 服务器 192.168.7.52 在内网没有公网 IP，网关机 192.168.7.50 有公网 IP。让公网访问“网关公网IP:8081”等于访问内网 Web 的 80 端口；回包要靠 IP 伪装（masquerade）改写来源地址才能原路返回。

```bash
# 全部在网关机（192.168.7.50）上操作
echo 'net.ipv4.ip_forward = 1' >> /etc/sysctl.d/99-nat.conf
sysctl -p /etc/sysctl.d/99-nat.conf        # 第一步：打开内核路由转发
firewall-cmd --permanent --add-masquerade   # 第二步：开启 IP 伪装
firewall-cmd --permanent \
  --add-forward-port=port=8081:proto=tcp:toport=80:toaddr=192.168.7.52
firewall-cmd --reload                       # 第三步：配置转发并生效
# 验证：外网机器 curl http://网关公网IP:8081 应返回内网 Web 页面
```

| NAT 配置检查清单 | 验证命令 |
| --- | --- |
| 内核转发已开启 | sysctl net.ipv4.ip_forward，值应为 1 |
| 伪装已开启 | firewall-cmd --query-masquerade，应为 yes |
| 转发规则存在 | firewall-cmd --list-forward-ports |
| 目标机自己放行了目标端口 | 在 130 上 firewall-cmd --list-ports 确认 80 |
| 流量到底卡在哪一跳 | tcpdump -i ens33 port 8081 -nn 逐跳抓包 |

## 十二、应急模式、Docker 共存与企业策略规划

### panic 模式：一键物理断网

```bash
firewall-cmd --panic-on      # 丢弃所有进出流量（含已建立连接）
firewall-cmd --query-panic   # 查询当前是否开启
firewall-cmd --panic-off     # 解除
# 适用：确认正在被入侵或对外发包攻击，先断网止血再慢慢排查
# 大坑：panic-on 后 SSH 也会断，只能在机房串口/云控制台操作！
```

### firewalld 与 Docker：各写各的规则，谁也别乱动谁

- Docker 启动容器时会自己往 iptables/nftables 里写 NAT 和 FORWARD 规则（DOCKER、DOCKER-USER 链），完全绕过 firewalld 管理。在部分版本上执行 firewall-cmd --reload 会清掉 Docker 写的链，导致容器端口映射突然失效，需要 systemctl restart docker 才能恢复。运维要记住这层关系：容器端口不通时，先 restart docker 试试，再去怀疑防火墙配置本身。

| 企业防火墙策略规划表（模板示例） | 开放端口 | 放行来源 | 备注 |
| --- | --- | --- | --- |
| 公司官网 | 80, 443 | 0.0.0.0/0（全网） | CDN 回源网段另行放行 |
| 运维堡垒机 | 52222 | 10.0.0.0/24 运维段 | 富规则限定，其余 drop |
| MySQL | 3306 | 192.168.8.0/22 办公网 | 严禁暴露公网 |
| Redis | 6379 | 不配任何规则 | bind 127.0.0.1 双保险 |

- 策略表的纪律：每次变更先改表、再动手；表里查不到的端口一律不放行；每季度照表核对线上实际规则，把没登记的“野端口”清掉。这张表在安全审计和交接班时都是救命文档。

## 十三、排错大全：从“配了不生效”到“把自己锁门外”

### 配了不生效：五步排查链

```bash
firewall-cmd --list-all              # ① 规则到底在不在（runtime 视角）
firewall-cmd --permanent --list-all  # ② 永久配置在不在（对照①找差异）
firewall-cmd --get-active-zones      # ③ 规则配在哪个区域？网卡绑的哪个区域？
ss -lntp | grep 端口                  # ④ 服务真在监听吗？监听 127.0.0.1 外网必然连不上
getenforce                           # ⑤ 防火墙排除了，再看 SELinux 拦没拦
```

- 经典误会三连：① 服务监听 127.0.0.1 只能本机连，防火墙放行也没用；② 规则配在了另一个区域，而网卡绑定的是 public，两边对不上；③ 加了 --permanent 忘了 --reload，验证自然失败。

### 重启丢失与双轨混乱

| 现象 | 根因 | 正确姿势 |
| --- | --- | --- |
| 重启后规则全丢 | 只加了 runtime 没加 --permanent | add 时带 --permanent，或收尾 --runtime-to-permanent |
| reload 后业务连接断了 | 误用 --complete-reload | 日常只用 --reload（不断已建立连接） |
| 两台机器规则不一致 | 手敲命令有遗漏 | 直接同步 /etc/firewalld/zones/*.xml 后 reload |

### SSH 自锁风险：改防火墙的保命三原则

- 原则一：动手前确认 SSH 在放行列表里（--list-services 里有 ssh）；原则二：新开一个 SSH 会话做变更，旧会话先别断，改完用新会话验证能登录再收尾；原则三：云服务器务必留好控制台（VNC/网页终端）入口，那是最后一道保命通道。

血泪教训：把默认区域改成 drop 又没放行 ssh，回车那一刻所有连接全断——没有控制台就只能进救援模式重装系统。

## 十四、面试题精选（附答题要点）

| 面试题 | 答题要点 |
| --- | --- |
| iptables 和 firewalld 的区别？ | 底层同为 netfilter；firewalld 按区域管理、支持 runtime/永久双轨与动态加载，iptables 链式匹配需整表重载 |
| runtime 和 permanent 的区别？ | runtime 立即生效但重启丢失；permanent 写配置需 --reload 生效；--runtime-to-permanent 反向存档 |
| 如何只允许指定网段访问某端口？ | 富规则 source address + port + accept，再补一条 drop 兜底，reload 后 --list-rich-rules 验证 |
| 8080 访问自动到 80 怎么做？ | --add-forward-port 端口转发；跨机加 toaddr 并开 net.ipv4.ip_forward |
| 服务器疑似被入侵，防火墙层如何应急？ | --panic-on 断网止血（控制台操作）或富规则封禁攻击源，随后转入排查取证 |
| 端口不通你的排查顺序？ | ss 看监听 -> 防火墙看规则与区域 -> SELinux -> 对端抓包，逐层排除 |

## 十五、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 层次 | netfilter 干活，firewalld 管规则 |
| zone | public 默认，--get-active-zones 看归属 |
| 双轨 | runtime 即时 / --permanent+reload 永久 |
| 精细控制 | 富规则 source+port+action |

口诀：内核门卫 netfilter，firewalld 排班表；zone 分信任，public 默认守；临时立即永久 reload，富规则圈网段，转发 toport 记心头。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
