---
tags:
  - kylin
  - v10
  - jf2152
---

# 第24课 Ansible入门与Ad-Hoc

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 为什么自动化 → 架构原理 → 安装与清单 → Ad-Hoc 实战（第 24 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件6《Ansible企业生产环境实战》

## 一、概念篇：自动化运维工具对比（手工的痛）

| 方式 | 10 台机器装 nginx | 痛点/优点 |
| --- | --- | --- |
| 手工 SSH 逐台 | 重复敲 10 遍 | 累、漏、错，无法回溯 |
| Shell 脚本+for | 一个循环搞定 | 要自己处理免密/报错/幂等 |
| Ansible | 一行命令+模块 | 幂等（执行N遍结果一样）、有记录、可编排 |
| SaltStack | 类似 | 需装 Agent，重；Ansible 无 Agent 更轻 |

- 幂等：同一个操作执行多少遍，结果都一样（已装就不重装）。这是 Ansible 和裸脚本的分水岭。本课用当前稳定版 ansible-core 2.21。

## 二、安装与配置篇

```bash
# 控制节点安装（被控端什么都不用装，只要能 SSH + 有 python）
dnf install -y ansible-core
ansible --version          # 确认版本与配置文件路径

# 主机清单 Inventory（默认 /etc/ansible/hosts）
vim /etc/ansible/hosts
[webs]
192.168.7.51
192.168.7.52
[dbs]
192.168.7.50
[webs:vars]
ansible_user=root          # 组内统一登录用户
```

- 清单支持分组、组变量、通配（web[1:3] 范围写法）。所有操作都通过 -i 清单 找目标机，一个清单管一个环境（生产/测试分开）。

## 三、实战篇：免密与第一条命令

```bash
# 免密（第04课三步）
ssh-keygen -t rsa
ssh-copy-id root@192.168.7.51

# 第一条 Ansible 命令：探活
ansible webs -m ping
# 129 | SUCCESS => {"ping": "pong"}   SUCCESS=通了

# 没配免密的临时方案：-k 用密码（提示输入）
ansible dbs -m ping -k
```

## 四、原理篇：Ad-Hoc 与两大常用模块

- Ad-Hoc = 一条命令临时干活（ ansible 组 -m 模块 -a 参数 ），不用写文件。模块=Ansible 内置的“标准化动作库”。

| 模块 | 作用 | Ad-Hoc 示例 |
| --- | --- | --- |
| ping | 连通性测试 | ansible webs -m ping |
| command | 执行命令（不走 shell，不支持管道） | ansible webs -m command -a 'uptime' |
| shell | 执行命令（支持管道/变量） | ansible webs -m shell -a 'cat /etc/passwd \| wc -l' |
| command vs shell | 有管道/重定向就 shell | 默认模块是 command |

```bash
# 常用参数
ansible webs -m shell -a 'free -h' -u root -b    # -u 登录用户 -b 提权sudo
ansible all -m command -a 'hostname' -i /etc/ansible/hosts --limit 129
# all=全部主机；--limit 只挑其中一台

# 查看文档（记不住参数时）
ansible-doc -l | wc -l        # 模块总数
ansible-doc copy              # 模块说明书（EXAMPLES 必看）
```

## 五、使用篇：Ad-Hoc 日常速查

| 想干嘛 | 一条命令 |
| --- | --- |
| 批量看内存 | ansible webs -m shell -a 'free -h' |
| 批量装包 | ansible webs -m dnf -a 'name=nginx state=present' -b |
| 批量建目录 | ansible webs -m file -a 'path=/data/logs state=directory' |
| 批量分发文件 | ansible webs -m copy -a 'src=/tmp/a.conf dest=/etc/' |
| 批量重启服务 | ansible webs -m service -a 'name=nginx state=restarted' -b |

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| UNREACHABLE | SSH 不通：免密没配/防火墙/IP 错 | 先 ssh root@IP 手工验证 |
| 第一次连卡在 host key 确认 | known_hosts 没记录 | ssh 第一次手工连一次；或 host_key_checking=False |
| 模块 not found | 被控端缺 python | 装 python3（ Ansible 执行依赖它） |
| 权限不够 | 非 root 且没提权 | 加 -b（become） |

