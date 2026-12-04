---
tags:
  - kylin
  - v10
  - jf2152
---

# 第15课 Zabbix监控入门与平台部署

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 为什么监控 → 架构原理 → 平台部署 → 初始化 → 排错（第 15 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件3《Zabbix分布式监控企业实战》

## 一、概念篇：为什么需要监控（没有监控的运维是瞎子）

| 没有监控 | 有监控 | 类比 |
| --- | --- | --- |
| 服务挂了客户先发现 | 告警先到手机 | 装了烟雾报警器 |
| 磁盘满了才手忙脚乱 | 80% 就预警，从容扩容 | 油表提前亮灯 |
| 性能问题全靠猜 | 图表回放，定位到分钟 | 行车记录仪 |

- 监控体系三层：指标采集（Agent/SNMP/API）→ 数据存储与判断（Server+DB）→ 展示与告警（Web/邮件/微信）。Zabbix 一套全包，本课采用 Zabbix 7.0 LTS（长期支持版，生产主流）。

| 核心名词 | 含义 | 类比 |
| --- | --- | --- |
| 主机 Host | 被监控的一台机器 | 一个体检的人 |
| 监控项 Item | 一个采集指标（如 CPU 使用率） | 一项体检项目 |
| 触发器 Trigger | 阈值表达式（CPU>90% 持续5分钟） | 体检报告的异常判定线 |
| 动作 Action | 触发后干什么（发邮件/微信） | 异常后通知家属 |
| 模板 Template | 一套监控项+触发器打包复用 | 标准体检套餐 |

## 二、原理篇：主动模式 vs 被动模式（Agent 怎么交数据）

| 模式 | 谁去找谁 | 特点 |
| --- | --- | --- |
| 被动（默认） | Server 主动来 Agent 拉数据 | 配置简单；Server 忙时采集有延迟 |
| 主动 | Agent 主动把数据推给 Server | 几百台机器时性能更好；跨网段友好 |

- 链路：Agent 采集（10050 端口）→ Server（10051）→ 写 MySQL → Web 读库画图。理解了数据流，排错就是逐段查谁断了。

## 三、安装篇：Zabbix 7.0 平台部署（LAMP 路线）

```bash
# 1) 麒麟 V10 属 el8 系，取 rhel/8 官方仓库
rpm -Uvh https://repo.zabbix.com/zabbix/7.0/release/rhel/8/noarch/zabbix-release-latest.el8.noarch.rpm
dnf clean all

# 2) 一键装齐：Server + 前端 + Agent + MySQL
dnf install -y zabbix-server-mysql zabbix-web-mysql zabbix-sql-scripts \
               zabbix-selinux-policy zabbix-agent2 mariadb-server

# 3) 建库授权
mysql> CREATE DATABASE zabbix CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
mysql> CREATE USER 'zabbix'@'localhost' IDENTIFIED BY 'Zbx@12345';
mysql> GRANT ALL PRIVILEGES ON zabbix.* TO 'zabbix'@'localhost';

# 4) 导入初始表结构（先解压再导）
zcat /usr/share/zabbix/sql-scripts/mysql/server.sql.gz | mysql -uzabbix -p zabbix

# 5) 改 Server 配置里的 DB 密码后启动
vim /etc/zabbix/zabbix_server.conf   # DBPassword=Zbx@12345
systemctl enable --now zabbix-server zabbix-agent2 httpd php-fpm
```

## 四、部署篇：Web 初始化五步

浏览器访问 http://IP/zabbix ① 检查前置条件（PHP 参数全 OK）→ ② 填数据库密码 → ③ 填 Server 名称 ④ 默认账号 Admin / 密码 zabbix（A 大写！）→ ⑤ 登录改密码、界面改中文 验证：Monitoring -> Latest data 能看到本机（zabbix-agent2 已装）的指标

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| Web 提示 Zabbix server is not running | Server 连不上库（密码/端口） | 看 /var/log/zabbix/zabbix_server.log；核对 DBPassword |
| Latest data 没数据 | Agent 没起/防火墙拦 10050 | systemctl status zabbix-agent2；放行端口 |
| 导入 SQL 卡住失败 | max_allowed_packet 太小 | my.cnf 调 64M 后重导 |
| 中文界面乱码 | 缺中文字体 | 上传 msyh.ttc 到前端字体目录改名替换 |

## 进阶篇：加主机监控 / 模板与宏 / 图形告警

