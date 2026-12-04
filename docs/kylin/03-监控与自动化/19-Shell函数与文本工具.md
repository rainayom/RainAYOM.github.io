---
tags:
  - kylin
  - v10
  - jf2152
---

# 第19课 Shell函数与文本工具

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 函数定义调用 → 数组 → find 查找 → 备份脚本实战（第 19 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件4《Linux Shell编程实战》

## 一、原理篇：函数——把重复动作打包

```bash
#!/bin/bash
# 定义：函数名(){ 命令块 }   注意 { 前有空格
log() {
    echo "[$(date '+%F %T')] $1"     # $1 是函数的第一个参数
}
# 调用：直接写函数名，像用命令一样
log "脚本开始"
log "备份完成，退出码 $?"

# 返回值：return 0成功/1失败（数字）；结果传递靠 echo 输出再用 $(函数) 接
ok() { return $?; }      # 典型：包装上一条命令的结果
```

- 函数三铁律：① 必须先定义后调用；② 函数内 $1 $2 是“函数自己的参数”，不与脚本参数冲突；③ 传结果用 echo + $(函数名) 接，判成败用 return/$?。

## 二、实战篇：数组

```bash
hosts=(192.168.7.50 192.168.7.51 192.168.7.52)
echo ${hosts[0]}        # 第一个元素（下标从0开始）
echo ${hosts[@]}        # 全部元素
echo ${#hosts[@]}       # 元素个数：3

for h in ${hosts[@]}; do      # 数组+for=批量操作三板斧
    ssh $h "uptime"
done
```

## 三、使用篇：find 查找（大海捞针神器）

| 需求 | 命令 | 说明 |
| --- | --- | --- |
| 按名找 | find /etc -name 'host*' | -iname 不区分大小写 |
| 按类型/大小 | find / -size +100M | +100M 大于，k/M/G |
| 按时间 | find /var/log -mtime +7 | +7 七天前改过的 |
| 找完就删 | find /tmp -mtime +3 -delete | 危险，先不带 -delete 看列表 |
| 找到并执行 | find /log -mtime +7 -exec rm {} \; | {} 代表找到的每个文件 |

- find 铁律：先裸跑看结果，确认列表没问题再加 -delete 或 -exec rm。误删事故大多发生在“没看清单直接删”。

## 四、实战篇：MySQL 备份脚本（企业模板，逐段讲透）

```bash
#!/bin/bash
# mysql_backup.sh —— 每晚 23:30 由 cron 拉起
BAK=/backup/mysql                        # 备份目录
D=$(date +%F)                            # 今天日期 2026-10-29
mkdir -p $BAK

backup() {
    mysqldump -uroot -p'Jfedu@123' --single-transaction \
              --all-databases > $BAK/all-$D.sql 2>/dev/null
    # --single-transaction：InnoDB 下备份不锁表，业务无感
}

backup
if [ $? -eq 0 ]; then
    gzip $BAK/all-$D.sql                 # 成功才压缩
    log="$D 备份成功"
else
    log="$D 备份失败！"
fi
echo "[$(date '+%F %T')] $log" >> $BAK/backup.log
find $BAK -name 'all-*.sql.gz' -mtime +7 -delete   # 只留7天
```

```bash
# 上 cron：每天 23:30 执行
crontab -e
30 23 * * * /usr/local/bin/mysql_backup.sh
crontab -l     # 检查写入
```

- 分=时=日=月=周 五个字段：30 23 * * * 就是“每天 23:30”。脚本上线前先手动 bash 跑一遍，看 backup.log 确认成功再挂 cron——直接挂 cron 是新手大坑（报错你都看不到）。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| syntax error: unexpected fi | 函数大括号/引号不配对 | bash -x；检查 { 空格、换行后 } |
| mysqldump 报 Access denied | 账号无权限/密码特殊字符没引 | 密码用单引号包住；测 SELECT 权限 |
| cron 执行了但没产物 | 环境变量缺失（PATH 不同） | 脚本内命令用绝对路径 /usr/bin/mysqldump |
| 磁盘还是被备份撑爆 | find 清理没生效 | 先 find 不带 -delete 验证匹配列表 |

## 进阶篇：find 进阶 / xargs / 远程备份与校验

### find 高级姿势：多条件与 xargs

