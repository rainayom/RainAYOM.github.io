---
tags:
  - kylin
  - v10
  - jf2152
---

# 第18课 Shell流程控制

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— if 判断 → for/while 循环 → case 菜单 → 综合实战（第 18 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件4《Linux Shell编程实战》

## 一、概念篇：判断式先过关（if 的原料）

| 判断类型 | 写法 | 例子 |
| --- | --- | --- |
| 数值 | -eq 等于 -ne 不等 -gt 大于 -lt 小于 -ge -le | [ $age -ge 18 ] |
| 字符串 | = 相等 != 不等 -z 空串 -n 非空 | [ "$name" = root ] |
| 文件 | -f 普通文件 -d 目录 -e 存在 -r 可读 -w 可写 -x 可执行 | [ -f /etc/hosts ] |
| 逻辑 | -a 与 -o 或 ! 非（或用 && \|\|） | [ -f a ] && echo 有 |

- [ 条件 ] 的空格是新手第一坑：[ 空格 条件 空格 ]，缺了直接报错。变量永远用双引号包住防空值炸语法。

## 二、实战篇：if 单/双/多分支

```bash
#!/bin/bash
# 单分支：磁盘使用率超 80 报警
use=$(df -P / | awk 'NR==2{print $5}' | tr -d %)
if [ $use -ge 80 ]; then
    echo "警告：根分区已用 ${use}%"
fi

# 双/多分支：服务状态三态
state=$(systemctl is-active nginx)
if   [ "$state" = active ];   then echo "nginx 正常"
elif [ "$state" = activating ]; then echo "启动中"
else echo "nginx 挂了，立即处理！"
fi
```

## 三、实战篇：for 与 while 循环

```bash
# for：批量探测 128-130 是否在线（C 语言式与列表式两种）
for ip in 128 129 130; do
    if ping -c1 -W1 192.168.7.$ip &>/dev/null; then
        echo "192.168.7.$ip 在线"
    else
        echo "192.168.7.$ip 不在线"
    fi
done

# while：读文件逐行处理（1..100 累加）
i=1; sum=0
while [ $i -le 100 ]; do
    sum=$[sum+i]; i=$[i+1]
done
echo "1..100 的和：$sum"      # 5050
```

- &>/dev/null 把所有输出扔掉只看“通不通”；-W1 ping 等 1 秒就放弃（默认等太久）。while 适合“不知道循环几次、按条件转”，for 适合“名单遍历”。

## 四、实战篇：case 菜单脚本（生产维护菜单模板）

```bash
#!/bin/bash
cat <<EOF
==== Nginx 管理菜单 ====
1) 启动  2) 停止  3) 重启  4) 状态
EOF
read -p "请选择: " opt
case $opt in
1) systemctl start nginx;;
2) systemctl stop nginx;;
3) systemctl restart nginx;;
4) systemctl status nginx;;
*) echo "无效选择";;
esac
```

- case 语法口诀：case 变量 in 模式) 命令;; … esac 收尾；*) 兜底相当于 default；每个分支双分号 ;; 结束。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| [: missing `]' | 括号两侧缺空格 | [ 空格 条件 空格 ] |
| unary operator expected | 变量为空导致 [ -ge 空 ] | 先判空 [ -z $var ] \|\| 用双引号包住 |
| 死循环刷屏 | while 条件永远为真且忘了改 i | 循环体内必须有 i=$[i+1] 这类推进 |
| 脚本在 Windows 改过就报错 | 行尾是 \r\n（CRLF） | dos2unix 文件名 转换 |

## 进阶篇：[[]] 与 (()) / break-continue / select / until

### 双中括号与双括号：新版判断与算术

```bash
# [[ ]] 双中括号：支持 && || 和通配符，字符串不用愁空格
if [[ $name == root && $uid -eq 0 ]]; then echo 管理员; fi
if [[ $file == *.log ]]; then echo 日志文件; fi      # 通配符匹配

# (( )) 双括号：算术自增自减不用 $ 符号
i=0
while (( i < 3 )); do echo $i; (( i++ )); done
# 对比老写法 [ $i -lt 3 ] / i=$[i+1]，新写法可读性高一截
```

### break 与 continue（循环的刹车和跳过）

for ip in 128 129 130 131; do     ping -c1 -W1 192.168.7.$ip &>/dev/null || continue   # 不在线跳过     ssh 192.168.7.$ip uptime || break                     # ssh 失败终止全部 done

### select 菜单与 until 循环

```bash
# select：自带编号的交互菜单（比 case 菜单更省事）
select svc in nginx mysqld redis quit; do
    case $svc in
    nginx)  systemctl status nginx;;
    mysqld) systemctl status mysqld;;
    redis)  systemctl status redis;;
    quit)   break;;
    *)      echo 无效选择;;
    esac
