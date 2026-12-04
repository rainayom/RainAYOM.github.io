---
tags:
  - kylin
  - v10
  - jf2152
---

# 第26课 Playbook与性能调优

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— YAML 语法 → 剧本结构 → handlers/模板 → roles → 调优（第 26 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件6《Ansible企业生产环境实战》

## 一、概念篇：Playbook = 自动化“剧本”

- Ad-Hoc 适合临时单步操作；成套的部署（装包→发配置→起服务→验证）写成 YAML 剧本，可重复执行、可进版本库、可交接——这就是 Playbook。类比：Ad-Hoc 是随口吩咐，Playbook 是标准作业手册（SOP）。

```bash
# nginx_deploy.yml —— 第一个剧本
---                                   # YAML 文档开始符
- name: 部署 nginx                     # 剧本名
  hosts: webs                          # 目标组（来自 Inventory）
  vars:                                # 变量（可复用）
    port: 8080
  tasks:
    - name: 安装 nginx                 # 每个任务一个 name
      dnf: name=nginx state=present
    - name: 分发配置
      copy: src=./nginx.conf.j2 dest=/etc/nginx/nginx.conf
      notify: reload nginx             # 配置真变了才触发 handlers
    - name: 启动服务
      service: name=nginx state=started enabled=yes
  handlers:                            # 被 notify 才执行，且只执行一次
    - name: reload nginx
      service: name=nginx state=reloaded

ansible-playbook nginx_deploy.yml      # 执行
```

- YAML 两大雷区：① 缩进用空格（2 格），绝不用 Tab；② 冒号后面必须跟空格。报 alignment/语法错九成是这两条。

## 二、原理篇：模板 templates（Jinja2 变量渲染）

```bash
# nginx.conf.j2 —— 模板里嵌变量，不同机器渲染出不同配置
worker_processes {{ ansible_processor_cores }};   # 事实变量：自动采集的CPU核数
listen {{ port }};                                 # 剧本 vars 里定义的

ansible webs -m setup | less       # 看某台机器的全部 facts（内置变量库）
# 执行剧本：ansible-playbook nginx_deploy.yml —— 每台机器按自己的核数生成配置
```

## 三、实战篇：roles 角色化（大项目标准姿势）

roles/ └── nginx/     ├── tasks/main.yml      # 任务清单（必写）     ├── handlers/main.yml   # 触发动作     ├── templates/          # *.j2 模板     ├── files/              # 直接拷的文件     └── vars/main.yml       # 角色变量 # 主剧本只写两行，干净利落： --- - hosts: webs   roles:     - nginx

- roles 好处：任务/模板/变量各归各位，一个角色可以被多个剧本复用——团队协作时“你写 nginx 角色、我写 mysql 角色”，拼装即可。

## 四、使用篇：ansible.cfg 与性能调优

| /etc/ansible/ansible.cfg 关键项 | 默认 | 调优建议 |
| --- | --- | --- |
| forks | 5 | 50 台机器改 20~50，并发翻倍 |
| inventory | /etc/ansible/hosts | 按环境分多份清单 |
| host_key_checking | True | 实验改 False 免首次确认 |
| pipelining | False | 改 True，SSH 往返减少执行更快 |
| gathering | implicit | 不动 facts 时改 smart 减少采集 |

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| YAML 语法错 | Tab 缩进/冒号后没空格 | --syntax-check 预检；改空格缩进 |
| 任务总显示 changed | 写法不幂等（如用 shell 改文件） | 换专用模块 file/lineinfile |
| handlers 没触发 | 任务没真变化（ok 不通知） | 正常逻辑：没变不用重启；确需强制用 force_handlers |
| 执行慢 | forks 小/pipelining 关 | 调 forks=20+；pipelining=True |

## 进阶篇：loop 循环 / when 条件 / tags / Vault

### loop 与 when：剧本里的循环与分支

tasks:   - name: 批量建目录     file: path={{ item }} state=directory     loop:                        # item 依次取列表值       - /data/logs       - /data/conf       - /data/backup   - name: 仅 麒麟 V10 系安装     dnf: name=nginx state=present     when: ansible_os_family == "RedHat"   # facts 变量做条件   - name: 仅内存够时启动压缩     service: name=nginx state=started     when: ansible_memtotal_mb > 2048

### tags：只跑想跑的那一步

tasks:   - name: 安装     dnf: name=nginx state=present     tags: install   - name: 发配置     copy: src=nginx.conf dest=/etc/nginx/nginx.conf     tags: conf ansible-playbook site.yml --tags conf        # 只执行配置分发 ansible-playbook site.yml --skip-tags install # 跳过安装步骤

