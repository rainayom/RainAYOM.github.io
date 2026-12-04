---
tags:
  - kylin
  - v10
  - jf2152
---

# 第44课 ELK架构与Elasticsearch部署

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 平台价值 → ES 核心概念 → 部署调优 → 集群验证 → Kibana（第 44 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件12《构建企业级ELK日志平台实战》

## 一、概念篇：为什么企业都要日志平台

| 没有日志平台 | 有了 ELK | 类比 |
| --- | --- | --- |
| 10 台机器逐台 grep，腰酸背痛 | 一个搜索框全网日志秒查 | 图书馆目录检索 |
| 故障发生时间点难对齐 | 时间轴统一回放 | 监控录像回放 |
| 日志随手删，无法追溯 | 集中留存可审计 | 黑匣子 |

- ELK = Elasticsearch（存+搜）+ Logstash（收+加工）+ Kibana（看图）。ELK 8.x/9.x 已内置安全（TLS+账号），部署即带认证——不用再手动装 X-PACK。

## 二、原理篇：ES 核心概念（对比 MySQL 一次记牢）

| ES 概念 | 对应 MySQL | 说明 |
| --- | --- | --- |
| Index 索引 | Database/Table | 一类日志一个索引（如 nginx-2026.10.29） |
| Document 文档 | 一行记录 | JSON 格式的一条日志 |
| Shard 分片 | 分库分表 | 索引切成 N 片分到不同节点，并行扛量 |
| Replica 副本 | 主从复制 | 每个分片的备份，节点挂了数据不丢 |

- 倒排索引一句话：普通索引按“文档找词”，倒排索引按“词找文档”——像书后术语表，查“error”直接列出所有含 error 的日志，这就是全文搜索快的秘密。

## 三、安装篇：ES 单机部署（RPM 方式）

```bash
# 1) 内核参数（ES 用 mmap，必须调，否则起不来）
sysctl -w vm.max_map_count=262144
echo 'vm.max_map_count=262144' >> /etc/sysctl.d/99-es.conf && sysctl --system

# 2) 安装（Elastic Stack 8.x；ES/Kibana/Logstash 版本必须一致）
rpm -ivh elasticsearch-8.19.0-x86_64.rpm

# 3) 配置 /etc/elasticsearch/elasticsearch.yml
cluster.name: jfedu-es
node.name: node-1
network.host: 0.0.0.0
http.host: 0.0.0.0
xpack.security.enabled: true        # 8.x 默认已开

# 4) JVM 堆（机器一半内存，且 ≤31G）
vim /etc/elasticsearch/jvm.options.d/heap.options
-Xms2g
-Xmx2g

# 5) 启动（首次启动日志里会打印 elastic 初始密码！）
systemctl enable --now elasticsearch
grep 'elastic' /var/log/elasticsearch/初始密码线索
curl -k -u elastic:密码 https://127.0.0.1:9200   # 出集群 JSON 信息=活了
```

## 四、部署篇：Kibana 安装与中文界面

```bash
rpm -ivh kibana-8.19.0-x86_64.rpm
vim /etc/kibana/kibana.yml
  server.host: "0.0.0.0"
  elasticsearch.hosts: ["https://127.0.0.1:9200"]
  elasticsearch.username: "kibana_system"
  i18n.locale: "zh-CN"                    # 界面中文
/usr/share/kibana/bin/kibana-encryption-keys generate   # 按提示补密钥配置
systemctl enable --now kibana
# 访问 http://IP:5601，用 elastic 账号登录
```

## 五、使用篇：集群健康与 head/Cerebro

```bash
curl -k -u elastic:密码 https://127.0.0.1:9200/_cluster/health?pretty
# status: green=全部分片就绪(生产要绿)
#         yellow=副本缺(单机必然黄,副本没地方放,正常)
#         red=主分片缺,数据有损(立即处理)
```