```bash
# 多条件：目录下 7 天前的 .log 且大于 100M
find /var/log -name '*.log' -mtime +7 -size +100M
-a 与(默认)  -o 或  ! 非

# -exec vs xargs：找到就处理
find /tmp -name '*.tmp' -exec rm {} \;      # 每个文件调一次 rm
find /tmp -name '*.tmp' | xargs rm -f        # 打包批量处理，更快
find . -name '*.conf' | xargs grep -l 'listen'   # 找包含关键字的配置文件
# 带空格文件名安全写法：find ... -print0 | xargs -0 rm -f
```

### locate：秒查全盘（有数据库加持）

```bash
dnf install -y mlocate && updatedb      # 先建索引库
locate nginx.conf                        # 秒出结果（查库，不扫盘）
# 新建的文件要 updatedb 后才搜得到；find 是实时扫，慢但绝对新
```

### 备份脚本升级：远程异地 + md5 校验

```bash
#!/bin/bash
D=$(date +%F)
mysqldump -uroot -p'Jfedu@123' --single-transaction --all-databases \
  | gzip > /backup/all-$D.sql.gz

# ① 校验完整性（md5 存档，恢复前先验）
md5sum /backup/all-$D.sql.gz > /backup/all-$D.md5
cd /backup && md5sum -c all-$D.md5       # 输出 OK = 文件没坏

# ② 异地容灾：推到备份机 129
rsync -az /backup/all-$D.sql.gz root@192.168.7.51:/remote_backup/
# 生产铁律：本地一份 + 异地一份 + 定期演练恢复
```

| 再补两个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| cron 里 scp 卡死不结束 | 首次连接要交互确认 host key | 配免密；ssh -o StrictHostKeyChecking=no |
| 备份文件 0 字节 | mysqldump 报错但重定向吞了 | 去掉 2>/dev/null 先看报错；判 $? 再压缩 |

## 六、进阶篇：函数传参/返回值/作用域/函数库/递归逐例

```bash
# ① 传参：函数内 $1 $2 是“函数自己的参数”，与脚本参数互不干扰
greet() {
    echo "你好，$1，今年 $2 岁"      # 这里的 $1 $2 来自调用处
}
greet 张三 22                       # 调用时直接跟参数，不加括号

# ② 返回值两条路：return 传成败(0~255)，echo 传结果
check_disk() {
    local use=$(df -P / | awk 'NR==2{print $5}' | tr -d %)
    [ $use -ge 80 ] && return 1 || return 0
}
check_disk; echo "检查退出码: $?"     # 0=正常 1=告急

get_ip() {
    hostname -I | awk '{print $1}'   # 把结果 echo 出去
}
ip=$(get_ip)                        # 用 $(函数名) 接结果
echo "本机 IP: $ip"

# ③ 作用域：local 只在函数内有效；不写 local 会污染全局
demo() { local tmp=函数内; }
demo; echo "tmp=${tmp:-全局看不到}"   # 输出：tmp=全局看不到
```

| 要点 | 说明 | 易错点 |
| --- | --- | --- |
| 先定义后调用 | 函数按脚本顺序生效 | 定义写在调用之后 = command not found |
| return vs echo | return 传成败，echo 传结果 | return 只能 0~255，别想传大数 |
| local | 限制变量作用域在函数内 | 漏写 local 会覆盖全局同名变量 |
| 函数参数 | $1 $2 是函数自己的 | 误以为能读到脚本参数 |
| 递归 | 函数调用自己 | 必须有终止条件，否则爆栈 |

```bash
# ④ 函数库：公共函数放进 lib 文件，其他脚本 source 复用
vim /usr/local/bin/mylib.sh
log() { echo "[$(date '+%F %T')] $1" >> /var/tmp/myjob.log; }

# 业务脚本开头 source 一下就能用
source /usr/local/bin/mylib.sh
log "任务开始"

# ⑤ 递归经典：阶乘
fact() {
    local n=$1
    if [ $n -le 1 ]; then echo 1; return; fi   # 终止条件必须在前
    echo $[ n * $(fact $[n-1]) ]
}
echo "5! = $(fact 5)"                # 120
```

## 七、工具篇：sort/uniq/cut/tr/paste 字典与组合管道

