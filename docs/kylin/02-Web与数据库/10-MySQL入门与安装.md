---
tags:
  - kylin
  - v10
  - jf2152
---

# 第10课 MySQL入门与安装

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 数据库概念 → 8.4 LTS 安装 → SQL 必备 → 账号管理 → 排错（第 10 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件2《Linux云计算基础服务篇》

## 一、概念篇：数据库是什么（把 Excel 想大想强）

- 数据库 = 一张超级 Excel：库=工作簿，表=工作表（sheet），行=一条记录，列=字段。区别是它能支撑百万并发读写、事务、备份恢复，还能远程多人同时访问。

- MySQL 是全球最流行的开源关系型数据库（LAMP/LNMP 的 M）。本课采用当前长期支持版 MySQL 8.4 LTS（8.0 已于 2026 年 4 月停止维护，5.7 更早——遇到老公司还在用别慌，操作大同小异）。

| 核心概念 | 英文 | 类比 |
| --- | --- | --- |
| 数据库实例 | instance | 一整个 Excel 程序在跑 |
| 库 | database | 一个工作簿 |
| 表 | table | 一个 sheet |
| 行/列 | row/column | 一条记录 / 一个字段 |
| SQL | Structured Query Language | 跟数据库说话的语言 |

## 二、安装篇：MySQL 8.4 LTS 三种装法选一

```bash
# 方式一：官方 dnf 仓库（麒麟 V10 属 el8 系，必须取 el8 版仓库包）
dnf install -y https://dev.mysql.com/get/mysql84-community-release-el8-1.noarch.rpm
dnf install -y mysql-community-server
systemctl enable --now mysqld

# 首次启动自动生成 root 临时密码，在日志里：
grep 'temporary password' /var/log/mysqld.log
mysql -uroot -p                  # 用临时密码登录
mysql> ALTER USER 'root'@'localhost' IDENTIFIED BY 'Jfedu@123';  # 立刻改密码
```

- 8.x 默认密码策略要求：至少 8 位、含大小写+数字+特殊符号（Jfedu@123 就合格）。实验图省事可改策略，生产务必保持强密码。

## 三、实战篇：SQL 必备 10 条（建库建表增删改查）

mysql> SHOW DATABASES;                     # 看有哪些库 mysql> CREATE DATABASE jfedu DEFAULT CHARSET utf8mb4;   # 建库（utf8mb4=全Unicode，存emoji不乱码） mysql> USE jfedu;                          # 切换到这个库 mysql> CREATE TABLE students (     ->   id INT PRIMARY KEY AUTO_INCREMENT, # 自增主键：每行唯一编号     ->   name VARCHAR(50) NOT NULL,        # 姓名：必填，最长50字符     ->   age  TINYINT UNSIGNED             # 年龄：无符号小整数 0-255     -> ); mysql> INSERT INTO students(name,age) VALUES ('张三',22); mysql> SELECT * FROM students;             # 查全部 mysql> UPDATE students SET age=23 WHERE name='张三'; mysql> DELETE FROM students WHERE id=1;    # 删数据（没WHERE=删全表！切记）

UPDATE/DELETE 必带 WHERE，执行前先拿 SELECT 确认影响的行——“先查后改”是数据库保命习惯。

## 四、使用篇：账号与授权（远程连不上先看这）

```bash
# 建一个只能从 192.168.7.0/24 网段连的应用账号
mysql> CREATE USER 'app'@'192.168.7.%' IDENTIFIED BY 'App@12345';
mysql> GRANT ALL PRIVILEGES ON jfedu.* TO 'app'@'192.168.7.%';
mysql> FLUSH PRIVILEGES;                  # 刷新权限立即生效

# 客户端验证
mysql -h 192.168.7.50 -uapp -p jfedu   # -h 指服务器IP
```

- 'app'@'192.168.7.%' 里的 @ 后面是“允许从哪里连”：localhost 只许本机，% 允许所有（危险），网段写法最常用。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| Can't connect ... (111) 拒绝 | mysqld 没起 | systemctl status mysqld；看 /var/log/mysqld.log |
| ERROR 1045 Access denied | 密码错/账号不允许该来源IP | 确认 host 部分；root 本地登录重置 |
| 远程连不上但本地可以 | bind-address=127.0.0.1 或防火墙 | my.cnf 改 0.0.0.0；firewall 放行 3306 |
| 密码太简单被拒 (ERROR 1819) | 默认密码策略 | 密码够复杂；实验可临时调 validate_password 等级 |

