---
tags:
  - kylin
  - v10
---

# 第06课 必备命令集(下)：网络与VIM

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 网络测试 → 下载 → VIM 编辑器 → 学习方法（第 06 课 / 全系列 47 课）

## 一、概念篇：网络测试两板斧 ping 与 curl

- ping = 敲邻居门看在不在家（网络层连通性）。它走 ICMP 协议，只证明“路通”，不证明“店里开门”（服务正常）。

```bash
[root@jfedu ~]# ping -c3 223.5.5.5
64 bytes from 223.5.5.5: icmp_seq=1 ttl=118 time=13.2 ms
64 bytes from 223.5.5.5: icmp_seq=2 ttl=118 time=12.8 ms
64 bytes from 223.5.5.5: icmp_seq=3 ttl=118 time=13.0 ms

--- 223.5.5.5 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2003ms
```

- 输出解读：逐行读：64 bytes=回包大小；icmp_seq=第几个包（连续说明没丢包）；ttl=还剩几跳寿命（每过一个路由器减 1）；time=往返耗时。最后的统计行 0% packet loss 才是关键——丢了说明链路不稳。

- -c3 发 3 个包就停（不加 -c 会一直 ping，Ctrl+c 停）；-i 0.5 每 0.5 秒发一次（默认 1 秒）。

- 第二板斧：curl = 不止看路通，还要看“店里有没有货”（应用层）。ping 通但网页打不开时，就轮到 curl 出场：curl -I http://IP 看响应头（HTTP 状态码 200 正常 / 404 页面没有 / 500 服务内部错）。

## 二、原理篇：ip 为什么取代了 ifconfig？

| 对比 | 老工具 ifconfig（net-tools 包） | 新工具 ip（iproute2 包） |
| --- | --- | --- |
| 出身 | 1990s 老工具，2001 年起基本停更 | 现代标配，持续更新 |
| 能力 | 只看 basic 网卡信息 | 网卡/路由/策略路由/隧道全覆盖 |
| 新特性 | 不显示多 IP、策略路由等 | 全支持 |
| 现状 | 要手动装才有，很多系统默认没有 | 默认自带，教材首选 |

- 对应关系一把抓：ifconfig → ip addr（看 IP）；route -n → ip route（看路由）；arp -n → ip neigh（看邻居）。以后只记 ip 一族。

- wget = 命令行下载器：wget http://地址 -O 存的名字（-O 指定保存文件名）。下到一半断了用 wget -c 继续（断点续传）。

## 三、实战篇：VIM 编辑器（服务器上的“Word”）

改配置文件是运维每天的工作，VIM 是 Linux 自带的编辑器。新手怕它，是因为它不像 Word 打开就能打字——它分三种模式，搞懂切换逻辑就再也不迷路：

![必备命令集(下)：网络与VIM](../images/06/image1.png)

图：VIM 三模式切换（Esc 是回城键）

| 你想干嘛 | 在普通模式按 | 说明 |
| --- | --- | --- |
| 开始写字 | i / a / o | i=光标前插入 a=光标后插入 o=下方新开一行（都进插入模式） |
| 删内容 | x / dd / 3dd | x=删一个字符 dd=删一行 3dd=删3行 |
| 复制粘贴 | yy / 3yy / p | yy=复制1行 p=粘贴到下一行 |
| 撤销/反悔 | u / Ctrl+r | u=撤销上一步 Ctrl+r=重做 |
| 查找 | /关键词 回车 | n=下一个 N=上一个 |
| 全局替换 | :%s/旧/新/g | %=全文件 s=替换 g=每行所有匹配 |
| 显示行号 | :set nu | 排错定位“第几行”必备 |
| 保存退出 | :wq 或 ZZ | w=写 q=退出 |
| 不存强退 | :q! | 改乱了不想保存，用它全身而退 |