| 工具 | 核心选项 | 作用 | 示例 |
| --- | --- | --- | --- |
| sort | -n 数字序 / -r 倒序 / -k2 按第2列 / -t: 指定分隔符 / -u 去重 | 排序 | sort -t: -k3 -n /etc/passwd |
| uniq | -c 计数 / -d 只显重复 | 相邻去重 | sort x \| uniq -c |
| cut | -d 分隔符 / -f 列号 / -c 字符位 | 切列 | cut -d: -f1 /etc/passwd |
| tr | -d 删除 / 'a-z' 'A-Z' 转换 | 字符级处理 | tr -d %（去掉百分号） |
| paste | -d 分隔符 | 两个文件按行合并 | paste -d, a.txt b.txt |

```bash
# 组合管道案例 1：统计 shell 使用人数排行（经典面试题）
cut -d: -f7 /etc/passwd | sort | uniq -c | sort -rn
# 解读：cut 取第7列 shell -> sort 排序让相同值相邻 -> uniq -c 计数
#      -> sort -rn 按次数倒序。四连招=分组计数排行榜

# 案例 2：提取网卡 IP（cut 字符位法）
ip addr show ens33 | grep 'inet ' | tr -s ' ' | cut -d' ' -f3 | cut -d/ -f1
# tr -s ' ' 把连续空格压成一个，方便 cut 切列

# 案例 3：两个文件并排对照
paste -d'|' user.txt pass.txt       # 第1行对第1行，出报表式两列

# 案例 4：大小写统一（日志规范化）
echo 'Error: Not Found' | tr 'A-Z' 'a-z'
```

- uniq 的隐藏规则：只合并“相邻”重复行，所以永远先 sort 再 uniq——榜单四连 sort | uniq -c | sort -rn | head 是三剑客之外最该背熟的组合。

## 八、实战篇：find 进阶批量管理案例（-exec/-ok/-mtime）

```bash
# 案例 1：30 天未访问的大日志归档（-mtime +30 与 -amin 区别）
find /var/log -name '*.log' -mtime +30 -size +50M \
     -exec gzip {} \;               # {} 是每个文件的占位符；\; 结束

# 案例 2：-ok 交互版（批量删除前逐个确认，教学/谨慎场景用）
find /tmp -name '*.tmp' -ok rm {} \;    # 每个文件问一次 y/n

# 案例 3：批量改权限（找到目录统一 755）
find /data/www -type d -exec chmod 755 {} \;
find /data/www -type f -name '*.php' -exec chmod 644 {} \;

# 案例 4：复制搜索结果到备份目录
find /etc -name '*.conf' -mtime -1 -exec cp {} /backup/conf/ \;

# 案例 5：按时间清理（mmin 分钟级）
find /var/tmp -mmin +60 -name 'sess_*' -delete    # 清理1小时前的会话文件
```

| 时间参数 | 含义 | 记忆 |
| --- | --- | --- |
| -mtime +7 | 修改时间在 7 天以前 | + 表示超过 |
| -mtime -7 | 7 天以内修改过 | - 表示之内 |
| -mtime 7 | 恰好第 7 天那天 | 不带符号=当天 |
| -mmin +60 | 60 分钟以前 | 分钟级用 mmin |
| -atime / -ctime | 访问时间 / 状态变更时间 | 内容变=mtime，权限变=ctime |

- -exec 批量语法三件套：{} 占位、\; 收尾（分号必须转义）、-type 先限定类型。-exec 每文件起一次进程，文件量大时换 xargs（下一节）性能更好。

## 九、实战篇：xargs 深度用法（多线程与占位符）

```bash
# 基本用法：把左边的输出变成右边的参数
find /tmp -name '*.tmp' | xargs rm -f

# -I 占位符：自定义 {} 放到参数的任意位置
cat host.txt | xargs -I {} scp /etc/hosts {}:/tmp/hosts.bak
# 每行一个主机名，{} 逐一替换成它

# -P 多线程并发：-P 4 表示同时跑 4 个
cat ip.txt | xargs -P 4 -I {} ping -c1 -W1 {} &>/dev/null
# 100 台机器的存活探测，4 路并发比单路快约 4 倍

# -n 3 每次最多拿 3 个参数给命令
echo {1..10} | xargs -n 3 echo "一组:"

# 安全习惯：-r（输入为空就不执行）、-0 配合 find -print0
find . -name '*.log' -print0 | xargs -0 rm -f     # 文件名带空格也不怕
```

