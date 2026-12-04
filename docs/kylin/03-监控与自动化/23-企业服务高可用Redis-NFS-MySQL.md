---
tags:
  - kylin
  - v10
  - jf2152
---

# 第23课 企业服务高可用Redis-NFS-MySQL

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 通用框架回顾 → 三种服务落地 → 对比 → 脑裂排查（第 23 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件5《LVS+Keepalived高可用实战》

## 一、原理篇：Keepalived 通用高可用框架（复习+升级）

第 21 课用 keepalived 2.4.3 保过 nginx，本课把框架抽象出来——它不关心你保的是什么服务，只做两件事：① VRRP 抢 VIP（谁优先级高谁拿）；② track_script 健康检查（服务死了主动降权让 VIP）。

```bash
# 通用骨架（两台机器，主 100 备 90）
vrrp_script chk_svc {
    script "/usr/local/bin/check_svc.sh"   # 换成对应服务的检查脚本
    interval 2      # 每2秒查一次
    weight -30      # 失败就把优先级减30(100->70<90)，VIP让位
    fall 2          # 连续失败2次才算真挂(防抖)
    rise 2          # 连续成功2次才恢复
}
vrrp_instance VI_1 {
    state MASTER / BACKUP
    interface ens33
    virtual_router_id 51      # 主备必须一致
    priority 100 / 90
    advert_int 1
    virtual_ipaddress { 192.168.7.60/24 }
    track_script { chk_svc }
}
```

## 二、实战篇：Redis + Keepalived（缓存高可用）

```bash
# 前提：128/129 已配 Redis 主从(REPLICAOF)，应用连 VIP:6379
# /usr/local/bin/check_redis.sh
#!/bin/bash
redis-cli -h 127.0.0.1 -a 'Redis@123' --no-auth-warning ping | grep -q PONG
# PONG=活着；Master 挂时由 notify 脚本把本机从库提升为主

# 从库升主脚本 redis_promote.sh（Master 的 notify_fault 调用）
redis-cli -a 'Redis@123' --no-auth-warning REPLICAOF NO ONE
```

- 流程：VIP 平时在主 Redis 上 → 主挂 → 检查脚本失败 → VIP 漂到备机 + 备机执行 REPLICAOF NO ONE 升主 → 应用无感。应用必须连 VIP 而不是固定 IP，这是高可用的前提。

## 三、实战篇：NFS + Keepalived（共享存储高可用）

- NFS 单点痛点：两台 Web 挂同一个 NFS，NFS 一挂全站图片/附件没了。解法：两台 NFS 主备 + VIP，数据用 rsync+inotify 实时同步。

```bash
# 备 NFS 数据实时同步（inotify 监听文件变化 -> rsync 推送）
dnf install -y inotify-tools
while inotifywait -r -e modify,create,delete /data/nfs; do
    rsync -az --delete /data/nfs/ 192.168.7.51:/data/nfs/
done
# 客户端（Web机）只挂 VIP：mount -t nfs 192.168.7.60:/data/nfs /webdata
```

- 注意 rsync 同步是“秒级”的，主库突挂可能差最后几秒写入——重要数据方案升级为分布式存储（后面云原生课程），教学实验够用。

## 四、实战篇：MySQL + Keepalived（双主+VIP）

```bash
# 双主：128/129 互为主从（两边都 CHANGE REPLICATION SOURCE TO 指向对方）
# 优点：任何一台挂，另一台既有完整数据，VIP 直接可用
# check_mysql.sh：
#!/bin/bash
mysql -uroot -p'Jfedu@123' -e 'SELECT 1;' >/dev/null 2>&1
# keepalived 挂 VIP，应用连 VIP:3306；split-brain 时靠优先级+检查兜底
```

## 五、使用篇：三种服务高可用对比

| 服务 | 检查脚本探测什么 | 故障切换动作 | 数据一致性风险 |
| --- | --- | --- | --- |
| Nginx | nginx: master 进程存在 | VIP 漂移 | 无（无状态） |
| Redis | ping 返回 PONG | VIP 漂移 + 从库升主 | 异步复制可能丢最后几条 |
| MySQL | SELECT 1 可执行 | VIP 漂移（双主数据对称） | 半同步可趋近零丢失 |
| NFS | showmount/rpc 探活 | VIP 漂移 + rsync 补齐 | 秒级差窗口 |

