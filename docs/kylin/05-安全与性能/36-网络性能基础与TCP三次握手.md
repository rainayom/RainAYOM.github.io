---
tags:
  - kylin
  - v10
  - jf2152
---

# 第36课 网络性能基础与TCP三次握手

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 报文结构 → 三次握手 → 四次挥手/TIME_WAIT → 优化实战（第 36 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件9《Linux服务器性能优化实战》

## 一、概念篇：TCP 报文关键结构

| 字段 | 作用 | 排错关联 |
| --- | --- | --- |
| 源/目的端口 | 找进程（房间号） | ss -lntp 看的就是它 |
| 序号 seq / 确认号 ack | 保证可靠有序 | 抓包看断在哪一步 |
| 标志位 SYN/ACK/FIN/RST | 连接建立/确认/关闭/重置 | 大量 RST=端口没人听或被拒 |
| 窗口 Window | 流量控制（接收能力） | 窗口小=接收方扛不住 |

## 二、原理篇：三次握手与四次挥手（对着图走）

![网络性能基础与TCP三次握手](../images/36/image1.png)

图：连接建立与关闭全过程

- 握手为什么 3 次：① 客户端证明“我能发”；② 服务端回=证明“我能收能发”；③ 客户端再 ACK=证明“服务端能发我也能收”——三步刚好闭环双方收发能力，两次有风险（老连接请求迟到会误开连接）。

- TIME_WAIT 是谁：主动关闭方关闭后要等 2MSL（约 60 秒）才彻底释放——确保最后的 ACK 到达、旧报文全部消亡。所以高并发短连接服务会堆积大量 TIME_WAIT，这是正常机制不是故障。

## 三、实战篇：抓包验证（tcpdump 眼见为实）

```bash
dnf install -y tcpdump
tcpdump -i ens33 -nn port 80 -c 20
# -i 网卡  -nn 不解析域名/端口名  port 80 只抓80  -c 20 抓20个包就停
# 输出示例：
# 09:41:01.123 IP 192.168.7.1.52344 > 192.168.7.50.80: Flags [S], seq 100
# 09:41:01.124 IP ...128.80 > ...1.52344: Flags [S.], seq 200, ack 101
# 09:41:01.124 IP ...1.52344 > ...128.80: Flags [.], ack 201
# [S]=SYN [S.]=SYN+ACK [.]=ACK —— 正好三次握手
```

## 四、实战篇：文件打开数优化（最常踩的坑）

ulimit -n                        # 当前每进程最大文件数（默认1024，太小） vim /etc/security/limits.conf    # 永久调整（*表所有用户） *  soft  nofile  65535 *  hard  nofile  65535 # systemd 服务还要改：/etc/systemd/system/xx.service 加 [Service] LimitNOFILE=65535 systemctl daemon-reload && systemctl restart 服务名 cat /proc/$(pgrep nginx | head -1)/limits | grep open    # 验证生效

- too many open files 报错的本质：进程打开的 socket/文件数超过 ulimit。它有两层开关：limits.conf（登录会话）和 systemd（服务进程），改了不生效就是改错了层。

## 五、使用篇：TIME_WAIT 过多处理

| 手段 | 内核参数 | 说明 |
| --- | --- | --- |
| 复用 TIME_WAIT 端口 | net.ipv4.tcp_tw_reuse=1 | 客户端/发起方有效，首选 |
| 扩大端口范围 | net.ipv4.ip_local_port_range="1024 65535" | 可用端口更多 |
| 长连接代替短连接 | 应用层 Keep-Alive | 治本：根本不频繁握手挥手 |

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| too many open files | ulimit 太小 | 两层都调：limits.conf + systemd LimitNOFILE |
| connect: Cannot assign address | 本地端口耗尽 | tw_reuse=1 + 扩 port_range |
| 大量 SYN_RECV | SYN Flood 攻击或后端慢 | tcp_syncookies=1；查后端处理能力 |
| 大量 CLOSE_WAIT | 程序收到 FIN 没关闭连接（代码bug） | 查应用连接释放逻辑（不是内核参数能救的） |

## 进阶篇：连接状态全景 / ss 统计 / 状态机速记

### TCP 十一种状态里必须认识的六个

