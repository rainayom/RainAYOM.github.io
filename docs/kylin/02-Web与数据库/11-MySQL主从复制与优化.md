---
tags:
  - kylin
  - v10
  - jf2152
---

# 第11课 MySQL主从复制与优化

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 为什么主从 → 复制原理 → 搭建实战 → 读写分离 → 排错（第 11 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件2《Linux云计算基础服务篇》

## 一、概念篇：为什么需要主从复制

| 痛点 | 主从带来的解决 | 类比 |
| --- | --- | --- |
| 单机挂了业务全停 | 从库可顶上（配合 keepalived 自动切换） | 备用发电机 |
| 读多写少，单机扛不住 | 写走主库，读分给 N 个从库 | 总店接单，分店取货 |
| 备份影响线上性能 | 在从库做备份，主库零压力 | 复印店在复印件上盖章 |

## 二、原理篇：binlog + 两个线程（必考）

![MySQL主从复制与优化](../images/11/image1.png)

图：主从复制数据流

- binlog（二进制日志）：主库把每一条“改变数据”的操作记成流水账。从库靠两个线程接力：IO 线程连主库把 binlog 搬回来存成 relay log（中转日志），SQL 线程照着 relay log 重放一遍——重放完，两边数据就一致了。

- 复制方式：异步复制（默认，主库不等从库，快但主库宕机可能丢最新几条）；半同步（至少一个从库收到才确认，兼顾安全）。教学实验用默认异步即可。

## 三、实战篇：一主一从搭建（两台机器对着敲）

```bash
# ===== 主库 192.168.7.50 =====
vim /etc/my.cnf
[mysqld]
server-id=1                  # 集群内唯一身份证
log-bin=mysql-bin            # 开启 binlog 并指定前缀
systemctl restart mysqld
mysql> CREATE USER 'repl'@'192.168.7.%' IDENTIFIED BY 'Repl@12345';
mysql> GRANT REPLICATION SLAVE ON *.* TO 'repl'@'192.168.7.%';
mysql> SHOW MASTER STATUS;   # 记下 File 和 Position 两个值！

# ===== 从库 192.168.7.51 =====
vim /etc/my.cnf   ->  [mysqld] server-id=2
systemctl restart mysqld
mysql> CHANGE REPLICATION SOURCE TO
    ->   SOURCE_HOST='192.168.7.50',
    ->   SOURCE_USER='repl', SOURCE_PASSWORD='Repl@12345',
    ->   SOURCE_LOG_FILE='mysql-bin.000001',   # 主库 File 值
    ->   SOURCE_LOG_POS=157;                   # 主库 Position 值
mysql> START REPLICA;
mysql> SHOW REPLICA STATUS\G   # 看 Replica_IO_Running / Replica_SQL_Running 都要 Yes
```

老教程写 CHANGE MASTER TO / SHOW SLAVE STATUS，8.0.22 起官方改名为 SOURCE/REPLICA 系列命令，老名字仍兼容——面试能说出新旧两套更稳。

```bash
# 验证：主库建库建表，从库立刻能查到
主库: mysql> CREATE DATABASE repl_test;
从库: mysql> SHOW DATABASES;   # repl_test 出现 = 复制成功
```

## 四、使用篇：基础优化参数（my.cnf 常用项）

| 参数 | 建议值 | 作用 |
| --- | --- | --- |
| innodb_buffer_pool_size | 内存的 50~70% | InnoDB 数据缓存，最大的性能开关 |
| max_connections | 500~1000 | 最大并发连接数 |
| binlog_expire_logs_seconds | 604800（7天） | binlog 保留时间，防磁盘涨爆 |
| character-set-server | utf8mb4 | 默认字符集，杜绝中文乱码 |

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| Replica_IO_Running: Connecting | 网络/账号/防火墙问题 | 从库测试 mysql -h主IP -urepl -p 能否登录 |
| Replica_SQL_Running: No | 主从数据冲突（两边都改过同一行） | SHOW REPLICA STATUS 看 Last_Error；跳过或重建从库 |
| 主从不一致（数据漂移） | 从库被单独写入 | 从库设 super_read_only=1 只读 |
| 复制延迟越来越大 | 从库机器弱/大事务 | 升配置；大表拆小事务；并行复制 |

## 进阶篇：GTID / 只读保护 / 备份策略

### GTID 模式（新式复制，告别手动记 Position）