## 六、故障排查篇：脑裂 split-brain（两台都抢 VIP）

- 现象：VIP 同时出现在两台机器上（ip addr 各有一个）。原因：心跳断了（防火墙拦 VRRP、网卡故障）双方都以为对方死了。解决：放行 vrrp 协议/组播 224.0.0.18；物理层查网线交换机；keepalived 2.4.x 可用 auth_hmac 加密心跳。

- 先切回单点：手动 down 掉一台的 keepalived（systemctl stop keepalived），确认 VIP 只剩一个，再排查心跳链路——业务先稳住，根因慢慢查。

## 进阶篇：三套检查脚本完整版 / 手动漂移演练

### 三套健康检查脚本完整版（直接抄进生产）

```bash
# check_redis.sh —— Redis 健康检查
#!/bin/bash
redis-cli -h 127.0.0.1 -a 'Redis@123' --no-auth-warning ping | grep -q PONG || exit 1
# 再确认角色正确：主库挂时避免脑裂，从库不抢 VIP
role=$(redis-cli -h 127.0.0.1 -a 'Redis@123' --no-auth-warning info replication | grep '^role' | cut -d: -f2 | tr -d '\r')
if [ "$role" = master ]; then ip addr | grep -q 192.168.7.60 || exit 1; fi
exit 0

# check_mysql.sh —— MySQL 检查（多一层数据写入能力验证）
#!/bin/bash
mysql -uroot -p'Jfedu@123' -e 'SELECT 1;' >/dev/null 2>&1 || exit 1
echo 1 > /proc/sys/net/ipv4/conf/all/arp_ignore 2>/dev/null || true

# check_nfs.sh —— NFS 检查（rpc 服务必须活着）
#!/bin/bash
systemctl is-active nfs-server >/dev/null && showmount -e 127.0.0.1 >/dev/null 2>&1
```

### VIP 手动漂移演练（上线前必做的验证）

```bash
# ① 正常态：ip addr show ens33 | grep 200     —— 只有 Master 有 VIP
# ② 模拟故障：systemctl stop redis（Master 上）
# ③ 观察漂移：在两台机器上轮询 ip addr，1~3 秒内 VIP 出现在 BACKUP 上
# ④ 应用验证：应用连 VIP 的服务全程不中断（可用 while curl 循环观察）
# ⑤ 恢复：systemctl start redis —— 看 weight/rise 配置决定 VIP 是否回切
#    生产建议 nopreempt：备机接管后不回切，避免二次抖动
```

## 七、概念深挖：高可用的三个层次——你到底要保什么

生活类比：把公司想成一家连锁餐厅。第一层保「灶台上这道菜能不能端出来」（服务级），第二层保「这个厨师倒了另一个能顶上」（节点级），第三层保「这条街塌了隔壁分店还能营业」（机房级）。Keepalived+VIP 解决的是第二层，但先得分清楚故障场景在哪一层，才不会病急乱投医。

| 层次 | 防的是什么故障 | 典型手段 | 课程对应 |
| --- | --- | --- | --- |
| 服务级（进程） | 服务进程挂了/僵死，机器还好好的 | systemd 自动重启、supervisor 守护 | 第21课 systemd |
| 节点级（整机） | 整台服务器宕机/断电/硬件坏 | Keepalived + VIP 漂移 + 双机热备 | 第21~23课（本课） |
| 机房级（站点） | 机房断网/断电/灾害 | DNS 故障转移、异地多活、冷备热备 | 云原生课程（进阶） |

三层是叠加关系而不是二选一：systemd 保证「进程死了能拉起来」，Keepalived 保证「整台机器死了 VIP 能漂走」，机房级保证「整个机房没了还有备份站点」。生产事故复盘时按这三层逐层检查，基本不会漏。

```bash
# 判断故障落在哪一层的快速检查命令
systemctl status redis          # 服务级：进程是否活着、是否被 systemd 重启过
uptime && ip addr show ens33    # 节点级：机器是否在线、VIP 在不在本机
ping -c 3 223.5.5.5             # 机房级：外网通不通（不通可能是机房出口问题）
```