### Vault：密码不进 Git（安全交底）

ansible-vault create vars/secret.yml      # 加密创建，设 vault 密码 ansible-vault edit vars/secret.yml        # 加密编辑 ansible-playbook site.yml --ask-vault-pass # 运行时输 vault 密码 # db_password: Jfedu@123 存进去的是密文，团队协作/代码仓库都不泄密

## 六、YAML 语法避坑：逐例对照

Playbook 九成的报错是 YAML 写法问题。YAML 是「用缩进表达层级」的语言，规则不多但条条致命。逐例对照下面的对错示范，遇到报错先回来查表。

| 规则 | 错误示范 | 正确示范 |
| --- | --- | --- |
| 缩进只能空格，禁 Tab | Tab 开头的行 | 每级固定 2 个空格 |
| 冒号后必须跟空格 | name:部署nginx | name: 部署nginx |
| 列表项用「- 」且缩进一致 | tasks:- name: x 挤一行 | tasks: 换行缩进后 - name: x |
| 字符串含冒号要加引号 | name: conf: 一号机 | name: "conf: 一号机" |
| 注释用 #，# 前留空格 | port: 8080# 注释 | port: 8080  # 注释 |

```bash
# 对错对照（前者报错写法，后者正确写法）
# 错：使用 Tab 缩进（下面一行行首是真实的制表符）
- hosts: webs
→ tasks:                    # Tab 会被 YAML 判定非法缩进

# 对：每级两个空格
- hosts: webs
  tasks:
    - name: ok
      command: uptime

# 多行文本：| 保留换行，> 合并成一行
  welcome: |
    第一行
    第二行                 # 渲染后保留两行
  summary: >
    很长的
    一句话                 # 渲染后合并为一行，适合长描述

# 预检命令（写完必跑）
ansible-playbook site.yml --syntax-check
```

- vim 护航：至少 set expandtab shiftwidth=2（Tab 键自动变空格），一大类缩进报错从此消失；再配 YAML 语法高亮更稳。

## 七、变量优先级专题：到底谁覆盖谁

同一个变量在 5 个地方定义了，最终生效的是哪个？官方定义了 20 多级优先级，实战记住「四主一辅」即可，其余场景极少遇到。生活类比：公司通知（全局）< 部门规定（组）< 小组约定（play/角色）< 领导现场指示（命令行 -e）——越靠近执行现场的优先级越高。

| 优先级 | 定义位置 | 覆盖关系 |
| --- | --- | --- |
| 低 | role 的 defaults/main.yml | 角色默认值，最容易被覆盖 |
| ↓ | group_vars / 清单组变量 | 覆盖角色默认值 |
| ↓ | play 的 vars: 段 | 覆盖清单变量 |
| 最高 | extra vars（-e 传入） | 谁也覆盖不了它 |
| 辅助 | facts（setup 采集） | 是「数据」不是「配置」，一般不冲突 |

```bash
# 同名变量 port 在三处定义，实际生效验证：
# ① 清单 [webs:vars] port=80 → ② play vars: port=8080 → ③ 命令行 -e port=9090
ansible-playbook site.yml                 # 生效 8080（play 覆盖清单）
ansible-playbook site.yml -e port=9090    # 生效 9090（-e 无敌）

# 调试：打印变量确认来源
tasks:
  - name: 打印变量
    debug:
      msg: "port={{ port }}"
```

- 团队规范：默认值放 role defaults（可被覆盖），环境差异放 group_vars，临时覆盖用 -e——三层各司其职，变量冲突自然消失。

## 八、handlers 触发链：从 notify 到执行

handlers 是「被通知才执行」的收尾动作，两大纪律：① 只有任务真正 changed 才触发 notify（ok 不触发）；② 一轮 Play 里同名 handler 无论被通知几次都只执行一次，且在所有任务跑完后统一执行。类比：装修工人（tasks）每改一处水电就贴一张「需验收」便签，全部干完后验收员（handlers）拿着便签汇总验收一次，而不是改一处验一次。

--- - hosts: webs   tasks:     - name: 分发配置       copy: src=nginx.conf dest=/etc/nginx/nginx.conf       notify:         - 校验配置            # 同一任务可通知多个 handler，按序执行         - reload nginx     - name: 再改一处参数       lineinfile: path=/etc/nginx/nginx.conf regexp='worker_connections' line='worker_connections 10240'       notify: reload nginx   # 第二次通知同名 handler，最终也只执行一次   handlers:     - name: 校验配置       command: nginx -t      # 配置有错这里失败，后面 reload 不会执行——好事     - name: reload nginx       service: name=nginx state=reloaded