```bash
# 老方式要抄 File+Position，GTID 给每笔事务发全局唯一编号，从库自动对齐
# 主从 my.cnf 都加：
gtid_mode=ON
enforce_gtid_consistency=ON
# 从库 CHANGE 时加一行： SOURCE_AUTO_POSITION=1
# SHOW REPLICA STATUS\G 里 Retrieved_Gtid_Set/Executed_Gtid_Set 持续增长=复制健康
```

### 从库保护：只读 + 延迟从库

SET GLOBAL super_read_only=1;    # 从库设只读(超级用户也写不了)——防“手滑写从库” # 延迟从库：故意落后 1 小时，主库误删表时还有 1 小时窗口来救数据 CHANGE REPLICATION SOURCE TO SOURCE_DELAY=3600;   # 秒

### 生产备份策略（3-2-1 思想落地）

| 层次 | 做法 | 频率 |
| --- | --- | --- |
| 全量备份 | mysqldump --single-transaction --all-databases | 每天凌晨 1 次 |
| 增量补齐 | 备份 binlog（主库 binlog 就是增量） | 实时/每小时 |
| 异地保存 | rsync/scp 推到备份机或对象存储 | 每天 |
| 恢复演练 | 在测试机真实恢复一遍验证可用 | 每月 1 次（没演练=没有备份） |

- 恢复演练是备份的最后一环：备份文件打不开等于没备份。每月挑一天在测试库真实导回并抽查数据。

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| ERROR 1236 binlog 找不到 | 主库 binlog 被清理/重建过 | 重新全备+重新 CHANGE 对齐新位点 |
| 复制用户密码错 ERROR 1045 | repl 账号密码改了 | CHANGE REPLICATION SOURCE TO 里更新密码 |
| 主键冲突 1062 复制中断 | 两边都写了同一行 | pt-table-checksum 校验；重建从库最稳 |

## 六、binlog 深挖：三种格式对比与 event 流程

binlog 是复制的“货物”，也是误删数据后按时间点恢复的救命稻草。它的记录格式有三种（binlog_format 参数），同一句 UPDATE 在三种格式下写进日志的内容完全不同，必须分清：

| 格式 | 日志里记什么 | 优点 | 缺点 | 默认 |
| --- | --- | --- | --- | --- |
| STATEMENT | 记录 SQL 语句原文 | 日志小 | NOW()/UUID() 等不确定函数主从结果可能不一致 | 老版本默认 |
| ROW | 记录每一行改动前后的数据 | 绝对一致，恢复最可靠 | 批量 UPDATE 日志暴涨（改10万行记10万行） | 8.x 默认 |
| MIXED | 平时 STATEMENT，遇不安全语句自动切 ROW | 折中 | 行为不直观，排错难 | 少用 |

```bash
# binlog 日常操作五连
mysql> SHOW VARIABLES LIKE 'binlog_format%';   # 看当前格式
mysql> SHOW BINARY LOGS;                        # 有哪些 binlog 文件及大小
mysql> SHOW MASTER STATUS;                      # 当前写到哪个文件哪个位点
mysql> PURGE BINARY LOGS BEFORE NOW() - INTERVAL 3 DAY;   # 手动清3天前的

# 解析 binlog 内容（ROW 格式默认加密编码，要加参数翻成可读 SQL）
mysqlbinlog --base64-output=DECODE-ROWS -v /var/lib/mysql/mysql-bin.000001 | less
# 输出里能看到的 event 流：
#   GTID/Query event  -> 一条事务的起点
#   Table_map         -> 涉及哪张表
#   Write_rows/Update_rows/Delete_rows -> 行级改动（ROW 格式的核心）
#   Xid               -> 事务提交点
```

- 补全复制线程全家福（面试升级问法）：主库侧有一个 dump 线程负责“发货”（把 binlog 推给从库），从库侧 IO 线程“收货”，SQL 线程“照着做”。三个线程各司其职，任何一个断了复制就停——SHOW REPLICA STATUS 就是看它们的状态。

## 七、GTID 原理与在线切换案例

传统复制靠“文件名+位点”对齐，换主库时要人肉找新位点，极易抄错。GTID 给每个事务发全局唯一编号：server_uuid:序号（uuid 可在 /var/lib/mysql/auto.cnf 里看），从库只说“我做到编号 X 了”，缺哪段自动补哪段——像快递单号，凭单号对账，不靠人记货架。