```bash
# 实战：把登录提示改成欢迎语（完整流程）
[root@jfedu ~]# vim /etc/motd        # motd = 登录后显示的公告栏
# 1) 按 i 进入插入模式 -> 输入：欢迎来到麒麟 Kylin 实验环境
# 2) 按 Esc 回普通模式
# 3) 输入 :wq 回车保存退出
[root@jfedu ~]# cat /etc/motd        # 验证写进去了
欢迎来到麒麟 Kylin 实验环境
```

- 新手最容易卡死的一幕：打开 vim 乱按一通不知道怎么退出——记住“先按 Esc，再输 :q! 回车”，万能脱困口诀。

## 四、使用篇：命令学习三把钥匙

- whatis 命令：一句话告诉你这命令干嘛的（如 whatis ping）。

- 钥匙二：命令 --help：速查参数，最实用，日常 90% 的疑问靠它。

- 钥匙三：man 命令：完整说明书（如 man ls），按 /关键词 搜索、q 退出。查深层次用法用它。

- Tab 补全 + 上下键历史 + clear（或 Ctrl+l）清屏，三个操作习惯从今天养起。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 输 vim 提示 command not found | 最小安装没装 vim（只有 vi） | dnf install -y vim；实在没网先用 vi，操作一样 |
| vim 里打字没反应/乱跳 | 在普通模式打字（它把字母当快捷键） | 先按 i 再写；Esc 回普通模式 |
| curl 通但下载很慢/失败 | 源服务器在国外或 DNS 慢 | 换国内镜像源；wget -c 断点续传 |
| ping 域名不通但 ping IP 通 | DNS 问题（第 03 课四步法第④步） | nmcli con mod 网卡 ipv4.dns 后 con up |

## 进阶篇：网络工具加深 + VIM 效率翻倍

### curl / wget 进阶参数（运维天天用）

```bash
curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' http://127.0.0.1
# -s 静默(不显示进度条)  -o /dev/null 丢弃正文
# -w 自定义输出：状态码+总耗时 —— 探活脚本标配！

curl -L http://旧地址              # -L 跟随 301/302 跳转
curl -X POST -d 'a=1&b=2' http://IP/api   # -X 指定方法 -d 带数据（调接口常用）

wget -c http://x/大文件.iso        # -c 断点续传
wget -q --spider http://IP/        # --spider 只探测不下载，-q 静默
```

### 端口测试三板斧（比 ping 更接近真相）

```bash
nc -zv 192.168.7.50 80       # 测端口通不通，秒级出结论
telnet 192.168.7.50 22       # 老牌工具，连上后 Ctrl+] 再 quit 退出
curl -m 3 http://192.168.7.50   # -m 3 最多等 3 秒，防卡死
```

| 排查层次 | 命令 | 证明什么 |
| --- | --- | --- |
| 网络通不通 | ping IP | 链路层可达 |
| 服务在不在 | nc -zv IP 端口 | 端口有进程监听 |
| 应用对不对 | curl -I http://IP | HTTP 层正常响应 |

### VIM 进阶：可视模式与效率操作

```bash
v / V / Ctrl+v       # 可视模式：按字符/按行/按块选中
# 块注释神器：Ctrl+v 选中多行 -> 大写 I 输入 # -> Esc，多行同时加 #
:r !date             # 把命令输出插入当前行下方（配置里留时间戳）
:1,5d                # 删除第 1~5 行
:g/^#/d              # 删除所有 # 注释行（g=全局）
:e /etc/hosts        # 当前窗口再开一个文件，:bn 来回切换
u 撤销 / Ctrl+r 重做 / . 重复上一次修改
```

| 必会替换写法 | 作用 |
| --- | --- |
| :%s/old/new/g | 全文件替换 |
| :5,10s/old/new/g | 只替换第 5~10 行 |
| :%s/^#//g | 去掉所有行首 #（批量取消注释） |
| :%s/old/new/gc | 每处替换都确认一遍（防误伤） |

### history 历史命令（手速神器）

```bash
history | tail           # 最近 10 条
!53                      # 重跑第 53 条
!!                       # 重跑上一条（忘输 sudo 时：sudo !!）
Ctrl+r 输入关键词         # 交互搜索历史命令，再按继续往前翻
```

