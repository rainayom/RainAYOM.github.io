---
tags:
  - kylin
  - v10
  - jf2152
---

# 第13课 Redis缓存与MyCAT读写分离

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— Redis 概念安装 → 核心配置 → 主从 → MyCAT 中间件（第 13 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件2《Linux云计算基础服务篇》

## 一、概念篇：Redis 是什么，为什么要缓存

- Redis = 住在内存里的键值数据库。内存比磁盘快百倍，所以它快得飞起。类比：MySQL 是仓库（大而全，取货慢），Redis 是手边货架（小而快，伸手就拿到）。

- 五大常用数据结构（面试必考）：

| 结构 | 存什么 | 典型用途 |
| --- | --- | --- |
| String | 单个值 | 缓存网页片段、计数器（点赞数 incr） |
| Hash | 对象多个字段 | 用户信息 {name:张三, age:22} |
| List | 有序列表 | 消息队列、最新动态 |
| Set | 去重集合 | 抽奖名单、共同好友 |
| ZSet | 带分数排序集合 | 排行榜（分数排序天然支持） |

- 本课采用当前开源稳定版 Redis 8.10（8.x 起内置更多功能；6/7 语法通用，生产按公司要求即可）。

## 二、安装与部署篇

```bash
dnf install -y redis          # 发行版仓库自带（编译安装版本更新，实验够用）
systemctl enable --now redis
redis-cli                      # 进入命令行
127.0.0.1:6379> set name zhangsan    # 写
OK
127.0.0.1:6379> get name             # 读
"zhangsan"
127.0.0.1:6379> del name             # 删
```

| /etc/redis.conf 核心项 | 默认 | 改法 |
| --- | --- | --- |
| bind 127.0.0.1 | 只听本机 | 远程访问改 bind 0.0.0.0（必须配 requirepass） |
| requirepass | 无 | 设密码：requirepass Redis@123 |
| maxmemory | 不限制 | 设上限如 512mb + maxmemory-policy allkeys-lru（满了删最久没用的） |
| appendonly no | 关 | 要持久化改 yes（AOF 追加日志） |

## 三、实战篇：Redis 主从复制（一条命令就能当从库）

```bash
# 从库 129 上：
redis-cli
127.0.0.1:6379> REPLICAOF 192.168.7.50 6379   # 认128当主
127.0.0.1:6379> INFO replication                  # role:slave + master_link_status:up
# 主库写 set test 1 -> 从库 get test 能读到 = 复制成功
# 读写分离落地：程序里“写”连主库，“读”连从库；配置文件写 replicaof 开机自动跟主
```

- Redis 复制默认异步——主库不等从库确认，和 MySQL 半同步是反的，速度极快但主库宕机可能差几条。要更稳用哨兵（Sentinel）自动故障转移，进阶再学。

## 四、原理篇：MyCAT——数据库中间件

MyCAT 站在应用和 MySQL 中间，像个“总调度台”：应用以为连的是一个库，其实 MyCAT 把“写”转给主库、把“读”摊给多个从库，还能按规则把大表拆到多台机器（分库分表）。

| MyCAT 概念 | 作用 | 类比 |
| --- | --- | --- |
| 逻辑库/逻辑表 | 应用看到的“假库表” | 前台报的菜单 |
| dataHost | 真实 MySQL 主机组 | 后厨群 |
| balance 属性 | 读写分离策略（0/1/2/3） | 分单规则：balance=3 读全走从库 |
| rule 分片规则 | 按 id 范围/哈希拆表 | 按地区分仓 |

- 流程：装 MyCAT（Java 环境）→ schema.xml 配逻辑库+dataHost（写主机 128，读主机 129/130）→ server.xml 配应用账号 → 应用连 MyCAT 的 8066 端口 → 在 MyCAT 上建表写入，去主从验证数据落位。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 远程连 Redis 被拒 | bind 只听本机 + 保护模式 | bind 0.0.0.0 且必须 requirepass，防火墙放行 6379 |
| 主从后从库只读报错 | 正常！从库默认只读 | 写操作走主库 |
| master_link_status:down | 网络/主库密码未配 masterauth | 从库配 masterauth 主库密码 |
| MyCAT 连不上 8066 | Java 未装/schema.xml 配错 | java -version 确认；看 mycat 日志 wrapper.log |