### 把第一台被监控机加进来（Web 页面六步）

① 被监控机(129) 装包：dnf install -y zabbix-agent2    vim /etc/zabbix/zabbix_agent2.conf -> Server=192.168.7.50（Server 端 IP）    systemctl enable --now zabbix-agent2 ② Web：Data collection -> Hosts -> Create host ③ 填 Host name(=129 主机名)/Groups 选 Linux servers/Interfaces 填 129 IP ④ Templates 里 linked template 选 "Linux by Zabbix agent"（官方套餐） ⑤ 保存后 Availability 列变绿色 ZBX = 通了 ⑥ Monitoring -> Latest data 挑几个指标 -> Graphs 页看曲线

### 模板与宏（复用与批量改的关键）

| 概念 | 作用 | 例子 |
| --- | --- | --- |
| 模板 Template | 监控项+触发器+图形打包复用 | Linux/MySQL/Nginx 官方模板，链一次顶配几百项 |
| 宏 {$MACRO} | 模板里的变量，主机级覆盖 | {$MYSQL.PASSWORD} 每台密码不同时只在主机上改 |
| 主机群组 Group | 权限与批量操作的单位 | 按业务分组：web组/db组 |

- 批量加 50 台机器的思路：写脚本调 Zabbix API（host.create）或用自动发现——手工点 50 遍是反面教材。

### 给关键指标画图与设置告警阈值参考

| 指标 | 参考阈值 | 超了说明 |
| --- | --- | --- |
| CPU utilization | > 85% 持续 5 分钟 | 有进程在吃 CPU，top 定位 |
| Memory utilization | > 90% 持续 10 分钟 | 内存不足，临近 OOM |
| / 磁盘使用率 | > 80% Warning / > 90% High | 提前清理或扩容 |
| agent 可用性 | = 不可用即告警 | Agent 挂了=这台机器失明 |

## 六、体系篇：监控什么——指标选型全景图

监控不是什么都采，而是“采了能指导动作”的才值得采。判断一个指标值不值得上监控，只问一句：它越界的时候，我是不是真的要动手处理？如果是，就采；如果只是“偶尔看看”，优先级放低。生产环境的监控对象可以归为五大类，每一类都有对应的主流采集手段：

| 监控类别 | 典型指标 | 底层采集命令/方式 |
| --- | --- | --- |
| 系统层 | CPU、内存、磁盘空间与 IO、负载、进程数 | free / df / top / iostat |
| 网络层 | 网卡流量、丢包、连通性、端口存活 | ping / ss / ip -s link |
| 应用层 | Nginx 并发数、MySQL 主从、Redis 内存 | 应用状态页 / 自定义脚本 |
| 业务层 | 订单量、登录失败次数、支付成功率 | 日志分析 / 业务 API |
| 硬件层 | 温度、风扇、电源、RAID 状态 | IPMI / SNMP / 厂商工具 |

0 基础阶段先把这些采集命令亲手跑一遍。Zabbix 的每个监控项背后，本质上就是“定时替你执行一条命令（或读一个系统文件）+ 记录结果 + 画图判阈值”，命令会了，监控就通了八成：

```bash
# 这些命令的输出，就是 Zabbix 各监控项的数据源头
uptime                      # 负载：load average 三个数 = 1/5/15 分钟平均
free -m                     # 内存：看 available 才是“真正还能用”的
df -P                       # 磁盘：-P 保证输出格式稳定，写脚本必加
ss -s                       # 连接统计：TCP 各状态数量一目了然
who | wc -l                 # 登录用户数：异常登录的初步判断
```

| 日常命令 | 对应监控概念 | Zabbix 内置键名示例 |
| --- | --- | --- |
| uptime 第 2 列 | 1 分钟负载 | system.cpu.load[all,avg1] |
| free -m available | 内存可用百分比 | vm.memory.size[pavailable] |
| df -P 第 5 列 | 分区使用率 | vfs.fs.size[/,pused] |
| /proc/net/dev | 网卡收发流量 | net.if.in[eth0] / net.if.out[eth0] |
| who \| wc -l | 登录用户数 | system.users.num |

- 看懂这张表的意义：Zabbix 不是魔法，它只是“定时跑命令 + 存结果 + 画图判阈值”的自动化管家。以后遇到任何想监控的东西，都套用“找到采集命令 → 注册成自定义键 → 建监控项建触发器”的思路，没有例外。

