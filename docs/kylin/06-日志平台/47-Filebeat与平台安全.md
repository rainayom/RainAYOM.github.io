---
tags:
  - kylin
  - v10
  - jf2152
---

# 第47课 Filebeat与平台安全

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— Filebeat 架构 → 收集 Nginx → 多日志索引 → 选型 → 安全加固（第 47 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件12《构建企业级ELK日志平台实战》

## 一、原理篇：Filebeat 是什么，凭什么替代 Logstash 上业务机

- Filebeat 是 Beats 家族的一员（Go 语言编写），专门干“读文件发出去”这一件事：内存 ~10MB、零依赖。Logstash 是 Java 大块头（默认 1G 堆），放几百台业务机太奢侈。

| 对比 | Filebeat | Logstash |
| --- | --- | --- |
| 资源占用 | 极低（10M 级） | 高（JVM 1G+） |
| 能力 | 只采集转发 | 采集+解析+输出全能 |
| 断点续传 | registry 文件记录偏移量 | sincedb |
| 架构角色 | 装在每台业务机（前端） | 集中在日志层（后端） |

## 二、实战篇：Filebeat 收集 Nginx 日志发 Logstash

```bash
rpm -ivh filebeat-8.19.0-x86_64.rpm
vim /etc/filebeat/filebeat.yml
filebeat.inputs:
- type: filestream
  id: nginx-access
  paths:
    - /var/log/nginx/access_json.log
  tags: ["nginx"]                  # 打标签，下游按标签分流

output.logstash:
  hosts: ["192.168.7.50:5044"]  # 发给 Logstash beats 端口

# Logstash 侧开 beats 输入接收
input { beats { port => 5044 } }
filter { if "nginx" in [tags] { json { source => "message" } } }

filebeat test config && filebeat test output   # 两步自检
systemctl enable --now filebeat
```

## 三、使用篇：多日志与自定义索引

```bash
# 多个 input：系统日志/Nginx/Tomcat 各配一段，打不同 tags
# Logstash output 按标签分流索引：
output {
  if "nginx" in [tags] {
    elasticsearch { index => "nginx-%{+YYYY.MM.dd}" ... }
  } else if "tomcat" in [tags] {
    elasticsearch { index => "tomcat-%{+YYYY.MM.dd}" ... }
  } else {
    elasticsearch { index => "sys-%{+YYYY.MM.dd}" ... }
  }
}
# 自定义索引按业务命名，Kibana 分别建视图、按需授权——多租户基础
```

## 四、使用篇：Filebeat vs Logstash 选型表

| 场景 | 方案 | 理由 |
| --- | --- | --- |
| 业务机几百台 | Filebeat -> Logstash 集群 -> ES | 前端轻，后端集中算 |
| 单机小规模 | Filebeat 直发 ES | 省一层组件 |
| 需要复杂解析 | 解析只放 Logstash | 业务机零负担 |
| 超大规模 | Filebeat -> Kafka -> Logstash -> ES | 队列抗洪峰 |

## 五、实战篇：Kibana 安全（8.x 内置安全栈）

```bash
# 8.x+ 默认 xpack.security.enabled=true：TLS+账号密码自带
# 1) 内置账号密码（安装时日志里 elastic 初始密码）
/usr/share/elasticsearch/bin/elasticsearch-reset-password -u elastic

# 2) 按团队建角色（最小权限）
Kibana -> Stack Management -> Security -> Roles：
  dev 角色：只读 nginx-* 索引 + 只能进指定 space
# 3) 用户绑定角色 -> 开发只看自己的日志，运维全量

# 对外暴露：Kibana 前面套 Nginx 反代 + HTTPS，勿裸奔 5601
```

## 六、故障排查篇：ELK 平台排错总表（结业总复习）