- 常见误区：只做服务级就以为高可用了。systemd 只能救「进程挂」，救不了「机器挂」——机器一挂 systemd 也跟着没了，所以必须叠加节点级方案。

- 判断口诀：机器活着服务死了=服务级；机器整个失联=节点级；一片机器同时失联=机房级/网络级。

## 八、专题：Keepalived 脑裂（split-brain）完整讲解

### 什么是脑裂，为什么危险

正常时 VIP 只在 Master 一台上。心跳链路断掉后，两台都收不到对方的 VRRP 广告包，都以为「对方死了，我该接管」，于是同时绑上同一个 VIP——这就是脑裂。生活类比：两名保安的对讲机同时没电，各自都以为岗位上没人，同时上岗，客人（客户端的 ARP 缓存）一会儿被指向 A 一会儿被指向 B，请求时通时断，比单点故障更难查。

| 脑裂成因 | 具体场景 | 对应预防 |
| --- | --- | --- |
| 防火墙拦了 VRRP | firewalld 未放行，心跳包根本过不去 | 放行 vrrp 协议：firewall-cmd --permanent --add-protocol=vrrp |
| 组播被交换机限制 | 交换机禁组播或 IGMP snooping 配错 | 改用 unicast 单播心跳（见下方配置） |
| 网卡/网线/交换机故障 | 心跳口物理断，业务口还通 | 心跳走独立网卡并 monitor 网卡状态 |
| 优先级配置错 | 两台都配了 100，谁也不让谁 | 主备优先级必须错开（如 100/90） |
| VRID 冲突 | 同网段另一组也用了 virtual_router_id 51 | 规划 VRID 分配表，全网唯一 |

### 脑裂的检测与处置

```bash
# 检测①：两台机器上各执行一次，正常应该只有一台有输出
ip addr show ens33 | grep '192.168.7.60'

# 检测②：在第三方监控机上观察 VIP 的 ARP 归属
watch -n 2 "ip neigh show | grep 192.168.7.60"
#   正常：硬件地址固定；在两个 MAC 之间来回跳 = 脑裂了

# 检测③：在真 Master 上抓 VRRP 包定位根因
tcpdump -i ens33 vrrp -nn
#   心跳包没到 = 链路/防火墙问题；心跳包到了还在抢 = 配置问题

# 处置三步（先止血后查因）：
systemctl stop keepalived      # ① 手动停一台的 keepalived，恢复单 VIP
ip addr show ens33             # ② 确认全网只剩一个 VIP，业务恢复
tcpdump -i ens33 vrrp -nn      # ③ 再抓包慢慢查心跳链路
```

### 预防配置：单播心跳

```bash
# 跨网段或交换机禁组播时，改单播心跳（两台配置互指对方）
vrrp_instance VI_1 {
    state MASTER
    interface ens33
    virtual_router_id 51
    priority 100
    advert_int 1
    unicast_src_ip 192.168.7.50      # 本机心跳源 IP
    unicast_peer {
        192.168.7.51                 # 对端 IP（备机配置反过来写）
    }
    virtual_ipaddress { 192.168.7.60/24 }
}
```

- 再叠加两道保险：① 主备之间放行 vrrp 协议；② 生产建议配 nopreempt，备机接管后不自动回切，避免二次抖动。脑裂预防宁可少点花活，心跳链路越简单越稳。

## 九、案例实战：Redis 主从切换后数据丢失排查

现象：主 Redis 宕机，Keepalived 顺利完成 VIP 漂移、从库升主，业务恢复；但第二天运营发现「昨晚最后几条订单没落库」。这类「切换成功但丢尾巴数据」是异步复制的固有窗口，排查按下面四步走。

### 排查步骤（逐条执行）

```bash
# ① 主库上确认复制架构与延迟字节数
redis-cli -a 'Redis@123' --no-auth-warning info replication
#   role:master / connected_slaves:1 / slave0:ip=...,offset=...
#   master_repl_offset（主库写入位置）减去 slave0 的 offset = 复制延迟字节数

# ② 查从库优先级（切换时谁优先升主的依据）
redis-cli -a 'Redis@123' --no-auth-warning config get replica-priority

# ③ 查持久化策略：只有 RDB 的话，崩溃窗口 = 上次快照之后的全部写入
redis-cli -a 'Redis@123' --no-auth-warning config get save
redis-cli -a 'Redis@123' --no-auth-warning config get appendonly

# ④ 从日志反推丢失时间窗
tail -200 /var/log/redis/redis.log | grep -iE 'sync|repl|master'
```

