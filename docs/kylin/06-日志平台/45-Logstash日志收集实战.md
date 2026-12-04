---
tags:
  - kylin
  - v10
  - jf2152
---

# 第45课 Logstash日志收集实战

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 管道模型 → 收集系统日志 → grok 解析 → Redis 队列架构（第 45 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件12《构建企业级ELK日志平台实战》

## 一、原理篇：三段式管道（必懂框架）

- Logstash 就是一条“日志流水线”：input 决定从哪进（文件/端口/beats 传来），filter 决定怎么加工（切割/改名/丢弃），output 决定存哪（ES/文件）。配置全在一个 .conf 文件里。

## 二、实战篇：收集系统日志 /var/log/messages

```bash
vim /etc/logstash/conf.d/system.conf
input {
  file {
    path => "/var/log/messages"      # 收集哪个文件
    start_position => "beginning"     # 从头开始(beginning)/从尾跟(默认end)
    type => "system"
  }
}
filter {
  grok {
    match => { "message" => "%{SYSLOGTIMESTAMP:time} %{DATA:host} %{DATA:prog}: %{GREEDYDATA:msg}" }
  }                                   # grok: 按正则模板把一坨文本切出字段!
}
output {
  elasticsearch {
    hosts => ["https://127.0.0.1:9200"]
    index => "system-%{+YYYY.MM.dd}"  # 按天建索引,方便按天清理
    user => "elastic" password => "密码" ssl_enabled => true ssl_certificate_verification => false
  }
}

# 测试配置再启动（先跑前台看输出）
/usr/share/logstash/bin/logstash -f /etc/logstash/conf.d/system.conf -t   # -t 只测语法
systemctl enable --now logstash
```

- grok 是 Logstash 灵魂：内置 %{SYSLOGTIMESTAMP} 等上百模板，把杂乱文本切成 time/host/msg 独立字段——切不出字段，Kibana 里就只能整段搜索没法聚合统计。

## 三、使用篇：Kibana Discover 验证

Kibana -> Stack Management -> 索引管理：看到 system-2026.10.29=数据进来了 Kibana -> Discover：创建数据视图(system-*) -> 选时间范围 -> 字段树里点 host/msg 聚合 # 搜语法：prog: sshd AND msg: "Failed password"  —— 精准定位爆破记录

## 四、原理篇：Redis 队列削峰架构（大流量必学）

```bash
# 采集端(filebeat/logstash) -> Redis(缓冲队列) -> Logstash集群消费 -> ES
output {
  redis { host => "192.168.7.51" data_type => "list" key => "logs" port => 6379 }
}
# 消费端 input 里 redis 读出来再写 ES
```

- 为什么加队列：日志洪峰（故障狂刷）直接灌 ES 会把它压垮；Redis 当“蓄水池”，前端随便倒，后端按自己节奏消费——削峰填谷，ES 稳如老狗。大厂用 Kafka 替代 Redis，原理相同。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| logstash 起不来端口 9600 | 配置语法错/内存不够 | -t 测试；jvm.options 降堆到 1g |
| ES 里没数据 | 索引权限/路径没权限读 | user/password 对；logstash 用户加读日志权限（setfacl） |
| grok 解析失败 _grokparsefailure | 正则模板对不上 | Kibana Grok Debugger 在线调模板 |
| 重复数据 | sincedb 记录被删后重读 | 同一文件只配一个 input；别乱删 /var/lib/logstash |

## 六、进阶篇：常用 filter 插件 与 Logstash 性能调优

### 6.1 三大常配 filter 插件

