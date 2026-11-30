---
tags:
  - 网络
---

# Linux常用网络命令

## tcpdump 抓包

### 一、安装与前置准备

```bash
# CentOS/RHEL/openEuler（最小化常缺）
yum install -y tcpdump

# Debian/Ubuntu
apt install -y tcpdump

# 查看可用网卡
tcpdump -D
ip link show
```

tcpdump 需要 CAP_NET_RAW 权限，普通用户需加 `sudo`，root 直接执行。生产环境建议用 `sudo`，不要长期 root 登录。

### 二、基本语法

```
tcpdump [选项] [过滤表达式]
```

核心选项速查：

| 选项              | 作用                                                      |
| ----------------- | --------------------------------------------------------- |
| `-i eth0`         | 指定网卡，`-i any` 抓所有网卡                             |
| `-n`              | 不反解域名（DNS），`-nn` 同时不解析端口名                 |
| `-c 100`          | 抓满 100 个包自动停止                                     |
| `-w a.pcap`       | 保存为 pcap 文件（二进制，供 Wireshark 分析）             |
| `-r a.pcap`       | 读取已保存的 pcap                                         |
| `-v / -vv / -vvv` | 详细输出（层级递增）                                      |
| `-X / -xx`        | 同时打印 hex 和 ASCII 内容                                |
| `-A`              | 只以 ASCII 打印 payload（看 HTTP 文本方便）               |
| `-s 2000`         | 每个包抓取长度，`-s 0` 抓完整包（老版本），新版默认已足够 |
| `-l`              | 行缓冲，便于管道实时处理                                  |
| `-t / -tt / -ttt` | 时间戳格式：无时间戳 / Unix 秒 / 相对时间差               |
| `-q`              | 简洁输出                                                  |
| `-C 100`          | 文件达到 100 MB 轮转，配合 `-w`                           |
| `-G 3600`         | 每 3600 秒轮转一个文件，配合 `-w`                         |
| `-Z tcpdump`      | 抓包后降权到指定用户                                      |

### 三、过滤表达式（BPF）

抓包性能的关键：**先在命令行过滤，别把所有包都抓下来再看**。

#### 1. 按 IP / 网段

```bash
# 与 192.168.1.100 的所有通信
tcpdump -nn host 192.168.1.100

# 只看源 IP / 目的 IP
tcpdump -nn src host 192.168.1.100
tcpdump -nn dst host 192.168.1.100

# 整个网段
tcpdump -nn net 192.168.1.0/24
tcpdump -nn src net 10.0.0.0/8 and dst net 172.16.0.0/12
```

#### 2. 按端口 / 协议

```bash
# 80 端口（TCP/UDP 都行，不限协议时）
tcpdump -nn port 80

# 指定 TCP 的 443，且只看方向
tcpdump -nn tcp port 443
tcpdump -nn dst port 3306
tcpdump -nn src port 53

# 端口范围（需要 proto 限定，新版支持）
tcpdump -nn tcp portrange 80-90
```

常用协议关键字：`tcp`、`udp`、`icmp`、`arp`、`ip`、`ip6`、`icmp6`。

#### 3. 逻辑组合

`and`（&&）、`or`（||）、`not`（!），组合时用括号要转义：

```bash
# 来自 192.168.1.0/24，访问本机 22 或 3306，且排除 192.168.1.5
tcpdump -nn 'src net 192.168.1.0/24 and (dst port 22 or dst port 3306) and not src host 192.168.1.5'
```

> 习惯把整个表达式用单引号包起来，避免 shell 解释括号和 `!`。

#### 4. TCP 标志位过滤（排障三连）

```bash
# 只抓 SYN（看谁在发起连接）
tcpdump -nn 'tcp[tcpflags] & tcp-syn != 0 and tcp[tcpflags] & tcp-ack == 0'

# 只抓 RST（连接被重置，排查拒绝/防火墙拦截）
tcpdump -nn 'tcp[tcpflags] & tcp-rst != 0'

# 抓 SYN 和 FIN（看连接建立与断开）
tcpdump -nn 'tcp[tcpflags] & (tcp-syn|tcp-fin) != 0'
```