- 可视化集群管理用 Cerebro（轻量）或官方 Stack Monitoring：看节点分片分布、磁盘水位、慢查询。教学用 head 插件也常见。

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| ES 启不来 bootstrap check failed | vm.max_map_count 小/文件数小 | 262144+nofile 65535 后重启 |
| 磁盘 85% 索引变只读 | floodgate 水位保护 | 清理磁盘/删旧索引，解除 index.blocks.read_only_allow_delete |
| yellow 状态 | 副本没地方放（单节点） | 单机属正常；集群下补节点 |
| Kibana 起不来 server is not ready | 连不上 ES/密钥没配 | kibana.yml 核对；日志 /var/log/kibana/ |

## 七、进阶篇：_cat API 运维必备 与 ILM 索引生命周期

### 7.1 _cat API：用命令行把 ES “摸”一遍

_cat 系列是 ES 的“体检表”接口，排障时比开 Kibana 快得多。加 ?v 显示表头，加 ?pretty 不需要（_cat 本来就是文本表格）。

```bash
curl -k -u elastic:密码 https://127.0.0.1:9200/_cat/health?v
# epoch timestamp cluster status node.total node.data shards pri relo init unassign ...
# ↑ status=green/yellow/red，unassign>0 说明有分片没分配，重点看

curl -k -u elastic:密码 https://127.0.0.1:9200/_cat/nodes?v        # 节点列表：堆内存、CPU、磁盘
curl -k -u elastic:密码 https://127.0.0.1:9200/_cat/indices?v     # 每个索引多大、多少文档、健康色
curl -k -u elastic:密码 https://127.0.0.1:9200/_cat/shards?v      # 分片分布在哪个节点
curl -k -u elastic:密码 https://127.0.0.1:9200/_cat/allocation?v  # 每节点磁盘占用与分片数
curl -k -u elastic:密码 -XDELETE https://127.0.0.1:9200/nginx-2026.10.01   # 删过期索引
```

| 常用 _cat 接口 | 看什么 | 什么时候用 |
| --- | --- | --- |
| _cat/health | 集群整体健康色、未分配分片数 | 每次排障第一步 |
| _cat/nodes?v | 节点存活、heap%、cpu%、disk% | 节点是不是“累了” |
| _cat/indices?v | 哪个索引暴涨、文档数异常 | 磁盘满时先看它 |
| _cat/shards?v | 分片放哪、UNASSIGNED 有多少 | 集群变 red/yellow |
| _cat/threads | 线程池排队情况 | 写入堆积、查询变慢 |

### 7.2 ILM 索引生命周期：磁盘不再是天天人工清

ILM（Index Lifecycle Management）= 给索引定一套“人生规划”：出生（热：随便写随便查）→ 变老（温：只读少查）→ 归档（冷：几乎不查）→ 去世（删除）。日志类索引最典型的策略就是“留 30 天自动删”。

```bash
# Kibana -> Stack Management -> Index Lifecycle Policies -> Create policy
#   Hot phase:  rollover（按天索引时可不配，配了更规范）
#   Warm phase: 7 天后转入，只读（index.blocks.write）
#   Delete phase: 30 天后删除索引

# 命令行等价操作（节选核心）：
PUT _ilm/policy/logs-30d
{
  "policy": {
    "phases": {
      "warm":   { "min_age": "7d",  "actions": { "forcemerge": { "max_num_segments": 1 } } },
      "delete": { "min_age": "30d", "actions": { "delete": {} } }
    }
  }
}
# 索引模板里挂上 policy：新索引自动生效；旧的用 _ilm/explain 查看执行到哪一步
```

| ILM 阶段 | 干了什么 | 为什么 |
| --- | --- | --- |
| Hot 热阶段 | 正常读写，副本分片齐全 | 刚产生的日志最常查 |
| Warm 温阶段 | forcemerge 合并段、只读 | 省内存省磁盘，查询照样快 |
| Delete 删阶段 | 到龄自动删除 | 磁盘水位永远安全 |
| _ilm/explain | 看某索引执行到哪个阶段 | 策略没生效先查这里 |

