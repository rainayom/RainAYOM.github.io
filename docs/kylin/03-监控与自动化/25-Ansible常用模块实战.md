---
tags:
  - kylin
  - v10
  - jf2152
---

# 第25课 Ansible常用模块实战

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 文件 → 软件与服务 → 用户与任务 → 执行与同步（第 25 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件6《Ansible企业生产环境实战》

## 一、文件类：copy / file / lineinfile

```bash
# copy：分发文件（src 本地 -> dest 远端）
ansible webs -m copy -a 'src=/tmp/motd dest=/etc/motd backup=yes'
# backup=yes 覆盖前先备份远端旧文件——生产必加

# file：管属性/建删目录软链
ansible webs -m file -a 'path=/data/www state=directory owner=nginx mode=755'
# state: directory 目录 / touch 空文件 / absent 删除 / link 软链

# lineinfile：精准改一行（改配置文件首选，幂等）
ansible webs -m lineinfile -a "path=/etc/ssh/sshd_config \
        regexp='^#?Port ' line='Port 22222'"
# regexp 匹配到的行会被替换成 line；没匹配到就追加——反复执行也只会有一行
```

## 二、软件与服务：dnf / service

```bash
# dnf：装/卸/确保存在（state 决定动作）
ansible webs -m dnf -a 'name=httpd state=present' -b       # present=装上
ansible webs -m dnf -a 'name=httpd state=absent' -b        # absent=卸载
ansible webs -m dnf -a 'name="@Development Tools" state=present' -b  # 包组

# service：起停自启
ansible webs -m service -a 'name=nginx state=started enabled=yes' -b
# state: started(确保开着) stopped restarted reloaded; enabled=开机自启
```

- state 用 started 而不是 start：started 是“确保状态”（本来开着就跳过），幂等的关键写法。

## 三、用户与任务：user / group / cron

```bash
# user：建用户（等价 useradd -m -s）
ansible webs -m user -a 'name=devops state=present shell=/bin/bash' -b
# 改密码（密码要哈希，明文会被当成哈希串）：
ansible webs -m user -a 'name=devops password={{ "Jfedu@123" | password_hash("sha512") }}' -b

# cron：定时任务（幂等，按 name 识别不会重复加）
ansible webs -m cron -a 'name="backup" minute=30 hour=23 job="/usr/local/bin/mysql_backup.sh"'
```

## 四、执行与同步：shell / script / synchronize

```bash
# script：把本地脚本传过去执行（执行完即删，不留文件）
ansible webs -m script -a /usr/local/bin/check_disk.sh

# synchronize：批量 rsync（大目录同步比 copy 快得多）
ansible webs -m synchronize -a 'src=/data/release/ dest=/data/www/' 
```

## 五、使用篇：模块速查表（贴工位）

| 场景 | 模块 | 关键 state/参数 |
| --- | --- | --- |
| 发配置文件 | copy | backup=yes 校验 before |
| 改配置某行 | lineinfile | regexp + line |
| 建删目录文件 | file | directory/touch/absent/link |
| 装卸软件 | dnf | present/absent/latest |
| 服务管理 | service | started/stopped/enabled |
| 定时任务 | cron | name 唯一识别 |
| 本地脚本批量跑 | script | 执行完即删 |

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| copy 报 dest is a directory | dest 只写了目录且 src 是目录递归 | 目录拷贝 src/ 加斜杠语义确认 |
| lineinfile 加了多行 | regexp 没匹配到旧行 | regexp 写准；先 grep 验证能匹配 |
| dnf 卡住 | 被控端 yum 锁被占 | 远端 rm -f /var/lib/rpm/.rpm.lock 后重试 |
| cron 没执行 | 用了 start 而非 started/没 enabled | service 模块 enabled=yes |

## 进阶篇：get_url / unarchive / wait_for / 一键部署实例

### 下载与解压类模块（离线部署三件套）

```bash
# get_url：下载文件（比 shell 里 wget 更有幂等性）
ansible webs -m get_url -a 'url=http://192.168.7.50/soft/app.tar.gz dest=/tmp/app.tar.gz'

# unarchive：解压（src 在控制机时无需被控端装 tar）
ansible webs -m unarchive -a 'src=/tmp/app.tar.gz dest=/opt/ remote_src=no'
# remote_src=yes 表示压缩包已在被控端

# wait_for：等待条件成立再继续（发布编排必备）
ansible webs -m wait_for -a 'port=8080 timeout=60'    # 等服务起来再验证
```