| 再补两个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| vim 编辑只读文件保存失败 | 当前用户没写权限 | :w !sudo tee % 强制写入（免重开） |
| curl 卡住不返回 | 端口通但服务不响应 | 加 -m 3 限时；或先 nc -zv 测端口 |
| 本机 curl 通但外部连不上 | 服务只监听 127.0.0.1 | 改配置监听 0.0.0.0 后重启服务，ss -tlnp 验证 |
| vim 打开提示 Found a swap file | 上次 vim 异常退出留下 .swp 文件 | 确认没有别处编辑后按 D 删除或 rm .swp |
| wget 报 403 Forbidden | 服务器拒绝默认 UA 或 URL 无权限 | 加 --user-agent 模拟浏览器；检查下载地址拼写 |

## 六、wget / curl 参数字典逐条精讲

下载和请求是运维每天的日常，这一节把两个工具的高频参数逐条讲透，并用真实输出说明每个参数改变了什么。

| wget 参数 | 作用 | 场景 |
| --- | --- | --- |
| wget 地址 | 下载到当前目录 | 默认文件名取 URL 最后一段 |
| -O 名字 | 指定保存的文件名 | URL 结尾是乱码时手动起名 |
| -c | 断点续传 | 大文件下到一半断了接着下 |
| -q | 安静模式不输出进度 | 放进脚本里不刷屏 |
| --spider | 只探测不下载 | 验证链接是否有效 |
| -P 目录 | 指定保存目录 | 下载到 /tmp 之类固定位置 |
| --limit-rate=200k | 限速下载 | 怕占满带宽影响业务时用 |

| curl 参数 | 作用 | 场景 |
| --- | --- | --- |
| -I | 只看响应头不看正文 | 确认状态码 200/404/500 最快方式 |
| -s | 静默不显示进度条 | 脚本探活标配 |
| -o /dev/null | 丢弃响应正文 | 只关心状态码和耗时 |
| -w 格式 | 自定义输出变量 | -w '%{http_code}' 单独打印状态码 |
| -L | 跟随 301/302 跳转 | 很多站点强制 https，不加 -L 只拿到 301 |
| -m 秒数 | 整个请求限时 | 防 curl 卡死拖垮脚本 |
| -X / -d | 指定请求方法 / 携带数据 | 调 POST 接口测试 |
| -H 头 | 自定义请求头 | 带 token 调接口 |

```bash
# 探活脚本的标准一句：状态码+耗时，两个工具参数全用上
[root@jfedu ~]# curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' -m 3 http://127.0.0.1
200 0.002s
# 读法：200=正常；0.002s=毫秒级响应。非 200 或超时都说明服务有问题
```

- 选择口诀：下载文件用 wget（断点续传稳），测试接口用 curl（方法头数据全可控）。两个都会，面试问区别时按“专注点不同”作答。

## 七、端口与连接工具箱：ss / nc / 报错字典

“服务起了但连不上”是新手最常见的场景。这一节解决两个问题：怎么确认端口在监听（ss），怎么从另一台机器验证端口可达（nc），最后附一张报错速查字典。

```bash
[root@jfedu ~]# ss -tlnp
State  Recv-Q  Send-Q  Local Address:Port  Peer Address:Port  Process
LISTEN 0       128     0.0.0.0:22          0.0.0.0:*          users:(("sshd",pid=1010))
LISTEN 0       128        [::]:80             [::]:*             users:(("nginx",pid=2030))
# 逐列读：State=LISTEN 表示在监听；Local Address:Port=监听地址和端口
# 0.0.0.0:22=所有网卡都能连 22 端口；127.0.0.1:xxxx=只有本机能连（远程连不上先看这！）
# Process 列直接告诉你哪个进程占用。找不到对应端口=服务根本没起来
```