生产提醒：单节点集群副本分片永远 yellow（副本没处放），属正常；磁盘最好留 30% 以上余量再谈性能。

## 八、演进篇：日志系统的三个时代（ELK 为什么会出现）

学任何平台先搞清它解决了什么痛。日志系统经历了三代演进，每一代都是被“机器越来越多、日志越来越乱”逼出来的。

| 时代 | 代表做法 | 优点 | 致命短板 |
| --- | --- | --- | --- |
| 第一代：手工 grep | ssh 上单机，grep/awk/tail -f 逐台翻 | 零成本，顺手就来 | 10 台能忍，100 台查不动；经验只存在人脑里 |
| 第二代：脚本集中 | rsyslog 转发到中心机 + shell 脚本定时分析 | 日志集中了，能定时出报表 | 格式五花八门，检索靠脚本硬写，无界面，查询分钟级 |
| 第三代：ELK/EFK | Filebeat 全量采集 → ES 倒排索引 → Kibana 可视化 | 全文秒查、看板、告警、审计留存一站式 | 组件多要运维、吃内存磁盘（用代价换效率） |

- 驱动力一——规模：机器从 10 台涨到 1000 台，“逐台 grep”物理上不可能。

- 驱动力二——微服务：一次下单请求穿过网关/订单/支付/库存十几个服务，日志散落在十台机器上，不集中就串不起来。

- 驱动力三——合规审计：等保与行业规范普遍要求日志集中留存 6 个月以上且防篡改，随手 rm 的日志过不了审计。

- 驱动力四——排障时效：半夜故障要求 5 分钟内定位到服务、机器、异常堆栈——只有统一平台做得到。

生活类比：日志平台之于运维，就像记账系统之于财务——十几笔账 Excel 能凑合，几万笔必须上系统。ELK 不是炫技，是规模到了必须换工具。

## 九、原理篇：倒排索引深挖（ES 快的真正秘密）

复习一句话：正排是“拿文档号找内容”（翻到第 45 页读这页），倒排是“拿内容找文档号”（查书后索引：容灾→第 12、45、102 页）。日志搜索 99% 的场景是“把含 error 的日志全找出来”——正是倒排的主场。

### 9.1 三条日志建索引的全过程

```bash
# 假设进来了三条日志（文档）
# 文档1: "nginx error upstream timeout"
# 文档2: "mysql error connection refused"
# 文档3: "nginx access 200 ok"

# 第 1 步 分词：把整句切成一个个词（英文按空格，中文需装 IK 分词器）
# 第 2 步 建词表：每个词记录出现在哪些文档——这就是倒排表
#
#   词(Term)         倒排表(Posting List)
#   nginx         -> [文档1, 文档3]
#   error         -> [文档1, 文档2]
#   mysql         -> [文档2]
#   timeout       -> [文档1]
#
# 搜 "nginx error"：查 nginx->[1,3]，查 error->[1,2]，求交集=[文档1]
# —— 两次查表 + 一次交集运算，毫秒级返回，与文档总量关系不大
```

### 9.2 为什么亿级数据也能毫秒返回

| 机制 | 它干了什么 | 类比 |
| --- | --- | --- |
| 分词器 analyzer | 整句切成一个个词项 term | 把句子拆成单词卡片 |
| 词项词典 Term Dictionary | 所有词排序存放 | 字典正文按拼音排好 |
| FST 词项索引 | 词前缀→词典位置，常驻内存 | 字典侧边的字母拇指索引 |
| 倒排表 Posting List | 词→文档 ID 列表，压缩存储 | 索引页里的“第 12、45、102 页” |
| 段 Segment | 索引的最小单元，生成后不可变 | 一册装订好的合订本 |

- 关键设计——段不可变（immutable）：写满一个段就封存不再修改，删除只是打“已删”标记，后台线程定期把小段合并成大段、顺手清掉带标记的文档。好处：不加锁、结果可全量缓存；代价：删除后磁盘不会立刻释放。