## 进阶篇：Inventory 进阶 / 并发与 facts

### Inventory 高级写法（生产清单长这样）

[web1]                       # 嵌套组：组里套组 192.168.7.51 [web2] 192.168.7.52 [webs:children]              # children=聚合组 web1 web2 [webs:vars] ansible_user=ops ansible_port=52222           # SSH 改过端口就要在这里声明 ansible_ssh_private_key_file=~/.ssh/id_rsa

### 并发执行与 facts 常用变量

```bash
ansible webs -m shell -a 'sleep 5' -f 20     # -f 20 并发20台一起跑(默认5)

# facts（setup 采集的主机信息）常用项：
ansible 129 -m setup -a 'filter=*mem*'       # 只过滤内存相关
# 剧本模板里高频引用：
#   {{ ansible_hostname }} 主机名
#   {{ ansible_default_ipv4.address }} 默认网卡IP
#   {{ ansible_processor_cores }} CPU核数
```

| 执行流程一句话 | 说明 |
| --- | --- |
| 解析清单→选择模块→传参数 | Ad-Hoc 与 Playbook 走同一条路 |
| SSH 传临时 python 脚本 | 被控端执行完即删，不留痕 |
| 返回 JSON | changed/ok/failed 状态与回显 |

## 七、演进史：自动化运维的四级台阶

生活类比：开一家连锁餐厅。一家店时老板亲自盯灶台（人肉运维）；十家店时写一本操作手册让大家照着做（脚本运维）；一百家店时上一套中央厨房系统，一个指令全部门店同步出餐（自动化工具）；一千家店时连菜单研发、采购、质检都进系统自动流转（运维平台）。Ansible 位于第三级，也是通往第四级的基石。

| 阶段 | 典型做法 | 痛点 | 代表工具 |
| --- | --- | --- | --- |
| 人肉运维 | SSH 逐台登录敲命令 | 慢、易漏、无法回溯 | —— |
| 脚本运维 | Shell/Python 脚本 + for 循环 | 异常处理/幂等/免密全要自己造 | 自写脚本 |
| 工具运维 | 声明式描述目标状态 | 要学习模块体系与 DSL | Ansible / SaltStack |
| 平台运维 | CI/CD、自愈、Web 界面编排 | 架构复杂、团队成本高 | Jenkins+Ansible / PaaS |

- 面试常问「为什么选 Ansible」：无 Agent（被控端零部署）、SSH 即用、YAML 上手快、模块幂等、社区模块海量。对比 SaltStack 要装 Agent、Puppet 学习曲线陡，Ansible 是中小团队性价比最高的选择。

## 八、架构深挖：一条命令背后发生了什么

类比寄快递：你（控制节点）填好面单（Ad-Hoc 命令+模块+参数），快递员（SSH 通道）把一个标准包裹（临时 Python 脚本）送到收件人（被管节点）手里，对方当场拆包执行，把签收回执（JSON 结果）交回来，包裹当场销毁。全程收件人不需要预先准备任何仓库——这就是「无 Agent」。

```bash
# 亲眼看见全过程：加 -vvv 跑一次（输出很长，抓关键行）
ansible webs -m ping -vvv 2>&1 | grep -E 'SSH|EXEC|python'
#   <192.168.7.51> SSH: EXEC ssh -C ...        ← ① 建立 SSH 连接
#   <192.168.7.51> ESTABLISH SSH CONNECTION    ← ② 通道就绪
#   /root/.ansible/tmp/ansible-tmp-xxx/AnsiballZ_ping.py  ← ③ 推送临时模块脚本
#   python3 AnsiballZ_ping.py                     ← ④ 远端用 python 执行
#   129 | SUCCESS => {"ping": "pong"}              ← ⑤ 返回 JSON
```

| 步骤 | 发生的事 | 排障启示 |
| --- | --- | --- |
| ① 解析清单与参数 | 找出目标主机、加载模块、合并变量 | 清单写错这里就报 no hosts matched |
| ② 建立 SSH 连接 | 用密钥/密码登录被控端 | UNREACHABLE 都出在这一步 |
| ③ 推送临时脚本 | 模块打包成 AnsiballZ 传到远端 tmp 目录 | 磁盘满/权限错会卡在这里 |
| ④ 远端执行 | 被控端 python 执行模块脚本 | 缺 python 报 module not found |
| ⑤ 返回 JSON | changed/ok/failed 与回显回传 | PLAY RECAP 数据的来源 |