```bash
# 从传统位点复制在线切到 GTID（滚动操作，服务不停）
# 1) 主从库都先设（在线改）
mysql> SET GLOBAL gtid_mode=OFF_PERMISSIVE;   # 第1步：允许出现 GTID
mysql> SET GLOBAL gtid_mode=ON_PERMISSIVE;    # 第2步：开始生成 GTID
mysql> SHOW GLOBAL STATUS LIKE 'ONGOING_ANONYMOUS%';  # 等匿名事务=0
mysql> SET GLOBAL gtid_mode=ON;               # 第3步：完全 GTID
mysql> SET GLOBAL enforce_gtid_consistency=ON;
# 2) my.cnf 永久化：gtid_mode=ON + enforce_gtid_consistency=ON
# 3) 从库改为自动定位
mysql> STOP REPLICA;
mysql> CHANGE REPLICATION SOURCE TO SOURCE_AUTO_POSITION=1;
mysql> START REPLICA;
mysql> SHOW REPLICA STATUS\G   # Retrieved_Gtid_Set/Executed_Gtid_Set 持续增长=健康
```

| GTID 关键状态字段 | 怎么读 |
| --- | --- |
| Retrieved_Gtid_Set | 从库已拉回来的事务编号范围 |
| Executed_Gtid_Set | 从库已重放完成的事务编号范围 |
| Auto_Position: 1 | 已启用 GTID 自动定位 |
| 两集合差距大 | SQL 线程重放慢，典型延迟，见下一节 |

## 八、半同步复制落地（安全与速度的折中）

异步复制：主库提交完不等从库，快，但主库宕机瞬间那几笔事务可能没送到从库就丢了。半同步：主库提交后至少等 1 个从库“确认收到 binlog”才对客户端报成功——快递必须等对方签收回执。代价是每个事务多一个网络往返。

```bash
# MySQL 8.4：主库装 source 端插件，从库装 replica 端插件
# 主库：
mysql> INSTALL PLUGIN rpl_semi_sync_source SONAME 'semisync_source.so';
mysql> SET GLOBAL rpl_semi_sync_source_enabled=1;
# 从库：
mysql> INSTALL PLUGIN rpl_semi_sync_replica SONAME 'semisync_replica.so';
mysql> SET GLOBAL rpl_semi_sync_replica_enabled=1;
mysql> STOP REPLICA; START REPLICA;   # 重启复制通道生效
# my.cnf 永久：rpl_semi_sync_source_enabled=1 等
```

| 半同步关键参数 | 含义 |
| --- | --- |
| rpl_semi_sync_source_timeout | 等从库 ACK 的超时（默认约10s），超时自动降级异步——不因从库抖动卡死主库 |
| rpl_semi_sync_source_wait_for_replica_count | 要等几个从库确认（默认1，可设多数派） |
| Rpl_semi_sync_source_status | 状态变量，ON=半同步在岗，OFF=已降级异步 |

- 面试一句话：半同步保证“至少一个从库收到了 binlog”，不保证“已重放完成”；超时自动降级异步保证可用性——这是 CAP 思想在 MySQL 里的体现。

## 九、主从延迟排查与 Seconds_Behind_Master 解读

Seconds_Behind_Master（SBM）= 从库 SQL 线程落后主库的秒数，粗算等于“最新搬运到的事务的时间戳 - 正在重放的事务的时间戳”。为 0 不代表绝对零延迟（主库没写入时恒为 0），但持续增长一定是重放跟不上。

| 延迟常见原因 | 对症处理 |
| --- | --- |
| 从库单线程重放，主库多线程写入 | 开并行复制 replica_parallel_workers=4（8.x 默认多线程） |
| 大事务（一条 SQL 改百万行） | 拆小事务；主库刷数据放业务低峰 |
| 从库机器配置弱/磁盘慢 | 从库配置不低于主库；SSD |
| 从库上跑重查询拖慢 SQL 线程 | 报表查询挪到独立延迟从库 |
| 网络带宽不足（binlog 传输慢） | IO 线程状态 Connecting 卡住时抓网络 |