新手误区：ES 的“更新文档”其实是“标记删除+写入新版本”，频繁更新大文档会放大磁盘占用——日志场景只写不改，正好是 ES 最擅长的姿势。

### 9.3 中文日志必装：IK 分词器

ES 自带分词器只认识英文按空格切，中文会被切成一个字一个字（“错误日志”被拆成 错/误/日/志），搜出来全是噪音。生产环境中文日志必须装 IK 分词器，注意版本必须与 ES 完全一致。

```bash
# 1) 下载与 ES 同版本的 elasticsearch-analysis-ik-8.19.0.zip
# 2) 解压到 plugins 目录（每个节点都要装）
mkdir /usr/share/elasticsearch/plugins/ik
unzip elasticsearch-analysis-ik-8.19.0.zip -d /usr/share/elasticsearch/plugins/ik
systemctl restart elasticsearch

# 3) 验证两种分词模式
POST _analyze
{ "analyzer": "ik_max_word", "text": "数据库连接超时错误" }
# ik_max_word：最细粒度切分（数据库/数据/连接/超时/错误）——建索引用
# ik_smart：  最粗粒度切分（数据库/连接/超时/错误）——搜素词用
```

| IK 模式 | 切分方式 | 用在哪 |
| --- | --- | --- |
| ik_max_word | 切到最细，词多多益善 | 写入建索引时用，保证能被搜到 |
| ik_smart | 粗粒度，不重叠 | 搜索时用，减少无效召回 |
| 自定义词库 | 品牌名/产品名进扩展词典 | IK 配置文件里加 remote_ext_dict |

## 十、原理篇：分片与副本深挖（数据怎么放、怎么不丢）

一个索引的数据量可能大到单机装不下、查询慢到没法用。ES 的答案：把索引水平切成 N 个主分片（primary shard）分摊到各节点，每个主分片再配 M 个副本分片（replica）做容灾与读分流。

### 10.1 文档落在哪个分片：路由算法

shard = hash(routing) % number_of_primary_shards # routing 默认取文档 _id，写入时也可手动指定 # 例：_id=abc123，主分片数=3，hash(abc123)%3=2 → 落到 2 号主分片 # 结论（面试高频）：主分片数在索引创建后【不能修改】—— # 从 3 改成 5，老文档按 3 算出的分片号和按 5 算的对不上，全找不到了。 # 想改只能重建索引或用 _reindex 迁数据；副本数随时可改。

### 10.2 一条日志的写入流程（主副分片如何协作）

| 步骤 | 发生什么 | 要点 |
| --- | --- | --- |
| 1 请求到达 | 客户端发给任意节点，该节点成为协调节点 | 每个节点都能当协调节点 |
| 2 路由转发 | 协调节点按 hash 算出目标主分片所在节点 | 写入只找主分片 |
| 3 主分片写入 | 写内存 buffer + translog（事务日志） | translog 防宕机丢数据 |
| 4 副本同步 | 主分片并行推给所有副本分片 | 副本确认后才算写成功 |
| 5 返回响应 | 协调节点汇总结果给客户端 | 整链路默认 1 秒内 |

- 查询流程一句话：协调节点把请求轮询发给主分片和副本分片（谁空闲用谁，读吞吐翻倍），各分片返回各自 top 结果，协调节点归并排序汇总——这就是“副本还能加速查询”的原因。

### 10.3 分片数怎么定（经验值表）

| 规划项 | 经验值 | 原因 |
| --- | --- | --- |
| 单个分片大小 | 20~50GB | 太小：分片数爆炸压垮集群；太大：恢复迁移慢 |
| 按天索引的分片数 | 每天日志量 ÷ 30GB 向上取整 | 按天建索引，当天写完就封死 |
| 分片总数上限 | 每 GB 堆内存约 20 个分片以内 | 集群元数据驻留堆里，分片越多堆越吃紧 |
| 副本数 | 单节点 0，生产集群 1 | 副本必须落在另一台节点才有意义 |