- 两个推论：① 被控端必须装受支持版本的 python；② 每次执行都有「建连+传脚本」的固定开销，所以机器一多必须调 forks/pipelining（见第十一节）。

## 九、Inventory 五种写法详解

```bash
# 写法① 分组（最基础）
[webs]
192.168.7.51
192.168.7.52

# 写法② 范围展开（数字/字母区间，少打很多字）
[webs]
192.168.7.[129:132]          # 等价 129 130 131 132
node[a:d].jfedu.com            # nodea~noded

# 写法③ 带参数的主机（非标准 SSH 端口/指定用户）
[dbs]
192.168.7.50 ansible_port=22 ansible_user=root

# 写法④ 子组聚合（children：组里套组）
[prod:children]
webs
dbs

# 写法⑤ 组变量（组内成员统一生效）
[webs:vars]
ansible_user=ops
http_port=8080
```

| 写法 | 解决什么问题 | 典型场景 |
| --- | --- | --- |
| 分组 | 按角色圈机器 | webs/dbs/cache 各管各的 |
| 范围展开 | 批量规律主机名/IP | 机房连续编号的机器 |
| 主机参数 | 端口/用户/密钥不一致 | 老机器改过 SSH 端口 |
| children 聚合 | 把小组拼成大组 | prod=webs+dbs 一次全操作 |
| 组变量 | 同组机器共用配置 | 统一登录用户、统一应用参数 |

- 多环境管理实战：生产 hosts-prod、测试 hosts-test 各一份，执行时用 -i 切换清单，命令和剧本一行不改——环境隔离靠清单文件分离实现。

## 十、Ad-Hoc 场景命令字典（20 例）

以下 20 条覆盖日常 90% 的临时批量操作，建议收藏贴工位。约定：webs 为目标组，-b 表示需要提权时才加。

| # | 场景 | 命令 |
| --- | --- | --- |
| 1 | 探活 | ansible webs -m ping |
| 2 | 批量看主机名 | ansible webs -m command -a 'hostname' |
| 3 | 看磁盘占用 | ansible webs -m shell -a 'df -h \| grep -v tmpfs' |
| 4 | 看内存 | ansible webs -m shell -a 'free -h' |
| 5 | 看负载 | ansible webs -m shell -a 'uptime' |
| 6 | 找大文件 | ansible webs -m shell -a 'find / -size +500M 2>/dev/null' |
| 7 | 批量装包 | ansible webs -m dnf -a 'name=htop state=present' -b |
| 8 | 批量卸包 | ansible webs -m dnf -a 'name=httpd state=absent' -b |
| 9 | 分发配置 | ansible webs -m copy -a 'src=./a.conf dest=/etc/app/ backup=yes' |
| 10 | 追加一行 hosts 解析 | ansible webs -m lineinfile -a "path=/etc/hosts line='10.0.0.5 zbx.jfedu.com'" |

| # | 场景 | 命令 |
| --- | --- | --- |
| 11 | 批量建目录 | ansible webs -m file -a 'path=/data/logs state=directory owner=app' |
| 12 | 批量删临时文件 | ansible webs -m file -a 'path=/tmp/clean.log state=absent' |
| 13 | 批量加软链 | ansible webs -m file -a 'src=/opt/app-2.1 dest=/opt/app state=link' |
| 14 | 重启服务 | ansible webs -m service -a 'name=nginx state=restarted' -b |
| 15 | 批量建用户 | ansible webs -m user -a 'name=ops shell=/bin/bash' -b |
| 16 | 批量改密码 | ansible webs -m user -a 'name=ops password={{ \"Pass@123\" \| password_hash(\"sha512\") }}' -b |
| 17 | 加定时任务 | ansible webs -m cron -a 'name=diskcheck hour=2 job=\"/usr/local/bin/chk.sh\"' |
| 18 | 跑本地脚本 | ansible webs -m script -a /usr/local/bin/audit.sh |
| 19 | 抓回远端文件 | ansible webs -m fetch -a 'src=/var/log/messages dest=/tmp/logs/' |
| 20 | 采集主机信息 | ansible webs -m setup -a 'filter=*ipv4*' |