| 现象 | 排查链 | 解决 |
| --- | --- | --- |
| 日志没进 ES | filebeat test output → logstash -t → ES _cat/indices | 逐段验，断点在谁修谁 |
| 数据重复 | registry 删过/多实例同文件 | 一个文件一个采集器；别删 registry |
| Kibana 401 | 密码错/账号没权限 | reset-password；核对角色 |
| ES 变 red | 节点掉线主分片丢失 | 拉回节点/分配分片 _cat/shards 看分布 |
| 磁盘 85% 只读 | 水位保护触发 | 清索引；ILM 策略防复发 |

## 七、原理篇：Filebeat 架构深挖（harvester 与 registry 生命周期）

Filebeat 内部是一条三节流水线：input 负责发现和看管文件，harvester 负责把单个文件逐行读成事件，spooler 负责攒批发送。断点信息记录在 registry 状态文件里——不丢不重的关键就在它。

| 组件 | 职责 | 生命周期 |
| --- | --- | --- |
| input（filestream） | 扫描 paths，发现新文件就分配 harvester | 常驻，定期扫描目录 |
| harvester | 打开单个文件逐行读，一行发一个事件，读到文件尾挂起等新内容 | 文件被删/轮转后关闭 |
| spooler | 聚合 harvester 的事件，攒批发往 output | 常驻，固定内存队列 |
| registry | 记录每个文件的 inode + 偏移量 | 状态文件，实时刷盘 |

```bash
# registry 文件（/var/lib/filebeat/registry）内容示意
# {"/var/log/nginx/access.log": {"inode": 35621, "offset": 1048576}}
# 含义：access.log 已读到第 1048576 字节，重启后从这里继续，不重读
# 排障要点：offset 不涨 = 没读到新日志；删掉 registry = 全部重头读 = 重复数据
```

- 日志轮转的真相：logrotate 用 rename 方式轮转时，文件名变了但 inode 不变，harvester 握着旧 inode 把剩余内容读完才关闭，新文件在下次扫描时被发现——所以不丢日志；若用 copytruncate（拷贝后截断），截断瞬间产生的新日志有丢失窗口，采集场景建议 logrotate 用 rename。

- registry 三个运维纪律：一不删（删了=全量重读）；二备份（/var/lib/filebeat 连目录整体备份，迁移机器时带走它就不重复收）；三留意权限（filebeat 服务用户必须可写该目录，否则断点记不上、反复重读）。

- 同目录多 input 不冲突：两个 input 收同一个目录的不同 pattern（access*.log 与 error*.log）各管各的 registry 条目；但同一个文件被两个 input 同时收就会重复——一个文件一辈子只属于一个 input。

## 八、实战篇：filebeat.yml 逐段精讲（配置即文档）

filebeat.inputs: - type: filestream            # 8.x 推荐类型（旧的 log 类型已废弃）   id: nginx-access             # 唯一 ID，registry 靠它认文件   enabled: true   paths:     - /var/log/nginx/access_json.log   exclude_lines: ['^#']         # 排除 # 开头的注释行   tags: ["nginx"]               # 标签数组，下游按标签分流   fields: { env: prod }         # 自定义结构化字段   fields_under_root: true       # 字段放到顶层（否则套在 fields. 下） output.logstash:   hosts: ["192.168.7.50:5044", "192.168.7.51:5044"]  # 多台自动切换   worker: 2                     # 每个 host 的并发连接数   loadbalance: true             # 多 host 轮询（默认只做故障切换） queue.mem:   events: 4096                  # 内存队列容量，洪峰时缓冲 logging.level: info             # 排障时改 debug 能看到每一步 max_procs: 2                    # 限制 CPU 使用，业务机上要收敛

| 配置段 | 管什么 | 新手坑 |
| --- | --- | --- |
| filebeat.inputs | 从哪读、打什么标签 | type 用 filestream；每个 input 的 id 必须唯一 |
| tags/fields | 给事件贴标签 | 下游分流全靠它；忘打标签只能全进一个索引 |
| output.logstash | 发到哪 | hosts 写多个实现高可用；5044 是 beats 协议端口 |
| queue.mem | 内存队列 | 默认 4096，洪峰丢数据可加大 |
| logging.level | 自己的日志级别 | 排不出问题先开 debug |