| 要点 | 说明 |
| --- | --- |
| 触发条件 | 对应任务本轮回显为 changed 才触发；ok 不触发 |
| 执行时机 | 所有 tasks 跑完后统一执行（中途失败则不执行） |
| 执行次数 | 同一 handler 一轮只执行一次，多次通知合并 |
| 链式触发 | handler 里也可以 notify 下一个 handler，形成链条 |

- 实用技巧：把校验命令（nginx -t）放在 reload 前面当 handler，坏配置会被拦下——这是「校验→生效」两段式发布的剧本化写法。

## 九、条件与结果控制：when / failed_when / changed_when

```bash
# when：条件为真才执行（支持 facts、注册变量、逻辑运算）
tasks:
  - name: 只在 RedHat 系安装
    dnf: name=nginx state=present
    when: ansible_os_family == "RedHat"
  - name: 多条件与
    debug: msg=big_machine
    when: ansible_memtotal_mb > 4096 and ansible_processor_cores >= 4
  - name: 多条件或
    shell: echo legacy
    when: ansible_hostname == 'web1' or env | default('dev') == 'legacy'

# 注册变量 + when：根据上一条命令的结果决定下一步
  - name: 检查 nginx 是否已装
    command: rpm -q nginx
    register: rpm_out
    failed_when: false          # 查不到不算失败，只是拿到结果
  - name: 未安装才安装
    dnf: name=nginx state=present
    when: rpm_out.rc != 0
```

| 关键词 | 作用 | 一句话记忆 |
| --- | --- | --- |
| when | 控制任务是否执行 | 满足条件才跑 |
| register | 把任务结果存进变量 | 给后面的 when 判断用 |
| failed_when | 自定义「什么算失败」 | 默认看退出码，可改为看输出内容 |
| changed_when | 自定义「什么算变更」 | 压掉永远 changed 的假变更 |
| ignore_errors | 失败也继续往下跑 | 探测类任务常用 |

```bash
# changed_when 实例：探活类 shell 每次回显一样也会标 changed，压掉它
  - name: 服务探活
    shell: curl -s -o /dev/null http://127.0.0.1:8080
    changed_when: false         # 永远显示 ok，不污染 PLAY RECAP
```

## 十、循环全家桶：loop / with_*

```bash
# loop：标准循环（新写法，item 依次取值）
tasks:
  - name: 批量建目录
    file: path={{ item }} state=directory
    loop: ["/data/logs", "/data/conf", "/data/backup"]

# loop + 字典：一次循环拿多个字段
  - name: 批量建用户
    user: name={{ item.name }} shell={{ item.shell }}
    loop:
      - { name: ops, shell: /bin/bash }
      - { name: app, shell: /sbin/nologin }

# with_fileglob：展开本地目录里匹配的文件（批量分发配置神器）
  - name: 分发 conf.d 下所有配置
    copy: src={{ item }} dest=/etc/nginx/conf.d/ backup=yes
    with_fileglob:
      - "./conf.d/*.conf"

# with_lines：用命令的输出当循环列表（动态来源，谨慎用）
  - name: 按清单文件批量加解析
    lineinfile: path=/etc/hosts line="192.168.7.10 {{ item }}"
    with_lines: cat ./hosts.list
```

| 写法 | 数据来源 | 典型用途 |
| --- | --- | --- |
| loop + 列表 | 手写或变量列表 | 批量建目录、装包 |
| loop + 字典 | 字典列表 | 用户、端口等成对参数 |
| with_fileglob | 本地文件通配 | 整目录配置分发 |
| with_lines | 命令输出 | 动态列表（来源可控再用） |

- with_items 是旧写法，效果同 loop；新剧本统一用 loop，读别人的旧剧本认识 with_* 家族即可。

## 十一、roles 完整工程案例：nginx 角色从零搭

```bash
# 目录树（ansible-galaxy init nginx 可自动生成骨架）
project/
├── ansible.cfg
├── inventory/hosts
├── site.yml                     # 主剧本
└── roles/
    └── nginx/
        ├── defaults/main.yml   # 默认变量（优先级低，可被覆盖）
        ├── vars/main.yml       # 角色固定变量（优先级高）
        ├── tasks/main.yml      # 任务主体
        ├── handlers/main.yml
        ├── templates/nginx.conf.j2
        └── files/index.html    # 原样分发的静态文件
```