## 进阶篇：五大结构全实操 / 过期与淘汰 / 持久化 / 哨兵

### 五大数据结构逐个实操（复制就跑）

```bash
# String：计数器
127.0.0.1:6379> set counter 10
127.0.0.1:6379> incr counter        # 自增1 -> 11（点赞/秒杀计数就用它）
127.0.0.1:6379> get counter

# Hash：对象
127.0.0.1:6379> hset user:1 name zhangsan age 22
127.0.0.1:6379> hget user:1 name    # 取一个字段
127.0.0.1:6379> hgetall user:1      # 取全部

# List：队列/最新动态
127.0.0.1:6379> lpush news a b c    # 左进
127.0.0.1:6379> rpop news           # 右出 -> "a"（先进先出=队列）

# Set：去重
127.0.0.1:6379> sadd lottery tom jerry tom   # 重复的自动忽略
127.0.0.1:6379> smembers lottery

# ZSet：排行榜
127.0.0.1:6379> zadd rank 95 tom 88 jerry
127.0.0.1:6379> zrevrange rank 0 9 withscores   # 分数从高到低取前10
```

### 过期时间与内存淘汰

127.0.0.1:6379> set code abc EX 300    # 300 秒过期（验证码场景） 127.0.0.1:6379> ttl code               # 剩余存活秒数；-1永不过期 -2已过期 # 内存满时的淘汰策略 maxmemory-policy： #   allkeys-lru 缓存场景首选(删最久没用的) / noeviction 默认(满了报错)

### 持久化：RDB vs AOF

| 对比 | RDB（快照） | AOF（追加日志） |
| --- | --- | --- |
| 原理 | 定时把内存全量拍照存盘 | 把每条写命令追加记录 |
| 恢复速度 | 快（直接载入） | 慢（逐条重放） |
| 数据安全 | 可能丢最近一次快照后的数据 | 最多丢 1 秒（everysec） |
| 组合 | 生产两者同开：RDB 快恢复 + AOF 低丢失 | 同左 |

### 哨兵 Sentinel（自动选主，概念储备）

- 手动 REPLICAOF 的痛点：主库半夜挂了要人爬起来升主。哨兵 = 3 个以上哨兵进程盯着主库，多数判定挂掉后自动把某个从库升主、通知客户端连新主。配置 sentinel monitor 主库名 IP 6379 2（2=至少2个哨兵同意才切换）。

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| 键莫名消失 | 配了 maxmemory 触发淘汰 | info memory 看 used_memory 与策略 |
| 连接数暴涨拒绝服务 | 客户端没连池，反复新建 | 应用连池；timeout + tcp-keepalive |
| 主从数据对不上 | repl-backlog 太小频繁全量同步 | repl-backlog-size 调大（如 64mb） |

## 六、六大结构命令字典（随手查的手册页）

第 13 课正文演示了五大结构，这里补全第六种 Stream 并给每种结构一张“命令字典表”。Stream 是 5.0 加入的消息队列结构，比 List 更适合生产（有消息 ID、消费组、ack 机制）。

| String 命令 | 作用 |
| --- | --- |
| set key val / get key | 写入 / 读取 |
| incr / incrby key n | 原子自增（计数器、秒杀库存） |
| setnx key val | 不存在才写入（分布式锁的雏形） |
| mget k1 k2 | 一次取多个（减少网络往返） |
| setex key 300 val | 写入并带 300 秒过期 |

| Hash / List 命令 | 作用 |
| --- | --- |
| hset user:1 name 张三 / hget user:1 name | 存/取对象的一个字段 |
| hgetall user:1 / hdel user:1 age | 取全部字段 / 删字段 |
| lpush / rpush 队名 值 | 左进 / 右进 |
| lpop / rpop 队名 | 左出 / 右出（一进一出即队列） |
| lrange 队名 0 9 | 取前 10 条（最新动态列表） |
| blpop 队名 5 | 阻塞取值：没消息等 5 秒（消费队列） |