| ss 常用组合 | 作用 |
| --- | --- |
| ss -tlnp | TCP 监听端口+进程，排查服务是否启动第一命令 |
| ss -ant | 所有 TCP 连接（含已建立），看连接数 |
| ss -antp \| grep :80 | 看 80 端口上有哪些连接 |
| ss -s | 连接状态汇总统计（总体健康度） |

```bash
# 从“本机之外”验证端口可达性——ss 只能看本机，nc 替你当客户员
nc -zv 192.168.7.50 22
# Connection to 192.168.7.50 22 port [tcp/ssh] succeeded!  <- 通
nc -zv -w2 192.168.7.50 3306
# Connection refused = 到达了机器但没进程听 3306
# 长时间无响应 = 中途被防火墙丢包。-w2 表示等 2 秒就放弃
```

| 网络报错速查字典 | 报错含义 | 第一反应 |
| --- | --- | --- |
| Connection refused | 机器可达但端口没进程监听 | 去服务端 ss -tlnp 看服务起没起 |
| No route to host | 路由不通/防火墙 REJECT | ip route 看路由；查两端防火墙 |
| Connection timed out | 包被静默丢弃（防火墙 DROP/链路断） | 先 ping 网关，再逐层查防火墙 |
| Could not resolve host | 域名解析失败 | 查 /etc/resolv.conf 和 hosts |

排查口诀：本机 ss -tlnp 看监听，远端 nc -zv 看可达，中间防火墙看策略。三步走完，九成“连不上”都有答案。

## 八、排查案例：能 ping IP 却上不了网（DNS 定位全过程）

现象：curl http://www.baidu.com 卡住报 Could not resolve host，但 ping 223.5.5.5 是通的。结论先行：链路没问题、域名解析挂了。按下面五步逐层锁死原因，这套顺序练熟后，任何“上不了网”都能定位。

```bash
# 第1步：确认确实是 DNS 问题（能 ping 通 IP = 链路是好的）
ping -c2 223.5.5.5            # 通
ping -c2 www.baidu.com        # Name or service not known <- 解析失败

# 第2步：看系统配了哪些 DNS
cat /etc/resolv.conf          # nameserver 行就是 DNS 服务器地址
nmcli dev show ens33 | grep DNS   # NetworkManager 管理的真实生效值

# 第3步：指定 DNS 测试解析，把“解析功能”和“本机配置”分开验证
nslookup www.baidu.com 223.5.5.5
# 有 Address 应答 = DNS 服务器本身没问题，是本机没配上

# 第4步：补上 DNS 并激活（nmcli 改的是配置，con up 才生效）
nmcli con mod ens33 ipv4.dns '223.5.5.5 114.114.114.114'
nmcli con up ens33

# 第5步：验证恢复
ping -c2 www.baidu.com        # 能解析出 IP = 修复完成
```

| DNS 排查四层 | 命令 | 判断 |
| --- | --- | --- |
| 第1层：链路 | ping 网关 IP | 不通=网卡/虚拟网络/网关问题，别盯 DNS |
| 第2层：路由 | ip route | 没有 default 行=没配网关 |
| 第3层：配置 | cat /etc/resolv.conf | 没有 nameserver 行=没配 DNS |
| 第4层：解析 | nslookup 域名 223.5.5.5 | 指定 DNS 也失败=出口被墙或 DNS 挂了 |

- /etc/hosts 是“本地通讯录”，优先级高于 DNS：内网服务和测试环境常在 hosts 里写死映射。排查解析问题先 cat /etc/hosts，看是不是被人写死了旧地址——真实运维里这个坑排第一。

- nslookup 是交互式解析工具：nslookup 域名 直接解析；nslookup 域名 DNS地址 用指定服务器解析。没装的话 dnf install -y bind-utils。

企业内网还常见“内网域名解析不了”：公网 DNS 查不到内网名字，必须用公司内部 DNS。表现为 ping 公网域名通、ping 内网域名不通——检查 resolv.conf 是否被 DHCP 改回了公网 DNS。

## 九、VIM 高级全景：寄存器、宏与替换修饰符