```bash
# roles/nginx/defaults/main.yml
nginx_port: 8080
nginx_worker: auto

# roles/nginx/tasks/main.yml
---
- name: 安装 nginx
  dnf: name=nginx state=present
- name: 分发配置
  template: src=nginx.conf.j2 dest=/etc/nginx/nginx.conf
  notify: reload nginx
- name: 分发首页
  copy: src=index.html dest=/usr/share/nginx/html/index.html
- name: 启动并自启
  service: name=nginx state=started enabled=yes

# roles/nginx/handlers/main.yml
---
- name: reload nginx
  service: name=nginx state=reloaded

# roles/nginx/templates/nginx.conf.j2
worker_processes {{ nginx_worker }};
server {
    listen {{ nginx_port }};
    root /usr/share/nginx/html;
}

# site.yml（主剧本，两行核心）
---
- hosts: webs
  roles:
    - nginx
```

- 约定即规则：tasks/main.yml、handlers/main.yml 这些文件名是固定的；role 内部引用模板/文件只写文件名不写路径——Ansible 自动去 templates/ 和 files/ 找，这就是「各归各位」的红利。

## 十二、性能调优深挖：facts 缓存 / free 策略 / mitogen

| 调优手段 | 原理 | 配置方法 |
| --- | --- | --- |
| facts 缓存 | setup 采集结果存起来，下次直接读 | gathering=smart + fact_caching=jsonfile（redis 更强） |
| free 策略 | 默认 linear 是最慢机器拖住全场；free 是谁跑完谁领下一个任务 | play 里写 strategy: free |
| forks 调大 | 并发翻倍 | ansible.cfg 里 forks=20~50 |
| pipelining | SSH 往返减半 | [ssh_connection] pipelining=True |
| mitogen 加速器 | 用持久化进程替代每次 SSH+python 启动开销，速度可翻倍 | 第三方插件，strategy_plugins 指向后启用 |

```bash
# facts 缓存（写进 ansible.cfg）
[defaults]
gathering = smart
fact_caching = jsonfile
fact_caching_connection = /tmp/ansible_facts
fact_caching_timeout = 86400        # 缓存 1 天

# free 策略（写在 play 级别）
---
- hosts: webs
  strategy: free                    # 各主机互不等待，整体完成更快
  tasks:
    - name: 批量升级
      dnf: name=* state=latest
```

- 选型提示：facts 缓存适合机器多、facts 变化少的场景；strategy: free 适合任务间无严格顺序依赖的批量操作；mitogen 属于锦上添花，先做好前三项再考虑。

## 十三、企业级部署 Playbook 全文逐行解读

下面是一份「新机器上线标准化」剧本（生产常叫 bootstrap.yml），覆盖：初始化→加固→装服务→验证。新机器到手一条命令完成全部标准化动作，这就是 Playbook 的价值——把 SOP 变成代码。

--- - name: 新机器标准化上线   hosts: new                        # 清单里专门标「新机器」的组   vars:     app_port: 8080   tasks:     - name: 关闭并禁用防火墙（内网区，有硬件防火墙兜底）       systemd: name=firewalld state=stopped enabled=no       tags: init     - name: 关闭 SELinux（写配置，重启后生效）       lineinfile: path=/etc/selinux/config regexp='^SELINUX=' line='SELINUX=disabled'       tags: init     - name: 创建运维账号       user: name=ops shell=/bin/bash state=present       tags: init     - name: 下发运维公钥       authorized_key: user=ops key={{ lookup('file', './ops.pub') }}       tags: init     - name: 安装基础工具包       dnf: name={{ item }} state=present       loop: [vim, wget, curl, htop, unzip]       tags: pkg     - name: 部署应用包       unarchive: src=app.tar.gz dest=/opt/       tags: app     - name: 启动应用       service: name=app state=started enabled=yes       tags: app     - name: 验证端口       wait_for: port={{ app_port }} timeout=60       tags: app     - name: 汇报结果       debug: msg="{{ inventory_hostname }} 上线完成，端口 {{ app_port }} 已就绪"

```bash
# 执行方式（预检→演练→真跑→只跑某段）：
ansible-playbook bootstrap.yml --syntax-check    # ① 语法预检
ansible-playbook bootstrap.yml -C                # ② 演练（check 模式），不真改
ansible-playbook bootstrap.yml                   # ③ 真跑
ansible-playbook bootstrap.yml --tags app        # ④ 只重跑应用段
```