## 进阶篇：数据类型 / 存储引擎 / 备份 / 忘记密码

### 常用数据类型速查（建表不再纠结）

| 类型 | 占用/范围 | 什么时候用 |
| --- | --- | --- |
| INT UNSIGNED | 0~42亿 | 自增主键、数量 |
| TINYINT | 0~255(无符号) | 状态码/年龄/开关(0/1) |
| VARCHAR(n) | 变长，按实际存 | 姓名/标题（必指定长度） |
| TEXT | 长文本 64K+ | 文章正文（别滥用，影响性能） |
| DECIMAL(10,2) | 精确小数 | 金额！绝不用 FLOAT 存钱 |
| DATETIME | 日期+时间 | 下单时间/创建时间 |

### 存储引擎：InnoDB vs MyISAM

| 对比 | InnoDB（默认） | MyISAM（老） |
| --- | --- | --- |
| 事务 | 支持（转账级安全） | 不支持 |
| 锁 | 行级锁（并发高） | 表级锁（一写全等） |
| 崩溃恢复 | 自动恢复 | 可能损坏 |
| 选型 | 一律默认它 | 只在旧系统遇到 |

### 客户端效率技巧与备份一条龙

mysql> SELECT * FROM students\G          # \G 竖排显示，字段多时神器 mysql> pager less; SELECT ...           # 结果超过一屏用 less 翻页 mysql> source /tmp/init.sql             # 批量执行 SQL 文件 # 备份（第 19 课有完整脚本）： mysqldump -uroot -p'Jfedu@123' --single-transaction jfedu > /tmp/jfedu.sql mysql -uroot -p jfedu < /tmp/jfedu.sql   # 恢复=反向导回

### 忘记 root 密码：skip-grant-tables 重置

```bash
vim /etc/my.cnf -> [mysqld] 下加： skip-grant-tables
systemctl restart mysqld
mysql                                    # 免密直接进
mysql> FLUSH PRIVILEGES;
mysql> ALTER USER 'root'@'localhost' IDENTIFIED BY 'New@Jfedu123';
vim /etc/my.cnf 删掉 skip-grant-tables -> systemctl restart mysqld
# 与 Linux 的 rd.break 一个思路：跳过校验层进去改凭据，改完立刻关后门
```

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| 中文变问号 | 库/表字符集不是 utf8mb4 | 建库指定 CHARSET=utf8mb4；my.cnf 全局配置 |
| 连接数满了 Too many connections | max_connections 太小或连接泄漏 | show processlist 查；调大+应用改连接池 |
| 磁盘慢查询多 | 没索引/索引失效 | EXPLAIN 看 SQL；给 WHERE/JOIN 列建索引 |

## 六、概念深挖：约束与事务 ACID（数据不出错的根基）

约束（Constraint）是给表列立的“规矩”，防止脏数据混进来。类比：入职登记表的必填项、身份证号唯一性。事务（Transaction）是一组“要么全成、要么全不算”的操作，类比银行转账：A 扣款和 B 到账必须绑在一起，只扣不到就是事故。

| 五大约束 | 作用 | 生活类比 |
| --- | --- | --- |
| PRIMARY KEY 主键 | 唯一标识一行，不能重复不能为空 | 身份证号 |
| NOT NULL 非空 | 该列必填 | 登记表的必填项 |
| UNIQUE 唯一 | 整列不许重复（可空） | 手机号不许重号 |
| DEFAULT 默认值 | 不填就自动填默认 | 表单预填项 |
| FOREIGN KEY 外键 | 值必须在另一张表里存在 | 班级编号必须在班级表中真实存在 |

| ACID 四特性逐条拆（面试必考） | 含义 | 转账场景对应 |
| --- | --- | --- |
| A 原子性 Atomicity | 事务内操作不可分割 | 扣款和到账同生共死，不会只执行一半 |
| C 一致性 Consistency | 事务前后数据都合法 | 总金额不变，不会凭空多钱少钱 |
| I 隔离性 Isolation | 并发事务互不干扰 | 两人同时转账互不看到对方半途状态 |
| D 持久性 Durability | 提交后掉电也不丢 | 落账即写盘，重启还在 |