单节点集群永远 yellow 的真相：主分片和副本不允许落在同一节点（放一起等于没备份），副本只能 UNASSIGNED 挂着——这是正常现象，不是故障。

## 十一、部署篇：单机部署逐命令精讲（知其所以然）

第三节的命令照抄能跑通，但面试官追问“为什么”就露馅了。这里把每条命令背后的原因讲透，再补上生产级优化。

| 命令/配置 | 字面意思 | 为什么要做 |
| --- | --- | --- |
| vm.max_map_count=262144 | 进程最大 mmap 映射数 | ES 一个段占一个内存映射，默认 65535 远远不够，不调直接拒绝启动 |
| -Xms2g -Xmx2g | JVM 初始堆=最大堆 | 两值一样大，避免运行时扩堆引发停顿抖动 |
| 堆 ≤31G | 最大不超过 31GB | 超过后 JVM 丧失指针压缩，实际可用内存反而变少 |
| network.host: 0.0.0.0 | 监听所有网卡 | 默认只听 127.0.0.1，改后外机才能访问（同时触发 bootstrap 安全检查） |
| 首次启动日志拿密码 | elastic 初始密码只打印一次 | 没记下来就 elasticsearch-reset-password 重置 |

```bash
# 系统层优化三件套（生产机必做）
# 1) 文件描述符与内存锁定：ES 打开的文件极多（每个段一个文件）
cat > /etc/security/limits.d/es.conf <<EOF
elasticsearch soft nofile 65535
elasticsearch hard nofile 65535
elasticsearch soft memlock unlimited
elasticsearch hard memlock unlimited
EOF

# 2) 关闭 swap：内存被换到磁盘，查询延迟从毫秒级恶化到秒级
swapoff -a

# 3) elasticsearch.yml 里配合开启内存锁定
bootstrap.memory_lock: true

# 验证：_cat/nodes 看 heap.pct 平稳、磁盘使用率不超 85%
```

| 重要目录 | 放什么 | 运维关注点 |
| --- | --- | --- |
| /etc/elasticsearch/ | 主配置、jvm.options.d/ | 改完 systemctl restart 生效 |
| /var/lib/elasticsearch/ | 数据（段、translog） | 磁盘大头，容量规划按这里算 |
| /var/log/elasticsearch/ | 集群日志、gc 日志 | 排障第一现场，起不来先看它 |
| /usr/share/elasticsearch/ | 程序与自带工具 | reset-password 等工具在这里 |

## 十二、使用篇：Kibana 数据视图与 Discover 逐界面精讲

Kibana 是运维的“脸面工程”：领导只看得见你的看板，同事只记得你的搜索框好不好用。按下面的顺序把每个界面点透。

### 12.1 先建数据视图——告诉 Kibana 查哪类索引

路径：Kibana 左侧菜单 -> Stack Management -> 数据视图(Data Views) -> 创建   名称：system-*                    # 支持通配符，一次匹配按天的全部索引   时间戳字段：@timestamp            # 必选！不选时间字段，顶部时间轴就废了 建好后进入 Discover，左上角选中这个视图即可开始探索

| 界面元素 | 位置 | 作用与新手坑 |
| --- | --- | --- |
| 数据视图选择器 | 左上角 | 相当于选进哪个库查；查 nginx 日志却选了 system-* 当然没数据 |
| 时间选择器 | 右上角 | 默认只看最近 15 分钟——明明有数据却搜不到，九成是时间范围不对 |
| KQL 搜索框 | 顶部 | 字段:值 的简易语法，回车即查 |
| 字段栏 | 左侧 | 点字段旁 + 号加为表格列；点字段名看 Top5 值分布 |
| 直方图 | 顶部柱状图 | 日志量随时间分布，突然拔高的柱子=日志暴增=多半是故障时刻 |
| 展开箭头 | 每行左侧 | 看这条日志全部字段，grok 没切好在这里现原形 |

