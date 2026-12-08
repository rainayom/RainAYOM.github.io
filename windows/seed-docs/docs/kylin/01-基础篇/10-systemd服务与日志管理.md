---
tags:
  - kylin
  - v10
  - systemd
  - 服务管理
---

# 实战03 systemd 服务与日志管理

写一个能开机自启、挂了自动拉起、日志一条命令查全的服务，靠的就是 systemd。这一篇覆盖 unit 文件逐段写法、systemctl 全套命令、timer 定时任务、journald 日志检索和最常见的 5 个排错坑。

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3（systemd 249）；节点 IP 从 `192.168.7.50` 起（见首页节点规划表）。

> 目标：把任何一个程序——自研服务、启动脚本、定时备份——交给 systemd 托管，做到开机自启、挂了自动拉起、日志一条命令查全。

## 一、systemd 是什么

一句话：PID 1 进程，负责开机启动流程、服务托管、日志收集、定时任务、资源限制。

对比老式 SysV init（`/etc/init.d/` + `service` + `chkconfig`）：

| 维度 | SysV init | systemd |
| --- | --- | --- |
| 启动方式 | 串行执行脚本 | 并行启动，按依赖排图 |
| 服务定义 | shell 脚本，自己写 start/stop | 声明式 unit 文件，统一规范 |
| 依赖关系 | 靠脚本里 sleep 硬等 | `After` / `Requires` 显式声明 |
| 进程守护 | 无，挂了就挂了 | `Restart=` 自动拉起 |
| 日志 | 各服务自己写文件 | journald 统一收集，`journalctl` 查 |
| 定时任务 | cron | `.timer` 单元（仍兼容 cron） |
| 资源限制 | ulimit / cgroup 手写 | `MemoryMax` / `CPUQuota` 一行搞定 |

开机流程简版：`BIOS → bootloader(grub) → kernel → initramfs → systemd(PID 1) → default.target → 各 service/timer`。

## 二、核心概念：unit 与 target

systemd 把一切可管理对象都叫 **unit（单元）**，用后缀区分类型：

| 后缀 | 类型 | 用途 | 例子 |
| --- | --- | --- | --- |
| `.service` | 服务 | 常驻进程、一次性任务 | `nginx.service` |
| `.timer` | 定时器 | 替代 cron | `backup.timer` |
| `.socket` | 套接字 | 按连接触发服务（按需启动） | `docker.socket` |
| `.target` | 目标 | 一组 unit 的集合，等价"运行级别" | `multi-user.target` |
| `.mount` / `.automount` | 挂载 | 管理挂载点 | `data.mount` |
| `.path` | 路径 | 文件变化触发 | `spool.path` |
| `.slice` | 资源组 | cgroup 分组限额 | `system.slice` |

**unit 文件存放的三个目录，优先级从高到低**（同名文件高优先级覆盖低的）：

| 路径 | 谁来写 | 说明 |
| --- | --- | --- |
| `/etc/systemd/system/` | 运维自己 | 自建服务、override 覆盖，**推荐唯一入口** |
| `/run/systemd/system/` | 运行时生成 | 重启即消失，临时用 |
| `/usr/lib/systemd/system/`（`/lib/systemd/system` 是它的软链） | 软件包安装 | 包管理器产物，**不要手改**，升级会被覆盖 |

要改软件自带的服务，正确做法是 `systemctl edit` 生成 drop-in（见第九节），而不是改 `/usr/lib` 下的原文件。

## 三、systemctl 常用命令

服务生命周期：

```bash
systemctl start nginx            # 启动
systemctl stop nginx             # 停止
systemctl restart nginx          # 重启（进程重建，连接断）
systemctl reload nginx           # 重载配置（进程不重建，需服务自身支持）
systemctl reload-or-restart nginx # 支持 reload 就 reload，否则 restart
systemctl status nginx           # 状态（含最近 10 行日志、PID、CGroup）
```

开机自启（enable 和 start 是两件独立的事，这是新手第一个坑）：