### 四、高频实战命令（直接复制）

```bash
# 1. 实时抓 eth0 上访问 3306 的包，不反解、看内容
tcpdump -nn -i eth0 tcp port 3306

# 2. 抓包存文件，同时屏幕只看摘要（推荐生产排障）
tcpdump -nn -i eth0 -w mysql.pcap 'tcp port 3306'

# 3. 抓满 500 包自动停止，便于取证
tcpdump -nn -i any -c 500 'host 10.0.0.5'

# 4. 看 HTTP GET/POST 文本内容（明文 HTTP 场景）
tcpdump -nn -i eth0 -A -s 0 'tcp port 80 and (((ip[2:2] - ((ip[0]&0xf)<<2)) - ((tcp[12]&0xf0)>>2)) != 0)'

# 5. ping 连通性排查：抓 ICMP
tcpdump -nn -i eth0 icmp

# 6. ARP 异常排查：抓 ARP 广播
tcpdump -nn -i eth0 arp

# 7. 长时间轮转抓包（每小时一个文件，保留现场）
tcpdump -nn -i eth0 -G 3600 -W 24 -w '/var/log/tcpdump/cap-%Y%m%d%H.pcap' 'port not 22'

# 8. 按大小轮转（单文件 200MB，保留 10 个）
tcpdump -nn -i eth0 -C 200 -W 10 -w loop.pcap
```

### 五、输出结果怎么读

一行典型 TCP 输出：

```bash
10:23:45.123456 IP 192.168.1.20.54321 > 10.0.0.5.3306: Flags [S], seq 123456, win 64240, options [mss 1460], length 0
```

| 字段                  | 含义                         |
| --------------------- | ---------------------------- |
| `10:23:45.123456`     | 时间戳（`-tt` 变 Unix 时间） |
| `IP`                  | 网络层协议（IP/IPv6/ARP）    |
| `源.端口 > 目的.端口` | 通信方向，`>` 表示数据包方向 |
| `Flags [S]`           | TCP 标志位                   |
| `seq` / `ack`         | 序列号 / 确认号              |
| `win`                 | 接收窗口大小                 |
| `length 0`            | payload 字节数（握手包为 0） |

TCP 标志位字母对照：

| 字符 | 标志    | 说明                      |
| ---- | ------- | ------------------------- |
| `S`  | SYN     | 发起连接                  |
| `.`  | ACK     | 确认                      |
| `S.` | SYN+ACK | 服务端响应建连            |
| `F`  | FIN     | 正常关闭                  |
| `P`  | PSH     | 立即推送数据              |
| `R`  | RST     | 强制重置（被拒/端口不通） |
| `U`  | URG     | 紧急指针                  |

### 六、排障思路（对应场景）

| 现象          | 抓包命令                                      | 关注点                                                       |
| ------------- | --------------------------------------------- | ------------------------------------------------------------ |
| 连不上服务    | `tcpdump -nn 'host 服务IP and tcp port 端口'` | 有没有 SYN 出去、有没有 SYN+ACK 回来；只有 SYN 没回 = 网络/防火墙/服务没起 |
| 连接被拒      | `tcpdump -nn 'tcp[tcpflags] & tcp-rst != 0'`  | 谁发的 RST，通常是端口未监听或被安全组拒绝                   |
| 数据慢/丢包   | 抓全量存 pcap 用 Wireshark                    | 看重传、乱序、RTT                                            |
| DNS 解析失败  | `tcpdump -nn -i any udp port 53`              | 请求发出是否有应答                                           |
| HTTP 返回异常 | `-A` 抓 80 端口文本                           | 直接读请求行和响应头                                         |
| 多客户端访问  | `host A and host B` 或网段过滤                | 缩小范围                                                     |