```bash
# 事务三件套实操：亲手体会“要么全成，要么全不算”
mysql> CREATE TABLE acct(id INT PRIMARY KEY, name VARCHAR(20), money DECIMAL(10,2));
mysql> INSERT INTO acct VALUES (1,'张三',1000),(2,'李四',500);
mysql> BEGIN;                                  # 开启事务
mysql> UPDATE acct SET money=money-100 WHERE id=1;   # 张三扣100
mysql> UPDATE acct SET money=money+100 WHERE id=2;   # 李四加100
mysql> COMMIT;                                 # 确认无误，正式落账
# 反悔场景：BEGIN 后发现第二条写错了 -> ROLLBACK; 两条全部作废，像没发生过
```

## 七、my.cnf 核心参数逐条精讲（看懂别人的配置）

```bash
# /etc/my.cnf 典型模板（[mysqld] 区块里每行一个服务端参数）
[mysqld]
port=3306                          # 监听端口
datadir=/var/lib/mysql             # 数据文件目录（备份/搬家最关心的目录）
socket=/var/lib/mysql/mysql.sock   # 本机 socket 连接文件
bind-address=0.0.0.0               # 监听所有网卡；127.0.0.1 则只有本机能连
character-set-server=utf8mb4       # 默认字符集，中文/emoji 不乱码的保险丝
max_connections=500                # 最大并发连接数
innodb_buffer_pool_size=1G         # InnoDB 缓存池，最重要的性能开关
log-bin=mysql-bin                  # 开 binlog（主从复制/按时间点恢复的前提）
slow_query_log=ON                  # 开慢查询日志
long_query_time=1                  # 超过 1 秒算慢查询
binlog_expire_logs_seconds=604800  # binlog 保留 7 天
[client]
socket=/var/lib/mysql/mysql.sock   # 客户端默认 socket 路径
```

| 高频参数记忆卡 | 调错场景 |
| --- | --- |
| datadir | 磁盘满了想挪数据目录 / 备份恢复时定位文件 |
| bind-address | 远程连不上的头号嫌疑 |
| max_connections | 报 Too many connections 时调大+应用改连接池 |
| innodb_buffer_pool_size | 机器内存的 50~70%；读多写少业务越大越快 |
| long_query_time | 0.5~1s 起步，越严格慢日志越多 |

- 查配置生效值不用背文件：mysql> SHOW VARIABLES LIKE '%buffer_pool%'; 直接看运行值；改全局参数用 SET GLOBAL 参数=值;（重启失效），要永久生效必须写进 my.cnf。

## 八、用户与权限体系：grant 语法字典

MySQL 权限模型一句话：谁能（user@来源）对哪一级（*.* 全部 / 库.* / 库.表）做什么（权限列表）。生产铁律：应用不用 root；每个应用一个专用最小权限账号。

| 常用权限 | 能干什么 | 给谁用 |
| --- | --- | --- |
| SELECT | 只读查询 | 报表/审计账号 |
| SELECT,INSERT,UPDATE,DELETE | 增删改查 | 业务应用常规账号 |
| ALL PRIVILEGES | 全部权限 | 只给管理员，慎用 |
| REPLICATION SLAVE | 拉取 binlog 的复制权限 | 主从的 repl 账号专用 |
| GRANT OPTION | 把自己的权限转授别人 | 一般不授 |

```bash
# 建只读账号：只能查 jfedu 库，只能从内网网段连
mysql> CREATE USER 'report'@'192.168.7.%' IDENTIFIED BY 'Rp@123456';
mysql> GRANT SELECT ON jfedu.* TO 'report'@'192.168.7.%';
# 查某人有哪些权限
mysql> SHOW GRANTS FOR 'report'@'192.168.7.%';
# 回收权限（不是删号）
mysql> REVOKE SELECT ON jfedu.* FROM 'report'@'192.168.7.%';
# 改密码 / 删号
mysql> ALTER USER 'report'@'192.168.7.%' IDENTIFIED BY 'New@12345';
mysql> DROP USER 'report'@'192.168.7.%';
# 8.x 注意：GRANT 已不能隐式创建用户，必须先 CREATE USER 再 GRANT
```