| Set / ZSet / Stream 命令 | 作用 |
| --- | --- |
| sadd / srem / smembers | 加 / 删 / 列出全部（自动去重） |
| sinter / sunion / sdiff | 交集（共同好友）/ 并集 / 差集（推荐算法原料） |
| scard | 集合元素个数 |
| zadd rank 分数 成员 | 按分数插入（排行榜写入） |
| zrevrange rank 0 9 withscores | 分数从高到低取前 10 |
| zincrby rank 5 tom | 给成员加 5 分（投票加分） |
| xadd mq * field val | Stream 追加消息（* 自动生成消息 ID） |
| xrange mq - + / xlen mq | 按 ID 范围读消息 / 消息总数 |
| xreadgroup / xack | 消费组读取 / 确认消费（可靠队列三件套） |

```bash
# 全体结构通用的通用命令（背 8 个）
127.0.0.1:6379> exists key      # 存在返回1
127.0.0.1:6379> type key        # 看结构类型 string/hash/list/set/zset
127.0.0.1:6379> del key         # 删（阻塞式，大 key 慎用）
127.0.0.1:6379> expire key 60   # 设 60 秒过期
127.0.0.1:6379> persist key     # 取消过期变永久
127.0.0.1:6379> dbsize          # 库里有多少个键
127.0.0.1:6379> scan 0 match user:* count 100   # 渐进遍历（生产禁用 keys *）
```

## 七、缓存三兄弟：穿透 / 击穿 / 雪崩（面试必考）

三者都是“请求绕过缓存直接砸数据库”的事故，只是砸法不同。用小区取快递类比：缓存=快递柜，数据库=快递站。

| 事故 | 定义 | 快递类比 | 解决方案 |
| --- | --- | --- | --- |
| 缓存穿透 | 查一个库里根本没有的数据，缓存永远不会有，每次都打到库 | 一直有人问“有没有寄给路人甲的件”，柜子永远空，全跑驿站问 | ① 空结果也缓存（短过期如30秒）；② 布隆过滤器先挡一道 |
| 缓存击穿 | 某个热点 key 过期瞬间，海量并发同时砸库 | 格子临期取件那一刻，全小区同时挤到驿站取同一件 | ① 热点 key 永不过期+后台异步刷新；② 互斥锁：只放一个请求去查库重建，其余等 |
| 缓存雪崩 | 大批 key 同一时刻过期（或 Redis 整体宕机），请求洪峰砸库 | 整排柜子同时清空，全小区涌向驿站 | ① 过期时间加随机值打散；② Redis 高可用（哨兵/集群）；③ 限流降级保库 |

```bash
# 伪代码感受三招（理解思想即可，第 20 课 Shell/脚本课再写完整版）
# 1) 空值缓存防穿透：
#    val = redis.get(key)
#    if val is None:  # 缓存没有
#        db_val = db.query(key)
#        redis.set(key, db_val or '', ex=30)   # 查不到也存空串30秒，挡住重复攻击
# 2) 互斥锁防击穿：
#    if redis.setnx(lock_key, 1, ex=10):    # 只有抢到锁的请求去查库
#        rebuild_cache(); redis.del(lock_key)
# 3) 防雪崩：set(key, val, ex=3600 + random.randint(0,600))  # 1小时+0~10分钟随机
```

## 八、持久化深挖：RDB 快照机制与 AOF 三档刷盘

| RDB 触发方式 | 说明 |
| --- | --- |
| save 900 1 / 300 10 / 60 10000 | 配置三档：900秒内1次修改 / 300秒10次 / 60秒1万次就快照 |
| bgsave 命令 | 手动触发：fork 子进程拍照，主进程继续服务 |
| save 命令 | 手动同步快照，主进程阻塞——生产禁用 |
| flushall/shutdown | flushall 清库会顺手触发一次 bgsave（想真清就改配置） |

| AOF 三档刷盘策略（appendfsync） | 含义 | 取舍 |
| --- | --- | --- |
| always | 每条写命令都刷盘 | 最安全最慢，几乎不用 |
| everysec | 每秒刷一次（默认） | 最多丢 1 秒数据，性能均衡——生产标配 |
| no | 交给操作系统决定 | 最快，丢失窗口不可控 |