```bash
# 延迟排查三板斧
mysql> SHOW REPLICA STATUS\G   # 1) 看 SBM 与 IO/SQL 线程状态
# Replica_IO_Running: Yes / Replica_SQL_Running: Yes
# Seconds_Behind_Master: 35   <- 落后35秒
mysql> SHOW PROCESSLIST;        # 2) 从库看 SQL 线程正卡在哪张表/哪条语句
[root@jfedu ~]# iostat -x 1     # 3) 看从库磁盘是否被打满
# 更精确用 pt-heartbeat（心跳表方案）：主库每秒写心跳，从库算时间差，
# 解决 SBM 在“主库空闲时恒为0”的失真问题
```

## 十、复制报错大全：1062 / 1032 / 1236 处理步骤

| 错误码 | 含义 | 触发场景 | 处理方向 |
| --- | --- | --- | --- |
| 1062 Duplicate entry | 主键冲突 | 从库被手滑写入过同一主键 | 核对数据后跳过或重建从库 |
| 1032 Can't find record | 找不到要改/删的行 | 主从数据已漂移，从库缺这行 | 核对差异；能接受就跳过 |
| 1236 binlog 缺失 | 主库上对应 binlog 已被清理 | 从库停太久，主库日志过期 | 只能重新全备+重建复制 |
| 1045 Access denied | 复制账号密码错/权限丢 | 改了 repl 密码 | CHANGE REPLICATION SOURCE TO 更新密码 |

```bash
# 传统模式跳过一个报错事务（确认无害后才能用！从库手动 STOP REPLICA 先）
mysql> STOP REPLICA;
mysql> SET GLOBAL sql_replica_skip_counter=1;   # 跳过1个错误事件
mysql> START REPLICA;

# GTID 模式注入空事务跳过（拿到报错事务的 GTID）
mysql> STOP REPLICA;
mysql> SET GTID_NEXT='xxxxxxxx-...:25';   # 报错信息里的那个 GTID
mysql> BEGIN; COMMIT; SET GTID_NEXT=AUTOMATIC;   # 补一个空事务占位
mysql> START REPLICA;

# 跳过不是万能药：先判断该事务“跳过会不会造成业务数据缺失”，
# 拿不准就用 pt-table-checksum 校验差异，或直接重建从库（最干净）
```

## 十一、面试题篇：主从复制八问速答

| 面试题 | 参考答法 |
| --- | --- |
| 复制原理一句话 | 主库记 binlog，从库 IO 线程搬成 relay log，SQL 线程重放 |
| 三种 binlog 格式？ | STATEMENT 记语句 / ROW 记行变更 / MIXED 自动切换；8.x 默认 ROW |
| GTID 解决什么问题？ | 告别 File+Position 人工对位，凭全局事务编号自动找差补齐 |
| 半同步和异步区别？ | 半同步至少等1从库 ACK 再提交确认；超时自动降级异步 |
| 延迟怎么排查？ | SHOW REPLICA STATUS 看 SBM -> 查大事务/并行复制/从库硬件 |
| 1062 报错怎么办？ | 先核对数据谁对，能跳过用 skip_counter 或 GTID 空事务；拿不准重建从库 |
| 怎么防止误写从库？ | super_read_only=1 |
| 误删库怎么救？ | 全备 + binlog 回放到删除点之前（延迟从库更是救命稻草） |

## 十三、my.cnf 复制相关参数逐条精讲

```bash
# 主库 my.cnf 复制区块（生产模板）
[mysqld]
server-id=1                        # 集群内唯一，绝不重复
log-bin=mysql-bin                  # 开 binlog
binlog_format=ROW                  # 行格式（8.x 默认），主从一致性最好
binlog_expire_logs_seconds=604800  # binlog 留 7 天，按磁盘量定
sync_binlog=1                      # 每事务刷盘 binlog，最安全（性能换安全）
innodb_flush_log_at_trx_commit=1   # 每事务刷 redo log，和上一条组成“双1”配置

# 从库 my.cnf 复制区块
server-id=2
relay_log=relay-bin                # 中转日志前缀
read_only=1                        # 普通用户只读
super_read_only=1                  # 连超管也只读（防手滑写从库）
replica_parallel_workers=4         # 并行重放线程数，治延迟
replica_parallel_type=LOGICAL_CLOCK  # 按事务依赖并行（8.4 默认）
```