- 账号存在 mysql 库的 user 表里，user 列和 host 列合起来才算“一个账号”——'app'@'localhost' 和 'app'@'192.168.7.%' 是两个不同账号，密码可以不一样。连不上时先想“host 部分允许我从这里连吗”。

## 九、备份恢复精讲：mysqldump 参数字典与完整案例

| mysqldump 参数字典 | 作用 |
| --- | --- |
| --single-transaction | InnoDB 一致性快照备份，不锁表（线上必备） |
| --all-databases | 备份所有库（含系统库） |
| --triggers / --routines / --events | 连触发器/存储过程/事件一起备 |
| --master-data=2 | 备份文件里记下 binlog 位点（配合增量恢复） |
| --no-data / --no-create-info | 只备表结构 / 只备数据 |
| --where | 按条件导部分数据（调试导样本用） |
| --quick | 逐行取数防大表撑爆内存（默认已开） |

```bash
# 完整演练：备份 -> 模拟删库 -> 恢复 -> 验证（考试就考这套流程）
# 1) 备份 jfedu 库
mysqldump -uroot -p'Jfedu@123' --single-transaction --triggers jfedu > /tmp/jfedu_$(date +%F).sql
head -30 /tmp/jfedu_2026-10-29.sql   # 开头是注释和建表语句，尾部有解锁/完成标记
# 2) 模拟事故
mysql -uroot -p -e 'DROP DATABASE jfedu;'
# 3) 恢复（库没了要先建库）
mysql -uroot -p -e 'CREATE DATABASE jfedu DEFAULT CHARSET utf8mb4;'
mysql -uroot -p jfedu < /tmp/jfedu_2026-10-29.sql
# 4) 验证
mysql -uroot -p -e 'SELECT COUNT(*) FROM jfedu.students;'
```

```bash
# 每天凌晨 2:30 自动备份并只留 7 天（一行 crontab 走天下）
30 2 * * * mysqldump -uroot -p'Jfedu@123' --single-transaction --all-databases | gzip > /backup/mysql_$(date +\%F).sql.gz && find /backup -name 'mysql_*.sql.gz' -mtime +7 -delete
```

## 十、慢查询日志：开启与逐行解读

```bash
# 方式一：my.cnf 永久开启（推荐）
[mysqld]
slow_query_log=ON
slow_query_log_file=/var/log/mysql/slow.log
long_query_time=1
log_queries_not_using_indexes=ON    # 没走索引的也记（哪怕不到1秒）
# 方式二：在线临时开（重启失效）
mysql> SET GLOBAL slow_query_log=ON;
mysql> SET GLOBAL long_query_time=1;

# 看慢日志一条记录（逐行读）
# Query_time: 2.345  Lock_time: 0.000  Rows_sent: 10  Rows_examined: 500000
# Query_time=实际耗时 2.3 秒；Rows_examined=扫了 50 万行才回 10 行——典型缺索引

# 自带分析工具：按“出现次数×耗时”归并同类 SQL
mysqldumpslow -s t -t 5 /var/log/mysql/slow.log   # 最耗时的前 5 条
```

- 拿到慢 SQL 后的第一步永远是 EXPLAIN：mysql> EXPLAIN SELECT ...\G，看 type 列（ALL=全表扫要警惕）和 rows 列（扫描行数）。给 WHERE/JOIN/ORDER BY 的列建索引后重跑 EXPLAIN 对比——这是数据库优化的日常循环。

## 十一、面试题篇：MySQL 入门八问速答

| 面试题 | 参考答法 |
| --- | --- |
| MySQL 服务名与端口？ | 服务 mysqld，端口 3306（my.cnf 的 port 可改） |
| InnoDB 为什么成为默认引擎？ | 支持事务、行级锁、崩溃自动恢复，MyISAM 全都不支持 |
| ACID 是什么？ | 原子性/一致性/隔离性/持久性，用转账例子逐条讲 |
| 为什么存钱不用 FLOAT？ | 浮点有精度误差，用 DECIMAL(10,2) 精确小数 |
| utf8 和 utf8mb4 区别？ | MySQL 的 utf8 是残缺 3 字节版，存不了 emoji；用 utf8mb4 |
| 线上怎么备份不锁表？ | mysqldump --single-transaction（InnoDB 一致性快照） |
| 慢查询怎么定位？ | 开慢日志 -> mysqldumpslow 归并 -> EXPLAIN 看执行计划 -> 建索引 |
| 远程连不上先查什么？ | 账号 host 允许范围 -> bind-address -> 防火墙 3306 |