## 七、原理篇：一条监控数据的旅程（架构深挖）

以“129 机器的 CPU 使用率”为例走一遍完整链路：Web 上配置的主机和监控项存在 MySQL 里 → Server 的采集进程 poller 按监控项定义的间隔，通过 10050 端口向 Agent 要数据 → Agent 执行采集（跑命令、读 /proc）把数值回传 → Server 把值写进 MySQL，同时交给触发器进程判断阈值 → 前端从库里读数据画图，超阈值时由告警进程把通知交给媒介发出。

| 组件/程序 | 角色 | 默认端口 |
| --- | --- | --- |
| zabbix_server | Server 主进程，大脑：调度采集、判阈值、发告警 | 10051 |
| zabbix_agent2 | 装在被监控机，采集本机指标（Go 重写的二代 Agent） | 10050 |
| zabbix_proxy | 分布式代理：替 Server 收集一片区域的数据再转发 | 10051 |
| zabbix_get | 命令行取值工具：手动向 Agent 要一个键的值，排错神器 | - |
| zabbix_sender | 命令行发送工具：把自定义数据主动推给 Server | - |
| httpd + php-fpm | Web 前端：只读写数据库，不直接连 Agent | 80 |

```bash
# 验证组件是否活着（部署后必做的三连）
ps -ef | grep zabbix               # 应看到 zabbix_server / zabbix_agent2 进程
ss -lntp | grep -E '10050|10051'   # 两个端口都应处于 LISTEN
zabbix_get -s 192.168.7.51 -k system.cpu.load   # 手动取值，通则立刻返回
```

| Server 内部工作进程 | 负责的事 |
| --- | --- |
| poller | 按监控项定义的间隔向 Agent 拉数据的主力部队 |
| trapper | 在 10051 端口接收 zabbix_sender 主动推来的数据 |
| alerter | 触发器命中后，负责把通知交给邮件/脚本等媒介 |
| housekeeper | 定期清理过期历史数据，防止库被撑爆 |
| icmp pinger | 执行 ICMP ping 类监控项（Simple checks） |

- 规模大了才需要 proxy：当机器跨机房或数量超过百台，Server 直接采不过来时，在各区域部署 proxy，让它先汇聚本区域数据再统一交给 Server——本课单机房阶段不用它，但面试常问。

- 排错心法：数据没来，就按“链路顺序”逐段验证——Agent 进程在吗 → 10050 通吗 → Server 日志报什么 → 库里有没有数。zabbix_get 是逐段验证的黄金工具，哪一步断了一眼就能看出来。

## 八、配置篇：zabbix_agent2.conf 逐段精讲

Agent 配置文件是 /etc/zabbix/zabbix_agent2.conf，企业里 90% 的 Agent 端排错都落在这十来行参数上。逐段过一遍：

```bash
# /etc/zabbix/zabbix_agent2.conf 核心段（逐行注释）
PidFile=/var/run/zabbix/zabbix_agent2.pid  # 进程号文件，一般不动
LogFile=/var/log/zabbix/zabbix_agent2.log  # 日志位置，排错第一现场
Server=192.168.7.50        # 【被动模式】允许哪台 Server 来拉数据（白名单）
ServerActive=192.168.7.50  # 【主动模式】Agent 主动把数据推给谁
Hostname=web-129              # 本机标识，必须与 Web 端 Host name 完全一致！
ListenPort=10050              # 监听端口，默认不改
Include=/etc/zabbix/zabbix_agent2.d/*.conf  # 自定义监控项统一放这个目录
Timeout=3                     # 采集脚本超时秒数，慢脚本要调大

# 主动/被动模式在配置上的差别：
# 被动模式只需配 Server=<Server IP>
# 主动模式额外需要 ServerActive=<Server IP>，且 Hostname 必须与 Web 端一致
# Web 建主机时：被动模式监控项类型选 Zabbix agent；主动模式选 Zabbix agent (active)
systemctl restart zabbix-agent2   # 任何配置修改后都必须重启才生效
```

| 参数 | 作用 | 配错的典型症状 |
| --- | --- | --- |
| Server | 被动模式来源白名单 | 填错 = Web 端 ZBX 图标灰色 |
| ServerActive | 主动模式推送目标 | 漏配 = 主动模式监控项全部取不到值 |
| Hostname | 本机标识，与 Web 一致 | 不一致 = 主动模式采不到数据（日志可见） |
| Include | 自定义 UserParameter 目录 | 自定义键放错位置 = 键不存在 |
| Timeout | 脚本执行超时秒数 | 脚本超 3 秒报 ZBX_TIMEOUT，需调大 |

