---
tags:
  - kylin
  - v10
  - jf2152
---

# 第16课 Zabbix企业应用实战

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 自动发现 → 邮件报警 → 微信报警 → 监控MySQL主从 → 自定义监控项（第 16 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件3《Zabbix分布式监控企业实战》

## 一、实战篇：自动发现与自动注册（批量接管的两种方式）

| 方式 | 原理 | 适用 |
| --- | --- | --- |
| 自动发现 Discovery | Server 按网段扫描，发现 Agent 自动加主机 | 机器多、网段固定 |
| 自动注册 Autoregistration | Agent 启动时主动到 Server 报到 | 云环境、机器频繁上下线 |

- 配置位置：Alerts/发现 → Discovery 规则（扫描 192.168.7.1-254 的 10050 端口）；自动注册在 Actions → Autoregistration 里配（元数据 metadata 用来区分组，如 linux-db）。

## 二、实战篇：邮件报警全流程（对着点）

① Alerts -> Media types -> Email：填 SMTP 服务器/端口(465)/账号/授权码    测试按钮 Test 发一封给自己，收到=媒介通 ② Users -> Admin -> Media：绑定收件邮箱，设置接收时段 1-7,00:00-24:00 ③ Alerts -> Actions -> Trigger actions -> 创建：    条件：Trigger severity >= Warning    操作：发给用户组 Zabbix administrators，用 Email 媒介 ④ 制造故障验证：在被监控机 systemctl stop zabbix-agent2    几分钟后收信："zabbix agent is not available" -> 修好再收一封 RESOLVED

- 报警闭环标志：既有 PROBLEM 告警、又有 RESOLVED 恢复通知。只有报没有好，半夜会被吓死。

## 三、实战篇：微信报警（企业微信机器人）

- 思路：企业微信群 → 添加群机器人拿到 webhook 地址 → Zabbix 写一个告警脚本 curl 该 webhook 发消息 → Media type 类型选 Script 指向脚本。

```bash
# /usr/lib/zabbix/alertscripts/weixin.sh（Server 端）
#!/bin/bash
webhook='https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=你的KEY'
curl -s "$webhook" -H 'Content-Type: application/json' -d "
{"msgtype":"text","text":{"content":"$1\n$2\n$3"}}"
# $1主题 $2内容 $3详情 —— Action 里按顺序传参；chmod +x 后 Test
```

## 四、实战篇：监控 MySQL 主从（自定义监控项思路模板）

- 套路固定四步，学会能监控任何东西：① Agent 机写脚本出“数字或状态”→ ② agent 配置里 UserParameter 注册自定义键 → ③ Web 建监控项引用这个键 → ④ 建触发器阈值 → 报警。

```bash
# ① 脚本：/usr/local/bin/check_repl.sh
#!/bin/bash
mysql -uzabbix_monitor -p'密码' -e 'SHOW REPLICA STATUS\G' | grep -c 'Yes'
# 输出 2=两个线程都正常，1 或 0=有问题

# ② 注册：/etc/zabbix/zabbix_agent2.d/repl.conf
UserParameter=mysql.repl,/usr/local/bin/check_repl.sh
systemctl restart zabbix-agent2
# 本机验证：zabbix_agent2 -t mysql.repl   输出 2

# ③④ Web：Items 建项 key=mysql.repl（类型 Zabbix agent）
#    Trigger：last()<2 触发 Warning 告警 —— 主从断了立刻知道
```

## 五、使用篇：自定义监控项速查