## 十三、SELECT 进阶：查询才是天天要写的 SQL

```bash
# 沿用 students 表，把查询基本功一次过完（每个词后面都跟中文注释）
mysql> SELECT name, age FROM students WHERE age >= 20 AND name LIKE '张%';
#   WHERE 过滤行；AND 连接条件；LIKE 模糊匹配，% 通配任意串，张%=姓张的
mysql> SELECT * FROM students ORDER BY age DESC LIMIT 5 OFFSET 0;
#   ORDER BY age DESC 按年龄倒序；LIMIT 5 只取5条；OFFSET 0 跳过0条（分页第二页就是5）
mysql> SELECT COUNT(*) AS total, AVG(age) AS avg_age FROM students;
#   聚合：COUNT 计数 AVG 平均值，还有 SUM/MAX/MIN；AS 给结果列起别名
mysql> SELECT class_id, COUNT(*) FROM students GROUP BY class_id HAVING COUNT(*) > 3;
#   GROUP BY 按班级分组统计；HAVING 过滤“分组后的结果”（WHERE 过滤分组前的行）
mysql> SELECT s.name, c.class_name FROM students s
    ->   JOIN classes c ON s.class_id = c.id;
#   JOIN 连表：两表用 ON 条件对上才出现在结果里（内连接）
#   LEFT JOIN：左表全保留，右表对不上的补 NULL——“查所有学生（含没分班的）”用它
```

| 易混点速判 | 一句话分清 |
| --- | --- |
| WHERE vs HAVING | WHERE 过滤原始行，HAVING 过滤聚合后的组 |
| DELETE vs TRUNCATE vs DROP | 删数据可回滚 / 清空表快但不可回滚 / 连表一起删 |
| UNION vs UNION ALL | UNION 去重合并（慢），UNION ALL 直接叠加（快） |
| IN vs EXISTS | 小结果集用 IN；外表大子查询大时 EXISTS 更优 |

## 十四、另外两种安装方式：通用二进制与源码编译

dnf 装不到目标版本、或者没有 root 不能配仓库时，通用二进制包（tar.xz，解压即用）是运维最常用的折中；源码编译则可以把参数调到极致。两种都至少要走通一遍流程。

```bash
# 通用二进制安装完整流程（以 8.4 LTS 为例）
dnf install -y libaio ncurses-compat-libs      # 运行依赖
useradd -r -s /sbin/nologin mysql               # 专用系统用户
tar xvf mysql-8.4.6-linux-glibc2.28-x86_64.tar.xz -C /usr/local/
ln -s /usr/local/mysql-8.4.6-linux-glibc2.28-x86_64 /usr/local/mysql
mkdir -p /data/mysql && chown -R mysql:mysql /data/mysql /usr/local/mysql
/usr/local/mysql/bin/mysqld --initialize --user=mysql \
  --datadir=/data/mysql       # 初始化：最后一行打印 root 临时密码，记下来！
echo 'export PATH=$PATH:/usr/local/mysql/bin' >> /etc/profile && source /etc/profile
cp support-files/mysql.server /etc/init.d/mysqld && systemctl enable --now mysqld 2>/dev/null || mysqld_safe --user=mysql &
mysql -uroot -p                                # 登录后立刻 ALTER USER 改密码
```

| 三种安装方式总对比 | 适合谁 |
| --- | --- |
| dnf 官方仓库 | 标准生产部署，自动依赖，最省心 |
| 通用二进制 | 仓库没有目标版本 / 离线环境 / 多实例部署同一台机器 |
| 源码编译 | 深度定制编译参数（字符集、存储引擎裁剪），编译耗时长 |
| 二进制多实例小技巧 | 不同 datadir + 不同 port + 不同 socket，一台机器跑 3306/3307 两套 |

## 十五、连接方式与客户端工具（连不上时知道查哪条路）