排错口诀：ZBX 灰色先看两边日志——Agent 日志看“连不上谁”，Server 日志看“取不到什么”，谁先报错修谁。

## 九、实战篇：自定义监控项完整案例（从写到图六步走）

以“监控当前登录用户数，超过 5 人告警”为例完整走一遍六步。这是企业里自定义监控的标准流程，照抄即可监控任何东西：

```bash
# 第①步：Agent 机上找到采集命令并手动验证
who | wc -l                          # 输出 2，说明命令可用
# 第②步：注册自定义键（写进 Include 目录）
vim /etc/zabbix/zabbix_agent2.d/login.conf
UserParameter=login.users,who | wc -l
systemctl restart zabbix-agent2
# 第③步：本机自测键名（必须先通再上 Web！）
zabbix_agent2 -t login.users         # 输出 login.users [s|2] 即注册成功
# 第④步：Server 端隔空再测一次
zabbix_get -s 192.168.7.51 -k login.users
# 第⑤步：Web 建监控项：主机 -> Items -> Create item
#   Name=登录用户数  Type=Zabbix agent  Key=login.users
#   Type of information=Numeric (unsigned)  Update interval=1m
# 第⑥步：Web 建触发器：主机 -> Triggers -> Create trigger
#   Expression: last(/web-129/login.users)>5
#   Severity: Warning
```

| 自测/验证命令 | 验证什么 | 期望结果 |
| --- | --- | --- |
| zabbix_agent2 -t 键名 | Agent 本机键是否注册成功 | 输出 [s\|值] 即可 |
| zabbix_get -s IP -k 键 | Server 端能否隔空取值 | 取不到 = 网络/防火墙/白名单 |
| Latest data 页面 | 监控项是否开始出数 | 没数 = 键名与 Web 端不一致 |
| Graphs 页面 | 曲线是否成形 | 几个采集周期后才有完整曲线 |

- 六步里最省时间的是③④两步自测——本机不通就别去 Web 上点。99% 的“取不到值”都死在三处：键名拼写不一致、脚本无执行权限、改完配置忘了重启 agent。

- 想出图不用单独画：监控项建好后，Monitoring -> Hosts -> Graphs 里按监控项名搜索即可看自动生成的曲线；多个相关指标可以手动建聚合图形放在一屏对比。

## 十、规划篇：模板机制原理与监控指标规划

模板的本质是“一套监控配置的母版”：模板里定义好监控项、触发器、图形，主机只需“链接”模板，这整套配置就整体继承过来。改模板一处，所有链接它的主机同步生效——这就是 50 台机器不用配 50 遍的秘密。解绑时还可以选择是否保留历史数据，灵活干净。

| 宏层级 | 优先级 | 使用场景 |
| --- | --- | --- |
| 主机宏 | 最高 | {$MYSQL.PASSWORD} 每台数据库密码不同，在主机上覆盖 |
| 模板宏 | 中 | 模板作者给的通用默认值，一般不动 |
| 全局宏 | 最低 | Administration -> Macros 里配全局兜底值 |

新机器接入只算完成了“采集”，真正决定半夜会不会被吵醒的是阈值规划。下表是中小企业生产环境的经验值，可直接当作落地基线（越界动作：Warning 先发消息，High 以上加电话/短信）：

| 指标 | Warning/High 阈值 | 建议采集间隔 | 数据保留 |
| --- | --- | --- | --- |
| CPU 使用率 | 85% / 95% | 1 分钟 | 90 天 |
| 内存使用率 | 90% / 95% | 1 分钟 | 90 天 |
| 根分区使用率 | 80% / 90% | 5 分钟 | 180 天 |
| Agent 可用性 | 不可用即告警 | 自动探测 | 90 天 |
| 网卡流量 | 对比历史基线 | 1 分钟 | 90 天 |
| 关键端口/进程 | down 即告警 | 1 分钟 | 90 天 |

- 新装一台业务机的标准动作清单：装 Agent → Web 建主机 → 链接 Linux by Zabbix agent 模板 → 按业务追加 MySQL/Redis/Nginx 模板 → 在主机级覆盖密码类宏 → 对照上表核对关键阈值 → 停一次 agent 验证告警能到手机。