| xargs 选项 | 作用 | 典型场景 |
| --- | --- | --- |
| -I {} | 占位符自由摆放 | scp/rssh 目标位置不固定时 |
| -P N | N 路并发 | 批量探测、批量下载提速 |
| -n N | 每次传 N 个参数 | 分批处理控制单批规模 |
| -0 | 以空字符分隔 | 配合 find -print0 处理怪文件名 |
| -r | 空输入不执行 | 防止空列表误跑命令 |

- -exec 与 xargs 的选择题：文件少、要精确逐个控制用 -exec；文件量大、追求速度、需要并发用 xargs（尤其 -P）。两者都能干，性能差距可能到十倍。

## 十、对比篇：压缩三剑客与 tar 打包字典（异地备份案例）

| 压缩工具 | 压缩率 | 速度 | 典型用途 | 用法 |
| --- | --- | --- | --- | --- |
| gzip | 低（约1/3） | 最快 | 日志轮转、常规备份 | gzip f / gunzip f.gz |
| bzip2 | 中 | 中 | 追求小一点的空间 | bzip2 f / bunzip2 f.bz2 |
| xz | 最高（约1/10） | 最慢 | 长期归档、镜像分发 | xz f / unxz f.xz |

```bash
# 三个工具的验证实验（肉眼对比大小与耗时）
cp /var/log/messages test.log
gzip -k test.log;  ls -lh test.log.gz    # -k 保留原文件
bzip2 -k test.log; ls -lh test.log.bz2
xz -k test.log;    ls -lh test.log.xz
# 结论：xz 最小最慢，gzip 最大最快——按“存多久、省多少”选型
```

| tar 关键选项 | 含义 | 记忆 |
| --- | --- | --- |
| c / x | 创建 / 解开包 | c 开 x 收 |
| v / f | 显示过程 / 指定文件名 | f 必须紧跟文件名 |
| z / j / J | 调 gzip / bzip2 / xz | 解包时同样加上 |
| -C 目录 | 解到指定目录 | 默认解到当前目录 |
| t | 只看包内容不解开 | 解包前先 t 一遍防覆盖 |

```bash
# 异地备份完整案例：打包+压缩+校验+推送一条龙
#!/bin/bash
D=$(date +%Y%m%d)
tar czf /backup/etc-$D.tar.gz /etc 2>/dev/null    # c创建 z=gzip f指定名
md5sum /backup/etc-$D.tar.gz > /backup/etc-$D.md5  # 生成校验文件
rsync -az /backup/etc-$D.tar.gz root@192.168.7.51:/remote_backup/
rsync -az /backup/etc-$D.md5  root@192.168.7.51:/remote_backup/
# 备份机上验证：md5sum -c etc-$D.md5 输出 OK 才算备份成功
find /backup -name 'etc-*.tar.gz' -mtime +7 -delete   # 本地只留7天
```

- 备份三铁律：本地一份 + 异地一份 + 定期演练恢复。没做过恢复演练的备份不叫备份，叫自我安慰。

## 十一、面试篇：函数与文本工具高频面试题

| 面试题 | 参考答案要点 |
| --- | --- |
| 函数如何返回结果？ | return 传 0~255 的退出码判成败；echo 输出结果用 $(函数名) 接收 |
| local 有什么用？ | 把变量限制在函数作用域内，防止覆盖全局同名变量引发隐蔽 bug |
| -exec 与 xargs 的区别？ | -exec 每文件一次进程；xargs 打包批量、支持 -P 并发，大文件量性能更好 |
| sort 和 uniq 为什么总是连用？ | uniq 只合并相邻重复，必须先 sort 让相同值相邻才能正确去重计数 |
| gzip/bzip2/xz 怎么选？ | gzip 快压缩率低，xz 压缩率高慢；日志轮转用 gzip，长期归档用 xz |
| 如何安全地 find -delete？ | 先不带 -delete 跑一遍看清单，确认后再加；或先 -ok 交互确认 |
| tar czf 三个字母什么意思？ | c 创建包、z 调用 gzip 压缩、f 指定包文件名，解包用 xzf |

## 十二、实战篇：日志轮转与定时清理（logrotate+find+压缩）

日志无限增长终将撑爆磁盘，防线有两层：第一层用系统自带的 logrotate 定时轮转切割；第二层用 find+gzip 做兜底清理，专治突增的超大日志。