```bash
systemctl enable nginx           # 只建开机自启软链，不启动
systemctl disable nginx          # 取消开机自启，不停止
systemctl enable --now nginx     # 建软链 + 立即启动（最常用）
systemctl disable --now nginx    # 取消自启 + 立即停止
systemctl is-enabled nginx       # enabled / disabled / static / masked
systemctl is-active nginx        # active / inactive / failed
systemctl mask nginx             # 彻底屏蔽：连手动 start 都不许（比 disable 狠）
systemctl unmask nginx           # 解封
```

查询与批量操作：

```bash
systemctl list-units --type=service --state=running   # 当前运行中的服务
systemctl list-unit-files --type=service --state=enabled  # 所有开机自启项
systemctl --failed                                   # 只看失败单元（排障第一命令）
systemctl cat nginx                                  # 打印 unit 内容 + 所有 drop-in
systemctl show nginx -p MainPID -p ExecStart         # 看某个属性的实际值
systemctl daemon-reload                              # 改完 unit 文件必须执行
systemctl list-dependencies nginx --reverse          # 谁依赖我
systemctl list-dependencies multi-user.target        # 这个 target 拉起什么
```

target 与启动性能：

```bash
systemctl get-default                 # 当前默认 target
systemctl set-default multi-user.target   # 设默认（等价旧版 修改 inittab 的 3）
systemctl isolate rescue.target       # 临时切换（单用户排障）
systemd-analyze                       # 总启动耗时
systemd-analyze blame | head -10      # 哪个服务最慢
systemd-analyze critical-chain        # 关键路径（串行阻塞点）
```

旧运行级别与 target 对照：

| 运行级别 | target | 含义 |
| --- | --- | --- |
| 0 | `poweroff.target` | 关机 |
| 1 / S | `rescue.target` | 单用户 |
| 3 | `multi-user.target` | 多用户命令行（服务器默认） |
| 5 | `graphical.target` | 图形界面 |
| 6 | `reboot.target` | 重启 |

### 用户级服务（不占 root）

systemd 除系统实例（`system`）外，每个登录用户还有一个 `user` 实例，unit 目录也是两套：

| 路径 | 谁来写 | 生效范围 |
| --- | --- | --- |
| `/usr/lib/systemd/user/` | 软件包安装 | 所有用户，升级会被覆盖 |
| `/etc/systemd/user/` | 管理员 | 所有用户，优先级更高 |
| `~/.config/systemd/user/` | 用户自己 | 只对自己生效（个人服务放这里） |

自己的脚本、开发环境这类服务不必占 root，也不需要写进 `/etc`：

```bash
mkdir -p ~/.config/systemd/user
vim ~/.config/systemd/user/mydemo.service      # 内容同样是 Unit/Service/Install 三段

systemctl --user daemon-reload
systemctl --user enable --now mydemo
systemctl --user status mydemo --no-pager
journalctl --user -u mydemo -f
```

两个前提差异：

- 用户级 unit 里不要写 `User=` / `Group=`（本来就是当前用户），`WantedBy=` 一般写 `default.target`。
- 用户服务默认**跟着登录会话走**，SSH 一断就被停。要常驻/开机即起，给它开 linger：

```bash
loginctl enable-linger appuser                 # 该用户不必登录也常驻
loginctl show-user appuser | grep Linger       # Linger=yes 才算生效
```

## 四、unit 文件三段结构

一个最小可用的服务单元：