- 用法提示：第 16 条里的 {{ }} 是 Jinja2 表达式，靠过滤函数把明文转成哈希再交给 user 模块——更稳妥的姿势是写进 Playbook（第 26 课）并配合 Vault 加密，而不是裸 Ad-Hoc 敲密码。

## 十一、并发与速度调优：-f / async / pipelining

Ansible 默认 forks=5：100 台机器每次只有 5 台同时在跑，串成 20 批，一次探活都能跑十几秒。提速三板斧如下。

```bash
# ① -f 提高并发（一次打 20 台）
ansible webs -m shell -a 'sleep 5' -f 20
#   forks 太大也有反效果：挤爆控制机 CPU/带宽、SSH 服务端并发上限
#   经验值：50 台以内 10~20；几百台 50~100，按控制机性能压测定

# ② 异步执行：长任务不等它跑完，先拿任务 ID 再轮询
ansible webs -m shell -a 'yum update -y' -B 1800 -P 60
#   -B 1800 最长跑 1800 秒；-P 60 每 60 秒回来看一眼进度
#   适合批量升级、大文件传输这类「按小时算」的任务

# ③ pipelining：写进 ansible.cfg，SSH 往返次数大减
[ssh_connection]
pipelining = True
#   原理：不再先传脚本文件再执行，直接通过标准输入喂给远端 python
```

| 手段 | 适用场景 | 注意点 |
| --- | --- | --- |
| -f 调大 forks | 机器多、任务短（探活/查状态） | 过大会挤爆控制机与 SSH 服务 |
| -B/-P 异步 | 单台耗时长（升级/传大文件） | 要拿 job id 再轮询结果 |
| pipelining | 全局提速，所有任务受益 | 个别 sudo requiretty 配置需先关闭 |
| --limit 收窄目标 | 只操作必要机器 | 减少无效目标本身就是提速 |

## 十二、ansible.cfg 逐段精讲

配置文件查找顺序：当前目录 ./ansible.cfg > ~/.ansible.cfg > /etc/ansible/ansible.cfg，就近优先——所以项目目录里放一份 ansible.cfg 是团队协作的标准做法，别人 clone 代码即得配置。

```bash
# 项目根目录下的 ansible.cfg（推荐模板，逐行注释）
[defaults]
inventory            = ./inventory/hosts   # 清单位置（相对当前目录）
forks                = 20                  # 并发数，默认 5 太保守
host_key_checking    = False               # 跳过首次连机指纹确认（实验环境）
gathering            = smart               # facts 智能采集，不重复采
retry_files_enabled  = False               # 不生成 .retry 残留文件
log_path             = ./ansible.log       # 执行日志落盘，事后可回溯
interpreter_python   = auto_silent         # 自动定位 python3，不再告警

[ssh_connection]
pipelining           = True                # 减少 SSH 往返，显著提速
ssh_args             = -o ControlMaster=auto -o ControlPersist=300s
#   ControlMaster：连一次后复用通道 300 秒，批量执行再快一档
```

| 配置项 | 默认值 | 生产建议 |
| --- | --- | --- |
| inventory | /etc/ansible/hosts | 项目内相对路径，随代码入库 |
| forks | 5 | 10~50，按控制机性能调 |
| host_key_checking | True | 内网实验可 False；生产保持 True 更安全 |
| log_path | 无 | 必开，操作审计靠它 |
| pipelining | False | 改 True，兼容性没问题就开 |

- 验证配置生效：ansible-config dump --only-changed 只列出非默认项；ansible --version 的输出里也会显示当前读取的是哪份配置文件。

## 十三、高频面试题（本课范围）