### 12.2 KQL 查询语法速成

status >= 500                         # 数值比较 message: "Failed password"            # 短语匹配（引号=当整体） host.name: node-1 and program: sshd   # and / or / not 组合 not uri: /healthcheck                 # 排除健康检查噪音 response_time >= 2 and status: 5*     # 通配符+组合：又慢又失败的请求

三种查询语言一张表分清：KQL 给人用（Kibana 搜索框），Lucene 语法（field:value AND ...）更老牌更强，DSL（JSON）给程序用——三者查同一份数据，能力逐级递进。

## 十三、查询篇：DSL 查询入门（运维必会的四个查询）

DSL 是 ES 的原生 JSON 查询语言。在 Kibana 开发工具（Dev Tools）里直接写、回车执行；写告警规则、写脚本都绕不开它。固定骨架：query 里放查询方式，查询方式里放字段和条件。

```bash
# 1) term 精确查询：不分词、完全相等，适合 status/主机名/标签
GET nginx-*/_search
{ "query": { "term": { "status": 500 } } }

# 2) match 全文查询：先分词再匹配，适合 message 大文本
GET nginx-*/_search
{ "query": { "match": { "message": "error timeout" } } }
# 注意：match 把 "error timeout" 拆成两个词，命中任一即返回（默认 OR）

# 3) range 范围查询：数值/时间区间，查慢请求、查时间窗口全靠它
GET nginx-*/_search
{ "query": { "range": { "request_time": { "gte": 2 } } } }

# 4) bool 组合查询：must=且 should=或 must_not=非 filter=不算分的且
GET nginx-*/_search
{ "query": { "bool": {
    "must":     [ { "term": { "status": 500 } } ],
    "filter":   [ { "range": { "request_time": { "gte": 1 } } } ],
    "must_not": [ { "term": { "uri.keyword": "/health" } } ] } } }
```

| 查询方式 | 分词吗 | 典型场景 | 易错点 |
| --- | --- | --- | --- |
| term | 不分词 | status/主机名/标签精确命中 | 对 text 字段 term 查整句会失败——改查 keyword 子字段 |
| match | 分词 | message 里找关键词 | 多词默认 OR，要 AND 加 operator 参数 |
| range | — | 耗时>2s、最近 1 小时 | 字段必须是数值/日期类型，字符串比大小没意义 |
| bool | — | 以上任意组合 | filter 不算分且结果可缓存，能用 filter 别用 must |

- 性能心法：must/match 每条结果都要算相关度得分（耗时）；filter/term 不算分且 ES 会缓存其结果——排障只关心“有没有”不关心“相关度”，条件尽量塞进 filter。

text 与 keyword 的区别是 DSL 第一大坑：uri 字段是 text 类型会被分词，term 查“/api/login”这种精确短语会失败；改查 uri.keyword 就命中。口诀：精确值查 .keyword，全文搜查原字段。

## 十四、规划篇：性能与容量规划（上线前先算账）

日志平台一动就是几百 GB 磁盘、几十 G 内存，上线前不算账，三个月后必然磁盘满、集群卡。下面两张表是实战和面试都常用的经验账本。

| 规划项 | 经验值/公式 | 说明 |
| --- | --- | --- |
| JVM 堆 | 物理内存 ÷ 2，且 ≤31G | 另一半留给操作系统文件缓存，Lucene 靠它提速 |
| 单分片大小 | 20~50GB | 按天索引定分片数的依据 |
| 主分片数 | 单日数据量 ÷ 30GB 向上取整 | 创建后不可改，宁多勿少 |
| 磁盘水位 | 日常 <70%，85% 触发只读 | 预留 30% 给段合并与洪峰 |
| 存储估算 | 原始量 × 1.1 × (1+副本数) × 天数 | 先算日增量再乘保留期 |
| 节点角色 | 小集群混合部署；大集群专职 master×3 | 保障选主稳定 |