```bash
# redis.conf 持久化区完整读懂
save 900 1
save 300 10
save 60 10000
dbfilename dump.rdb              # RDB 快照文件名
dir /var/lib/redis               # 快照落盘目录（备份它=备份全库）
appendonly yes                   # 开 AOF
appendfilename "appendonly.aof"
appendfsync everysec             # 每秒刷盘
auto-aof-rewrite-percentage 100  # AOF 涨到上次重写后体积的 2 倍
auto-aof-rewrite-min-size 64mb   # 且至少 64mb 时，自动 bgrewriteaof 瘦身
```

- AOF 为什么会越来越肥？同一批键被反复改写，日志记了全过程。重写（bgrewriteaof）按“最终状态”重新生成最小日志——像账本誊清：不管中间改了多少笔，只记每样东西现在剩多少。4.0 起支持混合持久化（aof-use-rdb-preamble yes）：重写后的基础数据用 RDB 格式存，又快又小。

## 九、哨兵配置全文解读（自动故障转移）

```bash
# /etc/redis-sentinel.conf 逐行读（3 台机器各跑一个哨兵进程）
port 26379
sentinel monitor mymaster 192.168.7.50 6379 2
#   mymaster=主库别名  IP端口=被监控的主库  2=quorum（至少2个哨兵同意主库挂了才切换）
sentinel auth-pass mymaster Redis@123     # 主库有密码时哨兵用它登录
sentinel down-after-milliseconds mymaster 5000   # 5秒连不上就标记“主观下线”
sentinel parallel-syncs mymaster 1        # 切换后从库逐个同步新主（1=稳，N=快）
sentinel failover-timeout mymaster 60000  # 一次故障转移最多 60 秒
```

| 哨兵运行要点 | 说明 |
| --- | --- |
| 为什么至少 3 个哨兵 | 奇数个投票防脑裂；1 个哨兵自己挂了就没人裁决 |
| 主观下线 -> 客观下线 | 一个哨兵觉得挂了是主观；quorum 个都同意才客观，才发起选举切换 |
| 客户端怎么找新主 | 向哨兵问 SENTINEL get-master-addr-by-name mymaster，哨兵返回当前主库地址 |
| 验证故障转移 | shutdown 主库，等 10 秒看 INFO replication 里 role 变 master |

- 防脑裂补充：主库配置 min-replicas-to-write 1 + min-replicas-max-lag 10——旧主发现自己收不到任何从库心跳就拒绝写入，避免网络分区时“两个主”各写各的数据。

## 十、MyCAT 读写分离配置逐行精讲

```bash
# schema.xml（核心三段：逻辑库 -> 数据节点 -> 数据主机）
<schema name="jfedu_db" checkSQLschema="true" sqlMaxLimit="100">
  <table name="orders" dataNode="dn1,dn2" rule="auto-sharding-long"/>
  <!-- orders 表按 id 范围拆到 dn1/dn2 两个节点 -->
</schema>
<dataNode name="dn1" dataHost="host1" database="db1"/>
<dataNode name="dn2" dataHost="host2" database="db1"/>
<dataHost name="host1" maxCon="1000" minCon="10" balance="3" writeType="0" dbType="mysql">
  <heartbeat>select user()</heartbeat>   <!-- 心跳探测主库存活 -->
  <writeHost host="w1" url="192.168.7.50:3306" user="mycat" password="Mcat@123">
    <readHost host="r1" url="192.168.7.51:3306" user="mycat" password="Mcat@123"/>
  </writeHost>
</dataHost>
# balance=3：读请求全走 readHost（主库只写）；writeType=0：写只走第一个 writeHost
```

| 常用分片规则（rule.xml） | 原理 | 适合 |
| --- | --- | --- |
| auto-sharding-long | 按 id 范围：1~500万进 dn1，500万~1000万进 dn2 | 自增主键大表，范围查询多 |
| mod-long | 按 id 取模均摊到各节点 | 数据分布要绝对均匀 |
| sharding-by-murmur | 一致性哈希，加减节点只搬一小部分数据 | 后期要扩容的表 |
| 分片不是必须 | 小表全放一个节点（不配 rule 就是单节点表） | 别为了分而分 |