```bash
# 两步自检，改完配置必做：
filebeat test config      # 语法检查
filebeat test output      # 真能连上 output 端吗
```

## 九、进阶篇：modules 机制深挖与 nginx module 实战

modules 是官方打包好的“采集+解析+看板”全家桶。它的解析不是在 Filebeat 里跑正则，而是把 Ingest Pipeline（ES 端的解析脚本）自动装进 ES——采集端更轻，解析集中到服务端。

```bash
# 1) 一行启用
filebeat modules enable nginx
# 2) 配路径：/etc/filebeat/modules.d/nginx.yml
- module: nginx
  access:
    enabled: true
    var.paths: ["/var/log/nginx/access_json.log"]   # access 与 error 分开收
  error:
    enabled: true
    var.paths: ["/var/log/nginx/error.log"]
# 3) 一次性把索引模板、ingest pipeline、Kibana 看板全部装好
filebeat setup --dashboards       # 需要能连上 ES 和 Kibana
systemctl restart filebeat
```

| 常用 module | 收集什么 | 自带能力 |
| --- | --- | --- |
| nginx | access/error 日志 | 字段解析 + 官方分析看板 |
| system | syslog/auth 日志 | 登录、sudo 事件视图 |
| mysql/redis | 慢查询、错误日志 | 慢 SQL 排行看板 |
| kibana/logstash | 组件自身日志 | 平台自监控 |

- 手写 input 与 modules 的取舍：常见组件（nginx/mysql/redis/system）优先 modules，十分钟上线还白送看板；自研业务日志才手写 input+tags 走 Logstash 解析。

## 十、进阶篇：processors 字典（Filebeat 端就地加工）

processors 让 Filebeat 在发送前就地做轻加工：打标签、丢噪音、展开 JSON、合并堆栈。原则：轻活自己干，重活（正则）留给 Logstash。

filebeat.inputs: - type: filestream   id: app-logs   paths: [ "/var/log/myapp/*.log" ]   processors:     # 1) add_fields：全局打业务标签，看板按 env/team 筛选     - add_fields: { fields: { env: prod, team: ops } }     # 2) drop_event：条件丢弃，健康检查日志不过网     - drop_event:         when: { contains: { message: "healthcheck" } }     # 3) decode_json_fields：JSON 字符串就地展开成字段     - decode_json_fields:         fields: [ "message" ]      # 展开哪个源字段         target: ""                  # 空串 = 字段放到顶层     # 4) add_host_metadata：自动补主机名/IP/系统版本     - add_host_metadata: ~     # 5) multiline：Java 堆栈在采集端合并（比 Logstash 端省资源）     - multiline:         type: pattern         pattern: '^\d{4}-'         negate: true         match: after               # 不匹配的行挂在上一条之后

| processor | 干什么 | when 条件写法举例 |
| --- | --- | --- |
| add_fields | 添加固定字段 | 无条件直接写 |
| drop_event | 丢弃整条事件 | contains / equals / range / regexp |
| decode_json_fields | JSON 字符串展开成字段 | fields 指源字段，target 指去处 |
| add_host_metadata | 补主机信息 | 无条件，写 ~ 即可 |
| multiline | 多行合并 | pattern / negate / match 三件套 |

## 十一、架构篇：Filebeat 输出三剑客对比（ES/Redis/Kafka）

| 维度 | 直连 ES | 经 Redis | 经 Kafka |
| --- | --- | --- | --- |
| 部署成本 | 最低（少一层） | 中（维护 Redis） | 高（Kafka 集群） |
| 吞吐上限 | 受 ES 写入限制 | 十万级/秒 | 百万级/秒 |
| 持久化 | ES 落盘 | RDB/AOF 可选，可靠性一般 | 多副本落盘，最强 |
| 消费回溯 | 无队列语义 | 读走即删 | offset 保留，可重放 |
| 适用规模 | 小环境 | 中型（第 45 课架构） | 大型/大厂 |