| 问题 | 答题要点 |
| --- | --- |
| Ansible 为什么不用装 Agent？ | 基于 SSH 推送临时模块脚本，执行完即删；被控端只需 python |
| Ad-Hoc 和 Playbook 的区别？ | Ad-Hoc 单条命令临时操作；Playbook 是 YAML 编排的成套流程 |
| command 和 shell 模块区别？ | shell 走 /bin/sh 支持管道变量重定向；command 直接 exec 更安全 |
| 幂等是什么意思？举例 | 执行 N 遍结果一致：file state=directory 存在就跳过；shell 则每次都跑 |
| 怎么给批量执行提速？ | 调 forks、开 pipelining、长任务 async、ControlMaster 复用连接 |
| UNREACHABLE 怎么排查？ | 先手工 ssh 验证，再查免密/端口/防火墙，最后核对清单参数 |

## 十四、实验全记录：从裸机到第一条命令跑通

把第 24 课的实验串成一条完整时间线，课后照着重打一遍，10 分钟内可复现全部效果。约定：128 是控制节点，129/130 是被控节点。

```bash
# ========== 控制节点 128 ==========
hostnamectl set-hostname ansible-ctl           # 0. 起个名字，养成好习惯
dnf install -y ansible-core                    # 1. 安装
ansible --version                              #    确认版本与配置文件路径
ssh-keygen -t rsa -N '' -f ~/.ssh/id_rsa       # 2. 生成密钥（-N 空密码免交互）
ssh-copy-id root@192.168.7.51               # 3. 分发公钥到被控端
ssh-copy-id root@192.168.7.52
vim /etc/ansible/hosts                         # 4. 写清单（写法见第九节）
ansible webs --list-hosts                      #    先确认清单解析对了
ansible webs -m ping                           # 5. 探活验证：两台都 SUCCESS
ansible webs -m command -a 'hostname'          # 6. 第一条真实命令
ansible webs -m shell -a 'free -h | head -2'   # 7. 带管道的命令
ansible-doc -l | wc -l                         # 8. 数数有多少模块可用
```

```bash
# 目标模式（pattern）速查：-m 前面那一段就是目标表达式
ansible all -m ping                    # 全部主机
ansible webs -m ping                   # 单个组
ansible 192.168.7.51 -m ping        # 单台（写 IP 或主机名）
ansible webs:dbs -m ping               # 并集：webs 加 dbs
ansible 'webs:!dbs' -m ping            # 差集：在 webs 但不在 dbs
ansible 'web*' -m ping                 # 通配：主机名以 web 开头
```

| 步骤 | 验证点 | 失败时的第一反应 |
| --- | --- | --- |
| 安装 | ansible --version 有输出 | dnf 源问题：dnf makecache 后重装 |
| 免密 | ssh root@129 不用输密码 | 重跑 ssh-copy-id；看远端 ~/.ssh/authorized_keys |
| 清单 | --list-hosts 能列出两台 | 组名拼写、方括号、IP 写错 |
| 探活 | ping 模块全绿 | 回到 ssh 手工验证；区分 UNREACHABLE 与模块报错 |

- 课堂口令：先 ssh 通、再 ping 通、再谈模块——三层递进，任何一层失败都别往下走，这样排查成本最低。

## 十五、常见误区与最佳实践清单

| 误区 | 后果 | 正确做法 |
| --- | --- | --- |
| 所有命令都用 shell 模块 | 不安全、不幂等、无预检 | 默认 command，有管道才升级 shell |
| 免密直接 root 全网互通 | 一台沦陷全网沦陷 | 普通用户登录 + -b 提权，按需授权 |
| 清单只建一个 all 组 | 无法按角色批量操作 | 按 webs/dbs/cache 等角色分组 |
| 第一次连机在剧本执行时确认 host key | 交互卡住自动化流程 | 提前手工连一次，或实验环境关检查 |
| 把密码明文写进命令行 | history 与日志泄密 | 改用 Playbook + Vault（第 26 课） |
| 改完 ansible.cfg 不验证 | 配置没生效也不知道 | ansible-config dump --only-changed 核对 |

- 最佳实践一句话：小步验证（--limit 一台先跑）、先 check 后真跑、日志必开（log_path）、清单和 cfg 进版本库随代码走。

## 十七、从 Ad-Hoc 到 Playbook：什么时候该写剧本