```ini
[Unit]
Description=Demo 业务服务
Documentation=https://example.com/demo
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=appuser
Group=appuser
WorkingDirectory=/opt/demo
Environment=APP_ENV=prod
EnvironmentFile=-/etc/sysconfig/demo
ExecStart=/opt/demo/bin/demo -c /opt/demo/conf/app.yaml
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=3
LimitNOFILE=65535
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### 4.1 `[Unit]` 段：身份与依赖

| 指令 | 作用 | 备注 |
| --- | --- | --- |
| `Description` | 人类可读描述，`status` 里显示 | 写清楚干什么、给谁用 |
| `Documentation` | 文档链接（可选） | 指向内部 wiki 或配置说明 |
| `After` / `Before` | 仅控制**启动顺序**，不保证对方启动成功 | 最常用的 `After=network-online.target` |
| `Requires` | 强依赖：对方启动失败则本服务也失败 | 慎用，容易连锁失败 |
| `Wants` | 弱依赖：对方失败不影响本服务 | 推荐用它代替 Requires |
| `Conflicts` | 互斥：启动本服务会先停对方 | 如两个监听同端口的服务 |
| `ConditionPathExists` | 条件启动：路径不存在则跳过（不算失败） | `ConditionPathExists=/etc/demo.conf` |
| `StartLimitIntervalSec` / `StartLimitBurst` | 限流：N 秒内最多重启 M 次 | 新版在 `[Unit]`，CentOS 7 写在 `[Service]` |

### 4.2 `[Service]` 段：怎么跑

`Type=` 决定 systemd 如何判断"服务已启动成功"，选错会出现 `start` 卡住或状态假 active：

| Type | 适用场景 | 启动判定 | 典型例子 |
| --- | --- | --- | --- |
| `simple` | 前台常驻进程（默认） | fork 完即认为成功 | `ExecStart=/usr/bin/python3 app.py` |
| `exec` | 同 simple，但等 exec 成功才返回 | 进程 exec 成功 | 大同小异，推荐 |
| `forking` | 自己 daemon 化、父进程退出 | 父进程退出即成功，需配 `PIDFile=` | 老式 Tomcat、部分自研程序 |
| `oneshot` | 一次性任务，跑完就退出 | 进程退出（且 `RemainAfterExit=yes` 才保持 active） | 初始化脚本、挂载 |
| `notify` | 程序主动调 `sd_notify` 报告就绪 | 收到 READY=1 | 支持 systemd 通知的服务 |
| `dbus` | 通过 D-Bus 激活 | 总线名出现 | 桌面类服务 |
| `idle` | 等其它任务都跑完再启动 | 同 simple | 想让自己输出不混进别的服务日志时用 |

常用执行指令：

| 指令 | 作用 |
| --- | --- |
| `ExecStart` | 启动命令，**必须绝对路径**；多条则每条都拉起，不能写 `;` 串联 |
| `ExecStartPre` / `ExecStartPost` | 启动前/后的钩子命令（可多条） |
| `ExecStop` | 停止命令；不写则默认发 SIGTERM |
| `ExecStopPost` | 停止之后再执行的清理命令（收尾：删锁文件、清临时目录） |
| `ExecReload` | `systemctl reload` 调用的命令，通常 `/bin/kill -HUP $MAINPID` |
| `WorkingDirectory` | 工作目录，服务里的相对路径以它为准 |
| `User` / `Group` | 降权运行（强烈建议，别用 root 跑业务） |
| `Environment` / `EnvironmentFile` | 环境变量；`EnvironmentFile` 前加 `-` 表示文件不存在也不报错 |
| `Restart` | 自动拉起策略，见下表 |
| `RestartSec` | 重启前等待秒数（默认 100ms，太短会疯狂刷日志） |
| `TimeoutStopSec` | 停止超时，超时后强杀 |
| `KillMode` | 停止时杀谁，四种取值见下表 |
| `LimitNOFILE` | 文件句柄上限，等价 `ulimit -n`（Nginx/Java 必调） |
| `PIDFile` | `Type=forking` 时指认 pid 文件路径 |
| `RemainAfterExit` | `oneshot` 退出后仍显示 active |
| `StandardOutput` / `StandardError` | `journal`（默认）/ `file:` 路径 / `null` |

`Restart=` 取值：

| 值 | 什么时候拉起 |
| --- | --- |
| `no` | 从不（默认） |
| `always` | 只要退出就拉起（含正常退出） |
| `on-failure` | 非 0 退出码、被信号杀、超时、看门狗触发 |
| `on-abnormal` | 被信号杀、超时、看门狗（正常 exit 不拉） |
| `on-abort` | 仅收到未被捕获的信号而终止时拉起（更窄） |
| `on-success` | 仅正常退出时拉起（少见） |
| `on-watchdog` | 仅看门狗超时 |

`KillMode=` 取值（决定 `systemctl stop` 时杀的范围，杀不干净就会残留进程占端口）：

| 值 | 行为 | 用在哪 |
| --- | --- | --- |
| `control-group`（默认） | 杀掉该服务 cgroup 内所有进程 | 绝大多数服务 |
| `process` | 只杀 `ExecStart` 的主进程 | 需要自己管理子进程的老程序 |
| `mixed` | 主进程收 SIGTERM，其余子进程收 SIGKILL | 子进程不响应 TERM 时 |
| `none` | 只执行 ExecStop，不发信号 | 由服务自己保证优雅退出 |

### 4.3 `[Install]` 段：开机怎么挂

| 指令 | 作用 |
| --- | --- |
| `WantedBy=multi-user.target` | 最常用：多用户模式启动时拉起（enable 就是给这个 target 的 wants 目录建软链） |
| `Alias=` | 给 unit 起别名，如 `Alias=nginx.service` |
| `Also=` | 同时 enable 另一个 unit（service + timer 配套时用） |

`systemctl enable` 干的活其实就一句：在 `/etc/systemd/system/multi-user.target.wants/` 下建符号链接指向 unit 文件。所以手工拷 unit 到 `/etc/systemd/system/` 后必须 `enable` 才开机自启。

## 五、实战一：把自研程序做成系统服务

场景：程序放在 `/opt/demo`，以 `appuser` 跑，配置在 `/opt/demo/conf/app.yaml`，挂了要自动拉起。

第 1 步，建运行用户与目录：

```bash
useradd -r -s /sbin/nologin appuser
mkdir -p /opt/demo/{bin,conf,logs}
chown -R appuser:appuser /opt/demo
```

第 2 步，写 unit 文件 `/etc/systemd/system/demo.service`：

```bash
cat > /etc/systemd/system/demo.service <<'EOF'
[Unit]
Description=Demo 业务服务 (8080)
After=network-online.target
Wants=network-online.target
StartLimitIntervalSec=60
StartLimitBurst=5