```bash
# 第一层：logrotate 轮转配置（/etc/logrotate.d/ 下新建）
vim /etc/logrotate.d/myapp
/var/log/myapp/*.log {
    daily                # 每天切一次
    rotate 7             # 保留 7 份旧的
    compress             # 旧日志 gzip 压缩
    missingok            # 日志不存在也不报错
    notifempty           # 空文件不轮转
    postrotate
        systemctl reload nginx >/dev/null 2>&1 || true
    endscript            # 切完后 reload，让服务写新文件
}
logrotate -d /etc/logrotate.d/myapp   # -d 演练：只打印计划不真执行

# 第二层：find 兜底清理（cron 每周跑）
find /var/log/myapp -name '*.log' -size +500M -exec gzip {} \;
find /var/log/myapp -name '*.log.gz' -mtime +30 -delete
```

| 策略 | 适用场景 |
| --- | --- |
| daily + rotate 7 + compress | 常规应用日志的标准配置 |
| -size +500M 先压缩 | 突增型大日志的急救处理 |
| -mtime +30 -delete | 过期归档的定期清理 |
| logrotate -d 演练 | 任何新配置上线前的第一步 |

- 验证轮转是否生效：ls /var/log/myapp/ 应看到 access.log-20261028.gz 这类带日期的压缩文件。顺序口诀：先演练（-d）、再观察、最后放开自动执行。

## 十三、实战篇：批量分发与远程执行（免密+rsync+函数）

```bash
# 第一步：配置 ssh 免密（三命令走天下）
ssh-keygen -t rsa -N '' -f ~/.ssh/id_rsa    # 生成密钥对（-N 空密码）
ssh-copy-id root@192.168.7.51            # 把公钥推到目标机
ssh root@192.168.7.51 hostname           # 不问密码 = 免密成功

# 第二步：批量执行与分发（函数 + 数组，5 行迷你 Ansible）
#!/bin/bash
hosts=(129 130 131)
run() { for h in ${hosts[@]}; do ssh root@192.168.7.$h "$1"; done; }
put() { for h in ${hosts[@]}; do rsync -az "$1" root@192.168.7.$h:"$2"; done; }

run "df -P / | tail -1"                     # 批量查磁盘
put /usr/local/bin/sys_check.sh /usr/local/bin/   # 批量发巡检脚本
```

| 工具对比 | 特点 | 适用 |
| --- | --- | --- |
| scp | 简单粗暴，每次全量拷 | 小文件、一次性传输 |
| rsync -az | 增量同步 + 保留属性 + 传输压缩 | 定时备份、大目录同步首选 |
| rsync --delete | 让目标与源完全一致 | 做目录镜像，慎用（会删多余文件） |

- 免密 + 这两个函数 = 三台机器的“手工集群”最小形态，第 19 课的巡检脚本就是靠 put 一键铺到全部机器。机器规模上百后再升级到第 24 课的 Ansible 批量管理。

## 十四、综合篇：一键初始化脚本（函数+条件+日志全套串联）

```bash
#!/bin/bash
# init_host.sh —— 新机器一键初始化：装包/时间同步/句柄数
set -e                                    # 一错即停
LOG=/var/tmp/init_$(date +%F).log
log() { echo "[$(date '+%F %T')] $1" | tee -a $LOG; }   # 屏幕+日志双写

check_ok() {                              # 通用断言函数
    if [ $? -eq 0 ]; then log "OK: $1"
    else log "FAIL: $1"; exit 1; fi
}

log "== 1. 基础软件包 =="
dnf install -y vim wget curl tar lrzsz &>> $LOG
check_ok "安装基础包"

log "== 2. 时间同步 =="
systemctl enable --now chronyd &>> $LOG
chronyc sources &>> $LOG
check_ok "时间同步"

log "== 3. 文件句柄数 =="
echo '* soft nofile 65535' > /etc/security/limits.d/nofile.conf
check_ok "句柄数调整"

log "初始化完成，日志见 $LOG"
```

| 设计点 | 说明 |
| --- | --- |
| set -e + check_ok | 关键步骤失败立即终止，不带病继续跑 |
| tee -a 双写 | 屏幕实时可见 + 日志留档审计 |
| &>> $LOG | 标准输出与错误输出全部追加进日志 |
| 分步编号 | 日志里一眼定位死在第几步 |