| 参数记忆卡 | 一句话 |
| --- | --- |
| 双 1 配置 | sync_binlog=1 + flush_log_at_trx_commit=1：不丢已提交事务，主库标配 |
| sync_binlog=100 | 攒 100 个事务刷一次：性能好，宕机可能丢，从库/测试库可用 |
| read_only vs super_read_only | 前者不拦 SUPER 权限用户，后者全拦——生产从库两个都开 |
| replicate-do-db / replicate-ignore-db | 选择性复制某库 / 排除某库（按需，别滥用） |
| relay_log_recovery=ON | 中继日志损坏时自动放弃本地、重新向主库拉，自救开关 |

## 十四、架构进阶：一主多从 / 级联 / 双主 / MGR

| 拓扑 | 怎么摆 | 优缺点 |
| --- | --- | --- |
| 一主多从 | 1 主带 N 从，读全摊从库 | 最常用；主挂了要人工/工具提升新主 |
| 级联复制 | 主 -> 从1 -> 从1的从库们 | 减轻主库发 binlog 压力；中间层挂了下游全断 |
| 双主（互为主从） | A<->B 互复制，都写有风险 | 配合 keepalived 漂 VIP；写冲突靠分库避开 |
| MGR 组复制 | 多节点投票写入，自动选主 | 8.x 原生高可用，配置重，大厂多用其衍生产品 |

```bash
# 双主搭建要点（在已有主从基础上反向再做一次）
# A 库(128) 与 B 库(129) 都开：server-id 不同 + log-bin + 双方互授 repl 账号
# 自增错峰，防两边同时插入撞主键：
auto_increment_offset=1      # A 库主键 1,3,5...
auto_increment_increment=2   # 步长2
# B 库则 offset=2（2,4,6...）
# 验证：A 建表插一条，B 能看到；B 再插一条，A 也能看到 = 双向复制成
```

- 双主的心魔是“两边同时写同一行”——GTID 下复制会互相打转报冲突。纪律是：应用层只写其中一台（另一台只做热备），VIP 由 keepalived 控制，谁拿 VIP 谁可写（第 23 课 MySQL+Keepalived 就这么干）。

## 十五、数据一致性校验与修复（pt-toolkit 两板斧）

```bash
# pt-table-checksum：主库上跑，用校验和比对主从每张表（对业务影响小）
pt-table-checksum --host=192.168.7.50 --user=repl --password='Repl@12345' \
  --databases=jfedu --no-check-binlog-format
# 输出看 DIFFS 列：0=一致；>0 的表就是主从不一致的表

# pt-table-sync：按主库为基准修从库（先 --print 预览再 --execute！）
pt-table-sync --print h=192.168.7.50,u=repl,p='Repl@12345',D=jfedu,t=students \
  h=192.168.7.51            # 先看会执行哪些语句
pt-table-sync --execute ...    # 确认无误再真改
```

| 校验修复安全守则 | 原因 |
| --- | --- |
| 先 --print 后 --execute | sync 直接改从库数据，盲跑等于二次事故 |
| 数据差异大时优先重建从库 | 重搭一条新从库（备份->恢复->CHANGE）比逐行修更稳更快 |
| 校验避开业务高峰 | checksum 也要扫描数据，大表挑凌晨跑 |

## 十六、面试题篇（补充五问）

| 面试题 | 参考答法 |
| --- | --- |
| 什么是“双 1”配置？ | sync_binlog=1 + innodb_flush_log_at_trx_commit=1，最安全不丢已提交事务 |
| 主从延迟的本质？ | 主库并行写、从库串行重放的速率差；解决靠并行复制+拆大事务 |
| 双主怎么防主键冲突？ | auto_increment_offset/increment 错峰 + 应用只写一台 |
| 怎么验证主从数据一致？ | pt-table-checksum 对比校验和，DIFFS>0 的表再深查 |
| 从库还能再挂从库吗？ | 能，级联复制，log_slave_updates 开启后从库也会写自己的 binlog |

## 十八、从库巡检清单与监控脚本（日常运维动作）

主从搭好只是开始，每天都要巡检。巡检就看 SHOW REPLICA STATUS\G 里的十来个字段，下表把它们全部翻译成人话，对着抄就是一份巡检 SOP：