```bash
# 三种 output 片段（按规模三选一）
output.elasticsearch:
  hosts: ["https://192.168.7.50:9200"]
  username: "elastic"
  password: "密码"

output.redis:
  hosts: ["192.168.7.51"]
  key: "logs"                  # list 队列名
  datatype: list

output.kafka:
  hosts: ["10.0.0.11:9092"]
  topic: "nginx-logs"
  required_acks: 1
```

## 十二、安全篇：TLS 加密传输逐行配置（日志明文裸奔要不得）

日志里常有 IP、账号、业务数据，明文跨网段传输等于裸奔。8.x 组件之间默认走 TLS，而 Filebeat→Logstash 这一段要自己配证书。

```bash
# 1) Logstash 端生成自签证书（内网够用）
openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
  -keyout /etc/logstash/certs/logstash.key -out /etc/logstash/certs/logstash.crt \
  -subj "/CN=192.168.7.50"

# 2) Logstash beats input 开 TLS
input {
  beats {
    port => 5044
    ssl_enabled => true
    ssl_certificate => "/etc/logstash/certs/logstash.crt"
    ssl_key => "/etc/logstash/certs/logstash.key"
  }
}

# 3) Filebeat 端信任该证书
output.logstash:
  hosts: ["192.168.7.50:5044"]
  ssl.certificate_authorities: ["/etc/filebeat/certs/logstash.crt"]
  # 严格校验主机名可再加 ssl.verification_mode: full
```

| 参数 | 配在哪端 | 作用 |
| --- | --- | --- |
| ssl_enabled | Logstash beats input | 开启 TLS 监听，不开就是明文 |
| ssl_certificate / ssl_key | Logstash（服务端） | 出示的证书与私钥 |
| ssl.certificate_authorities | Filebeat（客户端） | 信任谁——指向服务端 crt |
| verification_mode | Filebeat | full 严校验主机名 / none 只加密不校验（内网可接受） |

## 十三、安全篇：Elastic Stack 8.x 安全体系全景

8.x 把 7.x 时代手动配的 TLS、认证、角色全部默认化：装完即有账号密码和加密通信。安全三板斧：内置用户管组件、自建角色管人、API Key 管程序。

| 内置用户 | 干什么用 | 注意 |
| --- | --- | --- |
| elastic | 超级管理员，人为登录用 | 密码只打印一次，忘了解决：reset-password |
| kibana_system | Kibana 后端连 ES 专用 | 配在 kibana.yml，不要人用 |
| logstash_system | Logstash 监控上报用 | 写数据建议另建专用账号 |
| beats_system | Beats 监控上报用 | 同理最小权限 |

```bash
# 1) 重置密码
/usr/share/elasticsearch/bin/elasticsearch-reset-password -u elastic -i

# 2) 建角色：dev 只读 nginx-*（最小权限示范）
PUT _security/role/dev_reader
{ "indices": { "names": ["nginx-*"], "privileges": ["read", "view_index_metadata"] } }

# 3) 建用户绑角色
PUT _security/user/dev01
{ "password": "Jf@123456", "roles": ["dev_reader"] }

# 4) API Key：给采集端/脚本发独立凭证，不暴露账号密码
POST _security/api_key
{ "name": "filebeat-129", "role_descriptors": { "writer": { "indices": [
  { "names": ["nginx-*"], "privileges": ["write", "create_index"] } ] } } }
```

- 密码规范：elastic 强口令专人保管；每个采集端发独立 API Key，泄露了单独吊销（DELETE _security/api_key/名称）——比共用密码安全得多。

### 13.1 平台安全基线清单（上线自查六条）

- 传输加密：ES 节点间 TLS（8.x 默认）、Filebeat→Logstash TLS、Kibana 前置 Nginx 反代加 HTTPS，三段全密文。