## 十一、面试篇：Zabbix 部署高频面试题

| 面试题 | 参考答案要点 |
| --- | --- |
| Zabbix 的监控数据流程是什么？ | Agent(10050) 采集 → Server(10051) 接收并判阈值 → 写入 MySQL → Web 读库展示；超阈值由 Server 通过媒介发告警 |
| 主动模式和被动模式的区别？ | 被动：Server 来拉，配置简单；主动：Agent 去推，规模大时 Server 压力小、跨网段友好 |
| ZBX 图标灰色怎么排错？ | 四连查：Agent 是否运行 → 10050 端口是否放行 → Agent 端 Server 白名单 → 双方日志 |
| 如何自定义一个监控项？ | 脚本出值 → UserParameter 注册键 → zabbix_agent2 -t 自测 → Web 建监控项和触发器 |
| 模板和宏各解决什么问题？ | 模板解决“批量复用”，宏解决“同模板不同值”，如每台数据库密码不同只在主机宏改 |
| 生产上你会监控哪些指标？ | CPU/内存/磁盘/网络四基线 + Agent 可用性 + 应用端口与业务自定义项，阈值参考经验表 |
| proxy 什么时候用？ | 机器多、跨机房时，proxy 就近汇聚数据再交给 Server，减轻 Server 采集压力 |

## 十二、导航篇：Web 界面菜单地图与高频操作

登录 Zabbix 前端后，左侧菜单就是操作地图。0 基础阶段先把六大菜单的分工记牢，之后所有实验都知道“去哪里点”：

| 顶级菜单 | 负责什么 | 高频操作 |
| --- | --- | --- |
| Dashboards 仪表盘 | 首页看板，可自定义聚合 | 放系统状态、问题聚合、常用图形 |
| Monitoring 监控 | 看数据：最新数据/主机/问题 | 查最新值、看曲线、确认当前故障 |
| Data collection 数据采集 | 配置层：主机/模板/发现/维护 | 建主机、链模板、建自定义监控项 |
| Alerts 告警 | 动作/媒介/告警脚本 | 配邮件微信、查动作执行日志 |
| Users 用户 | 用户/用户组/权限 | 给同事开账号、分只读权限 |
| Administration 管理 | 全局设置/队列/宏 | 看采集队列堆积、配全局宏 |

```bash
# 高频操作路径速查（照着点不迷路）
# 1) 界面改中文：User settings -> Profile -> Language 选 zh_CN
# 2) 改密码：    User settings -> Profile -> Change password
# 3) 查指标最新值：Monitoring -> Latest data -> 按主机/名称过滤
# 4) 看曲线：    Monitoring -> Hosts -> Graphs -> 选图形
# 5) 看当前故障：Monitoring -> Problems
# 6) 看采集堵没堵：Administration -> Queue（理想状态几乎全空）
# 7) 导出模板备份：Data collection -> Templates -> 勾选 -> Export
```

- 两个排错习惯：①Latest data 里每个监控项可能带错误信息列（如 Access denied、ZBX_TIMEOUT），排错第一入口在这里；②Problems 页右上角按最低严重度过滤，值班只盯 High 以上，信息噪音少一半。

## 十三、总览篇：监控项类型与 Agent2 新特性

前面只用过 Zabbix agent 一种采集类型。实际 Zabbix 支持多种“探头”，不同对象用不同方式采，选型对了事半功倍：

| 监控项类型 | 原理 | 典型对象 |
| --- | --- | --- |
| Zabbix agent | 被监控机装 Agent 拉取本机指标 | Linux / Windows 服务器 |
| SNMP agent | 网络设备标准协议（UDP 161） | 交换机、路由器、打印机 |
| IPMI | 带外管理接口直读硬件 | 物理机温度/电源/风扇 |
| JMX | Java 管理扩展端口 | Tomcat / JVM 应用 |
| HTTP agent | 直接调 HTTP 接口取数 | 应用状态页、云厂商 API |
| Dependent item | 从主项返回的 JSON 里拆字段 | 一次采集派生多项，省请求 |

```bash
# zabbix_agent2 是 Go 重写的二代 Agent，插件化采集：
# MySQL/Redis/Docker 等开箱即用，不必自己写 UserParameter
# 常用内置插件键：
docker.info                  # Docker 引擎状态与容器统计
mysql.ping                   # MySQL 可达性（主机宏填连接凭据）
redis.ping                   # Redis 可达性
system.cpu.util              # CPU 使用率
```