| 状态 | 出现时机 | 运维视角 |
| --- | --- | --- |
| LISTEN | 服务在监听端口 | ss -lntp 有它=服务活着 |
| ESTAB | 连接建立正常通信中 | 数量=当前并发量 |
| TIME_WAIT | 主动关闭方等 2MSL | 多属正常，可 tw_reuse |
| CLOSE_WAIT | 被动方收到 FIN 没关 | 持续多=应用代码泄漏连接 |
| SYN_RECV | 半连接（握手第二步后） | 暴增=SYN Flood 攻击嫌疑 |
| FIN_WAIT2 | 等对面的 FIN | 多=对端不优雅关闭 |

### ss 状态统计一条龙（值班速查）

```bash
ss -ant | awk 'NR>1{print $1}' | sort | uniq -c | sort -rn
#   320 ESTAB   <- 当前有效连接数
#   180 TIME-WAIT
#    45 LISTEN
ss -ant state established '( dport = :3306 )' | head    # 只看连数据库的连接
ss -tnp state close-wait | head    # 找出 CLOSE_WAIT 的进程（甩锅给开发有据）
```

- 两次挥手四次的记忆法：全双工=两条独立车道，每条车道要各发一次 FIN、各回一次 ACK，所以是四次，而不是两次。

## 七、分层模型：网络到底分几层（生活类比版）

面试常问 OSI 七层，工程上记住五层就够了，每一层都可以用“寄快递”来类比：物理层是公路和卡车，数据链路层是同城配送只管两个相邻站点，网络层是全国物流分拨选路线（IP 地址），传输层是收件时确认“送到你家哪个人手上”（端口号），应用层是你写的那封快递单内容本身。

| 层次 | 职责 | 代表协议/设备 | 快递类比 |
| --- | --- | --- | --- |
| 应用层 | 给用户提供具体服务 | HTTP/SSH/DNS | 快递单上的内容 |
| 传输层 | 进程到进程、可靠与流量控制 | TCP/UDP | 确认送到家里哪个人 |
| 网络层 | 跨网络选路（IP 寻址） | IP/ICMP、路由器 | 全国分拨中心选路线 |
| 数据链路层 | 相邻节点间帧传输 | 以太网、交换机 | 同城两个站点间的配送 |
| 物理层 | 比特流变成电/光信号 | 网线/光纤/网卡 | 公路与卡车 |

- 排错时分层的思想：ping 不通查下三层（线通吗、IP 对吗、路由有吗）；ping 通但服务连不上查上两层（端口监听、防火墙、服务本身）。这也是防火墙排错五步链的理论依据。

- 再补一个面试延伸：OSI 七层比五层模型多了“表示层”和“会话层”，实际工程里它们都被合并进应用层了——加密/编码（表示层职责）和长连接会话管理（会话层职责）现在都由应用自己处理，所以记五层更贴近实战。

## 八、TCP 报文头逐字段解剖

0                   1                   2                   3  0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 +-------------------------------+-------------------------------+ |          源端口号 16位         |         目的端口号 16位        | +-------------------------------+-------------------------------+ |                        序号 seq (32位)                        | +---------------------------------------------------------------+ |                        确认号 ack (32位)                      | +-------+-+-+-----------+---------------+-----------------------+ |头长度|保留|URG|ACK|PSH|RST|SYN|FIN|         窗口 16位        | +-------+-+-+-----------+---------------+-----------------------+ |        校验和 16位         |       紧急指针 16位        | +---------------------------------------------------------------+

| 字段 | 作用（讲人话） | 排错价值 |
| --- | --- | --- |
| 源/目的端口 | 找到是哪个进程在收发（房间号） | ss -lntp 看到的就是它 |
| seq 序号 | 我发出去的数据从第几个字节开始 | 判断重传/丢包 |
| ack 确认号 | 期望对方下次从第几个字节发来 | 确认对端收到哪里 |
| SYN/ACK/FIN/RST | 建连/确认/关闭/异常重置 | 大量 RST=端口没人听或被拒 |
| Window 窗口 | 接收方还能吃下多少数据 | 窗口缩到很小=接收方扛不住 |
| PSH | 催促应用赶紧取走数据 | 交互式应用常见 |
| URG/紧急指针 | 插队数据（极少用） | 基本可以忽略 |

- seq/ack 不是“第几个包”，而是“第几个字节”——这就是 TCP 可靠有序的根基：每个字节都有编号，接收方按编号重组并回确认，缺了编号就重传。

## 九、握手挥手逐包演算（seq/ack 怎么变）

以客户端 C 给服务端 S 发 “Hello”（5 字节）为例，把每一步的编号变化算出来，抓包时就能看懂每一行：