| 想监控什么 | 脚本里取什么值 | 键名建议 |
| --- | --- | --- |
| Nginx 存活 | curl -s localhost/nginx_status \| wc -l | nginx.alive |
| 磁盘超 80% | df -P \| awk 磁盘行 取 Use% | disk.usage{#MOUNT} |
| 进程数 | pgrep -c nginx | proc.count |
| 登录用户数 | who \| wc -l | login.users |

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 自定义键 zbx 取不到值 | 脚本无执行权限/agent 未重启/SELinux 拦 | chmod +x；restart；zabbix_agent2 -t 本机先通 |
| 邮件测试报 SMTP 错 | 用了登录密码而非授权码/端口错 | 465 SSL+授权码（QQ/163 都要授权码） |
| 报警风暴刷屏 | 触发器没配恢复/动作无间隔 | 配 RESOLVED 事件；action 加间隔 3600s |
| 微收不到 | 脚本路径对不上/webhook 过期 | alertscripts 目录固定；手工跑脚本验证 |

## 进阶篇：触发器函数 / 告警升级 / 维护窗口

### 触发器常用函数（写阈值表达式的积木）

| 函数 | 含义 | 触发器示例 |
| --- | --- | --- |
| last() | 最新一个值 | last(/host/mysql.repl)<2 |
| avg(5m) | 最近 5 分钟平均 | avg(/host/CPU,5m)>85 防瞬时抖动 |
| max(#3) | 最近 3 次采样的最大值 | max(/host/disk,#3)>90 |
| nodata(5m) | 5 分钟没数据 | 数据断流本身也是故障！ |
| change() | 与上一个值的差 | change(/host/ip)>0 检测变化类事件 |

### 告警升级（Escalation）：不处理就继续闹

```bash
# Action -> Operations 里配多级操作：
第 1 步(0分钟)：通知值班运维（邮件）
第 2 步(30分钟)：还没恢复 -> 通知运维经理（短信/电话）
第 3 步(60分钟)：升级到部门群机器人 + 每小时重复
# 配合 Recovery operations：恢复时通知所有已通知的人
```

### 维护窗口（变更期间免打扰）

Data collection -> Maintenance：建维护期   时间：周日凌晨 2:00-6:00；主机：db 组   类型：不采集数据 / 照采不告警（推荐后者，图表不断档） # 月度例行维护前先建窗口，不然告警风暴半夜轰炸全员

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| 告警恢复了却没人知道 | 没配 Recovery operations | Action 里补恢复通知 |
| 报警说不清哪台机器 | 消息模板没用宏 | 主题/正文用 {HOST.NAME} {ITEM.NAME} {ITEM.VALUE} |
| 图形中文变方块 | Zabbix Web 服务器缺字体 | 同前端乱码处理：换 msyh 字体 |

## 六、函数篇：触发器表达式函数深度字典

触发器表达式的基本骨架是 函数(/主机/键名, 参数)，例如 last(/web-129/login.users)>5。能不能写出“既灵敏又不误报”的表达式，全看对函数字典的熟练度。逐个过：

| 函数 | 含义 | 示例 | 易错提醒 |
| --- | --- | --- | --- |
| last(/h/k) | 最新一个值 | last(/h/nginx.alive)=0 | 瞬时抖动会误报，重要指标配 avg |
| avg(/h/k,5m) | 最近 5 分钟平均值 | avg(/h/k,5m)>85 | 时间参数用 m，次数参数用 #3 |
| max(/h/k,10m) | 时间窗口内最大值 | max(/h/k,10m)>100 | 抓尖峰，适合流量类 |
| min(/h/k,10m) | 时间窗口内最小值 | min(/h/k,10m)<100 | 抓“至少低到过多少” |
| nodata(/h/k,5m) | 窗口内无数据则为真 | nodata(/h/k,5m)=1 | Agent 挂了没数据也能告警 |
| diff(/h/k) | 最新值与上一值不同为真 | diff(/h/k)=1 | 适合检测配置/内容变更 |
| change(/h/k) | 最新值减上一值的差 | change(/h/k)>0 | 增长类事件（如 IP 变了） |
| sum(/h/k,10m) | 窗口内求和 | sum(/h/k,10m)>1000 | 错误次数累计类 |
| count(/h/k,10m) | 窗口内取到的值个数 | count(/h/k,10m)<3 | 顺带判断采集是否正常 |

```bash
# 组合逻辑：and（同真才真）/ or（有一即真）/ not（取反）
# 例：CPU 高 且 内存剩余低 —— 两个都危险才升级 High
last(/web-129/system.cpu.util,5m)>85 and last(/web-129/vm.memory.size[pavailable])<10

# 例：进程挂了 或 连续 3 分钟取不到数据 —— 任一发生即告警
last(/web-129/nginx.alive)=0 or nodata(/web-129/nginx.alive,3m)=1
```

- 写表达式三原则：① 瞬时值必须用 avg 抹平抖动，防止半夜假告警；② “没数据也是故障”，每个关键主机至少配一条 nodata 兜底；③ 保存前用 Web 表达式输入框自带的测试功能跑一遍，确认结果符合预期。

## 七、机制篇：告警分级与依赖（不刷屏的艺术）

严重度（Severity）共六档，从 Not classified 到 Disaster。分级的意义是“不同的火用不同的铃”：Information 只记档不吵人，Disaster 才值得半夜打电话。动作条件里用 severity>=Warning 一条就能框住所有中高等级。

| 严重度 | 典型场景 | 通知方式 |
| --- | --- | --- |
| Information | 常规事件记录 | 不通知，只入库 |
| Warning | 磁盘 80%、负载偏高 | 企业微信 / 邮件 |
| Average | 磁盘 90%、主从有延迟 | 邮件 + 企业微信 |
| High | 服务宕机、CPU 95% 持续 | 短信 |
| Disaster | 核心业务整体不可用 | 电话 |

- 依赖（Dependencies）是防风暴的第二道闸：交换机挂了会导致下面 10 台机器同时“失联”，10 条告警齐飞。在交换机触发器上建立依赖关系后，上层故障期间下游的 PROBLEM 只挂起不发送，恢复后自动放行——排查时只看根因那一条。

```bash
# Web 配置位置：触发器编辑页 -> Dependencies 标签
# 例：web-129 的 agent 不可用 触发器 依赖 核心交换机不可达 触发器
# 规则：被依赖者处于 PROBLEM 期间，依赖者的告警不发通知
# 恢复类事件（OK event closes problem）保持默认勾选即可
```

## 八、配置篇：动作（Action）逐字段精讲与 webhook 进阶

Action 是告警的“执行计划书”，两个区域必须分清：Conditions 定“什么事件才处理”，Operations 定“发给谁、用什么媒介、多久重发”。逐字段过一遍：

| Action 字段 | 作用 | 生产建议 |
| --- | --- | --- |
| Name | 动作名称 | 用“主机组+级别”命名，便于日后审计 |
| Conditions | 触发条件 | severity>=Warning AND host group=生产组 |
| Enabled | 启用开关 | 调试期可先停用，防测试告警打扰全员 |
| Operations | 通知操作 | 发给用户组而非个人，防漏接 |
| Recovery operations | 恢复操作 | 必须配，RESOLVED 也要通知 |
| Update operations | 确认/更新操作 | 人工确认后知会相关人员 |

| Operations 内关键字段 | 含义 |
| --- | --- |
| Send to users / user groups | 发给谁：按用户组管理，人员变动不用改动作 |
| Send only via | 指定媒介：Email / 企微脚本 / 钉钉脚本 |
| Custom message | 勾选后用自己写的宏模板替换默认消息 |
| Steps / interval | 升级节奏：第几步执行、未恢复每隔 N 秒重发 |
| Pause escalation | 维护期内暂停升级，变更时不打扰 |

```bash
# 钉钉群机器人脚本（关键词安全设置：内容必须包含"告警"二字）
#!/bin/bash
curl -s "https://oapi.dingtalk.com/robot/send?access_token=你的token" \
  -H 'Content-Type: application/json' \
  -d "{\"msgtype\":\"text\",\"text\":{\"content\":\"Zabbix告警：$1\n$2\"}}"

# 企业微信机器人脚本：key 即鉴权，路径固定在 alertscripts 目录
# 两种机器人都用 chmod +x 后手工跑一遍验证再接入媒介
```

| 机器人对比 | 安全机制 | 注意事项 |
| --- | --- | --- |
| 钉钉 | 关键词 / 加签 / IP 白名单三选一 | 消息内容必须命中关键词，否则静默丢弃 |
| 企业微信 | webhook key 即鉴权 | key 泄露等于别人能进群说话，过期需重建 |
| 媒介类型 Script | Zabbix 调本机脚本传参 | 参数顺序与脚本 $1 $2 $3 一一对应 |

## 九、案例篇：官方模板应用（HTTP/Redis/MySQL）

官方模板是“前人踩好坑的套餐”，能用就不手搓。三个最常用场景的落地要点：

```bash
# 场景一：HTTP 服务可用性（不需要 Agent，Server 直接测）
# Web：主机 -> Web scenarios -> Create scenario
#   URL=http://192.168.7.51:8080/index.html  间隔 1m
# 触发器：响应码不等于 200 即告警
last(/web-129/web.test.rsp[首页检查,响应码])<>200
```

```bash
# 场景二：Redis（Template DB Redis by Zabbix agent 2）
# 链接模板后在主机宏里补密码：
{$REDIS.PASSWORD}=你的Redis密码
# 关键监控项：redis.status（up/down）、内存使用率、连接数、命中率
```

| MySQL 模板关键项 | 看什么 | 触发建议 |
| --- | --- | --- |
| mysql.ping | 库是否可达 | =0 触发 High |
| 主从复制状态 | 两个线程是否 Yes | Yes 计数<2 触发 Warning |
| 连接数使用率 | 占 max_connections 比例 | >85% 触发 Warning |
| 慢查询速率 | 每秒慢查询增量 | 突增时人工介入 |

- 模板链上、ZBX 变绿不等于监控成功——数据库类模板必须在主机宏里填对账号密码，否则监控项报 Access denied。排错入口：Latest data 列表里直接看每个监控项的错误信息列，报什么改什么。

## 十、排错篇：监控排错大全（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| ZBX 灰色 | Agent 未起 / 端口不通 / 白名单错 | status + ss + 双方日志三连查 |
| ZBX 红色 | 端口通但握手失败（版本/TLS 配置） | 看 Agent 日志具体报错逐条对 |
| Monitoring -> Queues 堆积 | Server 采集能力不足 | 调大 StartPollers；降低非关键项频率 |
| ZBX 绿但 Latest data 空 | 主动模式 Hostname 不一致 / 键名不符 | 核对 Hostname 与 Key 拼写 |
| 图形出现断点 | 维护窗口跳采 / Server 重启过 | 查 Maintenance 计划与 server.log |
| 邮件通、微信不通 | 脚本执行失败或路径不对 | 手工切到 zabbix 用户跑脚本复现 |

```bash
# 排错命令包（复制即用）
tail -f /var/log/zabbix/zabbix_server.log      # Server 第一现场
tail -f /var/log/zabbix/zabbix_agent2.log      # Agent 第一现场
zabbix_get -s 192.168.7.51 -k agent.ping    # 链路通断测试
systemctl status zabbix-server --no-pager      # 服务状态
grep -i error /var/log/zabbix/zabbix_server.log | tail   # 快速捞错误
```

- 黄金法则：先看日志再猜原因。日志里的报错关键词直接复制对照，比凭经验猜快十倍；改任何配置后 systemctl restart 对应服务再观察。

## 十一、面试篇：企业应用高频面试题

| 面试题 | 参考答案要点 |
| --- | --- |
| 告警三件套是什么关系？ | 触发器定义“什么算异常”，Action 定义“异常了做什么”，媒介定义“用什么方式通知” |
| 如何防止告警风暴？ | avg 抹抖动 + 触发器依赖抑制下游 + Action 重发间隔 + 维护窗口 |
| 主从断了怎么第一时间知道？ | 脚本出 Yes 计数 → UserParameter 注册 → 触发器 last()<2 告警 |
| 触发器函数 last 和 avg 怎么选？ | 普通指标 avg 防抖；可用性/存活类用 last 即时判断 |
| Server 端性能优化做过吗？ | 调 StartPollers 线程数、库分区与索引调优、削减冗余监控项频率、Proxy 分担 |
| 告警收不到怎么全链路排查？ | 触发器是否命中 → Action 是否启用且条件匹配 → 媒介测试 → 用户媒介绑定 → 手工跑脚本 |

## 十二、模板篇：告警消息模板与宏变量精讲

默认告警消息只有一句话，值班同学在手机上根本判断不了轻重。一条合格的告警要包含五要素：谁、哪台、什么问题、多严重、持续多久——这些信息全靠宏变量拼进消息模板。

| 宏变量 | 含义 |
| --- | --- |
| {HOST.NAME} / {HOST.IP} | 主机名 / 主机 IP |
| {TRIGGER.NAME} | 触发器名称（问题一句话描述） |
| {ITEM.NAME} / {ITEM.VALUE} | 监控项名 / 触发时刻的值 |
| {EVENT.SEVERITY} | 严重度等级 |
| {EVENT.DATE} {EVENT.TIME} | 发生日期与时间 |
| {EVENT.AGE} | 故障已持续时长 |
| {EVENT.STATUS} | PROBLEM 或 RESOLVED |

```bash
# Action -> Operations -> 勾选 Custom message 后填：
# 主题（一行说清，手机推送列表里就要能看清轻重）：
【{EVENT.SEVERITY}】{HOST.NAME} {TRIGGER.NAME}

# 正文（五要素齐全）：
主机: {HOST.NAME} ({HOST.IP})
问题: {TRIGGER.NAME}
当前值: {ITEM.NAME} = {ITEM.VALUE}
时间: {EVENT.DATE} {EVENT.TIME}，已持续 {EVENT.AGE}
状态: {EVENT.STATUS}

# 恢复通知另配一份：主题前缀改【已恢复】，正文附恢复时间
```

- 模板打磨标准：不看监控页面，只看手机消息就能判断“要不要爬起来开电脑”。主题 = 严重度 + 主机 + 问题；正文 = 五要素。宏写错不会被检查，测试告警发一条到手机逐字段核对。

## 十三、进阶篇：Zabbix API 批量管理入门

手工点 Web 只适合一两台机器。批量加主机、导资产报表、把故障对接到大屏或工单系统，都走 Zabbix API——它是标准的 JSON-RPC 接口，地址固定为 http://Server_IP/zabbix/api_jsonrpc.php，调用套路是“登录取 token → 带 token 调业务方法”。

```bash
# ① 登录取 token
curl -s -X POST http://192.168.7.50/zabbix/api_jsonrpc.php \
  -H 'Content-Type: application/json-rpc' -d "{
  \"jsonrpc\": \"2.0\", \"method\": \"user.login\", \"id\": 1,
  \"params\": {\"username\": \"Admin\", \"password\": \"zabbix\"}}"
# 返回 JSON 里的 "result" 字段就是 token，后续请求都带上

# ② 查主机列表（把 token 填进 auth 字段）
#    method: host.get   params: {"output": ["host", "status"]}
# ③ 批量建主机
#    method: host.create  params 里给 host / groups / templates
```

| 常用 API 方法 | 用途 |
| --- | --- |
| user.login / user.logout | 登录取 token / 安全退出 |
| host.get | 查主机清单，做资产报表的数据源 |
| host.create | 脚本循环调用，一次接入几十台 |
| item.get / trigger.get | 查某主机的监控项与触发器配置 |
| problem.get | 拉当前故障列表，对接值班大屏 |

- 典型落地：写一个 Python 脚本读 IP 清单，循环调 host.create 十秒接入 50 台；或每小时调 problem.get 把未恢复故障推到值班群。API 是 Zabbix 与外部系统之间的万能桥梁，面试提到它是加分项。

## 十四、调优篇：Server 性能参数与容量规划

机器到几百台、监控项到几万个时，Server 会先在“采集”和“写库”两端露怯。/etc/zabbix/zabbix_server.conf 里这几个参数是第一波调优对象：

| 参数 | 默认 → 建议 | 说明 |
| --- | --- | --- |
| StartPollers | 5 → 20~50 | 通用采集线程数，队列持续堆积时加大 |
| StartTrappers | 5 → 15 | 接收主动推送数据的线程数 |
| CacheSize | 8M → 64~128M | 配置缓存，主机/监控项多时必须加大 |
| HistoryCacheSize | 8M → 64M | 历史数据写库前的缓冲 |
| TrendCacheSize | 4M → 32M | 趋势数据缓冲 |

```bash
# 修改后重启生效，并用队列页验证效果
vim /etc/zabbix/zabbix_server.conf
StartPollers=30
CacheSize=128M
systemctl restart zabbix-server
# 验证：Administration -> Queue 长期几乎为空 = 采集能力够用
# 数据库侧：mariadb 调 innodb_buffer_pool_size 到物理内存的一半
```

| 容量常识 | 经验值 |
| --- | --- |
| 写入量估算 | 每个监控项每分钟 1 次 ≈ 1 条历史记录/分钟 |
| 库增长估算 | 1000 个监控项保留 90 天历史，约 10~30 GB |
| 缩小库两开关 | 降低采集间隔 + 缩短 History 保留期 |
| housekeeper | 自动清理过期数据；超大库改用表分区按期删除 |

- 调优顺序口诀：先看 Queue 定位瓶颈在采集端还是写库端，再动对应参数；数据库慢先调索引与内存，最后才考虑加机器。一次只改一个参数，观察一天再继续——一口气全改完，出了问题都不知道是谁的锅。

## 十五、设计篇：告警策略设计单（从指标到手机响的完整思考）

告警做得好不好，不看技术多炫，看三条：该响的响了没有、不该响的静不安静、响了以后信息够不够。下表把新手最常见的坏设计与正确做法对照列出：

| 设计问题 | 坏设计 | 好设计 |
| --- | --- | --- |
| 磁盘阈值 | 50% 就报，天天狼来了 | 80% Warning / 90% High，留足处理窗口 |
| CPU 判定 | last>90% 秒报 | avg(5m)>85% 抹平瞬时抖动 |
| Agent 掉线 | 只等采集失败被动发现 | 加 nodata(5m) 主动兜底 |
| 通知方式 | 所有告警发一个大群 | 按严重度分层：企微/短信/电话 |
| 恢复通知 | 只发 PROBLEM | PROBLEM 与 RESOLVED 成对出现 |
| 告警文案 | 默认一句话 | 五要素宏模板（见第十二节） |

```bash
# 三条可直接抄的合格触发器
# 1) 磁盘：连续 5 分钟高于 85% 才报，防抖
avg(/web-129/vfs.fs.size[/,pused],5m)>85
# 2) Agent：3 分钟没数据即报（采集断了也是事故）
nodata(/web-129/agent.ping,3m)=1
# 3) 内存：最新值超 95% 即报（内存是急症，不用平均）
last(/web-129/vm.memory.size[pavailable])<5
```

- 上线前自问三个问题：这条告警半夜触发我该做什么动作？没有动作的告警删掉或降级；它一天会触发几次？超过 3 次的阈值不合理；恢复时值班同学能从消息里知道吗？不能就补 RESOLVED 模板。

## 十六、上机篇：告警全链路 30 分钟实验单

```bash
# 实验目标：从触发器到微信消息完整走一遍，全链路不留盲区
# 步骤 1（5min）：媒介配置——Email 填 SMTP+授权码，点 Test 收到测试邮件
# 步骤 2（5min）：用户绑定媒介，接收时段 1-7,00:00-24:00
# 步骤 3（10min）：建 Action——条件 severity>=Warning，操作发用户组
#                  消息用五要素宏模板（见第十二节）
# 步骤 4（5min）：制造故障——被监控机 systemctl stop zabbix-agent2
#                  预期：几分钟内收到【High】主题的 PROBLEM 邮件
# 步骤 5（5min）：恢复故障——start 回来，收到【已恢复】RESOLVED 邮件
# 扩展：把邮件换成企业微信机器人脚本，重复 4~5 步验证手机弹窗
```

| 检查点 | 预期现象 | 卡住先查 |
| --- | --- | --- |
| 媒介 Test | 测试邮件/消息到手 | 端口 465、授权码非登录密码 |
| 触发告警 | Problems 页出现故障条目 | 触发器表达式、表达式测试按钮 |
| 动作执行 | Reports -> Action log 有发送记录 | Action 是否启用、条件是否匹配 |
| 收到通知 | 手机收到 PROBLEM | 用户媒介绑定、接收时段 |
| 恢复通知 | RESOLVED 消息到手 | Recovery operations 是否配置 |

- Action log 是本实验的核验中枢：每一条告警“判没判、发没发、发给谁、成没成”都在里面。以后任何“收不到告警”的问题，先来这里看动作有没有执行，再决定查触发器还是查媒介。

### 附录：告警收不到的四问排错法

| 自问 | 排查点 | 工具/位置 |
| --- | --- | --- |
| 1. 触发器判了吗？ | 故障是否进入 Problems | Monitoring -> Problems |
| 2. 动作跑了吗？ | 动作是否执行、条件是否匹配 | Reports -> Action log |
| 3. 媒介通吗？ | 邮件/脚本能否独立发信 | Media types 的 Test 按钮 |
| 4. 人绑定了吗？ | 用户媒介与接收时段 | Users -> Media 配置 |

- 四问按顺序问下去，第一问没过就查触发器，不要跳步。90% 的“收不到告警”最终都卡在第 2 问：Action 条件写得太窄或动作被停用了。

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 告警三件套 | 触发器（判）+ Action（做）+ 媒介（发） |
| 自定义监控 | 脚本出数 → UserParameter 注册 → Web 建项建触发器 |
| 验证习惯 | 本机 zabbix_agent2 -t 键名 先自测 |
| 闭环 | PROBLEM 与 RESOLVED 都要有 |

口诀：发现注册两路收，媒介邮件加企微；自定义项四步走，脚本注册建触发；本机先测再上图，报修恢复都到手机。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