### 丢失原因与对策对照

| 丢失原因 | 典型表现 | 对策 |
| --- | --- | --- |
| 异步复制窗口 | master_repl_offset 与 slave offset 有差值 | 热点数据写 MySQL 兜底再异步进缓存；或提高同步要求 |
| 未开 AOF | appendonly=no，重启后回到 RDB 快照点 | appendonly yes + appendfsync everysec |
| 从库数据偏旧 | 升主前 offset 落后太多 | min-replicas-to-write 1 + min-replicas-max-lag 10 |
| 升主太急 | REPLICAOF NO ONE 后立即对外服务 | 升主脚本里先等 offset 追平再对外 |

```bash
# 预防配置（写进 /etc/redis.conf）：延迟过大时主库拒绝写入，把丢数据窗口压进 10 秒
min-replicas-to-write 1      # 至少 1 个从库在线才接受写
min-replicas-max-lag 10      # 从库延迟超过 10 秒视为不在线
appendonly yes               # AOF 持久化，重启不丢秒级数据
```

- 面试要点：Redis 复制是异步的，主从切换最多丢「max-lag 窗口内」的数据；要趋近零丢失就得牺牲可用性（等从库确认）或引入外部存储兜底——CAP 取舍的活例子。

## 十、生产坑大全：NFS 锁、权限与跨网段

NFS 是「最简单的共享存储」，也是「坑最多的」。下面四个坑几乎每个生产环境都踩过一遍，逐个过。

| 坑 | 现象 | 根因与解决 |
| --- | --- | --- |
| 文件锁失效 | 两台 Web 同时写一个文件，内容互相覆盖 | 锁依赖 rpcbind+rpc.statd；检查服务状态，客户端挂载用 vers=4（v4 锁内建） |
| root 被压缩 | 客户端 root 写进去的文件属主变成 nobody | 服务端默认 root_squash（安全设计）；确需 root 直写才显式 no_root_squash |
| 跨网段挂载失败 | ping 通但 mount 卡死或报错 | 防火墙拦 111/2049 及动态端口；NFSv4 只用 2049，优先 vers=4 |
| umount 卡死 | NFS 服务器宕机后客户端 umount 一直挂起 | 挂载用 hard+intr/timeo；卡死后 umount -l 懒卸载 |

```bash
# 生产推荐挂载参数（写进 /etc/fstab）
# 192.168.7.60:/data/nfs  /webdata  nfs  vers=4,hard,intr,timeo=50,_netdev  0 0
#   vers=4      用 NFSv4：只要 2049 一个端口，锁内建
#   hard+intr   服务器恢复后请求自动续发，可被信号打断（比 soft 不易丢写）
#   timeo=50    超时 5 秒（单位 0.1 秒）后重试
#   _netdev     等网络就绪后再挂载，避免开机卡住

# 服务端导出配置 /etc/exports 示例
/data/nfs 192.168.7.0/24(rw,sync,all_squash,anonuid=1000,anongid=1000)
#   all_squash：所有访问者统一映射为 anonuid 指定用户——权限最可控的做法

# 权限排查三板斧：
cat /etc/exports && exportfs -ra       # ① 服务端：导出表是否正确生效
showmount -e 192.168.7.50           # ② 中间：客户端能否看到导出清单
mount | grep nfs && id                 # ③ 客户端：挂载参数与本地用户身份
```

- 经验法则：能用 NFSv4 就不用 v3；权限用 all_squash 统一映射比逐台对 uid 省心得多；写操作频繁的目录先压测再上线。

## 十一、进阶：MySQL MHA 与主从故障切换演练

### MHA 是什么，和 Keepalived 方案有何不同

Keepalived 管「VIP 谁来拿」，但不管「从库的数据比主库旧多少」。MHA（Master High Availability）是经典的 MySQL 专用切换工具：主库挂掉时，它先对比各从库的复制位点，把数据最新的从库提升为新主，再把其他从库改挂到新主上，并尽力补齐旧主未同步的中继日志——相当于「先算账再接班」。