### 实战：一条命令批量部署应用（四步串起来）

```bash
ansible webs -m get_url   -a 'url=http://128/soft/app.tar.gz dest=/tmp/a.tgz'
ansible webs -m unarchive -a 'src=/tmp/a.tgz dest=/opt/remote_src=no'
ansible webs -m file      -a 'src=/opt/app-2.1 dest=/opt/app state=link'
ansible webs -m service   -a 'name=app state=restarted' -b
ansible webs -m wait_for  -a 'port=8080 timeout=60'
# 这五行就是“灰度发布脚本”的雏形——第 26 课把它们写进 Playbook 更优雅
```

| 再补两个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| copy 慢/大文件传输失败 | copy 走 base64 编码 | 大文件用 synchronize 模块 |
| unarchive 报缺少 tar | remote_src=yes 时被控端没 tar | dnf install tar 或 remote_src=no |

## 七、模块分类地图：六大类先立框架

Ansible 模块有几千个，硬背必死。先记住六大类，用到哪类再查哪类——ansible-doc 是字典不是课文。类比超市分区：生鲜/日用品/家电各归各的货架，买东西按区找，不用背全部商品。

| 类别 | 代表模块 | 一句话职责 |
| --- | --- | --- |
| 文件类 | copy / fetch / file / lineinfile / blockinfile / template | 管文件的存在、内容、属性、分发与回收 |
| 命令执行类 | command / shell / script / raw | 在被控端执行命令或脚本 |
| 软件包类 | dnf / yum / apt / pip / get_url / unarchive | 装卸软件、下载解压 |
| 服务类 | service / systemd | 起停、重载、开机自启 |
| 用户权限类 | user / group / authorized_key | 账号、用户组、免密公钥 |
| 任务调度类 | cron / wait_for / async_status | 定时、延时、等待条件成立 |

- 分类记忆法：问自己三个问题——动的是文件？装的软件？管的服务/账号？三问定位到类别，再 ansible-doc 查参数，永远不用凭记忆硬敲。

## 八、copy / fetch / template 三兄弟对比

三者都管「文件搬运」，方向和加工方式不同：copy 是「从管理机发出去」，fetch 是「从被控端抓回来」，template 是「copy 的加强版」——发送前先用 Jinja2 渲染变量。类比：copy=寄标准快递，fetch=收退货，template=按收件人定制包装。

| 模块 | 方向 | 是否渲染变量 | 典型用途 |
| --- | --- | --- | --- |
| copy | 管理机 → 被控端 | src 文件原样；content 串可渲染 | 发配置、发证书、发脚本 |
| fetch | 被控端 → 管理机 | 不渲染 | 回收日志、抓配置备份 |
| template | 管理机 → 被控端 | 先渲染 *.j2 再发送 | 按主机生成差异化配置 |

```bash
# copy：带备份分发（backup=yes 生成带时间戳的旧文件副本）
ansible webs -m copy -a 'src=./nginx.conf dest=/etc/nginx/nginx.conf backup=yes' -b

# copy 用 content 直接写字符串（不经过本地文件）
ansible webs -m copy -a 'content="deny all\n" dest=/etc/nginx/deny.conf' -b

# fetch：抓回被控端的 hosts 文件（自动按主机建目录存放）
ansible webs -m fetch -a 'src=/etc/hosts dest=/tmp/backup/ flat=no'

# template：渲染变量后分发（变量体系第 26 课详解）
ansible webs -m template -a 'src=./motd.j2 dest=/etc/motd'
```

- fetch 的 dest 目录会按「目标主机/源路径」分目录存放，天然去重不覆盖——批量备份配置用它比 shell+scp 干净得多。

## 九、file 模块与 state 状态机思想

file 模块的精髓是一个词：state（目标状态）。你不描述「怎么做」，只描述「世界应该长什么样」，Ansible 负责把现实扳到目标状态——这就是声明式/状态机思想。类比点外卖：你说「要一份微辣牛杂」（目标状态），不用教厨师先烧油再下牛杂。

| state 取值 | 目标状态 | 不存在时会怎样 |
| --- | --- | --- |
| directory | 目录存在 | 自动创建（含父目录） |
| touch | 文件存在 | 自动创建空文件 |
| link | 软链接存在 | 链接指向 src 指定的目标 |
| hard | 硬链接存在 | 同上（不能跨文件系统） |
| absent | 不存在 | 存在则删除（文件目录通吃） |
| file（默认） | 已存在的文件仅调整属性 | 不会创建新文件 |