| 逐段解读 | 设计意图 |
| --- | --- |
| hosts: new | 新机器单独成组，与存量机器隔离操作 |
| vars + tags 双保险 | 端口集中改变量；tag 支持「只重跑某段」 |
| systemd 关防火墙 | state=stopped + enabled=no 一条管当下和开机 |
| lookup('file', ...) | 从管理机读公钥文件内容注入任务 |
| wait_for 收尾 | 把「验证」也写进剧本，跑完即自证成功 |

## 十四、高频面试题（本课范围）

| 问题 | 答题要点 |
| --- | --- |
| -e 传入的变量为什么最大？ | extra vars 优先级最高，任何文件里定义的同名变量都会被它覆盖 |
| handlers 什么时候执行？ | tasks 全部跑完后执行；对应任务 changed 才触发，同名只跑一次 |
| loop 和 with_items 区别？ | 功能等价；loop 是新标准，with_* 是旧语法 |
| roles 目录约定了哪些子目录？ | tasks/handlers/defaults/vars/templates/files/meta，文件名固定 |
| 怎么给 Playbook 提速？ | facts 缓存、strategy: free、调 forks、pipelining、mitogen |
| -C 参数的作用？ | check 模式演练，只报告会改什么不真改，上线前必做 |

## 十五、调试与精准执行技巧

```bash
# 语法预检（不碰任何机器）
ansible-playbook site.yml --syntax-check
# 列出会命中哪些主机（防止误伤生产）
ansible-playbook site.yml --list-hosts
# 列出剧本里全部 tag
ansible-playbook site.yml --list-tags
# 从某个任务开始接着跑（长剧本中断后续跑）
ansible-playbook site.yml --start-at-task='启动应用'
# 只对一台机器执行（灰度验证）
ansible-playbook site.yml --limit 192.168.7.51
# 详细输出定位变量问题：-v 基本，-vv 更详细，-vvv 到连接级
ansible-playbook site.yml -v
```

| 场景 | 工具/参数 |
| --- | --- |
| 改完 YAML 先查语法 | --syntax-check |
| 想知道会动哪些机器 | --list-hosts / --limit |
| 长剧本中途失败 | --start-at-task 接着跑 |
| 变量值不对 | debug 模块 + -vv 看合并过程 |
| 只想跑某一段 | --tags / --skip-tags |

- 灰度纪律：新剧本永远先 --limit 一台跑通，再放全组——生产事故里「剧本第一次跑就全量执行」是高频原因。

## 十六、剧本组织进阶：import_tasks 与 include_tasks

剧本一长就该拆文件。拆分有两个关键字：import_tasks（静态导入，解析时展开，像「把内容复制进来」）和 include_tasks（动态包含，跑到那一步才加载，像「运行时再翻页」）。类比：import 是把参考书内容抄进笔记本，include 是笔记本里夹一张「此处查阅第 X 页」的纸条。

| 对比项 | import_tasks | include_tasks |
| --- | --- | --- |
| 加载时机 | 剧本解析时（静态） | 执行到该任务时（动态） |
| tags 处理 | 子任务的 tags 在解析期合并 | 继承 include 那一行的 tags |
| when 条件 | 作用于每个子任务 | 只作用于 include 本身 |
| 适用场景 | 固定流程拆文件好维护 | 按条件决定是否加载某段 |

```bash
# 主剧本按阶段拆文件（工程化推荐）
---
- hosts: webs
  tasks:
    - name: 初始化阶段
      import_tasks: tasks/init.yml      # 静态导入，--list-tasks 能看到全部子任务
    - name: 部署阶段
      import_tasks: tasks/deploy.yml

# tasks/init.yml
---
- name: 建目录
  file: path=/data/app state=directory
- name: 建用户
  user: name=app state=present shell=/sbin/nologin

# 动态包含示例：只有升级时才加载回滚预案
  - name: 需要时加载回滚预案
    include_tasks: tasks/rollback.yml
    when: do_rollback | default(false) | bool
```

- 新手建议：先用 import_tasks 拆文件（行为直观、tags 好预测），include_tasks 等遇到「条件加载」需求再上。

## 十七、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 剧本骨架 | hosts + tasks + handlers，两个空格缩进 |
| handlers | notify 才跑，且一轮只跑一次 |
| 模板 | *.j2 + {{ 变量 }}，facts 免费拿主机信息 |
| 预检三连 | --syntax-check → -C 演练 → 再真跑 |

口诀：YAML 缩进两空格，tasks 逐步 handlers 等；j2 模板变量嵌，roles 分工各归位；forks 开大跑得快，syntax check 先预演。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