[Service]
Type=simple
User=appuser
Group=appuser
WorkingDirectory=/opt/demo
Environment=JAVA_OPTS=-Xms512m -Xmx512m
EnvironmentFile=-/etc/sysconfig/demo
ExecStart=/opt/demo/bin/demo -c /opt/demo/conf/app.yaml
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=5
LimitNOFILE=65535
TimeoutStopSec=30
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
```

如果程序本身是个"启动脚本"（脚本里 `nohup ... &` 把真正进程甩到后台、自己就退出了），`Type=simple` 会立刻判定服务已退出，出现 `activating` 或反复重启。两种改法任选其一：把脚本末尾改成前台 `exec /opt/demo/bin/demo -c ...`（推荐，保持 `simple`）；或保留脚本写法，改 `Type=forking` 并配 `PIDFile=/run/demo.pid`（脚本里要把子进程 pid 写进这个文件）。

第 3 步，权限收紧（unit 文件不该让普通用户改）：```bash
chown root:root /etc/systemd/system/demo.service
chmod 644 /etc/systemd/system/demo.service
```

第 4 步，加载并启动：

```bash
systemctl daemon-reload          # 新增/修改 unit 后必须执行，否则找不到或跑的是旧内容
systemctl enable --now demo
systemctl status demo --no-pager
```

第 5 步，验证自愈与开机自启：

```bash
# 自愈：杀掉主进程，看是否 5 秒后被拉起
systemctl show demo -p MainPID --value | xargs -r kill -9
sleep 8 && systemctl is-active demo          # 期望 active

# 开机自启：确认软链已建
ls -l /etc/systemd/system/multi-user.target.wants/demo.service