前面会了“打开-改-存”，这一节是效率分水岭：跨文件搬运靠寄存器，重复劳动交给宏，批量替换吃透修饰符。内容偏进阶，第一次看懂框架即可，用多了自然熟练。

#### 寄存器：VIM 的多块剪贴板

| 操作 | 含义 | 场景 |
| --- | --- | --- |
| "ayy | 把当前行复制到 a 号寄存器 | "a 指定寄存器名（26 个字母随便用） |
| "ap | 把 a 号寄存器内容粘贴出来 | 两份内容来回搬不互相覆盖 |
| "+yy | 复制到系统剪贴板 | 从 vim 拷出去贴到浏览器/聊天窗 |
| :reg | 查看所有寄存器内容 | 忘了复制到哪个寄存器时查看 |

#### 宏：把一套动作录下来重复 N 次

```bash
q a            # 1) 按 qa 开始录制，动作存进寄存器 a
…… 一顿操作 ……   # 2) 中间做的每一步都会被记录
q              # 3) 再按 q 结束录制
@ a            # 4) 重放一遍 a 里的动作
1 0 @ a        # 5) 数字+@a = 重放 10 遍（100 行同结构数据 30 秒整理完）
# 典型场景：把 500 行 IP,端口 逐行改成配置文件格式——录一遍，@a 刷到底
```

#### 替换命令完整语法与修饰符

```bash
:[范围]s/旧/新/[修饰符]
:%s/old/new/g         # % 全文件  g 每行所有匹配都换
:%s/old/new/gc        # c = 每处确认：y 换 / n 跳过 / a 全换 / q 退出
:1,10s/^#//g          # 只处理 1~10 行；^ 锚定行首
:%s/\s\+$//g          # 去掉所有行尾空格（\s 空白符 \+ 一个或多个 $ 行尾）
:%s/old/new/gi        # i = 忽略大小写
:%s#/data/old#/data/new#g   # 内容里有 / 时，分隔符可换成 # 避免写反斜杠
```

| 其他提效配置 | 写法 | 说明 |
| --- | --- | --- |
| 永久显示行号 | echo 'set nu' >> ~/.vimrc | ~/.vimrc 是 vim 的个人配置，每次打开自动生效 |
| 语法高亮 | ~/.vimrc 加 syntax on | 改配置文件颜色分明不易错 |
| 多文件切换 | :bn / :bp | :e 多开几个文件后来回翻 |
| 分屏对比 | vim -O 文件1 文件2 | 左右分屏，Ctrl+ww 切换焦点 |
| 跳转 | gg / G / 数字+G | 文件头 / 文件尾 / 第 n 行（配合 :set nu 定位报错行） |

撤销能力比想象中强：u 能一路退回很久以前，Ctrl+r 重做。改错不慌，Esc 后连按 u 到满意为止，别急着 :q! 放弃全部修改。

## 十、高频面试题（网络与 VIM 真题 10 题）

围绕网络测试命令与 VIM 的岗位高频题，答案按“先结论后展开”组织，背熟框架再补细节。

- 【题1】问：ping 不通一个 IP，怎么排查？

答：分层走：① ip addr 看自己网卡有没有 IP；② ping 网关，不通查本机到网关的链路（虚拟机查 VMnet/NAT 设置）；③ ping 公网 IP 如 223.5.5.5，不通查 ip route 的 default 行；④ ping 域名，不通才是 DNS 问题，查 /etc/resolv.conf。一层一层缩小范围，别一上来就重启。

- 【题2】问：ping 得通但 curl 不通，可能是什么问题？

答：链路通但应用层不通。常见原因：服务没启动（ss -tlnp 看端口）、防火墙拦端口（firewall-cmd --list-all）、服务只监听 127.0.0.1 而不是 0.0.0.0。核心一句话：ping 只证明路通，不证明店开门。

- 【题3】问：如何查看本机监听了哪些端口？