- 认证强制：9200/5601 不允许匿名访问；生产禁用匿名 realm；密码定期轮换并进密码库管理。

- 最小权限：按团队建角色，只授本业务索引的 read；写权限（write/create_index）只给采集专用账号。

- 网络隔离：9200/5044 只对内网段放行，防火墙白名单到具体机器；Kibana 不直接暴露公网。

- 审计留存：开启审计日志（xpack.security.audit.enabled: true），谁查过什么、谁改过权限都有账可查。

- 备份兜底：快照仓库 + SLM 定时策略，权限误操作或索引被误删时有后悔药。

## 十四、排错篇：日志没进 ES 的七段定位法（链路逐段排查）

整条链路七段：文件 → Filebeat 读取 → Filebeat 发送 → Logstash 接收 → Logstash filter → Logstash 写 ES → ES 存储。任何一段断掉，表现都是“ES 里没数据”。定位法：从前往后逐段验证，断在哪修哪。

| 段 | 检查什么 | 怎么查 |
| --- | --- | --- |
| 1 文件在写吗 | 日志文件 mtime/大小在变 | ls -l 看 mtime；tail -f 蹲新行 |
| 2 Filebeat 读了没 | registry 里 offset 涨没涨 | grep offset /var/lib/filebeat/registry* |
| 3 Filebeat 发了没 | filebeat 日志有无连接报错 | logging.level: debug；journalctl -u filebeat |
| 4 Logstash 收了没 | 5044 连接、beats input 计数 | filebeat test output；curl 127.0.0.1:9600/_node/stats |
| 5 filter 对没 | 有无 _grokparsefailure 标签 | stdout rubydebug 看事件；Discover 搜该标签 |
| 6 写 ES 成功没 | output 报错（密码/证书/磁盘） | /var/log/logstash/logstash-plain.log |
| 7 ES 存了没 | 索引存在吗、时间范围对吗 | _cat/indices；Discover 时间选择器拉大 |

```bash
# 七段定位常用命令包
tail -f /var/log/nginx/access.log                 # 段1：源头有数据
filebeat test config && filebeat test output      # 段2/3：Filebeat 自检
journalctl -u filebeat -n 50                      # 段3：Filebeat 日志
ss -tnp | grep 5044                               # 段4：连接建立了没
curl 127.0.0.1:9600/_node/stats?pretty            # 段4/5：Logstash 吞吐计数
curl -k -u elastic:密码 'https://127.0.0.1:9200/_cat/indices/nginx-*?v'  # 段7
```

经验排序：七成故障出在段 3 和段 6——Filebeat 连不上 output（防火墙/密码/证书），以及 Logstash 写不进 ES（磁盘水位/认证）。先查这两段，再补全链路。

### 14.1 三个常见误判（链路没断，是别的原因）

| 误判现象 | 真实原因 | 一招识破 |
| --- | --- | --- |
| ES 里“没数据” | Kibana 时间范围默认最近 15 分钟，而日志是昨天的 | 时间选择器拉到“最近 7 天”再看 |
| Discover 搜不到关键字 | 字段是 text 被分词了，整句短语查不到 | 改搜子字段 message.keyword 或单词 |
| 图表全是空的 | 数据视图时间字段选错（选了普通 date 字段） | Stack Management 里改回 @timestamp |

- 排错心法：先把“链路断没断”和“查的方式对不对”分开——七段定位法管链路，这一节管查询姿势。两把刷子都用上，才不会被“没数据”三个字吓住。

## 十五、面试篇：Filebeat 与安全高频面试题