```bash
# server.xml：给应用分配连接账号
<user name="app">
  <property name="password">App@12345</property>
  <property name="schemas">jfedu_db</property>   <!-- 这个账号只能看到该逻辑库 -->
</user>

# 验证读写分离三步：
mysql -h192.168.7.50 -uapp -p -P8066 jfedu_db   # 1) 8066 端口连 MyCAT
mysql> explain insert into orders(id,amt) values(6000001,99);  # 2) 看路由到哪个 dn
# 3) 主库写一条 -> 主从都查得到；从库单独停复制，MyCAT 的读不受主库影响
```

## 十一、面试题篇：Redis/MyCAT 八问速答

| 面试题 | 参考答法 |
| --- | --- |
| Redis 为什么快？ | 纯内存操作 + 单线程无锁竞争 + IO 多路复用 + 高效数据结构 |
| 五种结构各举一用例？ | String 计数器 / Hash 对象 / List 队列 / Set 去重 / ZSet 排行榜 |
| 穿透/击穿/雪崩区别？ | 穿透查不存在的数据；击穿单热点过期；雪崩大批 key 同时过期或宕机 |
| RDB 和 AOF 怎么选？ | 两者同开：RDB 快恢复，AOF 少丢失（everysec） |
| Redis 主从怎么建？ | 从库 REPLICAOF 主IP 6379，INFO replication 验证 master_link_status:up |
| 哨兵 quorum 是什么？ | 判定主库客观下线所需的最少哨兵票数 |
| MyCAT balance=3 是什么？ | 读请求全部分给 readHost，写走 writeHost，实现读写分离 |
| 生产禁用 keys * 为什么？ | 一次性遍历百万键会阻塞单线程，全站卡死；用 scan 渐进遍历 |
| Redis 单线程为什么还这么快？ | 纯内存 + epoll 多路复用，瓶颈在内存和网络而非 CPU |
| UNLINK 和 DEL 区别？ | DEL 同步删大 key 会卡；UNLINK 后台线程异步回收，不阻塞主线程 |

## 十四、Redis 安全加固专项（公网裸奔=被勒索）

Redis 默认无密码+只听本机，一旦改成 bind 0.0.0.0 却忘了 requirepass，公网扫到几小时内就会被写入挖矿定时任务（攻击者利用 CONFIG SET dir 把恶意脚本写进 crontab）。加固四板斧必须养成肌肉记忆：

```bash
# redis.conf 安全区
bind 127.0.0.1 192.168.7.50   # 只听内网地址，千万别 0.0.0.0 裸奔
requirepass Redis@123            # 强密码
protected-mode yes               # 无密码时不允许远程访问（保护模式保持开）
port 6379                        # 可改高位端口减小扫描面（可选）
rename-command FLUSHALL ""       # 禁用危险命令（置空=删除）
rename-command CONFIG  "NEWCFG9" # 或改名为只有运维知道的暗号

# 防火墙收口：只放行业务网段
firewall-cmd --permanent --add-rich-rule='rule family=ipv4 source address=192.168.7.0/24 port port=6379 protocol=tcp accept'
firewall-cmd --reload

# 登录验证与改密
redis-cli -h 192.168.7.50 -a Redis@123   # -a 带密码登录
127.0.0.1:6379> CONFIG SET requirepass NewPass@456   # 在线改密
```

| 加固清单（照抄进运维手册） | 目的 |
| --- | --- |
| bind 内网 + requirepass 强密码 | 基础两件套，缺一不可 |
| rename-command 危险命令 | FLUSHALL/CONFIG/DEBUG 等防滥用 |
| 低权限用户运行 + 目录权限收紧 | 即使被打也难提权（不用 root 跑） |
| 开启日志与 maxmemory 上限 | 异常写入有迹可循，内存不被打爆 |
| 定期升级小版本 | 安全补丁及时吃 |

## 十五、慢日志与大 Key 排查（Redis 也很慢过）