done

# until：条件为真才停（与 while 反着来）
until ping -c1 -W1 223.5.5.5 &>/dev/null; do echo 等待网络...; sleep 2; done
echo 网络已恢复                            # 开机等网脚本常用
```

## 六、实战篇：if 三分支业务案例——服务健康检查脚本逐行解读

把单/双/多分支串成一个真实业务：写一个“服务健康检查”脚本，判断 nginx 的运行状态、进程数量、端口监听三件事，任何一件不对都给出明确提示。逐行解读：

```bash
#!/bin/bash
# check_nginx.sh —— 服务健康检查（if 多分支模板）
# 第 1 段：用 systemctl 拿到服务状态字符串
state=$(systemctl is-active nginx)      # active / inactive / failed
# 第 2 段：多分支判定，elif 从上到下短路匹配
if   [ "$state" = active ]; then
    # 第 3 段：活着的再进一步查进程数（master+worker 至少 2 个）
    n=$(pgrep -c nginx)
    if [ $n -ge 2 ]; then
        echo "nginx 正常，进程数 $n"
    else
        echo "nginx 异常：状态正常但进程数仅 $n，疑似正在崩溃重启"
    fi
elif [ "$state" = activating ]; then
    echo "nginx 启动中，请稍后再检查"
else
    echo "nginx 已停止（$state），建议立即: systemctl start nginx"
    exit 1                              # 非 0 退出码供上层调用方感知失败