```bash
# 建立连接（三次握手）
① C -> S: SYN,    seq=x            # 我从第 x 字节开始发
② S -> C: SYN+ACK, seq=y, ack=x+1   # 我从 y 开始发；你的 x 收到了，下个发 x+1
③ C -> S: ACK,    seq=x+1, ack=y+1  # 双方编号对齐，连接 ESTABLISHED

# 传数据
④ C -> S: seq=x+1, len=5  "Hello"
⑤ S -> C: ack=x+6                     # 5 个字节收到了（x+1~x+5），下个发 x+6

# 关闭连接（四次挥手，假设 C 先关）
⑥ C -> S: FIN, seq=x+6, ack=y+1
⑦ S -> C: ACK, ack=x+7                # 服务端可能还有话说
⑧ S -> C: FIN, seq=y+1
⑨ C -> S: ACK, ack=y+2 -> 双方进入关闭，C 等 2MSL 后彻底释放
```

| 步骤 | 编号变化规律 | 记忆点 |
| --- | --- | --- |
| SYN 消耗 1 个序号 | x -> 下次 x+1 | SYN/FIN 都占一个序号，数据没有 |
| ACK 确认 | ack = 收到的最后字节 + 1 | “下个该发什么”而不是“收到几个” |
| FIN 挥手 | 每次 FIN 也占 1 个序号 | ack 再 +1 |

## 十、状态迁移深挖：TIME_WAIT 与 CLOSE_WAIT 专题

TCP 一条连接从生到死共有 11 种状态，运维不需要全背，但 TIME_WAIT 和 CLOSE_WAIT 这两个“高频过客”必须能一眼判断健康还是异常：TIME_WAIT 堆积是机制正常，CLOSE_WAIT 堆积是代码有病——这一句话就是面试和值班的分水岭。

| 对比项 | TIME_WAIT | CLOSE_WAIT |
| --- | --- | --- |
| 出现在谁身上 | 主动关闭方 | 被动关闭方 |
| 形成原因 | 关闭后按协议等 2MSL（约 60 秒） | 收到对方 FIN 后，自己的程序一直不调 close() |
| 堆积的意义 | 正常现象：高并发短连接必然有 | 故障信号：应用泄漏连接，越攒越多直到 fd 耗尽 |
| 处理方式 | tcp_tw_reuse=1 + 长连接化（治本） | 改代码：请求处理完必须关闭连接/释放资源 |
| 内核参数能救吗 | 能缓解 | 不能！任何 sysctl 都救不了代码 bug |

```bash
# 一条命令看清全局状态分布（值班贴墙上）
ss -ant | awk 'NR>1{print $1}' | sort | uniq -c | sort -rn
# 解读：TIME-WAIT 几百上千=短连接业务正常
#       CLOSE_WAIT 持续上涨且不回落=后端应用在漏关连接
ss -tnp state close-wait | head   # 直接揪出是哪个进程漏关的
```

## 十一、滑动窗口与拥塞控制（讲人话版）

滑动窗口解决“别把接收方撑死”，拥塞控制解决“别把网络挤死”。发送方不用每发一个字节就等一个确认，而是发一片（窗口大小）再统一确认，接收方通过 Window 字段不断告诉对方“我还能吃多少”——窗口就像端水盆的手，水多就放大步子，手抖就收小。

| 机制 | 人话解释 | 类比 |
| --- | --- | --- |
| 慢启动 | 刚上路小步试探，每轮窗口翻倍 | 新手开车先慢行 |
| 拥塞避免 | 窗口到阈值后改线性增长，稳着加 | 上了高速匀速提速 |
| 快重传 | 收到 3 个重复 ACK 立即重传丢失段，不等超时 | 听到三声“没收到”马上补发 |
| 快恢复 | 确认拥塞后窗口减半重新爬坡，而不是从零慢启动 | 刹车降速而不熄火 |

- 排错关联：长肥管道（延迟大带宽大）吞吐上不去，通常是窗口/缓冲太小，可调 net.core.rmem_max、wmem_max；抓包看到大量重复 ACK 和重传，则优先查丢包（交换机/网卡/线路），而不是急着调内核。

## 十二、ss 深度使用与 tcpdump 进阶