```bash
# 建目录+设属主权限（一条管齐）
ansible webs -m file -a 'path=/data/www state=directory owner=nginx group=nginx mode=0755' -b
#   mode=0755 带前导 0 写八进制，防止被当成十进制

# 递归改属性：recurse=yes 连子文件子目录一起改
ansible webs -m file -a 'path=/data/www state=directory owner=nginx recurse=yes' -b

# 删除：目录带文件一并清掉（危险操作，先确认 path 再回车）
ansible webs -m file -a 'path=/tmp/old_release state=absent'
```

- 状态机思想自检法：把你的命令重复执行第二遍，如果第二遍显示绿色 ok（而不是黄色 changed），写法就是声明式的；显示 changed 说明它在「做动作」而不是「保状态」。

## 十、lineinfile vs blockinfile：精确改配置

改配置文件两大纪律：① 不用 shell 跑 sed 替代（不幂等、转义地狱、无法预检）；② 单行用 lineinfile，整段用 blockinfile。类比：lineinfile 是「改身份证上的一个字段」，blockinfile 是「在文件里贴一张有头有尾的便利贴」。

| 模块 | 操作单位 | 幂等机制 | 典型场景 |
| --- | --- | --- | --- |
| lineinfile | 单行 | regexp 匹配行后替换，匹配不到则追加 | 改端口、改开关、加一行解析 |
| blockinfile | 多行块 | 按 marker 标记识别自己管理的块 | 追加 sysctl 参数段、SSH 配置段 |

```bash
# lineinfile：regexp 匹配到的行被替换成 line；没匹配到就在文件尾追加
ansible webs -m lineinfile -a "path=/etc/ssh/sshd_config regexp='^#?Port ' line='Port 22222'" -b

# lineinfile 删除匹配行：state=absent
ansible webs -m lineinfile -a "path=/etc/hosts regexp='.*old\.jfedu\.com' state=absent"

# blockinfile：带标记块，反复执行只维护这一块
ansible webs -m blockinfile -a "path=/etc/sysctl.conf block='net.ipv4.tcp_tw_reuse = 1\nnet.core.somaxconn = 65535' marker='# {mark} ANSIBLE MANAGED'" -b

# 验证（改完必做）：
ansible webs -m shell -a 'grep -E "Port|tcp_tw_reuse" /etc/ssh/sshd_config /etc/sysctl.conf' -b
```

- marker 里的 {mark} 占位符会被替换成 BEGIN/END：块内容更新时整块替换，块删除时连标记一起清干净——这是它比 sed 高级的地方。

## 十一、command vs shell vs script：安全与取舍

三个执行类模块的差异在于「在哪儿、以什么方式执行」：command/shell 都在被控端跑命令，区别是 shell 走 /bin/sh 解析（支持管道、重定向、变量），command 直接 exec 不经 shell；script 则把你管理机上的脚本整包传过去跑完就删。安全等级：command > shell > script（自由度越高，翻车面越大）。

| 模块 | 解析方式 | 支持管道/变量 | 适用场景 |
| --- | --- | --- | --- |
| command | 直接 exec，不走 shell | 否 | 默认首选，最安全 |
| shell | /bin/sh 解析整条命令 | 是 | 需要管道、重定向、$变量时 |
| script | 传本地脚本到被控端执行 | 脚本内部自由 | 多行复杂逻辑、现成运维脚本群发 |

```bash
# command：能干就干它（参数化、无注入面）
ansible webs -m command -a 'uptime'

# shell：有管道才升级到它
ansible webs -m shell -a 'dmesg | tail -5'

# script：本地写好的巡检脚本直接群发执行（远端不留文件）
ansible webs -m script -a /usr/local/bin/daily_audit.sh

# 反面教材：shell 里嵌变量+引号套引号，转义出错极难排查
# 更稳的做法：复杂逻辑写成脚本文件进版本库，用 script 模块群发
```

- 经验法则：一行命令用 command/shell；超过三行的逻辑写成脚本文件进 Git，再用 script 模块分发——可审计、可回滚、可复用。

## 十二、service / systemd 与包管理模块字典

```bash
# service：通用服务管理（自动适配 sysvinit/systemd）
ansible webs -m service -a 'name=nginx state=started enabled=yes' -b
#   state: started/stopped/restarted/reloaded
#   enabled: 开机自启（等价 systemctl enable）

# systemd：明确 systemd 环境可用它，多一个 daemon_reload
ansible webs -m systemd -a 'name=app state=restarted daemon_reload=yes' -b
#   自己写了新 unit 文件后必须 daemon_reload=yes，否则 systemd 感知不到
```