答：ss -tlnp，-t TCP、-l 监听、-n 用数字显示端口、-p 显示进程。老系统用 netstat -tlnp。判断“服务起了但连不上”，第一步就是看它有没有监听、监听在哪个地址。

- 【题4】问：VIM 里如何把文件中所有 ERROR 替换为 WARN？

答：:%s/ERROR/WARN/g。加 c 每处确认；只替换行首的加 ^；忽略大小写加 i。考察点是替换命令的五段结构：范围、s、旧、新、修饰符。

- 【题5】问：误入 vim 后如何安全退出？

答：Esc 回普通模式，:q! 不保存退出，要保存 :wq。若保存时报 E212 说明没写权限，用 :q! 退出后以 sudo 重新打开，或 :w !sudo tee % 强制写入。

- 【题6】问：wget 和 curl 的区别？

答：wget 专注下载，支持断点续传 -c 和递归下载，适合拉文件；curl 专注请求交互，能自定义方法/请求头/数据，适合调接口、探活。运维两个都要会，按场景选工具。

- 【题7】问：如何测试远端 3306 端口是否开放？

答：nc -zv IP 3306，秒级返回 succeeded/failed；没有 nc 用 telnet IP 3306 或 curl -m 3 telnet://IP:3306。注意测试机和被测机之间的防火墙也可能拦截，两端都要看。

- 【题8】问：ping 输出里 ttl=64 和 ttl=118 说明什么？

答：TTL 是包的存活跳数，每过一个路由器减 1，防环路。Linux 默认 64，Windows 默认 128。ttl=118 接近 128，说明对面大概率是 Windows 或路径很短；ttl=64 说明对面是 Linux。可用来粗判对端系统和网络距离。

- 【题9】问：VIM 如何给 10~20 行统一加注释？

答：方法一末行命令：:10,20s/^/#/；方法二块操作：光标到第 10 行，Ctrl+v 块选到 20 行，大写 I 输入 # 后按 Esc。考察块可视模式的掌握。

- 【题10】问：怎么快速重复上一条命令？忘记 sudo 了怎么办？

答：!! 重跑上一条，sudo !! 立刻带 sudo 重跑；!$ 引用上一条命令的最后一个参数；Ctrl+r 按关键词交互搜索历史；history 看编号后 !编号 重跑。这些是手速和效率的直接体现。

| 考点分布速记 | 出现频率 |
| --- | --- |
| 分层排查（链路/路由/DNS/端口） | 几乎必问 |
| ss 看端口 / nc 测端口 | 高频 |
| 替换命令与块操作 | 高频 |
| ping 通但服务不通的定位 | 高频 |

## 十一、nmcli 网络配置字典（配合第 03 课四步法）

第 03 课用过 nmcli 配 IP，这一节把它整理成字典。核心概念一句话：connection（连接配置）是“档案”，device（网卡）是“人”，nmcli con mod 改档案，nmcli con up 让档案对人生效。

| nmcli 命令 | 作用 | 说明 |
| --- | --- | --- |
| nmcli con show | 列出所有连接配置 | 找到网卡对应的名字（NAME 列） |
| nmcli dev status | 看网卡设备状态 | connected/disconnected 一目了然 |
| nmcli con mod ens33 ipv4.method manual | 改成静态 IP 模式 | 默认 dhcp，静态必须先改这个 |
| nmcli con mod ens33 ipv4.addresses '192.168.7.50/24' | 设 IP 和掩码 | 引号包住，斜杠位数不能少 |
| nmcli con mod ens33 ipv4.gateway 192.168.7.2 | 设网关 | 上外网的门 |
| nmcli con mod ens33 ipv4.dns '223.5.5.5' | 设 DNS | 多个用空格加引号 |
| nmcli con up ens33 | 激活配置 | mod 之后必须 up 才生效！ |
| nmcli dev disconnect ens33 | 断开网卡 | ip link set down 的 nmcli 版 |