| 面试题 | 答题要点 |
| --- | --- |
| Filebeat 如何保证不丢不重？ | registry 记录 inode+offset，重启续读；收到 output 确认才更新 offset——至少一次语义，极端情况可能重复但基本不丢 |
| 日志轮转会丢日志吗？ | logrotate 用 rename 方式不丢（harvester 按 inode 读完旧文件）；copytruncate 有丢失窗口 |
| Filebeat 为什么只要 10M 内存？ | Go 语言、只读转发不做解析、spooler 固定内存队列 |
| Filebeat/Logstash/Kafka 各放哪？ | Filebeat 上业务机（轻），Logstash 集中解析（重），Kafka 当缓冲队列（抗洪峰+解耦） |
| 8.x 安全默认开了什么？权限怎么管？ | TLS+认证+内置角色；权限=角色（索引/集群权限）+Space（界面隔离）+API Key（程序凭证） |
| 日志链路怎么排错？ | 七段定位法：文件→读取→发送→接收→filter→写ES→存储，逐段验证断点 |
| 日志里有敏感信息怎么办？ | 传输 TLS 加密、存储角色权限隔离、采集端 processors 脱敏（drop/mutate 掉密码字段） |
| Kibana 搜不到日志但 ES 里有？ | 先查三处：时间范围、数据视图时间字段、text 分词导致短语查不到——多数不是链路问题是查询姿势 |
| 如何给日志平台做高可用？ | Filebeat 多 output 地址轮询、Logstash 多实例+队列、ES 三节点起步、Kibana 多实例前置负载均衡 |

## 十六、进阶篇：Filebeat modules 与 processors

### 16.1 一行开启的 modules：官方调好的采集模板

```bash
# 手写 input 要自己配路径/字段/multiline；modules 是官方打包好的“预设卡带”
filebeat modules enable nginx mysql redis system
vim /etc/filebeat/modules.d/nginx.yml   # enable: true + 日志路径
# modules 自带：路径模板、字段解析（配合 Logstash/Ingest pipeline）、Kibana 自带看板

# 关键一步：导入官方看板（在 Kibana 里直接出现 nginx 日志分析页）
filebeat setup --dashboards
```

### 16.2 processors：在 Filebeat 端就地加工

filebeat.inputs:   - type: filestream     id: app-logs     paths: [ "/var/log/myapp/*.log" ]     processors:       - add_fields: { fields: { env: prod, team: ops } }   # 全局打标签，方便按团队筛       - drop_event:                                        # 丢弃没用的心跳日志，省带宽           when:             contains: { message: "healthcheck" }       - decode_json_fields: { fields: ["message"], target: "" }  # JSON 日志就地展开       - add_host_metadata: ~                                # 自动补主机 IP/系统信息

| 能力 | 手写 input + Logstash | modules + processors |
| --- | --- | --- |
| 上手速度 | 全手工，学得深 | 一行 enable，起步快 |
| 解析位置 | 集中到 Logstash 算 | 轻解析在采集端，重的留给 Logstash |
| 适用场景 | 任意自定义格式 | Nginx/MySQL/Redis 等常见组件 |
| 企业实践 | 复杂业务日志 | 常规组件优先 modules，够用 |

结课寄语：从第 1 课的 ls 到第 47 课的 ELK 集群，47 课覆盖了一条完整的 Linux 云计算工程师成长线——系统 → 网络 → 服务 → 自动化 → 虚拟化 → 容器 → 容器编排 → 可观测性。笔记在手，命令要多敲：纸上得来终觉浅，绝知此事要躬行。

## 十七、速查小结（全系列结课）

| 要点 | 一句话记忆 |
| --- | --- |
| Filebeat 定位 | 轻量采集器，registry 记断点 |
| 架构公式 | Filebeat 前端采 + Logstash 集中算 + ES 存 + Kibana 看 |
| 安全 | 8.x 自带 TLS+账号，按角色授权 |
| 提效 | 常见组件用 modules，看板 filebeat setup 一步到位 |
| 排错总法 | test 自检 → 逐段验证 → _cat API 看真相 |

口诀：filebeat 轻装上阵地，registry 记断点；采集转发不打折，解析交给 logstash；安全自带八点点，角色授权分租户；test 自检逐段查，ELK 平台稳如山。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