# 真重启验证（实验机可做）
reboot
```

一次性任务（`oneshot`）写法差别只在这几行：

```ini
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/opt/demo/bin/init.sh
```

`oneshot` 没有常驻进程，`Restart=always` 对它无意义。

## 六、实战二：timer 定时任务（替代 cron）

`.timer` 负责"什么时候跑"，配套的 `.service` 负责"跑什么"。两者同名放同一目录。

要执行的脚本 `/opt/demo/bin/backup.sh`（自己加 `chmod +x`），配 `/etc/systemd/system/demo-backup.service`：

```ini
[Unit]
Description=Demo 数据备份（由 timer 触发）

[Service]
Type=oneshot
User=appuser
ExecStart=/opt/demo/bin/backup.sh
Nice=10
IOSchedulingClass=best-effort
IOSchedulingPriority=7
```

配 `/etc/systemd/system/demo-backup.timer`：

```ini
[Unit]
Description=每天 03:30 备份 Demo 数据

[Timer]
OnCalendar=*-*-* 03:30:00
Persistent=true
RandomizedDelaySec=300
Unit=demo-backup.service

[Install]
WantedBy=timers.target
```

关键参数：

| 指令 | 作用 |
| --- | --- |
| `OnCalendar=` | 绝对时间，日历表达式；`Persistent=true` 表示关机期间错过的任务开机后补跑 |
| `OnBootSec=` | 开机后多久开始（`5min`） |
| `OnUnitActiveSec=` | 上次运行后隔多久再跑（`1h`），配合 `OnBootSec` 做"每 N 小时" |
| `RandomizedDelaySec=` | 随机抖动，避免几十台机器同时压后端 |
| `Unit=` | 指定触发的 service（默认同名） |
| `AccuracySec=` | 精度（默认 1min，调小会更耗电） |

`OnCalendar` 写法：

| 表达式 | 含义 |
| --- | --- |
| `*-*-* 03:30:00` | 每天 03:30 |
| `Mon..Fri 09:00` | 周一至周五 09:00 |
| `Mon 04:00` | 每周一 04:00 |
| `*-*-01 02:00:00` | 每月 1 号 02:00 |
| `hourly` / `daily` / `weekly` / `monthly` | 简写 |
| `*:0/15` | 每 15 分钟（0、15、30、45 分） |

写完先验证表达式对不对，别等到凌晨才发现没跑：

```bash
systemd-analyze calendar "Mon..Fri 09:00"        # 打印下次触发时间
systemd-analyze calendar "*-*-* 03:30:00" --iterations=3
```

启用与检查：

```bash
systemctl daemon-reload
systemctl enable --now demo-backup.timer
systemctl list-timers --all | grep demo          # NEXT / LAST / 剩余时间 一目了然
systemctl start demo-backup.service              # 手动跑一次验证脚本本身
journalctl -u demo-backup.service -n 30 --no-pager
```

注意：`enable` 的是 **timer**，不是 service；service 由 timer 触发，不要给它加 `[Install]`。

## 七、journald 日志：一条命令查全机器

systemd 把 stdout/stderr、内核日志、syslog 全部收进 journal（二进制、带结构化字段），`journalctl` 检索。

最常用组合：

```bash
journalctl -u nginx -f                       # 跟踪某个服务（排障常驻窗口）
journalctl -u nginx --since "10 min ago"     # 最近 10 分钟
journalctl -u nginx --since "2026-12-04 09:00" --until "2026-12-04 10:00"
journalctl -p err -b                         # 本次开机所有 error 及以上
journalctl -b -1                             # 上一次开机的日志（崩溃后排查神器）
journalctl -k                                # 只看内核（等价 dmesg）
journalctl -n 50 --no-pager                  # 最后 50 行，不分页
journalctl -xeu nginx                        # 带解释、带 unit 上下文的错误（最实用）
journalctl _PID=1234                         # 按进程号
journalctl -u nginx -o json-pretty | head    # 结构化输出，方便 jq 处理
```

| 参数 | 含义 |
| --- | --- |
| `-u` | 按 unit 过滤（可写多个） |
| `-p` | 级别：`emerg/alert/crit/err/warning/notice/info/debug` |
| `-b` / `-b -1` | 本次 / 上次开机 |
| `--since` / `--until` | 时间范围，支持 `"2 hours ago"` 相对写法 |
| `-f` | 跟随输出（类似 `tail -f`） |
| `-n` | 行数 |
| `-x` | 追加 explain 提示 |
| `-o` | 输出格式：`short`/`verbose`/`json`/`json-pretty` |

**默认日志重启就丢**（存在 `/run/log/journal`，内存盘）。要持久化：

```bash
mkdir -p /var/log/journal
systemd-tmpfiles --create --prefix /var/log/journal
systemctl restart systemd-journald
journalctl --disk-usage                 # 当前占用
```

或在 `/etc/systemd/journald.conf` 里显式写：

```ini
[Journal]
Storage=persistent
SystemMaxUse=2G
SystemMaxFileSize=200M
MaxRetentionSec=30day
ForwardToSyslog=no
```

然后 `systemctl restart systemd-journald`。清理旧日志（不想等自动轮转）：

```bash
journalctl --vacuum-time=7d      # 只留 7 天
journalctl --vacuum-size=500M    # 只留 500M
```

## 八、资源限制与轻量加固

`[Service]` 段里直接写（推荐）：

```ini
[Service]
MemoryMax=1G              # 内存硬上限，超了 OOM 杀本服务（cgroup v2 / systemd 240+）
MemoryHigh=800M           # 软上限，超了先限速回收
CPUQuota=150%             # 最多用 1.5 个核
TasksMax=512              # 进程/线程数上限
LimitNOFILE=65535
IOWeight=100              # IO 权重（相对值）
```

CentOS 7（systemd 219，cgroup v1）用旧名：`MemoryLimit=`、`CPUShares=`，且需要 `systemctl daemon-reload` 后重启服务生效。

不改 unit 文件、临时调限额：

```bash
systemctl set-property demo MemoryMax=2G CPUQuota=200%
systemctl show demo -p MemoryMax -p CPUQuota
```

（`set-property` 会写进 `/etc/systemd/system/demo.service.d/50-*.conf`，持久有效。）

安全加固项（服务只需读文件时加上，越权面立刻收窄）：

| 指令 | 效果 |
| --- | --- |
| `ProtectSystem=strict` | 整个 `/usr`、`/boot`、`/etc` 只读 |
| `ProtectHome=true` | 屏蔽 `/home`、`/root` |
| `PrivateTmp=true` | 独立 `/tmp`，互不可见 |
| `NoNewPrivileges=true` | 禁止提权（setuid 失效） |
| `ReadWritePaths=/var/lib/demo` | 配合 `ProtectSystem=strict` 开放必要写目录 |

## 九、改别人写的 unit：drop-in 覆盖

不要 `vim /usr/lib/systemd/system/nginx.service`。正确姿势是生成覆盖片段：

```bash
systemctl edit nginx            # 生成 /etc/systemd/system/nginx.service.d/override.conf
```

编辑器里只写要改的段，例如把句柄数调大：

```ini
[Service]
LimitNOFILE=65535
```

保存后：

```bash
systemctl daemon-reload
systemctl restart nginx
systemctl cat nginx             # 确认原文件 + override 叠加后的最终内容
```

要整份替换而不是叠加，用 `systemctl edit --full nginx`（会复制完整 unit 到 `/etc/systemd/system/`）。只想临时试一次、重启就还原，用 `systemctl edit --runtime nginx`（写 `/run`）。

**改了 unit 但没生效？** 99% 是漏了 `daemon-reload`。systemd 只在 reload 时重新读盘。

## 十、排错：5 个最常见的坑

第 1 步永远是这两条：

```bash
systemctl status demo --no-pager      # 看 Active 行、Process 行、最后几行日志
journalctl -xeu demo -n 50 --no-pager # 看完整报错与 explain 提示
```

`status` 输出怎么读：

| 看到 | 含义 | 下一步 |
| --- | --- | --- |
| `Active: inactive (dead)` | 没运行 | `systemctl start` 后立刻看日志 |
| `Active: failed (Result: exit-code)` | 进程非 0 退出 | 手动执行 `ExecStart` 那条命令，复现报错 |
| `Active: activating (auto-restart)` | 正在被反复拉起 | 看 `Restart=` 与 `StartLimitBurst`，先修根因 |
| `status=203/EXEC` | 找不到或不可执行 `ExecStart` | 查路径、`chmod +x`、SELinux 上下文 |
| `status=1/FAILURE` | 程序自己报错退出 | 手动跑命令，看程序自己的 stdout |
| `code=killed, signal=KILL` | 被 OOM 杀 | `dmesg -T \| grep -i oom`，调 `MemoryMax` |

五个高频坑：

1. **`ExecStart` 没写绝对路径** → `203/EXEC`。`/usr/bin/python3` 而非 `python3`。
2. **改了 unit 没 `daemon-reload`** → 状态跟文件对不上，或提示 unit not found。
3. **`Type=forking` 却没 `PIDFile=`** → 状态永远 `activating`，或 stop 杀不掉。
4. **`User=` 降权后目录没权限** → 服务启动即退出，日志里 `Permission denied`；`chown -R appuser /opt/demo`、日志目录同理。
5. **端口被占或 SELinux 拦** → `ss -lntp | grep :8080` 查占用；`getenforce`、`ausearch -m avc -ts recent` 查 SELinux 拒绝。

排查完的收尾动作：

```bash
systemctl reset-failed demo     # 清掉 failed 计数，否则被 StartLimit 卡住不再拉起
```

## 十一、上线一个服务的标准清单

照着走，不漏项：

1. 建专用用户（`useradd -r -s /sbin/nologin appuser`），目录属主给它。
2. 程序放 `/opt/<名>/`，配置 `/opt/<名>/conf/`，日志走 journal（或不写文件）。
3. unit 写进 `/etc/systemd/system/<名>.service`，`chmod 644`、属主 root。
4. `systemctl daemon-reload` → `systemctl enable --now <名>`。
5. `systemctl status` 确认 `active (running)`，`journalctl -u` 无报错。
6. 杀进程验证自动拉起；`reboot` 验证开机自启；`systemctl list-unit-files --state=enabled` 复核。
7. 定时任务用 `.timer`，`systemd-analyze calendar` 验表达式，`systemctl list-timers` 复核。
8. 日志持久化：`/var/log/journal` + `SystemMaxUse`，别让 journal 吃满根分区。

速查口诀：**写 unit 三段落（Unit/Service/Install），改完必须 daemon-reload；enable 建链、start 起进程，两件事别混；Restart 拉起、LimitNOFILE 调句柄，203/EXEC 就查绝对路径。**


## 十二、麒麟 V10 上要留意的三点

**① 旧命令别写进脚本。** `service nginx restart`、`chkconfig --list` 在 Kylin V10 上要么被转成 systemctl 调用、要么根本不存在（`ntsysv` 已移除）。脚本、文档、交接清单一律写 `systemctl`；查开机项用 `systemctl list-unit-files --type=service --state=enabled`。

**② 改系统自带服务，走 drop-in，别直接编辑。** Kylin 带 kysec 安全增强，会在文件层保护 `/usr`、`/etc` 下的系统文件，直接改 `/usr/lib/systemd/system/nginx.service` 可能报 `Operation not permitted`，就算改成功也会在升级包时被覆盖。用 `systemctl edit nginx` 生成 `/etc/systemd/system/nginx.service.d/override.conf`，既绕开保护又持久。kysec 状态可用 `getstatus` 查看（系统未装该命令则跳过）。

**③ 麒麟自带的系统服务不要随手 disable。** `systemctl list-units --type=service --state=running` 里名字带 `ky`、`kylin`、`kysec` 的属于安全/授权组件，停掉可能影响登录与文件完整性校验。要停先确认依赖：`systemctl list-dependencies 服务名 --reverse`。

顺带一个 systemd 家族的命令，Kylin 上做时间同步用它就够：

```bash
timedatectl                      # 看时区、NTP 是否开启
timedatectl set-timezone Asia/Shanghai
timedatectl set-ntp true         # 交给 chronyd 持续校时
systemctl status chronyd         # 校时服务本身的状态
```