```bash
# 完整示例：把 ens33 从 DHCP 改成静态 IP
nmcli con mod ens33 ipv4.method manual
nmcli con mod ens33 ipv4.addresses '192.168.7.50/24'
nmcli con mod ens33 ipv4.gateway 192.168.7.2
nmcli con mod ens33 ipv4.dns '223.5.5.5 114.114.114.114'
nmcli con up ens33                    # 生效
ip addr show ens33 | grep inet        # 验证 IP 已变成设定的值
```

- 新手三大坑：① 忘了 con up，改了半天不生效；② method 还是 dhcp 时设的静态地址不生效；③ 远程 SSH 改网卡配置，ip 变了连接直接断——生产上改网卡用控制台或带外管理，别用 SSH 赌。

## 十二、VIM 实战案例集（三个真实场景）

#### 案例 1：一键清理配置文件里的注释和空行

```bash
vim /etc/ssh/sshd_config
:g/^\s*#/d        # 删除所有注释行（行首可有空白后跟 #）
:g/^\s*$/d        # 删除所有空行
:wq
# 看干净后的有效配置就剩十来行，改起来不再大海捞针
```

#### 案例 2：给连续多行统一缩进或加注释

```bash
J               # 普通模式下：合并下一行（整理粘贴乱的配置超好用）
5 >>            # 当前行起 5 行整体右缩进；5 << 左缩进
=               # 自动缩进当前行；=G 从当前行缩进到文件尾
Ctrl+v 选中多行 -> I 输入 # -> Esc   # 块注释（前面讲过，最常用）
```

#### 案例 3：不打开编辑器也能批量替换（vim 命令行模式）

```bash
vim +'%s/Listen 80/Listen 8080/g' +wq /etc/httpd/conf/httpd.conf
# 打开文件 -> 执行替换 -> 保存退出，一条命令全做完，适合放进脚本
# 日常批量改文本还是用 sed：sed -i 's/Listen 80/Listen 8080/' 文件
```

| 场景 | 推荐工具 | 理由 |
| --- | --- | --- |
| 交互式仔细改一份配置 | vim 手动编辑 | 能逐行确认，配合 :set nu 定位 |
| 脚本里无人值守替换 | sed -i | 不进编辑器，一条命令完事 |
| 对比两份配置差异 | vim -O 文件1 文件2 | 左右分屏直观比对 |

vim 练习没有捷径：每天用 tail -f 看日志、用 vim 改一个配置，两周后肌肉记忆自然形成。怕敲错就先 cp -a 备份原文件，练坏了随时恢复。

### bash 快捷键补充：终端里的效率开关

| 快捷键 | 作用 | 场景 |
| --- | --- | --- |
| Ctrl+a / Ctrl+e | 光标跳到行首 / 行尾 | 长命令敲错了不用按半天方向键 |
| Ctrl+u / Ctrl+k | 删光标前 / 后的所有内容 | 整行重来最快的方式 |
| Ctrl+w | 往前删一个词 | 只改最后一个参数时超好用 |
| Ctrl+l | 清屏 | 等价 clear，但不用腾出手敲命令 |
| Ctrl+r | 搜索历史命令 | 输入关键词找到后回车直接执行 |
| Ctrl+c / Ctrl+z | 终止 / 暂停当前命令 | 卡住了先 Ctrl+c；Ctrl+z 配 fg 恢复 |

```bash
# 快捷键 + history 的组合拳（真实工作节奏）
systemctl restart nginx     # 敲完发现忘了 sudo
sudo !!                     # 上一条自动带 sudo 重跑，一步到位
Ctrl+r 输入 nginx           # 半秒找回十分钟前那条 nginx 命令
```

## 十三、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 网络测试 | ping 查路通，curl 查店开门 |
| 网络工具 | ifconfig 已退役，ip addr / ip route 接班 |
| VIM 模式 | 普通=指挥官，i 进插入写字，: 进末行存盘 |
| 万能脱困 | Esc 然后 :q! 回车 |

口诀：ping 看路 curl 看店，ip addr 把 IP 献；vim 三模要记全，i 写 Esc 指，冒号存盘才算完；q! 脱困记心间。