- MySQL 客户端连服务端走两条路：本机默认走 socket 文件（/tmp/mysql.sock 或 my.cnf 指定的路径），快且不走防火墙；指定 -h IP 就走 TCP 3306，受 bind-address 和防火墙管。同一个库，“socket 通 TCP 不通”和“TCP 通 socket 不通”都是常见报障，先问清走的哪条路。

| 连接姿势 | 走哪条路 | 受什么控制 |
| --- | --- | --- |
| mysql -uroot -p | socket（本机） | my.cnf 的 socket 路径 |
| mysql -h127.0.0.1 -uroot -p | TCP（写 IP 就走 TCP） | bind-address + 防火墙 + 账号 host |
| mysql -h192.168.7.50 -P3306 -uapp -p | TCP 远程 | 同上；-P 大写指定端口 |
| Navicat / DBeaver / phpMyAdmin | TCP 远程（图形界面） | 需要一个允许远程的账号（第八节的 grant） |

```bash
# 连接排错三板（背会，工作天天用）
ss -lntp | grep 3306        # 服务在不在听？听的是 0.0.0.0 还是 127.0.0.1？
mysql -hIP -uapp -p         # 换账号+IP 精确复现：是账号问题还是网络问题？
telnet 192.168.7.50 3306 # 防火墙通不通（连上但乱码=端口通；refused=不通）
```

## 十七、字符集专项：中文乱码一网打尽

```bash
# 乱码先看四个层面是否统一为 utf8mb4（服务端/库/表/连接）
mysql> SHOW VARIABLES LIKE 'character%';
# character_set_server     服务端默认（my.cnf 改）
# character_set_database   当前库默认（建库时定）
# character_set_client / connection / results   本次连接的三件套

# 三处逐一修：
[mysqld]
character-set-server=utf8mb4          # 1) 服务端（重启生效）
mysql> CREATE DATABASE jfedu DEFAULT CHARSET utf8mb4;   # 2) 建库时
mysql> ALTER DATABASE jfedu CHARACTER SET utf8mb4;      #    或补救已有库
mysql -uroot -p --default-character-set=utf8mb4         # 3) 客户端连接时
```

| 乱码三型对照 | 症状与根因 |
| --- | --- |
| 中文变 ??? | 存进去就坏了：库/表字符集不是 utf8mb4，重新按上面三层修并重录数据 |
| 本机正常远程乱 | 客户端连接字符集没对齐，--default-character-set 或连接串加参数 |
| SELECT 出来是乱码但长度对 | 终端编码问题：SecureCRT/Xshell 会话编码改成 UTF-8 |

- 排查铁律：乱码先定位“坏在哪一环”——用 SELECT HEX(name) 看存的字节（utf8mb4 中文每字 3 字节起），字节对说明存得好，是展示端的问题；字节不对才回库找。别一乱码就重建，先取证。

## 十八、新手练习清单（本课作业，全部在实验机可做）

| 10 道练习 | 考核点 |
| --- | --- |
| 1. dnf 装 8.4 并用临时密码登录改密 | 安装与首登 |
| 2. 建 jfedu 库（utf8mb4）+ students 表（含五大约束） | 建库建表 |
| 3. 插入 5 条数据并用 \G 竖排查询 | INSERT 与查询 |
| 4. 建只读账号 report@192.168.7.% 并从另一台验证 | grant 与 host |
| 5. 演练 BEGIN/ROLLBACK 转账事务 | 事务 |
| 6. mysqldump 备份 jfedu，删库后完整恢复 | 备份恢复 |
| 7. 写 crontab 每日备份并保留 7 天 | 自动化 |
| 8. 开慢查询日志，造一条慢 SQL 并解读日志 | 慢日志 |
| 9. 忘记 root 密码，用 skip-grant-tables 重置 | 救急 |
| 10. 通用二进制方式再装一个 3307 实例 | 第二种装法 |

## 十九、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 版本 | 新装直接 MySQL 8.4 LTS，8.0 已 EOL |
| 服务与端口 | 服务名 mysqld，端口 3306 |
| 临时密码 | 首次密码在 /var/log/mysqld.log |
| 保命习惯 | UPDATE/DELETE 必带 WHERE，先 SELECT 后动手 |

口诀：库表行列像 Excel，3306 上 mysqld 守；临时密码日志找，8.4 LTS 新装好；增删改查 WHERE 不能少，授权 grant 后 flush 才生效。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