| 包管理模块 | 适用系统 | 关键字段 |
| --- | --- | --- |
| dnf | RHEL8+/麒麟 V10/麒麟 V108+ | name / state: present,absent,latest / enablerepo |
| yum | 麒麟 V107 及旧系统 | 同 dnf |
| apt | Debian/Ubuntu | name / state / update_cache=yes |
| pip | Python 包（全平台） | name / state / virtualenv |

- state=present 是「装上就行」，state=latest 是「每次都升到最新」——latest 执行完经常显示 changed，还可能带来不兼容升级，生产多用 present 锁定版本。

## 十三、高频场景命令 20 例（带注释与回显解读）

```bash
# ① 探活：129 | SUCCESS => {"ping":"pong"}，红了先查 SSH
ansible webs -m ping
# ② 批量看内核版本（升级前摸底）
ansible webs -m shell -a 'uname -r'
# ③ 找出磁盘使用率超 80% 的挂载点
ansible webs -m shell -a "df -h | awk '$5+0 > 80'"
# ④ 查看时间同步源（chrony 已配时）
ansible webs -m shell -a 'chronyc sources | head -3' -b
# ⑤ 分发新的 hosts 解析（backup=yes 自动留旧文件）
ansible webs -m copy -a 'src=./hosts dest=/etc/hosts backup=yes' -b
# ⑥ 改 SSH 端口并验证
ansible webs -m lineinfile -a "path=/etc/ssh/sshd_config regexp='^#?Port ' line='Port 22222'" -b
ansible webs -m shell -a 'ss -tlnp | grep sshd' -b
```

```bash
# ⑦ 批量建应用运行用户（不可登录、无家目录）
ansible webs -m user -a 'name=app shell=/sbin/nologin create_home=no' -b
# ⑧ 给运维账号发公钥（免密登录一步到位）
ansible webs -m authorized_key -a 'user=ops key={{ lookup(\"file\", \"~/.ssh/id_rsa.pub\") }}' -b
# ⑨ 批量装并启用 nginx
ansible webs -m dnf     -a 'name=nginx state=present' -b
ansible webs -m service -a 'name=nginx state=started enabled=yes' -b
# ⑩ 批量打安全补丁（security=yes 只挑安全更新）
ansible webs -m dnf -a 'name=* state=latest security=yes' -b
# ⑪ 批量追加定时任务（按 name 幂等，不会重复加）
ansible webs -m cron -a 'name=ntpsync minute=\"*/5\" job=\"/usr/sbin/ntpdate 192.168.7.50 >/dev/null\"'
# ⑫ 抓回所有机器的 crontab 做备份
ansible webs -m fetch -a 'src=/var/spool/cron/root dest=/tmp/cron_bak/' -b
```

```bash
# ⑬ 解压发布包到指定目录
ansible webs -m unarchive -a 'src=/tmp/app.tgz dest=/opt/app/'
# ⑭ 建多级目录并上权限
ansible webs -m file -a 'path=/data/app/logs state=directory owner=app' -b
# ⑮ 等待服务端口就绪再执行后续动作
ansible webs -m wait_for -a 'port=8080 timeout=60'
# ⑯ 批量重启并确认进程数
ansible webs -m service -a 'name=app state=restarted' -b
ansible webs -m shell -a 'pgrep -c app'
# ⑰ 批量改文件属主（递归）
ansible webs -m file -a 'path=/data/app owner=app group=app recurse=yes' -b
# ⑱ 删掉危险配置行
ansible webs -m lineinfile -a "path=/etc/ssh/sshd_config regexp='^PermitRootLogin yes' state=absent" -b
# ⑲ 一键采集所有机器的网卡信息
ansible webs -m setup -a 'filter=ansible_default_ipv4'
# ⑳ 批量挂载 NFS（fstab+立即挂载）
ansible webs -m mount -a 'src=192.168.7.60:/data/nfs path=/webdata fstype=nfs opts=vers=4 state=mounted' -b
```

| 回显三色含义 | 样子 | 处理 |
| --- | --- | --- |
| 绿色 ok | 目标状态已满足，没做任何事 | 正常，幂等的证明 |
| 黄色 changed | 本次真的修改了被控端 | 确认它符合预期 |
| 红色 failed | 执行失败，该主机后续任务中断 | 按报错信息逐条排查 |