### 七、保存后用 Wireshark 分析

```bash
# 在服务器抓包落地，下载到本地分析
tcpdump -nn -i eth0 -w debug.pcap 'host 10.0.0.5'

# 服务器上快速读取
tcpdump -nn -r debug.pcap
tcpdump -nn -r debug.pcap 'tcp port 3306'
```

Wireshark 常用显示过滤（和 BPF 语法不同）：`tcp.port == 3306`、`ip.addr == 10.0.0.5`、`tcp.flags.reset == 1`、`http.request`。

### 八、生产注意事项

1. **别在高流量网卡裸抓**：不加过滤直接 `tcpdump -i eth0`，会打爆磁盘和 CPU，务必带表达式或 `-c`。
2. **保存路径单独分区**，避免 pcap 写满系统盘；用 `-C`/`-G` 轮转。
3. **`-w` 存的是原始二进制**，屏幕 `-nn -A` 看实时，两者按需分开。
4. **抓包会绕过加密**：HTTPS/TLS 只能看到握手和密文，明文内容需在客户端或服务端解密。
5. **抓包涉及合规**，生产取证需走审批，注意隐私与等保要求。



下面按图片清单整理一份**Linux 常用网络命令速查 + 实战用法**，每个都给可直接复制的命令。

## 1. ping：检测网络连通

```bash
# 测试是否能通目标 IP / 域名
ping baidu.com
ping 192.168.1.1

# 发 5 个包就停，适合脚本/快速测试
ping -c 5 baidu.com

# 限定包大小，排查 MTU / 大包问题
ping -s 1472 -c 3 baidu.com

# 指定网卡出口
ping -I eth0 baidu.com
```

看返回：`time=xx ms` 通；`Destination Host Unreachable` 目的不可达；`Request timeout` 丢包；`Name or service not known` 域名解析失败。

## 2. nc（netcat）：模拟监听端口 / 端口测试

```bash
# 安装
yum install -y nmap-ncat        # CentOS/RHEL
apt install -y netcat-openbsd   # Ubuntu

# A 机启动监听 8888 端口
nc -l 8888

# B 机连接测试，能连通即通
nc 192.168.1.10 8888

# 一行测端口是否开放（TCP）
nc -zv 192.168.1.10 22

# 批量测端口
nc -zv 192.168.1.10 22 80 443 3306
```

`-z` 只探测不发数据，`-v` 显示详细。

## 3. nmap：端口扫描

```bash
yum install -y nmap

# 扫描目标开放端口
nmap 192.168.1.10

# 全端口扫描（1-65535）
nmap -p- 192.168.1.10

# 指定端口扫描
nmap -p 22,80,443,3306 192.168.1.10

# 探测服务版本 + OS
nmap -sV -O 192.168.1.10

# 扫描整个网段存活主机
nmap -sn 192.168.1.0/24
```

> `-sn` 只做主机发现不扫端口。

## 4. telnet：检查端口是否开启

```bash
yum install -y telnet

# 测试目标端口（连通会黑屏/进入，断开用 Ctrl+] 后 quit）
telnet 192.168.1.10 22
telnet baidu.com 80

# 连接成功说明端口通；Connection refused = 端口未监听；超时 = 被防火墙挡
```

## 5. netstat：查看端口 / 连接（老命令）

```bash
# 查看所有 TCP 连接，不反解析
netstat -tunlp

# 只看监听状态
netstat -tunlpen

# 找某个端口被谁占用（如 3306）
netstat -tunlp | grep 3306
```

参数：`-t` TCP、`-u` UDP、`-n` 数字、`-l` 监听、`-p` 进程、`-e` 扩展信息。

## 6. ss：查看端口（推荐替代 netstat）