### 14.1 一次完整的容量演算（照这个套路算）

```bash
# 已知：100 台机器，每天 100GB 原始日志，留存 30 天，副本 1 份
#
# 第 1 步：ES 实际占用 = 100GB × 1.1（倒排索引开销约 10%）= 110GB/天
# 第 2 步：加副本 = 110GB × 2 = 220GB/天
# 第 3 步：30 天总量 = 220GB × 30 = 6.6TB
# 第 4 步：预留 30% 水位 = 6.6TB ÷ 0.7 ≈ 9.5TB 总磁盘
# 第 5 步：3 个数据节点 → 每节点 ≥3.2TB，配 4TB SSD 留余量
# 第 6 步：日增 110GB → 每天索引 4 个主分片（每片约 27GB）+1 副本
# 内存：64G 机器 → 堆 31G + 剩余全给 OS 文件缓存
```

| 结论项 | 演算结果 | 备注 |
| --- | --- | --- |
| 集群规模 | 3 节点混合角色 | 小集群每台都当 master+data |
| 单机磁盘 | 4TB SSD | 不必上 RAID——副本本身就是冗余 |
| 单机内存 | 64G（堆 31G） | 预算紧可 32G/堆 16G，性能打折 |
| 索引策略 | 按天索引 + ILM 30 天删 | 第七节 ILM 策略直接套用 |

算账的两个隐藏项别忘了：一是日志增速（业务增长每年 30% 很常见，容量按一年后算）；二是查询高峰（月底对账、大促值班时查询量翻倍，查询堆内存会瞬时冲高）。

- 监控自身三板斧：Stack Monitoring 看集群健康；_cat/indices 每天巡检索引增速；磁盘告警线设在 70%——留给清理动作的时间窗。

- 面试加分句：容量规划的本质是“用 ILM 把总量锁死”，无论日志怎么涨，30 天滚动删除让磁盘占用永远稳定在一个上界，而不是无限增长。

## 十五、面试篇：ELK 高频面试题与答题要点

| 面试题 | 答题要点 |
| --- | --- |
| ES 为什么查询快？ | 倒排索引（词→文档列表）+ FST 常驻内存定位词 + 段不可变可全量缓存 + 写入时已建索引，查询免全表扫描 |
| 主分片数能改吗？为什么？ | 不能。路由=hash(routing)%主分片数，改了老文档分片号对不上；副本数随时可改 |
| green/yellow/red 区别？ | green 主副全就绪；yellow 副本缺失（单机正常）；red 主分片丢失=数据受损，立即处理 |
| ES 8.x 安全默认开了什么？ | TLS 加密通信 + 账号认证 + 内置角色；首次启动打印 elastic 初始密码 |
| 堆内存怎么设？ | 物理内存一半且 ≤31G，Xms=Xmx 相等，开 memory_lock 并关 swap |
| 磁盘 85% 会怎样？ | flood 水位保护把索引置只读、写入全停；清理后需手动解除 read_only_allow_delete，并用 ILM 防复发 |
| 如何保证日志不丢？ | 三道保险：采集端断点续传（registry/sincedb）、队列削峰（Redis/Kafka）、ES 副本+translog |
| 单节点部署 yellow 正常吗？ | 正常。副本不能与主分片同节点无处分配；生产补节点或副本设 0 |

## 十六、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 版本铁律 | ES/Logstash/Kibana 三件同版本 |
| 概念映射 | 索引=库 文档=行 分片=分库 副本=从 |
| 健康色 | 绿好黄单机正常红危险 |
| 必调内核 | vm.max_map_count=262144 |
| 运维两板斧 | _cat API 体检 + ILM 自动清盘 |

口诀：收集存储展示三段忙，索引文档分片副本装；倒排索引查词快，max_map 先调再上；三件同版色要绿，磁盘八五变只读。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