fi
```

| 脚本设计要点 | 为什么这么写 |
| --- | --- |
| 状态用 $( ) 接进变量 | systemctl is-active 的输出就是判定原料 |
| 先判状态再判进程数 | 嵌套 if 表达“活着才有资格查细节” |
| 失败分支 exit 1 | 退出码是脚本间协作的接口，上层靠 $? 感知 |
| 提示语带修复建议 | 告警信息里附动作，值班同学不用现查命令 |

- 把这段脚本接上 Zabbix：用 UserParameter 注册 nginx.health，输出 normal/abnormal，触发器 last(...)=abnormal 即告警——第 16 课的自定义监控四步在这里闭环。

## 七、实战篇：for 五种写法全解

```bash
# 写法一：列表遍历（最常用，名单写死）
for ip in 128 129 130; do echo $ip; done
# 写法二：范围展开 {起..止}，步长用 {1..10..2}
for i in {1..5}; do echo "第 $i 次巡检"; done
# 写法三：遍历命令结果（名单来自系统）
for f in $(ls /var/log/*.log); do echo "处理 $f"; done
# 写法四：C 语言式三段（i 初始; 条件; 步进）
for ((i=1; i<=5; i++)); do echo $i; done
# 写法五：嵌套循环（笛卡尔积：批量 ping 网段）
for last in 128 129 130; do
    for port in 22 80; do
        timeout 1 bash -c "echo > /dev/tcp/192.168.7.$last/$port" \
            && echo "192.168.7.$last:$port 通" || echo "...$port 不通"
    done
done
```

| 写法 | 适用场景 | 注意点 |
| --- | --- | --- |
| 列表式 | 固定名单批量操作 | 名单元素按空格拆分 |
| {1..5} 范围式 | 固定次数重复 | 不支持变量起止，变量场景改 seq |
| 命令结果式 | 名单动态来自系统 | 文件名带空格会拆错，慎用 |
| C 式 (( )) | 需要计数器/步进 | 三段用两个分号隔开 |
| 嵌套 for | 组合批量（IP×端口） | 内层 done 先闭合，别写反 |

- /dev/tcp/是 bash 内置的探测通道，不依赖 ping/nc 就能测端口连通性；timeout 1 限定最多等 1 秒，防止对不通的地址死等。

## 八、实战篇：while 与 until 深度案例

```bash
# while 案例 1：读文件逐行处理（日志/名单分析标配）
# 名单文件 servers.txt 每行一个 IP
while read ip; do
    ping -c1 -W1 $ip &>/dev/null && echo "$ip 在线" || echo "$ip 掉线"
done < servers.txt
# 要点：done < 文件 = 整个循环的 stdin 接到文件上
# 行内有空格要拆字段时：while read ip comment; do ... done < servers.txt

# while 案例 2：条件循环累加
i=1; sum=0
while [ $i -le 100 ]; do
    sum=$[sum+i]; i=$[i+1]      # 循环体内必须推进条件，否则死循环
done
echo "1..100 的和：$sum"        # 5050

# while 死循环：监控系统/守护任务专用（配合 sleep 控制节奏）
while true; do
    use=$(df -P / | awk 'NR==2{print $5}' | tr -d %)
    [ $use -ge 90 ] && echo "$(date '+%T') 磁盘 ${use}%" >> /var/tmp/alert.log
    sleep 60                     # 每分钟检查一次，sleep 必不可少
done

# until：条件成立才停——开机等网络恢复
until ping -c1 -W1 223.5.5.5 &>/dev/null; do echo 等待网络...; sleep 2; done
echo 网络已恢复
```

| 循环选择 | 适合场景 | 案例 |
| --- | --- | --- |
| for | 名单已知、次数确定 | 批量 ping / 批量改文件 |
| while | 次数不定、按条件转 | 读文件逐行 / 死循环监控 |
| until | “等到…为止”语义 | 等服务恢复、等文件出现 |
| while read | 逐行处理大文件 | 日志分析比 awk 更灵活可控 |

- while 读文件的隐藏坑：循环体里如果有 ssh 命令，ssh 会吃掉 stdin 导致只循环一次。修复：ssh -n 或把重定向写到 done 后面。

## 九、实战篇：case 菜单系统完整脚本逐行解读

case 的价值是“一个变量对多个值”时的清爽分支。下面是一个可以直接抄去用的服务管理菜单，逐行拆解：

```bash
#!/bin/bash
# menu.sh —— 服务管理菜单（case 完整模板）
while true; do                          # 外层死循环：执行完回到菜单
    clear                               # 清屏
    cat <<EOF                           # here-doc 打印菜单，$ 仍可解析
================ 服务管理菜单 ================
  1) 查看 nginx 状态     2) 启动 nginx
  3) 停止 nginx          4) 重启 nginx
  q) 退出
============================================
EOF
    read -p "请选择: " opt              # 读用户选择
    case $opt in                        # 对 $opt 做多值匹配
    1) systemctl status nginx --no-pager;;   # --no-pager 防止分页卡住脚本
    2) systemctl start nginx && echo 已启动;;
    3) systemctl stop nginx  && echo 已停止;;
    4) systemctl restart nginx && echo 已重启;;
    q|Q) echo 再见; exit 0;;            # | 表示或，大小写都算退出
    *) echo "无效选择，请重新输入";;    # * 兜底 = default
    esac
    read -p "回车返回菜单..." tmp       # 停顿一拍，让用户看清结果
done
```

| case 语法要素 | 说明 |
| --- | --- |
| case $var in ... esac | esac 就是 case 反写，与 fi 之于 if 同理 |
| 模式) 命令;; | 每个分支以双分号收尾 |
| a\|b) 命令;; | 竖线表达“或”，多值共用一个分支 |
| *) 命令;; | 兜底分支，接收一切未匹配值 |
| [0-9]) 命令;; | 支持通配符模式匹配 |

- 菜单脚本三防：① systemctl status 加 --no-pager 防止卡在分页器；② 每个操作用 && 串联成功提示，失败时自然无提示；③ 循环末尾加“回车继续”，防止结果一闪而过。

## 十、技巧篇：break/continue 进阶、随机数与时间处理

```bash
# break N / continue N：数字 = 跳出几层循环
for u in user1 user2 user3; do
    for f in /tmp/$u/*.log; do
        [ ! -f "$f" ] && continue        # 只跳过本次内层
        grep -q CRITICAL "$f" && break 2 # 严重错误：两层全退出
        echo "检查 $f"
    done
done

# 随机数：$RANDOM 范围 0~32767
echo $RANDOM                     # 原始随机数
echo $[RANDOM%100+1]             # 1~100 的随机数（猜数字游戏核心）

# 时间处理（cron 备份命名全靠它）
date +%F                        # 2026-10-29
date +%Y%m%d_%H%M%S             # 20261029_103015：备份文件名标准格式
date -d '-1 day' +%F            # 昨天
date -d 'next monday' +%F       # 下周一
```

| 技巧 | 一句话说明 |
| --- | --- |
| break N | 跳出 N 层循环，嵌套巡检提前止损 |
| continue N | 跳过外层本次迭代，进入外层下一轮 |
| $RANDOM%范围+1 | 取指定区间随机数的固定套路 |
| date +%Y%m%d_%H%M%S | 文件名带秒级时间戳，永不重名 |
| date -d '-N day' | N 天前日期，删旧日志/旧备份的计算依据 |

- 猜数字游戏骨架：answer=$[RANDOM%100+1]，while true 里 read 猜值，用 -gt/-lt 提示大小、猜中 break——这是把 if/while/随机数串起来的最佳练习题。

## 十一、面试篇：流程控制高频面试题

| 面试题 | 参考答案要点 |
| --- | --- |
| for 和 while 怎么选？ | 名单确定用 for；次数不定按条件转用 while；读文件逐行用 while read |
| case 和 if 的区别？ | case 适合一个变量的多值匹配，结构清爽；if 适合范围/复合条件判断 |
| 如何避免死循环？ | while 条件循环体内必须推进条件变量；死循环监控必须配 sleep 控制频率 |
| break 和 continue 的区别？ | break 终止整个循环；continue 只跳过本次进入下一轮；都可带层数 N |
| 脚本里 $(( )) 和 $[] 区别？ | 功能基本等价，$(( )) 支持更多语法细节且更通用，新代码统一用它 |
| [ ] 里为什么要空格？ | [ 本质是 test 命令，操作数之间必须用空格分隔为独立参数 |
| while read 读文件为什么推荐？ | 行级处理内存占用小、可拆字段、配合重定向不产生子 shell 变量丢失 |

## 十二、综合案例：并发批量主机探测（for+if+函数+后台）

```bash
#!/bin/bash
# ping_scan.sh —— 并发探测 128~135 并统计在线率
probe() {                       # 探测函数：结果分别写入两个文件
    if ping -c1 -W1 192.168.7.$1 &>/dev/null; then
        echo "192.168.7.$1 在线" >> /tmp/ok.txt
    else
        echo "192.168.7.$1 掉线" >> /tmp/down.txt
    fi
}
for last in {128..135}; do
    probe $last &               # & 放后台 => 8 个 ping 同时发
done
wait                            # 等全部后台任务结束再统计
alive=$(wc -l < /tmp/ok.txt 2>/dev/null || echo 0)
dead=$(wc -l < /tmp/down.txt 2>/dev/null || echo 0)
echo "在线 $alive 台，掉线 $dead 台"
rm -f /tmp/ok.txt /tmp/down.txt
```

| 脚本要点 | 为什么这么写 |
| --- | --- |
| 函数封装探测逻辑 | 写一次，循环里反复调用，干净 |
| & 后台并发 | 8 个 ping 同时出去，比串行快数倍 |
| wait 等待 | 不等后台就统计，数字必然不准 |
| 临时文件汇总结果 | 多进程各自写文件再统计，简单可靠 |
| 2>/dev/null \|\| echo 0 | 文件可能不存在（全掉线/全在线），防空报错 |

- 规模扩大到 {1..100} 依旧秒级出结果；再配合 crontab 每小时跑一次、用 diff 对比前后两次 /tmp/down.txt，就是一个极简版“掉线告警系统”——先能用，再谈优雅。

## 十三、综合案例：随机数实战——猜数字游戏与随机密码

```bash
#!/bin/bash
# guess.sh —— 猜数字（while+if 三分支+随机数综合练习）
answer=$[RANDOM%100+1]          # 生成 1~100 的答案
count=0
while true; do
    read -p "猜一个 1~100 的数: " n
    count=$[count+1]            # 每猜一次计数 +1
    if [ $n -eq $answer ]; then
        echo "猜中了！共用了 $count 次"; break   # 中奖退出
    elif [ $n -gt $answer ]; then
        echo "大了"
    else
        echo "小了"
    fi
done
```

```bash
# 随机密码生成（初始化机器、发账号常用）
openssl rand -base64 12                          # 12 字节随机串
tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 16; echo
# /dev/urandom 是系统熵池，tr 过滤出纯字母数字，head -c 取 16 位
```

| 随机数手段 | 特点 | 用途 |
| --- | --- | --- |
| $RANDOM | 0~32767，%N+1 变区间 | 游戏、抽样、简单打散 |
| openssl rand | 密码学级随机性 | 生成密码、token |
| /dev/urandom + tr | 自定义字符集，长度可控 | 批量初始密码 |

- 猜数字这一小段覆盖了 while、if 三分支、read 交互、算术计数、break 五个知识点。把整段默写一遍再跑通，第 18 课的流程控制就算真正过关。

## 十四、进阶篇：here-doc 与 here-string（喂文本的高级姿势）

```bash
# here-doc：多行文本一次喂给命令（常用于生成配置文件）
cat > /tmp/app.conf <<EOF
server {
    listen 8080;
    server_name $HOSTNAME;    # 不带引号的 EOF：$ 变量会被解析
}
EOF

# 带引号的 EOF：内容完全原样，$ 不解析（写模板场景）
cat > /tmp/tpl.txt <<'EOF'
价格：$price，日期：$date
EOF

# here-string：把一个字符串直接当 stdin 喂给命令
grep -c root <<< "root:x:0:0:root:/root:/bin/bash"   # 输出 1
```

| 写法 | 行为 | 典型用途 |
| --- | --- | --- |
| <<EOF | 多行输入，$ 变量解析 | 生成含变量值的配置 |
| <<'EOF' | 多行输入，完全原样 | 输出代码/模板本身 |
| <<<字符串 | 单字符串当 stdin | 给命令喂一次性测试输入 |

- 第 9 节菜单脚本里的 cat <<EOF 就是 here-doc：部署脚本用 here-doc 一次生成整份 Nginx/MySQL 配置，比十几行 echo 干净十倍；模板类内容记得用带引号的 <<'EOF' 防止变量被意外展开。

## 十五、练习篇：流程控制动手题集（附参考答案）

```bash
# 题 1：九九乘法表（嵌套 for + seq + printf 对齐）
for i in {1..9}; do
    for j in $(seq 1 $i); do
        printf "%dx%d=%-3d" $j $i $[i*j]    # %-3d 左对齐占 3 位
    done
    echo                                     # 每行结束换行
done

# 题 2：批量把 /tmp/img 下的 .jpeg 改成 .jpg
for f in /tmp/img/*.jpeg; do
    [ -f "$f" ] || continue                 # 防空：没匹配到就跳过
    mv "$f" "${f%.jpeg}.jpg"               # ${f%.jpeg} 去掉尾部扩展名
done

# 题 3：成绩等级判断（多分支 if/elif）
read -p "输入分数: " score
if   [ $score -ge 90 ]; then echo 优秀
elif [ $score -ge 80 ]; then echo 良好
elif [ $score -ge 60 ]; then echo 及格
else echo 不及格
fi
```

| 题目 | 覆盖知识点 |
| --- | --- |
| 题 1 | 嵌套 for、seq 生成序列、printf 格式化 |
| 题 2 | 通配符遍历、${f%.jpeg} 去尾、continue 防空 |
| 题 3 | if/elif 多分支、数值比较链 |

- 题 2 是企业真实场景的极简版：批量改后缀、批量改名全是“for 遍历 + ${} 加工 + mv”一个套路。动手前先 echo "mv ..." 预览命令，确认无误再去掉 echo 真执行——这是批量改名脚本的保命习惯。

## 十六、排错篇：流程控制报错速查与 bash -x 输出解读

| 报错/现象 | 原因 | 解决 |
| --- | --- | --- |
| unexpected EOF while looking for matching `fi' | if 缺 fi 或大小写写反 | 补配对；esac 同理 |
| syntax error near unexpected token `done' | for/while 缺 do，或多写了 do | do 与 done 成对检查 |
| [: : integer expression expected | 参与数值比较的变量为空或含非数字 | 先判空 [ -n "$v" ]，清洗成纯数字 |
| case 分支全落进 *) | 匹配值与分支模式不一致（空格/引号） | bash -x 看 $opt 实际值 |
| 菜单脚本一闪而过退出 | select/while 里 break 用错层 | break N 跳出正确的层 |
| while read 只循环一次 | 循环体内 ssh 吃掉了 stdin | ssh -n 或重定向放 done 后 |
| 循环永不停止刷屏 | while 条件变量没推进 | 循环体内补 i=$[i+1] 类推进 |

```bash
# bash -x 输出解读示范（+ 开头的是实际执行的命令）
$ bash -x demo.sh
+ read -p 猜一个 1~100 的数: n      # 变量未展开前
+ count=1                           # 赋值直接显示
+ '[' 50 -eq 42 ']'                 # [ 展开后就是这个样子：test 命令
+ echo 大了                         # 走了哪个分支一目了然
# 技巧：把 -x 输出里“展开后的值”与“你心里的预期”逐行对照，
# 第一个不一致的地方就是 bug 所在。
```

- 写循环三步自检：① 条件能推进吗（不死循环）② 变量加引号了吗（不炸语法）③ 循环体里有 sleep/等待吗（不空转打满 CPU）。三问全过再跑，跑的时候先 bash -x。

## 十七、上机篇：流程控制 40 分钟实验单

```bash
# 实验目标：四种流程结构各写一个小成品
# 成品 1（10min）：if——磁盘水位检查 disk.sh（80% 报警）
# 成品 2（10min）：for——批量探测 {128..135} 网段并统计在线数
# 成品 3（10min）：while——猜数字游戏 guess.sh（第 13 节参考实现）
# 成品 4（10min）：case——两选项迷你菜单（查看时间 / 查看磁盘）

# 成品 4 参考骨架：
read -p "1)时间 2)磁盘 请选: " opt
case $opt in
1) date '+%F %T';;
2) df -P / | awk 'NR==2{print $5}';;
*) echo 无效选择;;
esac
```

| 成品 | 验收标准 |
| --- | --- |
| disk.sh | 人为造一个大文件后能输出报警信息 |
| 探测脚本 | 在线/掉线统计与实际一致 |
| guess.sh | 三次以内猜中体验流畅，break 退出正常 |
| 迷你菜单 | 选 1/2 各出正确结果，乱选走兜底 |

- 四个成品全过，就把 if/for/while/case 四大结构用“手”记住了。写每个成品都遵守同一条纪律：先 bash -x 调通，再收工——这个习惯从课堂带到岗位，值日夜班能少熬很多次。

### 附录：流程控制必背默写清单

| 结构 | 最小骨架 | 口诀 |
| --- | --- | --- |
| if 多分支 | if 条件; then … elif … else … fi | if-fi 成对，elif 承上 |
| for 列表式 | for x in a b c; do … done | 名单遍历首选 |
| for C 式 | for ((i=0;i<5;i++)); do … done | 计数器场景 |
| while | while 条件; do … done | 条件真就转，记得推进 |
| until | until 条件; do … done | 等到条件成立为止 |
| case | case $v in 模式) …;; *) …;; esac | 双分号收分支，esac 反写收尾 |
| break/continue | break N / continue N | 跳出 N 层 / 跳过本轮 |
| select | select x in 列表; do … done | 自带编号的交互菜单 |
| while read | while read line; do … done < 文件 | 逐行处理大文件 |

- 默写标准：九种结构各自写出最小骨架并跑通一遍。所有循环的公共纪律——条件要推进、变量加引号、死循环必配 sleep——三句话贴在显示器边上。

```bash
# 收尾口令自测：不运行先猜输出，再运行验证
for i in {1..3}; do echo $i; done          # 1 2 3
i=0; while [ $i -lt 2 ]; do echo $i; ((i++)); done   # 0 1
for x in a b; do for y in 1 2; do echo $x$y; done; done  # a1 a2 b1 b2
case abc in a*) echo A开头;; *) echo 其他;; esac     # A开头
```

## 十八、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 判断式 | [ 两侧空格 ]；数值eq系 字符串= 文件-fd |
| 选循环 | 有名单用 for，按条件用 while，菜单用 case |
| 保命写法 | 变量双引号包，结果重定向 /dev/null |
| 排错 | bash -x 逐行看 |

口诀：括号两侧空格全，eq 系数值字符串等；for 遍名单 while 条件转，case 双分号 esac 收；bash -x 一开，错误现形跑不掉。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