```bash
# 查看所有监听端口 + 进程
ss -tunlp

# 查看已建立连接
ss -tnp state established

# 查指定端口
ss -tunlp | grep 22

# 统计各状态连接数
ss -s
```

`ss` 比 `netstat` 快，大并发服务器上优先用。

## 7 / 8. traceroute / tracert：路由跟踪

```bash
# Linux
traceroute baidu.com
traceroute -n 192.168.1.1        # -n 不反解域名

# 指定用 TCP / ICMP 探测（部分环境 UDP 被限）
traceroute -I baidu.com
traceroute -T -p 443 baidu.com

# Windows 上叫 tracert
tracert baidu.com
```

用于定位**在哪一跳断**：逐跳显示经过的路由器和延迟，`* * *` 表示该节点不响应。

## 9. iftop：查看网卡实时流量

```bash
yum install -y iftop

# 监控 eth0
iftop -i eth0

# 不反解主机名/端口
iftop -nN -i eth0

# 只看指定网段
iftop -i eth0 -F 192.168.1.0/24
```

界面里上方是带宽刻度，中间是对端连接，底部是汇总 TX/RX。

## 10. dstat -nf：综合系统指标

```bash
yum install -y dstat

# 网络 + 文件系统（-n 网络，-f 文件系统）
dstat -nf

# 只看网络
dstat -n

# 每 1 秒采样，共 10 次
dstat -n 1 10
```

## 11. route：查看网关 / 路由表

```bash
# 查看路由表
route -n

# 添加默认网关（临时）
route add default gw 192.168.1.1

# 添加静态路由：去 10.0.0.0/24 走 192.168.1.254
route add -net 10.0.0.0 netmask 255.255.255.0 gw 192.168.1.254

# 删除路由
route del -net 10.0.0.0/24
```

现代也可用 `ip route`，临时路由重启失效，永久要写进网卡配置（ifcfg）。

## 12. 单个网卡配置多个 IP

```bash
# 临时添加（eth0:1，立即生效，重启失效）
ip addr add 192.168.1.200/24 dev eth0

# 查看
ip addr show eth0

# 删除
ip addr del 192.168.1.200/24 dev eth0
```

永久配置（CentOS/RHEL 传统脚本）：

```bash
# 复制一份别名配置
cp /etc/sysconfig/network-scripts/ifcfg-eth0 /etc/sysconfig/network-scripts/ifcfg-eth0:1
# 编辑：DEVICE=eth0:1，IPADDR=192.168.1.200，ONBOOT=yes
nmcli connection reload
ifup eth0:1
```

## 13. nslookup：DNS 解析

```bash
# 查域名对应 IP
nslookup baidu.com

# 指定 DNS 服务器查询
nslookup baidu.com 114.114.114.114

# 查 MX / 指定记录类型
nslookup -type=MX baidu.com
```

返回 `Address` 即解析结果；出现 `can't find` 说明 DNS 不通或域名不存在。

## 14. iftop（重复项）

即第 9 条，监控网卡上下行流量，无需重复安装。

## 15. iotop：磁盘 IO 监控

> 注意：这是**磁盘 I/O** 命令，不是网络命令，常和网络排查一起用定位"卡顿是不是磁盘写满"。

```bash
yum install -y iotop

# 只看实际在做 IO 的进程
iotop -o

# 非交互，每秒打印一次
iotop -bn 5
```

## 常用排障组合思路

| 排查问题         | 命令顺序                                        |
| ---------------- | ----------------------------------------------- |
| 网络不通         | `ping` → `traceroute` → `telnet/nc` 测端口      |
| 端口/进程占用    | `ss -tunlp` → `netstat -tunlp` → `lsof -i:端口` |
| DNS 异常         | `nslookup` → `cat /etc/resolv.conf`             |
| 流量异常         | `iftop -i eth0` → `dstat -nf`                   |
| 路由错误         | `route -n` / `ip route`                         |
| 对方主机是否在线 | `nmap -sn 网段`                                 |