| SHOW REPLICA STATUS 关键字段全集 | 怎么读 |
| --- | --- |
| Replica_IO_Running: Yes | 搬货线程正常；No/Connecting 都要查网络与账号 |
| Replica_SQL_Running: Yes | 重放线程正常；No 就是撞上复制错误 |
| Seconds_Behind_Master | 延迟秒数；持续增长要处理 |
| Last_IO_Errno / Last_IO_Error | IO 线程最近的错误码与详情（1045=密码，2003=连不上） |
| Last_SQL_Errno / Last_SQL_Error | SQL 线程最近的错误码与详情（1062/1032 见第十节） |
| Retrieved_Gtid_Set / Executed_Gtid_Set | 已拉取/已重放的事务号；差距大=SQL 线程慢 |
| Source_Host / Source_Port | 连的是哪个主库（多级复制时确认没连错） |

```bash
# 一行脚本巡检：输出异常就报警（第 16 课 Zabbix 就监控这两项）
mysql -uroot -p'Jfedu@123' -e "SHOW REPLICA STATUS\G" | grep -E 'Replica_(IO|SQL)_Running|Seconds_Behind'
# 正常输出应是：
#        Replica_IO_Running: Yes
#        Replica_SQL_Running: Yes
#        Seconds_Behind_Master: 0

# 每天全量巡检清单（写在交接班本上）
# 1) 两个 Running 都是 Yes   2) SBM < 60s
# 3) show binary logs 最老的 binlog 还没过期断流  4) 磁盘剩余 > 30%
# 5) 从库 super_read_only 仍是 ON  6) 昨晚备份文件存在且非 0 字节
```

## 十九、从库重建流程（复制玩坏了的万能解法）

```bash
# 报错修不动/数据漂移严重时，重建从库是“重开一局”，五步走：
# 1) 主库做一致性全备（顺带记录 binlog 位点）
mysqldump -uroot -p'Jfedu@123' --single-transaction --all-databases \
  --source-data=2 > /tmp/all_$(date +%F).sql
# --source-data=2：备份文件注释里记录 CHANGE REPLICATION SOURCE 所需的位点
# 2) scp 到从库；3) 从库 STOP REPLICA; RESET REPLICA ALL; 清空旧复制信息
# 4) 导入：mysql -uroot -p < /tmp/all_2026-10-29.sql
# 5) 按备份文件里的位点（GTID 模式直接 SOURCE_AUTO_POSITION=1）重新 START REPLICA
```

- 记住这个万能兜底：任何复制疑难杂症——1236、神秘 1062、数据漂移——只要有一致性全备，重建从库 30 分钟内恢复青春。平时练熟这条流程，故障夜就不慌。

## 二十、误删救援案例：延迟从库的实战价值

把第九节“延迟从库”落到一个真实故事里，帮助记忆：周三下午开发人员误执行 DROP TABLE orders。普通从库秒级同步、表跟着没了；而故意落后 1 小时的延迟从库里，这张表还“活在 1 小时前”——立刻 STOP REPLICA 冻结它，从延迟从库把表 mysqldump 导出，回灌主库，损失定格在 1 小时内。

```bash
# 救援五步（延迟从库 DELAY 3600）
mysql> STOP REPLICA;                    # 1) 冻结延迟从库，不再追赶
mysqldump -uroot -p jfedu orders > /tmp/orders_rescue.sql   # 2) 从它导出误删表
mysql -h主库IP -uroot -p jfedu < /tmp/orders_rescue.sql      # 3) 回灌主库
mysql> START REPLICA;                   # 4) 恢复制跑，追平后继续当延迟从库
# 5) 复盘：收回开发直连库权限；高危操作走审批；把 --source-data 全备提频
```

| 三种“后悔药”对比 | 适用窗口 |
| --- | --- |
| 延迟从库 | 窗口=延迟时长（1小时），恢复最快，需专门机器 |
| 全备 + binlog 回放 | 任意时间点，但回放耗时随日志量增长 |
| 云数据库快照 | 云上环境最快，注意快照频率决定丢失窗口 |

## 二十一、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 复制三要素 | server-id 唯一 + 主库开 binlog + 授权 repl 账号 |
| 两个 Yes | IO 线程和 SQL 线程都要 Yes 才算通 |
| 新命令 | CHANGE REPLICATION SOURCE TO / SHOW REPLICA STATUS |
| 读写分离 | 写主读从，程序或中间件（MyCAT/代理）分发 |

口诀：binlog 记流水，IO 搬货 SQL 做；server-id 要唯一，File 和 Pos 要记牢；两个 Yes 才算通，主写从读不冲突。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