Ad-Hoc 和 Playbook 不是二选一，而是分工：临时、一次性、单步的动作用 Ad-Hoc；要重复执行、要交接、要进版本库的成套流程写 Playbook。判断标准一句话——这条操作你会不会做第二遍、别人会不会也需要做。

| 场景 | 选 Ad-Hoc | 选 Playbook |
| --- | --- | --- |
| 应急看一眼内存/磁盘 | √ | —— |
| 批量重启一次服务 | √ | —— |
| 新机器初始化（10 步以上） | —— | √ 一次编写反复使用 |
| 月度补丁升级 | —— | √ 定时+可审计 |
| 给全组发配置并 reload | —— | √ 带校验和 handlers |
| 排查时随手探测 | √ | —— |

```bash
# 同一件事的两种写法对比：给 webs 发配置并 reload nginx

# Ad-Hoc 写法（两条命令，改完即丢，无记录）：
ansible webs -m copy    -a 'src=./nginx.conf dest=/etc/nginx/nginx.conf backup=yes'
ansible webs -m service -a 'name=nginx state=reloaded' -b

# Playbook 雏形（存成 update_nginx.yml，可重复、可交接）：
---
- hosts: webs
  tasks:
    - name: 分发配置
      copy: src=nginx.conf dest=/etc/nginx/nginx.conf backup=yes
      notify: reload nginx
  handlers:
    - name: reload nginx
      service: name=nginx state=reloaded
# 区别一目了然：剧本多了「变了才重启」的判断，第 26 课正式展开
```

- 经验值：同一个操作做完第二遍时，就值得把它写成 Playbook——这是自动化运维最朴素的转化时机。

## 十八、综合案例：把 Ad-Hoc 包装成每日巡检

Ad-Hoc 不只能人肉跑——把几条巡检命令包进 shell 脚本丢进 crontab，就是一个最小可用的每日巡检系统，小规模集群可以直接投产，也为后面 Zabbix 监控课打好直觉基础。

```bash
# /usr/local/bin/daily_check.sh —— 控制节点上的巡检脚本
#!/bin/bash
LOG=/var/log/daily_check.log
echo "===== $(date '+%F %T') 巡检开始 =====" >> $LOG
ansible webs -m shell -a 'df -h | grep -E "[89][0-9]%"' >> $LOG 2>&1   # 磁盘 80%~99% 的行（空输出=健康）
ansible webs -m shell -a 'free -m | awk "NR==2"' >> $LOG 2>&1          # 内存行：total/used 一眼看比例
ansible webs -m shell -a 'systemctl is-active nginx' >> $LOG 2>&1      # 服务状态：active 才正常
ansible webs -m shell -a 'uptime' >> $LOG 2>&1                         # 负载与最近登录
echo "===== 巡检结束 =====" >> $LOG

# 赋权 + 上定时（每天早上 8 点半跑）
chmod +x /usr/local/bin/daily_check.sh
crontab -e        # 加入：30 8 * * * /usr/local/bin/daily_check.sh
```

| 巡检项 | 判定标准 | 后续优化方向 |
| --- | --- | --- |
| 磁盘 | 无 80% 以上使用率行 | 接入 Zabbix 阈值告警（第15/16课） |
| 内存 | used 占 total 比例低于 90% | 持续超 90% 触发告警 |
| 服务状态 | 全部返回 active | 异常时自动执行恢复 Playbook |
| 负载 | load1 低于 CPU 核数 | 连续超标联动性能分析 |

- 进阶提示：巡检逻辑复杂后就别在 -a 参数里硬写 awk 了——独立成脚本文件用 script 模块分发更好维护；集群上规模后的标准做法是 Zabbix/Prometheus 常驻监控，脚本巡检是小规模的过渡方案。

## 十九、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 架构 | 控制节点 + 清单 + SSH，被控零部署 |
| 命令骨架 | ansible 目标 -m 模块 -a 参数 |
| 模块选择 | 有管道用 shell，否则 command |
| 第一步 | ping 通了才谈其他 |

口诀：清单登记 SSH 通，-m 模块 -a 传参；shell 有管 command 无，ping 不通查免密；ansible-doc 当字典，幂等执行不翻车。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