| 对比项 | Keepalived + 双主 | MHA |
| --- | --- | --- |
| 切换依据 | 健康检查脚本，不看数据位点 | 对比 binlog 位点，选数据最新的从库 |
| 数据丢失 | 双主半同步可趋近零，异步会丢尾巴 | 可补齐旧主中继日志，丢失更少 |
| 部署复杂度 | 低：两个配置文件 | 中：manager 节点 + 各节点工具 + 切换脚本 |
| 适用场景 | 两台小规模、可接受秒级风险 | 一主多从、对一致性要求高的场景 |

### 手工故障切换演练（看懂 MHA 在干什么）

```bash
# 拓扑：128(主) -> 129(从) / 130(从)
# ① 平时检查复制状态（从库执行）
mysql -uroot -p'Jfedu@123' -e "SHOW REPLICA STATUS\G" | grep -E 'Source_Host|Running|Seconds_Behind'

# ② 模拟主库宕机（128 上执行）
systemctl stop mysqld

# ③ 在数据最新的从库 129 上停止复制并升主
mysql -uroot -p'Jfedu@123' -e "STOP REPLICA; RESET REPLICA ALL;"

# ④ 另一台从库 130 改挂新主（GTID 模式一条命令搞定）
mysql -uroot -p'Jfedu@123' -e "STOP REPLICA; CHANGE REPLICATION SOURCE TO SOURCE_HOST='192.168.7.51', SOURCE_USER='repl', SOURCE_PASSWORD='Repl@123', SOURCE_AUTO_POSITION=1; START REPLICA;"

# ⑤ 验证：130 上 Seconds_Behind 应为 0；129 上可正常写入
```

- MHA 就是把上面 ③④ 两步自动化，并多做了两件事：切换前校验 SSH 与复制健康，切换后用脚本把写 IP/VIP 指向新主。先理解手工步骤，自动化脚本才看得懂。

## 十二、选型对比与高频面试题

### 企业高可用方案选型表

| 业务规模 | 推荐方案 | 理由 |
| --- | --- | --- |
| 两台机器的缓存层 | Keepalived + Redis 主从 + 升主脚本 | 部署最轻，秒级切换，可接受秒级丢失 |
| 多台 Web 共享存储 | Keepalived + NFS 主备 + inotify/rsync | 简单可靠；数据重要则升级分布式存储 |
| 核心数据库 | MHA / MGR / 云数据库高可用版 | 按位点切换少丢数据，有仲裁更稳 |
| 对外流量入口 | Keepalived + LVS/nginx 双活 | 第21课方案，本课通用框架的出处 |

### 高频面试题（本课范围）

| 问题 | 答题要点 |
| --- | --- |
| 什么是脑裂？怎么防？ | 心跳断双方都抢 VIP；放行 vrrp/单播心跳/独立心跳网卡/nopreempt，外加监控告警 |
| Redis 主从切换会丢数据吗？ | 异步复制有窗口；min-replicas-to-write 限写 + AOF 把损失压到秒级 |
| Keepalived 怎么判断服务挂了？ | vrrp_script 自定义脚本，fall/rise 防抖，weight 调优先级触发漂移 |
| NFS 客户端 root 写文件为什么属主是 nobody？ | 服务端 root_squash 安全机制，防客户端越权；需要时显式 no_root_squash |
| MySQL 双主和主从的区别？ | 双主互为复制、两边都可写可切；数据对称所以 VIP 方案简单，但要防自增主键冲突 |

## 十三、上线 checklist 与日常维护

高可用架构最怕「上线时没验证过切换」。按下面的 checklist 逐项打勾，全部通过才敢交给业务方——演练过的故障切换才叫高可用，没演练过的只是图纸。

| 上线前检查项 | 验证命令/动作 | 通过标准 |
| --- | --- | --- |
| VIP 归属正确 | ip addr show ens33（两台各执行一次） | 只有 Master 有 VIP |
| 健康检查生效 | Master 上 systemctl stop redis 后轮询 ip addr | 1~3 秒内 VIP 漂到备机 |
| 服务恢复自愈 | systemctl start redis 观察回切行为 | 按 rise 配置恢复，无报错 |
| 脑裂检测通过 | 第三方机 watch ip neigh 看 VIP 的 MAC | MAC 固定不跳变 |
| 应用连接方式 | 检查应用配置文件 | 连的是 VIP 不是固定 IP |
| 回切策略明确 | 确认是否配 nopreempt | 与团队约定并记录在案 |