```bash
# ss -i：看单条连接的往返时延/拥塞窗口等内核统计
ss -tni state established dst 192.168.7.52
# 输出示例：rtt:0.4ms/0.5ms cwnd:10 ...  rtt 往返时延，cwnd 拥塞窗口
# rtt 突然变大 = 网络变差；cwnd 很小 = 拥塞控制被压住了

# ss -o：看连接的存活定时器（TIME_WAIT 还剩多久一目了然）
ss -tno state time-wait | head
# timer:(timewait,54sec,0) 表示这条 TIME_WAIT 还有 54 秒释放

# tcpdump 进阶：只抓握手，写入文件用 Wireshark 复盘
tcpdump -i ens33 -nn host 192.168.7.52 and port 80 -w /tmp/http.pcap
tcpdump -i any -nn 'tcp[tcpflags] & (tcp-syn|tcp-ack) != 0' -c 10
# 第二条只抓带 SYN/ACK 标志的包，握手看个明明白白
```

| tcpdump 常用参数 | 含义 |
| --- | --- |
| -i 网卡/any | 指定抓哪块网卡，any 表示全部 |
| -nn | IP 和端口都显示数字，不做反解析（必加，否则慢） |
| -c N | 抓够 N 个包自动停止 |
| -w 文件 / -r 文件 | 存成 pcap 供 Wireshark 分析 / 回放读取 |
| host x and port y | 过滤表达式：限定主机与端口，可 and/or 组合 |

## 十三、网络排错命令全家桶：从 ping 到 curl 计时

一套完整的网络排错流程就像查快递为什么没到：ping 确认“路通不通”，traceroute/mtr 看卡在哪个中转站，dig 确认“地址抄对没有”，最后 curl 带计时看是哪个环节慢——DNS 解析慢还是服务器响应慢，一测便知。

```bash
ping -c 4 192.168.7.52
# 64 bytes: icmp_seq=1 ttl=64 time=0.35 ms
# time=往返时延；持续大于 50ms 内网就不正常；丢包看 icmp_seq 是否连续

traceroute 8.8.8.8            # 逐跳列出途经路由（看卡在第几跳）
mtr 8.8.8.8                   # traceroute 的加强版，实时统计每跳丢包率

dig www.jd.com +short         # 只看解析结果；解析不出=DNS 问题
nslookup www.jd.com           # 另一个查 DNS 的工具，输出更友好

# curl 计时：一次 HTTP 请求拆成四段看哪段慢
curl -o /dev/null -s -w 'DNS解析:%{time_namelookup} 建连:%{time_connect} \
TLS:%{time_appconnect} 首字节:%{time_starttransfer} 总计:%{time_total}\n' https://www.jd.com
```

| 症状 | 第一命令 | 解读要点 |
| --- | --- | --- |
| 服务完全不通 | ping 目标IP | 通=查上层；不通=查路由/防火墙/对端关机 |
| ping 通但端口不通 | telnet IP 端口 或 nc -zv | 拒接=端口没监听或被防火墙拦 |
| 域名打不开 IP 能开 | dig 域名 | DNS 解析故障，查 /etc/resolv.conf |
| 网站时快时慢 | curl -w 四段计时 | namelookup 大=DNS 慢；starttransfer 大=后端慢 |
| 外网慢内网正常 | mtr 公网IP | 看丢包集中在哪一跳，找运营商 |

## 十四、长连接实战：Keep-Alive 与心跳

第 36 课前面讲了 TIME_WAIT 多是因为短连接频繁握手挥手，治本方案是长连接。但长连接也有自己的麻烦：中间的防火墙/NAT 设备会掐掉“闲置太久”的连接，所以要么开 TCP keepalive 保活探测，要么应用层自己定时发心跳包。

| 保活方式 | 配置位置 | 特点 |
| --- | --- | --- |
| TCP keepalive | 内核参数 tcp_keepalive_time 等 | 内核自动探测，但默认 7200 秒才启动，太久 |
| 应用层心跳 | 应用自己定时发包 | 最可控，还能顺便探测应用是否假死（主流做法） |
| HTTP Keep-Alive | Web 服务器配置 | 复用 TCP 连接传多个 HTTP 请求，减少握手 |
| 连接池校验 | 数据库连接池配置 | 借出连接前先 validate/心跳，防拿到死连接 |

```bash
# 调小 TCP keepalive：空闲 600 秒后开始探测（默认 7200 太慢）
net.ipv4.tcp_keepalive_time = 600
net.ipv4.tcp_keepalive_intvl = 30     # 每次探测间隔
net.ipv4.tcp_keepalive_probes = 3     # 3 次没回应就断开

# Nginx 侧开启 HTTP 长连接（反向代理场景前后端都要开）
keepalive_timeout 65;
keepalive_requests 100;

# 经典坑：MySQL 默认 8 小时空闲自动断连，Java 连接池次日一早报
# Communications link failure —— 解法：连接池配心跳检测/validateQuery
```