- 选型口诀：主机用 agent，网络设备用 SNMP，Java 应用用 JMX，有状态页/API 的用 HTTP agent，一个接口返回多项数据用 dependent item。原则是先找官方模板与内置插件，实在没有再写自定义脚本。

## 十四、运维篇：部署验收清单与日常巡检动作

平台部署完不等于“完事”，要按验收清单逐项打勾才算正式上线。这份清单同时就是日常巡检的动作表：

```bash
# 部署验收五步（复制即用的自检命令）
systemctl is-active zabbix-server zabbix-agent2 httpd php-fpm
# 五个服务应全部输出 active
ss -lntp | grep -E ':10050|:10051|:80'      # 端口应全部 LISTEN
tail -5 /var/log/zabbix/zabbix_server.log   # 日志应无 error
# Web 登录后：Latest data 有本机数据，ZBX 图标绿色
# 告警演练：systemctl stop zabbix-agent2 -> 几分钟内 Problems 出现告警
#           start 回来后收到 RESOLVED = 告警闭环
```

| 验收项 | 合格标准 | 不达标先查 |
| --- | --- | --- |
| 服务状态 | server/agent/httpd/php-fpm 全 active | journalctl -u 服务名 |
| 端口监听 | 80 / 10050 / 10051 全部 LISTEN | 防火墙与 SELinux |
| 数据库连通 | server.log 无 DB 相关报错 | DBPassword 与账号权限 |
| 采集正常 | Latest data 持续出现新值 | Agent 配置与 Server 白名单 |
| 告警闭环 | 停 agent 能收到 PROBLEM 和 RESOLVED | Action 是否启用、媒介测试 |

- 日常运维三动作：每天瞄一眼 Problems 与 Queue；每周检查数据库所在磁盘水位（Zabbix 库是增长最快的目录）与备份情况；每月演练一次“停服务 → 收告警 → 恢复 → 收恢复通知”的全链路。

## 十五、上机篇：40 分钟实验单（把本课串起来做一遍）

学完不练等于没学。下面这张实验单用两台机器（128 当 Server、129 当被监控机），40 分钟能把本课全部知识点走一遍，每个步骤都有明确的检查点：

```bash
# 实验目标：给 129 建立完整监控并验证告警闭环
# 步骤 1（10min）：129 装 Agent 并配白名单
dnf install -y zabbix-agent2
vim /etc/zabbix/zabbix_agent2.conf   # Server=192.168.7.50
systemctl enable --now zabbix-agent2
# 步骤 2（5min）：Web 建主机，链 Linux by Zabbix agent 模板
# 步骤 3（5min）：Latest data 应能看到 129 的 CPU/内存等新值
# 步骤 4（10min）：自定义监控项 login.users 六步走（见第九节）
# 步骤 5（5min）：systemctl stop zabbix-agent2 -> 等告警 -> start -> 等 RESOLVED
# 步骤 6（5min）：Monitoring -> Graphs 截一张 CPU 曲线图写进实验报告
```

| 步骤检查点 | 预期结果 | 卡住了看哪 |
| --- | --- | --- |
| Agent 启动 | systemctl status 显示 active | zabbix_agent2.log |
| Web 建主机 | Availability 出现绿色 ZBX | Server 白名单、10050 端口 |
| 数据入库 | Latest data 出现最新值 | 键名拼写、采集间隔 |
| 自定义项出数 | login.users 有数值 | zabbix_agent2 -t 自测 |
| 告警到手机 | 收到 PROBLEM 与 RESOLVED | Action 启用状态、媒介测试 |

- 实验报告就写三样：关键命令清单、告警消息截图、卡过的坑与解决办法。这张实验单同样是入职新环境时的部署 SOP 雏形——把 IP 和阈值换成真实值就能直接用。

## 十六、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 组件 | Agent 采、Server 判、DB 存、Web 看 |
| 端口 | Agent 10050，Server 10051 |
| 初始账号 | Admin / zabbix，登录先改密 |
| 排错 | zabbix_server.log 说了算 |

口诀：监控三步采存看，agent 采数 server 判；七点零长支装起来，Admin 登录改中文；不是 running 查日志，一百零五端口拦。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