## 十四、高频面试题（本课范围）

| 问题 | 答题要点 |
| --- | --- |
| copy 和 template 区别？ | template 先用 Jinja2 渲染变量再发，copy 原样分发 |
| lineinfile 比 sed 好在哪？ | 幂等、regexp 精确匹配、无 shell 转义问题、可纳入剧本预检 |
| command 和 shell 怎么选？ | 无管道用 command 更安全；需要管道/变量才用 shell |
| state=started 和 start 的区别？ | started 是声明目标状态（已开则跳过）幂等；start 是动作每次都执行 |
| 大文件分发用什么模块？ | synchronize（rsync 增量）；copy 走 base64 慢且耗内存 |
| fetch 的典型用途？ | 批量回收日志/配置到管理机，自动按主机分目录 |

## 十五、综合演练：10 台新机器一键标准化

把本课模块串成一条「新机器初始化流水线」：装包→建组→建用户→建目录→发配置→起服务→验证。单条 Ad-Hoc 各管一步，第 26 课再把它们写进 Playbook 更优雅。

```bash
# 目标机器组 webs（10 台），逐条执行：
ansible webs -m ping                                           # ① 先探活
ansible webs -m dnf     -a 'name=nginx,htop state=present' -b   # ② 逗号分隔批量装包
ansible webs -m group   -a 'name=app state=present' -b          # ③ 先建组
ansible webs -m user    -a 'name=app group=app shell=/sbin/nologin create_home=no' -b  # ④ 再建用户
ansible webs -m file    -a 'path=/data/www state=directory owner=app group=app mode=0755' -b  # ⑤ 建目录上权限
ansible webs -m copy    -a 'src=./nginx.conf dest=/etc/nginx/nginx.conf backup=yes' -b         # ⑥ 发配置
ansible webs -m service -a 'name=nginx state=started enabled=yes' -b                           # ⑦ 起服务
ansible webs -m wait_for -a 'port=8080 timeout=30'                                              # ⑧ 等端口就绪
ansible webs -m cron    -a 'name=logclean hour=1 job="/usr/bin/find /data/logs -mtime +7 -delete"'    # ⑨ 日志清理定时任务
ansible webs -m shell   -a 'curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8080'       # ⑩ 最终验证：200 才算成
```

| 步骤要点 | 为什么这么写 |
| --- | --- |
| 先建组再建用户 | user 模块的 group 参数要求组已存在 |
| copy 带 backup=yes | 覆盖旧配置可回滚 |
| service 用 started+enabled | 当下在跑 + 开机自启，一次管全 |
| wait_for 收尾验证 | 端口通才算部署成功，剧本自证完成 |

- 10 条命令打完，10 台机器全部就绪且可重复执行——第二遍再跑全部绿色 ok，这就是模块化+幂等的力量。

## 十六、模块报错信息速查表

模块报错关键字集中在参数、权限、路径三类。见到报错先对表定位，再用 ansible-doc 核对参数名——报错信息本身英文不多，值得逐条记熟。

| 报错关键字 | 含义 | 处理 |
| --- | --- | --- |
| dest is required | 少写目标路径参数 | 补 dest（copy/fetch）或 path（file） |
| Unsupported parameters | 参数名拼错或不属于该模块 | ansible-doc 模块名 核对参数拼写 |
| Failed to find required executable | 被控端缺对应命令 | 先 dnf 安装依赖软件再执行 |
| Permission denied | 非 root 改系统文件 | 加 -b（become）提权 |
| Could not find or access | 管理机上 src 路径不存在 | 相对路径相对于当前目录，用绝对路径最稳 |
| Timeout / Connection timed out | 网络或 SSH 链路卡住 | 先 ssh 手工验证，查防火墙与安全组 |

- 定位习惯：先看报错发生在「哪台主机、哪个模块」，再判断是「连接问题」「权限问题」还是「参数问题」，三选一命中率九成。

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 模块用法 | ansible-doc 模块名 看 EXAMPLES 抄 |
| 幂等写法 | started/present/directory 才是“确保状态” |
| 改配置 | lineinfile（一行）/ copy（整文件） |
| 生产习惯 | copy 加 backup=yes |

口诀：copy 分发 lineinfile 改行，file 管属性；dnf 装包 service 守，user 建 cron 定时；state 用 started 才幂等，ansible-doc 是字典。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