## 十五、端口连通性与带宽测试工具箱

判断“端口通不通”和“带宽够不够”是网络排错两大基本功，工具各有分工：telnet/nc 测端口能否建立 TCP 连接，iperf3 实测带宽吞吐，ab/wrk 模拟 HTTP 压力。这四个工具写进肌肉记忆，值班遇事不慌。

```bash
# nc 测端口（比 telnet 更好用，超时可控）
nc -zv 192.168.7.52 3306        # -z 只测端口不传数据 -v 显示过程
# 输出：Connection to 192.168.7.52 3306 port [tcp/mysql] succeeded!
nc -zv -w 2 10.0.0.5 6379          # -w 2 最多等 2 秒（脚本里必加）

# 服务端模拟监听（没有业务服务时自己搭测试口）
nc -l 9999                         # 对端用 nc -zv 本机IP 9999 验证防火墙规则

# iperf3 实测带宽（两端都要装 dnf install -y iperf3）
iperf3 -s                          # 服务端：192.168.7.52 上执行
iperf3 -c 192.168.7.52 -t 10    # 客户端：测 10 秒
# 输出末尾：[SUM] 0.00-10.00 sec 1.10 GBytes 945 Mbits/sec sender
# 千兆网卡跑出 945 Mbits/sec = 链路正常；只有 100 Mbits/sec = 网线/协商问题
```

| 工具 | 测什么 | 典型用法 |
| --- | --- | --- |
| telnet / nc -zv | TCP 端口能否建立连接 | 防火墙规则配完立即验证 |
| ping | 三层连通性与时延 | 通不通的第一判断 |
| iperf3 | 实际带宽吞吐 | 网络升级前后对比、压测前摸底 |
| ab -n 1000 -c 100 URL | HTTP 并发压力 | Web 服务性能基线（简单够用） |

- 排错分工口诀：ping 通 nc 不通 = 端口/防火墙问题；nc 通但业务慢 = 服务或带宽问题，用 iperf3 和 ab 继续收窄。每一步只回答一个问题，别一把梭。

## 十六、排错演练：三条真实故障链完整走一遍

光认识命令还不够，把三条高频故障按“现象 → 排查 → 根因 → 修复 → 复盘”完整走一遍，面试讲故事和值班应急都能直接套用。每条链里注意：每一步只验证一个假设，并且把关键输出截图留痕。

### 演练一：网站突然大量 502

现象：监控告警 502 激增，用户打不开页面 ① ss -lntp | grep 9000        # 后端 php-fpm 的 9000 端口没人听了！ ② systemctl status php-fpm    # inactive (dead) —— 服务挂了 ③ dmesg -T | grep -i oom      # 内存耗尽，OOM killer 把 php-fpm 全杀了 修复：systemctl restart php-fpm；限制 php 内存上限；available 加告警 复盘：根因是内存被脚本任务吃光 -> 预防靠内存限制+提前告警，而非重启

### 演练二：SSH 突然连不上，网站却正常

现象：ssh 超时，但网站响应正常（网络和机器都活着） ① ping 服务器      通        # 网络层没问题 ② nc -zv IP 22     拒绝      # 22 端口没监听 -> SSH 服务本身的问题 ③ 控制台登录：systemctl status sshd -> failed ④ sshd -t          # 语法检查：报 /etc/ssh/sshd_config line 23 有错 修复：改回配置 -> systemctl restart sshd -> 新窗口验证能登录 复盘：昨晚有人手改配置没做语法检查就重启 -> 规定 sshd -t 通过才能 restart

### 演练三：一跑备份业务就卡顿

现象：每天凌晨备份时网站响应慢 10 倍 ① iostat -x 2 5    %util 持续 98%    # 磁盘被打满 ② iotop -oPa       rsync 写入最大     # 元凶是备份任务 ③ sar -u -f /var/log/sa/sa28  凌晨 2 点 wa 飙高，与告警时间吻合 修复：rsync --bwlimit=20000 限速；备份挪到业务量最小的 4 点；独立备份盘 复盘：业务盘和备份盘不分家是根因 -> 长期方案是磁盘读写分离

| 演练 | 根因一句话 | 预防措施 |
| --- | --- | --- |
| 502 风暴 | 内存耗尽 OOM 杀掉后端 | 内存上限 + available 告警 |
| SSH 失联 | 改配置未做语法检查 | sshd -t 前置检查 + 第二会话验证 |
| 备份卡业务 | 备份与业务抢同一块盘 | 限速错峰 + 磁盘分离 |