```bash
# 1) 慢日志：记执行超过阈值的命令
127.0.0.1:6379> CONFIG SET slowlog-log-slower-than 10000   # 超过 10000 微秒=10ms 记录
127.0.0.1:6379> CONFIG SET slowlog-max-len 128             # 保留最近128条
127.0.0.1:6379> SLOWLOG GET 5     # 看最近5条慢命令：序号/时间戳/耗时us/命令原文
127.0.0.1:6379> SLOWLOG RESET     # 清空

# 2) 大 Key 扫描（线上低峰执行，自带工具边扫边报）
redis-cli --bigkeys
# 输出示例：
#   [00.00%] Biggest string found 'page:home' has 256000 bytes
#   [50.00%] Biggest set    found 'user:tags' has 120000 members

# 3) 单个键精查
127.0.0.1:6379> MEMORY USAGE user:tags SAMPLES 0   # 这个键占多少字节
127.0.0.1:6379> DEBUG SLEEP 0; LLEN user:tags      # 看长度（list/set）
```

| 大 Key 的危害与治理 | 说明 |
| --- | --- |
| 删除卡顿 | 几十万元素的 key，DEL 会阻塞单线程；用 UNLINK（异步删） |
| 网络放大 | 一次 get 拉回几十 MB，打满带宽 |
| 治理三招 | 拆分（大 hash 按 id 取模拆多个）、过期分片（附时间戳清理）、改存储结构 |
| 热 Key | 另一类问题：某 key 被疯狂访问 -> 本地缓存副本/读写分离 |

## 十六、MyCAT 安装部署步骤实战

```bash
# 1) 前置：JDK 1.8+（MyCAT 基于 Java）
dnf install -y java-17-openjdk && java -version
# 2) 下载解压（社区版 MyCAT2 或经典 MyCAT1.6.7.6）
tar xzf Mycat-server-1.6.7.6-release.tar.gz -C /usr/local/
ln -s /usr/local/mycat /usr/local/mycat
# 3) 目录一览：
#   conf/schema.xml   逻辑库与数据节点（最重要）
#   conf/server.xml   连接账号与系统参数
#   conf/rule.xml     分片规则
#   logs/wrapper.log  启动排错第一现场
useradd mycat && chown -R mycat:mycat /usr/local/mycat
# 4) 启停与验证
/usr/local/mycat/bin/mycat start
ss -lntp | grep -E '8066|9066'   # 8066=数据端口(应用连) 9066=管理端口(运维连)
mysql -h127.0.0.1 -P8066 -uapp -pApp@12345 jfedu_db   # 像 MySQL 一样连
mysql -h127.0.0.1 -P9066 -uapp -p -e 'show @@heartbeat;'   # 心跳：RS_CODE=1 为正常
```

| MyCAT 三个配置文件分工 | 类比 |
| --- | --- |
| schema.xml | 菜单：应用能看到哪些库表、每张表放在哪个后厨组 |
| server.xml | 员工卡：给应用发账号、限连接数 |
| rule.xml | 分单规则：按什么把数据切到不同机房 |
| wrapper.log / mycat.log | 黑匣子：起不来先看它 |

## 十七、新手练习清单（本课作业）

| 8 道练习 | 考核点 |
| --- | --- |
| 1. 装 Redis 并 set/get/incr 走一遍 | 基本操作 |
| 2. 远程访问配置：bind+requirepass+防火墙三连 | 安全两件套 |
| 3. 五大结构各写 3 条命令并记录输出 | 数据结构 |
| 4. 配 zadd 做一个学生排行榜取前三 | ZSet 应用 |
| 5. 主从一条命令搭建并验证复制 | REPLICAOF |
| 6. 演示过期：set EX 30 后观察 ttl 变化 | 过期机制 |
| 7. 扫描 --bigkeys 并用 UNLINK 删除大 key | 大 key 治理 |
| 8. 部署 MyCAT 连通主从并 explain 一条写入 | 中间件入门 |

## 十八、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| Redis 定位 | 内存货架快，MySQL 仓库全 |
| 主从 | REPLICAOF 一句话认主，INFO replication 验证 |
| 安全 | 远程必配 requirepass |
| MyCAT | 逻辑库假象，balance 拆读写 |

口诀：redis 内存快如飞，六三七九把门擂；远程必配密码防，REPLICAOF 认主归；MyCAT 当中当调度，读从写主不排队。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