- 这个脚本把第 17~19 课串成了一件事：变量与命令替换、函数与 return、if 判断、重定向与日志。新员工入职第一周写的第一个生产脚本，基本就是这个模式——分步、留痕、可失败。

## 十五、上机篇：函数与文本工具自测实验单

```bash
# 实验 1（函数）：写 log() 带时间戳记日志，调用两次验证文件内容
log() { echo "[$(date '+%F %T')] $1" >> /tmp/lab.log; }
log 实验1开始; log 实验1结束; cat /tmp/lab.log

# 实验 2（数组+for）：批量 ping 三个地址并统计
hosts=(223.5.5.5 114.114.114.114 192.0.2.1)
for h in ${hosts[@]}; do ping -c1 -W1 $h &>/dev/null && echo $h 通 || echo $h 不通; done

# 实验 3（find）：统计 /var/log 下 7 天前 log 文件的总大小
find /var/log -name '*.log' -mtime +7 -exec du -ch {} + | tail -1

# 实验 4（xargs 并发）：4 路并发探测一个网段
seq 1 254 | xargs -P 4 -I {} ping -c1 -W1 192.168.7.{} &>/dev/null

# 实验 5（打包+校验）：打包 /etc 并 md5 校验
tar czf /tmp/etc-lab.tar.gz /etc && md5sum /tmp/etc-lab.tar.gz
md5sum -c <(md5sum /tmp/etc-lab.tar.gz)   # 输出 OK 即校验通过
```

| 实验 | 验收标准 |
| --- | --- |
| 实验 1 | /tmp/lab.log 两行，时间戳相差可见 |
| 实验 2 | 三个地址判定结果与实际网络一致 |
| 实验 3 | 输出形如 12M total 的合计行 |
| 实验 4 | time 计时明显快于串行逐个 ping |
| 实验 5 | md5sum -c 显示 OK |

- 实验 3 里 -exec du -ch {} + 的 + 号表示“把文件攒一批一次执行”，比 \; 快；实验 5 的 <(命令) 是进程替换，把命令输出临时当文件用——两个小技巧都是面试加分项。

## 十六、排错篇：函数与备份脚本报错速查表

| 报错/现象 | 原因 | 解决 |
| --- | --- | --- |
| command not found 调用函数 | 函数定义写在调用之后 | 定义永远放脚本前部或统一放库文件 |
| 函数内 $1 是空的 | 误读了脚本的位置参数 | 调用时函数名后跟参数：myfunc 值 |
| return: numeric argument required | return 了 256 以上的数 | return 只传 0~255，大结果走 echo |
| 变量在函数外丢了 | 函数内用了 local | 需要全局可见就去掉 local |
| 备份文件 0 字节 | mysqldump 报错但 2>/dev/null 吞了 | 先去掉重定向看真实报错，判 $? 再压缩 |
| gzip: No such file | dump 失败后仍执行了压缩 | if [ $? -eq 0 ] 分支控制 |
| cron 没跑备份 | cron 环境变量与登录 shell 不同 | 脚本内用绝对路径；cron 日志查执行痕迹 |
| find -delete 误删 | 没先看匹配清单 | 先裸跑 find 确认列表，再 -delete |

```bash
# 备份脚本加固模板：任何一步失败都留痕
if ! mysqldump -uroot -p'Jfedu@123' --single-transaction \
     --all-databases > $BAK/all-$D.sql 2>> $BAK/err.log; then
    echo "[$(date '+%F %T')] dump 失败，详见 err.log" >> $BAK/backup.log
    exit 1                 # 失败就退出，不做后续压缩与清理
fi
```

- 函数类报错九成源于“作用域”误会：$1 是谁的、变量是不是 local、return 和 echo 走哪条路。写函数前在纸上画清“输入→处理→输出（echo）→成败（return）”四格，基本不会错。

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 函数 | 先定义后调用；结果 echo 传、成败 return 传 |
| 数组 | hosts=(a b c)；${h[@]} 全量 ${#h[@]} 个数 |
| find | 先裸跑后删除；-mtime -size -name 三板斧 |
| 备份脚本 | dump → $? 判断 → gzip → 留7天 → 挂 cron |

口诀：函数打包重利用，echo 结果 return 评；find 先看后动手，备份五步 dump 判压留删；cron 五段定时跑，手动先测再挂表。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