## 十七、内核里的两个队列：半连接与全连接

三次握手在内核里其实是在两个队列里排队：客户端 SYN 进来先放半连接队列（SYN 队列），服务端回完 SYN+ACK 等第三次 ACK；三次握手完成、等应用 accept() 取走的连接放在全连接队列（accept 队列）。两个队列任何一个满了，新连接都会被丢弃——这就是高并发下“偶发 connect 超时”最常见的内核层原因。

| 对比项 | 半连接队列 | 全连接队列 |
| --- | --- | --- |
| 存放状态 | SYN_RECV（握手第二步后） | 完成握手、等 accept() |
| 长度控制 | tcp_max_syn_backlog | min(backlog, somaxconn) |
| 溢出表现 | 客户端握手超时重试 | 服务端丢弃并重发 SYN+ACK |
| 典型调优 | 高峰丢包时调到 4096 | somaxconn 与应用 backlog 一起调 |
| 异常信号 | SYN_RECV 暴增=SYN Flood | 溢出计数增长=应用 accept 太慢 |
| SYN Flood 兜底 | tcp_syncookies=1 | 队列放不下时改用算法握手（默认开启） |

```bash
# ss -lnt：监听态的 Recv-Q/Send-Q 有特殊含义
ss -lnt
# State  Recv-Q  Send-Q  Local Address:Port
# LISTEN      0     128    0.0.0.0:80
# Recv-Q = 当前全连接队列里堆了多少（接近 Send-Q 就要溢出）
# Send-Q = 全连接队列长度上限（min(backlog, somaxconn)）

# 看溢出计数：数值在增长就是实锤
nstat -az | grep -i listen
# ListenOverflows / ListenDrops 持续增长 = 全连接队列不够用
```

- 排错心法：业务偶发 connect timeout 时，先看 ss -lnt 的 Recv-Q 是否逼近 Send-Q，再看 ListenDrops 是否增长——两个都正常，才轮到怀疑网络和应用本身。一句话总结：队列问题看 Recv-Q，应用问题看 accept 速度，攻击问题看 SYN_RECV。

### 队列调优实操（Nginx 场景完整对齐）

```bash
# 目标：全连接队列跑到 4096，三处必须同时对齐
# ① 内核层
net.core.somaxconn = 4096
# ② 应用层（nginx.conf）
listen 80 backlog=4096;
# ③ 重启验证
sysctl -p /etc/sysctl.d/99-web.conf && systemctl restart nginx
ss -lnt | grep ':80 '      # Send-Q 应显示 4096
# 三处只改一处是初学者最常见的“调了没效果”——长度取的是最小值
```

## 十八、面试题精选（附答题要点）

| 面试题 | 答题要点 |
| --- | --- |
| 三次握手为什么不能两次？ | 两次无法防止“历史失效的 SYN”误建连接，也无法让服务端确认客户端能收；三次刚好闭环双方收发能力 |
| TIME_WAIT 和 CLOSE_WAIT 的区别？ | TIME_WAIT 在主动关闭方、等 2MSL、堆积正常；CLOSE_WAIT 在被动方、因程序不 close、堆积是代码泄漏 |
| 服务器 TIME_WAIT 上万怎么处理？ | 确认是高并发短连接所致后：tcp_tw_reuse=1、扩大端口范围、应用层长连接化（治本） |
| too many open files 怎么解决？ | 进程层 limits.conf + systemd LimitNOFILE 两层都要改，再核对全局 fs.file-max |
| 抓包怎么确认握手成功？ | tcpdump 看 Flags [S] -> [S.] -> [.] 三包齐了即 ESTABLISHED |
| 大量 SYN_RECV 说明什么？ | 半连接队列被占满：可能是 SYN Flood 攻击，也可能后端 accept 慢；开 tcp_syncookies 并查后端处理能力 |

## 十九、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 握手挥手 | 3 次建立，4 次关闭，TIME_WAIT 等 2MSL |
| 抓包 | tcpdump -nn port 端口，看 Flags [S][S.][.] |
| 文件数 | 两层开关 limits.conf + LimitNOFILE |
| TIME_WAIT | tw_reuse 治标，长连接治本 |

口诀：三次握手闭环定，四次挥手双向停；TIME_WAIT 等六十，tw_reuse 来复用；open files 两层调，tcpdump 里看真章。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
