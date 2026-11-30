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

```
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