filter {   # 1) date：把日志里的时间顶替成 @timestamp（否则入库时间是“读到日志的时间”）   date { match => [ "timestamp", "dd/MMM/yyyy:HH:mm:ss Z" ] target => "@timestamp" }   # 2) mutate：字段增删改最常用的瑞士军刀   mutate {     convert => { "status" => "integer" "bytes" => "integer" }   # 字符串转数字才能做数值统计     remove_field => [ "message", "host", "path" ]                # 删冗余字段省磁盘     add_field => { "env" => "prod" }   }   # 3) geoip：把 clientip 变成国家/省市/经纬度（做地图看板用）   geoip { source => "clientip" fields => ["country_name", "city_name", "location"] } }

| filter 插件 | 干什么 | 不用它会怎样 |
| --- | --- | --- |
| date | 把日志自带时间写成 @timestamp | 全部日志时间=采集时刻，时序图全错 |
| mutate | 类型转换/删字段/改名/拼接 | status 是字符串没法 avg；冗余字段白吃磁盘 |
| geoip | IP → 地理位置 | 没法画全国访问分布地图 |
| grok | 正则切字段（本课主角） | 所有内容挤在 message 一坨 |

### 6.2 性能调优：单机 Logstash 能扛多少

| 调优点 | 怎么调 | 效果 |
| --- | --- | --- |
| pipeline.workers | = CPU 核数（默认自动） | filter 并行度，吞吐翻倍 |
| pipeline.batch.size | 默认 125，可调 250~500 | 一批多打点，减少往返 |
| JVM 堆 | jvm.options -Xms4g -Xms4g 一样大 | 避免动态扩堆抖动；别超过内存一半 |
| grok 复杂度 | 能用 dissect/json 就别上 grok | grok 正则是 CPU 大户 |
| 拆多 pipeline | config/pipelines.yml 分场景 | 互不阻塞，一条卡死不拖全局 |

验证吞吐：bin/logstash -e 后看 events/s 统计，或 Kibana Stack Monitoring 看 pipeline 延迟。洪峰扛不住就上 Redis/Kafka 队列，这是本课架构的答案。

## 七、插件篇：input 输入插件家族字典

input 决定“从哪读日志”。企业里九成的场景就是下面五个插件，把常用选项记熟，input 段就不求人。

| 插件 | 典型场景 | 关键选项 |
| --- | --- | --- |
| file | 读本机日志文件（messages/nginx） | path 路径、start_position 头/尾、sincedb_path 断点库、tags 标签 |
| beats | 接收 Filebeat 发来的日志（生产主力） | port 5044、host 监听地址、TLS 证书（第 47 课细讲） |
| tcp/udp | 接收网络直传日志（网络设备/中间件） | mode server/client、port 监听端口 |
| redis | 从 Redis 队列消费日志（削峰架构） | host、port、key 队列名、data_type list/channel |
| kafka | 从 Kafka 消费日志（大厂标配） | bootstrap_servers、topics、group_id 消费组 |

```bash
# file 插件四个关键选项逐一说明
input {
  file {
    path => "/var/log/nginx/*.log"      # 支持通配符，多文件一起收
    start_position => "beginning"        # beginning 从头读 / end 从尾跟（默认）
    sincedb_path => "/var/lib/logstash/sincedb"   # 断点记录库；删了会重头再读=重复数据
    tags => ["nginx"]                    # 打标签，output 段按标签分流索引
  }
}
```

- start_position 记忆法：beginning=把历史旧账全收上来（首次上线用）；end=只跟新账（默认）。注意：它只在 sincedb 里没有该文件记录时生效——测试想反复重读，把 sincedb_path 指到 /dev/null。

## 八、原理篇：grok 语法逐段解剖（Logstash 的灵魂）

grok 本质是“给正则起名字”：把一段正则包成 %{模式名:字段名}，几十个字符就能表达几十行正则。拆开看：百分号+花括号里写“模式名:字段名”，模式负责匹配，冒号后的名字决定切出来的字段叫什么。

### 8.1 一条 nginx 日志的逐段解剖

```bash
# 原始日志：
# 192.168.1.5 - - [29/Oct/2026:10:20:30 +0800] "GET /api/login HTTP/1.1" 200 1234

# grok 模板（逐段对应）：
%{IPORHOST:clientip}    # 匹配 IP 或主机名 -> 存入 clientip
%{DATA:ident}           # DATA=惰性匹配任意串，占位用 -> ident
%{DATA:auth}            # 第二个 "-" -> auth
\[%{HTTPDATE:time}\]      # 中括号要转义；HTTPDATE 认识 nginx 时间格式 -> time
"%{WORD:method} %{URIPATHPARAM:uri} HTTP/%{NUMBER:httpversion}"   # 请求行三件套
%{INT:status} %{INT:bytes}    # 状态码与字节数

# 切完后 Kibana 里就能按 status 聚合、按 uri 排行、按 clientip 揪爬虫
```

### 8.2 常用内置模式字典（背下这 10 个覆盖八成场景）

| 模式名 | 匹配什么 | 示例 |
| --- | --- | --- |
| NOTSPACE | 不含空格的连续串 | sshd、nginx |
| DATA | 任意短串（非贪婪） | 占位用，尽量少用 |
| GREEDYDATA | 任意长串（贪婪） | 通常放行尾兜底收剩余 |
| IP / IPORHOST | IP 或主机名 | 192.168.1.5 |
| WORD | 单个英文单词 | GET、POST |
| INT / NUMBER | 整数 / 含小数 | 200、0.05 |
| HTTPDATE | nginx 时间格式 | 29/Oct/2026:10:20:30 +0800 |
| SYSLOGTIMESTAMP | syslog 时间 | Oct 29 10:20:30 |
| LOGLEVEL | 日志级别 | ERROR、WARN |
| QS | 带引号字符串 | “/api/login”引号内的内容 |

### 8.3 自定义模式与多模板匹配

```bash
# 内置模式不够用时，自己写正则存成文件
mkdir -p /etc/logstash/patterns
echo 'JFLEVEL (ERROR|WARN|FATAL)' > /etc/logstash/patterns/extra  # 定义 JFLEVEL

filter {
  grok {
    patterns_dir => ["/etc/logstash/patterns"]       # 指向自定义模式目录
    match => { "message" => "%{JFLEVEL:level} %{GREEDYDATA:msg}" }
    match => { "message" => "%{TIMESTAMP_ISO8601:ts} %{LOGLEVEL:level} %{GREEDYDATA:msg}" }
    # 多模板自上而下依次尝试，第一条命中即停——混格式日志靠它
  }
}
```

排错神器：Kibana Dev Tools 里的 Grok Debugger，把原始日志和模板粘进去实时看切出的字段，比改配置重启快十倍。解析失败的事件会带 _grokparsefailure 标签，Discover 里一搜便知。

## 九、优化篇：正则调优与 dissect 替代方案

grok 靠正则引擎，是 CPU 消耗大户；日志量大时 filter 段八成的 CPU 都花在 grok 上。优化思路三级跳：能 JSON 不 dissect，能 dissect 不 grok，必须 grok 就把正则写得更“省”。

| 方案 | 原理 | 速度 | 适用 |
| --- | --- | --- | --- |
| json 插件 | 日志本身是 JSON，直接反序列化 | 最快 | Nginx/应用等可控格式（第 46 课首选） |
| dissect 插件 | 按分隔符原地切割，零正则 | 快 5~10 倍 | 分隔符稳定的固定格式日志 |
| grok | 正则匹配，灵活无敌 | 慢、吃 CPU | 格式混乱、必须模糊匹配的场景 |

```bash
# dissect：用 %{字段} 占位，分隔符原样照写——看一眼就会
filter {
  dissect {
    mapping => {
      # 原始：Oct 29 10:20:30 node-1 sshd[12345]: Failed password
      "message" => "%{month} %{day} %{time} %{hostname} %{prog}[%{pid}]: %{msg}"
    }
  }
}
# grok 调优三板斧：
#   1) 正则加 ^ 锚定开头，不匹配立刻失败，省掉大量回溯
#   2) 少用 DATA/GREEDYDATA 兜底，多用 NOTSPACE 等具体模式
#   3) 多模板按命中率排序，最常命中的放第一条
```

## 十、实战篇：filter 插件实战六例（每例可直接抄）

filter {   # 例1 date：修正事件时间（几乎所有日志都该配）   date {     match => [ "time", "dd/MMM/yyyy:HH:mm:ss Z", "ISO8601" ]  # 多个格式依次尝试     target => "@timestamp"       # 结果写回主时间字段   }   # 例2 mutate：类型转换/改名/替换/删除，瑞士军刀   mutate {     convert => { "status" => "integer" "bytes" => "integer" "rt" => "float" }     rename  => { "clientip" => "client_ip" }          # 字段改名     gsub    => [ "uri", "\?.*$", "" ]                 # 正则去掉 uri 的问号参数     remove_field => [ "message", "ident", "auth" ]    # 删冗余字段省磁盘   }   # 例3 grok：从 msg 里再切一层（嵌套解析）   grok { match => { "msg" => "from %{IP:src_ip} - %{WORD:action}" } }   # 例4 geoip：IP 变地理位置，地图看板的原料   geoip { source => "src_ip" fields => [ "country_name", "city_name", "location" ] }   # 例5 drop：直接丢弃——健康检查日志没分析价值，白吃磁盘   if [uri] == "/health" { drop { } }   # 例6 ruby：小段代码做 mutate 干不了的事（数值取整）   ruby { code => "event.set('rt_ms', (event.get('rt').to_f * 1000).round)" } }

| filter 插件 | 一句话定位 | 最常踩的坑 |
| --- | --- | --- |
| date | 把日志自带时间顶替 @timestamp | 格式串写错整条失败；时区差 8 小时要配 timezone |
| mutate | 转换/改名/删除/替换 | convert 改了类型，下游判断要跟着改 |
| grok | 正则切字段 | 失败打 _grokparsefailure 标签，用 Debugger 调 |
| geoip | IP → 国家/城市/经纬度 | 内网 IP 查不出结果，先排除 192.168/10 段 |
| drop | 无条件丢弃事件 | 丢错找不回来，上线前先用 stdout 验证条件 |
| ruby | 自由代码处理特殊逻辑 | 语法错会让 pipeline 起不来，先小范围测 |

## 十一、插件篇：output 输出插件与调试套路

| 插件 | 干什么 | 关键选项 |
| --- | --- | --- |
| elasticsearch | 正式写进 ES（最终归宿） | hosts、index 索引名、user/password、ssl 参数 |
| stdout | 打印到屏幕（调试神器） | codec => rubydebug 整条事件格式化展示 |
| redis | 写进 Redis 队列（削峰） | host、key、data_type => list |
| file | 落地本地文件（中转/留底） | path 输出路径、codec 行格式 |
| kafka | 写进 Kafka（大厂队列） | bootstrap_servers、topic_id |

```bash
# 黄金调试流程：新配置先 stdout 看真相，确认无误再切 ES
output {
  stdout { codec => rubydebug }    # 屏幕上逐字段展示事件长什么样
}
# 确认字段切对了、类型对了、时间对了，再把 stdout 换成：
output {
  elasticsearch {
    hosts => ["https://127.0.0.1:9200"]
    index => "system-%{+YYYY.MM.dd}"   # 按天建索引，方便按天清理
    user => "elastic" password => "密码"
    ssl_enabled => true ssl_certificate_verification => false
  }
}
```

## 十二、进阶篇：多 pipeline 配置（一条卡死不拖全局）

默认一个 Logstash 进程只跑一条 pipeline：nginx 解析卡住，系统日志也跟着堵。多 pipeline 把不同场景拆成独立管道，各有各的 worker 和队列，互不拖累。

```bash
# 1) 编辑 /etc/logstash/pipelines.yml
- pipeline.id: nginx
  path.config: "/etc/logstash/conf.d/nginx.conf"
  pipeline.workers: 4                # 分到的 CPU 核数
- pipeline.id: system
  path.config: "/etc/logstash/conf.d/system.conf"
  pipeline.workers: 2

# 2) 重启后验证：9600 是 Logstash 自带监控端口
curl 127.0.0.1:9600/_node/pipelines?pretty
# 能看到 nginx / system 两条 pipeline 各自的事件计数
```

| 配置项 | 含义 | 建议 |
| --- | --- | --- |
| pipeline.id | 管道唯一标识 | 与配置文件名对应，好认 |
| path.config | 该管道读哪个 conf | 一个场景一个文件 |
| pipeline.workers | 管道并行线程数 | 约等于分给它的 CPU 核数 |
| pipeline.batch.size | 每批事件数 | 默认 125；grok 重可降、IO 重可升 |
| queue.type | memory 内存 / persisted 持久队列 | 生产建议 persisted，断电不丢 |

- 持久化队列（PQ）是比 Redis 更轻的削峰方案：queue.type: persisted 把事件先落盘再处理，Logstash 崩了重启接着发——中小规模够用，超大流量再上 Kafka。

### 8.4 grok 使用三大陷阱（踩过一次就记住）

- 陷阱一——贪婪匹配吃掉内容：GREEDYDATA 放在中间会把后面的模式全吞掉，字段切出来是空的。原则：GREEDYDATA 只放行尾。

- 陷阱二——特殊字符没转义：日志里的中括号、引号、竖线都是正则元字符，必须加反斜杠转义（\[、\"、\|），否则模板报错或匹配不上。

- 陷阱三——字段名用了关键字：字段名别叫 version、type 这类 ES 保留含义的名字，否则入库后映射冲突，索引直接建不出来。

判断 grok 是否命中的土办法：Discover 里搜 _grokparsefailure，有多少条失败就调多少；成功切出的字段在左侧字段栏立刻能看见——看不到字段=没切出来，别急着怀疑 ES。

## 十三、实战篇：一条生产级综合管道（从 beats 到双路输出）

把本课所有插件串成一条真实可抄的管道：Filebeat 把日志发到 5044，Logstash 按 tags 分流，JSON 日志直接解、纯文本用 grok 切，时间字段统一修正，最后按业务写进不同索引。先看配置，再看逐段解读。

```bash
# /etc/logstash/conf.d/main.conf —— 生产主管道
input {
  beats {
    port => 5044                       # 接收所有 Filebeat 的日志
  }
}
filter {
  # 1) 分流：JSON 日志（nginx）与纯文本日志（system）走不同分支
  if "nginx" in [tags] {
    json { source => "message" remove_field => [ "message" ] }
    date { match => [ "time", "ISO8601" ] target => "@timestamp" }
    mutate { convert => { "status" => "integer" "rt" => "float" } }
  } else if "system" in [tags] {
    grok { match => { "message" => "%{SYSLOGTIMESTAMP:sys_time} %{DATA:hostname} %{DATA:prog}: %{GREEDYDATA:msg}" } }
    date { match => [ "sys_time", "MMM dd HH:mm:ss", "MMM  dd HH:mm:ss" ] target => "@timestamp" }
  } else {
    mutate { add_field => { "index_name" => "misc" } }   # 兜底分支
  }
  # 2) 公共加工：不管什么日志都执行
  if [clientip] { geoip { source => "clientip" fields => [ "country_name", "location" ] } }
  mutate { remove_field => [ "host", "agent", "ecs" ] }   # Beats 自带的元数据按需删减
}
output {
  if "nginx" in [tags] {
    elasticsearch { hosts => ["https://127.0.0.1:9200"] index => "nginx-%{+YYYY.MM.dd}" user => "elastic" password => "密码" ssl_enabled => true ssl_certificate_verification => false }
  } else if "system" in [tags] {
    elasticsearch { hosts => ["https://127.0.0.1:9200"] index => "system-%{+YYYY.MM.dd}" user => "elastic" password => "密码" ssl_enabled => true ssl_certificate_verification => false }
  } else {
    elasticsearch { hosts => ["https://127.0.0.1:9200"] index => "misc-%{+YYYY.MM.dd}" user => "elastic" password => "密码" ssl_enabled => true ssl_certificate_verification => false }
  }
}
```

| 配置段 | 干什么 | 为什么这么写 |
| --- | --- | --- |
| beats input 单口收全量 | 所有采集端都发 5044 | 只开一个口，防火墙只放行一个端口，好管理 |
| if tags 分流 | 不同日志走不同解析分支 | 一台 Logstash 承载所有日志，互不干扰 |
| nginx 分支用 json | 结构化日志直接反序列化 | 省 CPU，永不解析失败 |
| system 分支用 grok | syslog 纯文本必须正则切 | grok 只用在没办法的地方 |
| date 两种格式 | syslog 日期单双位数空格不同 | MMM dd 与 MMM  dd（两个空格）都要写 |
| 公共 geoip/remove | 所有日志统一补地理、删元数据 | 公共逻辑只写一遍，DRY 原则 |
| output 按标签写索引 | nginx/system/misc 各进各的索引 | 按业务分索引，权限和清理都方便 |

### 13.1 上线前的四步验证法

```bash
# 第 1 步：语法
/usr/share/logstash/bin/logstash -f /etc/logstash/conf.d/main.conf -t
# 第 2 步：前台跑，盯 stdout/日志第一屏有没有报错
# 第 3 步：业务机造一条测试日志 echo "test" >> /var/log/messages
# 第 4 步：ES 侧验证
curl -k -u elastic:密码 'https://127.0.0.1:9200/_cat/indices/*-2026.10.29?v'
```

| 场景 | 插件组合 | 一行口诀 |
| --- | --- | --- |
| nginx 访问日志 | beats + json + date + mutate | 源头 JSON，进来直接解 |
| 系统日志 | beats + grok + date | syslog 用 grok，时间必须修 |
| Java 应用日志 | beats(multiline) + grok + date | 堆栈采集端并，异常一条整 |
| 防火墙/网络设备 | tcp/udp + grok + geoip | 网络日志走端口，IP 落地成地图 |
| 全链路加密 | beats TLS + ES https | 两端证书，中间密文 |

## 十四、面试篇：Logstash 高频面试题与答题要点

| 面试题 | 答题要点 |
| --- | --- |
| Logstash 和 Filebeat 区别？ | Filebeat 轻量（Go，10M 内存）只采集转发；Logstash 是 JVM 大块头，采集+解析+输出全能。生产组合：Filebeat 采、Logstash 加工 |
| grok 是什么原理？ | 预置命名正则 %{PATTERN:field}，匹配原始日志并把命中内容切成字段；失败打 _grokparsefailure 标签 |
| 数据为什么重复？怎么防？ | sincedb/registry 断点记录被删或文件轮转后重读；不删断点库、一个文件只配一个 input |
| 日志洪峰把 ES 打挂怎么办？ | 前置 Redis/Kafka 队列削峰；Logstash 开持久化队列；ES 端控制 bulk 并发 |
| filter 顺序重要吗？ | 重要，自上而下执行：先 grok 切出字段，date 才有字段可用，geoip 要在 IP 字段切出之后 |
| date 插件为什么必须配？ | 不配则 @timestamp=采集时间而非事件发生时间，时序排查全错位 |
| Logstash 怎么调优？ | workers=核数、堆=内存一半、能 json/dissect 不 grok、多 pipeline 隔离、看 9600 找瓶颈 |
| 配置改了不生效？ | 先 -t 测语法；确认改的文件被 pipelines.yml 引用；重启后看 /var/log/logstash/ |

## 十五、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 管道三段 | input 进 filter 加工 output 出 |
| grok | 切字段全靠它，Debugger 调模板 |
| 索引按天 | system-%{+YYYY.MM.dd}，好清理 |
| 削峰 | Redis/Kafka 队列保 ES 命 |
| 调优三板 | workers=核数、堆对半分、能 json 不 grok |

口诀：进加工出三段管，grok 切字段是灵魂；索引按天好管理，-t 测试再上机；洪峰来了队列挡，Discover 里看真相。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