```bash
# 日常维护速查
systemctl status keepalived        # 服务状态与最近事件
journalctl -u keepalived -n 50     # 最近 50 条日志（谁抢了 VIP、检查失败原因）
ip addr show ens33                 # 当前 VIP 归属
tcpdump -i ens33 vrrp -nn          # 抓 VRRP 心跳，priority 一目了然
# 改配置后：先 systemctl restart keepalived，再确认 VIP 没漂错方向
```

- 变更纪律：动 keepalived 配置必须两台都改、优先级错开、改完逐台重启验证——生产环境半数脑裂事故源自「只改了一台」。

## 十四、综合案例：从单机 Redis 到双机高可用的改造路径

把既有单机 Redis 改造成双机高可用，按五步走，每一步都可独立回退——改造老业务的核心是「随时能退回原状」，而不是一口气梭哈。

| 步骤 | 动作 | 回退方法 |
| --- | --- | --- |
| ① 部署备机 | 129 装 Redis，REPLICAOF 指向 128 | 停掉备机，业务无感知 |
| ② 验证同步 | 129 执行 info replication | master_link_status:up 且 offset 在涨 |
| ③ 上 Keepalived | 两台安装配置 VIP（先不接业务） | 两台 stop keepalived 即可 |
| ④ 健康检查接入 | vrrp_script + 升主脚本 | 注释掉 track_script 再 reload |
| ⑤ 应用切 VIP | 应用配置改连 200，灰度观察 | 改回原固定 IP 重启应用 |

- 第 ⑤ 步务必选低峰期灰度：先切一台应用观察半天，再切其余——缓存类服务切换瞬间的连接抖动要提前打预防针（客户端重试+连接池）。

## 十五、监控接入：让高可用「可观测」

没有监控的高可用等于盲飞——VIP 漂没漂、什么时候漂的、为什么漂，全靠事后翻日志就晚了。最小可用方案：监控三项核心指标 + 漂移事件落日志。

| 监控项 | 采集方式 | 告警阈值建议 |
| --- | --- | --- |
| keepalived 进程状态 | systemctl is-active keepalived | 非 active 立即告警 |
| VIP 归属变化 | 定时采集 ip addr 中 VIP 所在主机 | 发生漂移即告警（事件通知） |
| 健康检查失败次数 | 脚本退出码计数 | 5 分钟内失败 2 次告警 |
| 复制状态（Redis/MySQL） | info replication / SHOW REPLICA STATUS | 延迟超阈值或断开告警 |

```bash
# VIP 漂移检测脚本（监控机 crontab 每分钟跑，配合 Zabbix/告警平台）
#!/bin/bash
# 检查 VIP 当前在谁身上，和上次记录比对，变化则告警
CUR=$(ssh root@192.168.7.50 'ip addr | grep -c 192.168.7.60')
LAST=$(cat /tmp/vip_owner 2>/dev/null || echo 1)
if [ "$CUR" != "$LAST" ]; then
    echo "$(date '+%F %T') VIP 漂移：$LAST -> $CUR" >> /var/log/vip_drift.log
    # 此处接入告警：企业微信/钉钉 webhook 或 Zabbix trapper
fi
echo "$CUR" > /tmp/vip_owner
```

- 复盘价值：vip_drift.log 记录了每一次漂移的时间与方向，结合 journalctl -u keepalived 就能还原完整故障时间线——面试讲故障复盘时这是加分项。

## 十六、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 通用框架 | vrrp_script 查健康 + weight 降权 + VIP 漂移 |
| Redis HA | VIP + 从库 REPLICAOF NO ONE 升主 |
| NFS HA | VIP + inotify+rsync 秒级同步 |
| MySQL HA | 双主互备 + VIP，半同步降丢数据 |
| 脑裂 | 两台都有 VIP=心跳断了，先单点再排查 |

口诀：框架通用脚本换，VRRP 抢主查健康；Redis 升主 NO ONE，NFS 同步 inotify；MySQL 双主对称美，脑裂先停再查心。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
