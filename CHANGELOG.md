# 变更日志

## v1.3.0 — 2026-12-07

> 从 v1.2.0 到此版本，共 383 个文件变更、约 3.4 万行新增。主题是「知识库成型」：麒麟课程与项目实战两条线补齐，旧的一级目录归一，顺带修掉一批渲染问题。

### 新增

- **麒麟 V10 课程笔记整套上线**（`docs/kylin/`，6 章 52 篇）：基础篇 10 课、Web 与数据库 7 课、监控与自动化 10 课、容器与云原生 10 课、安全与性能 4 课、日志平台 4 课。每篇带 `!!! note "实验环境"` 与章节路线，命令按麒麟 V10 SP3 实机口径写。
- **Shell 脚本编程** 3 篇：基础语法、流程结构、函数与正则表达式，另配索引页。
- **项目实战线**（`docs/project/`）五篇：
  - 01 统一底层基座（docker-ce + `openeuler-ssh` 镜像 + 可 SSH 的容器）
  - 02 Portainer 管理台（中文社区汉化版）
  - 03 一键部署脚本（4 个幂等脚本）
  - 04 KVM 虚拟化平台 + WebVirtCloud 面板
  - 05 mall 电商全栈传统部署与监控（1822 行，21 个组件的官网下载汇总表 + systemd 单元 + Prometheus/Grafana 全链路）
- **Linux 运维 · Web 服务** 6 篇：Nginx 入门与安装、常用模块、反向代理与负载均衡、HTTPS 配置、Location 匹配与 Rewrite、LNMP 架构部署。
- **Linux 运维 · 其他**：网络/HTTP 协议基础、Rsync 与 lsync 文件同步、`linux基础/6` 实验环境准备、`linux基础/7` SSH 远程连接与免密登录、`linux基础/8` systemd 服务与日志管理。

### 重构

- `Linux基础教程/` 并入 `Linux运维/`：原 1–5 号平移为 `linux基础/`，整体改为 7 个子域——`linux基础`、`Web服务`、`网络`、`数据库与中间件`、`容器与云原生`、`自动化与监控`、`项目练习`；旧目录的 0、6–11 号文件与 index 下线，避免两套目录并存。
- 一级目录 `ansible/`（4 篇）、`网络/`（2 篇）迁入 `Linux运维/` 对应子域，站点导航由 4 个一级入口收敛。

### 修复

- **麒麟课程 42 篇笔记的代码块被压成一行**：docx→md 转换丢了段内软换行（`<w:br/>`），同一段落里的多行命令挤成一整行（典型：`mysql>` 会话 12 行合成 1 行 629 字符、注释与命令粘在一起）。回到 `/tmp/kylin_src/lesson_*.docx` 按 `document.xml` 里 `<w:br/>` 的位置还原分行并补围栏，**合计新增 94 个代码块、涉及 44 个文件**；缩进丢失的 yaml/xml 用 docx 原文行重建，跨文件的 IP 差异（`.101.128` 与 `.7.50`）用归一化后模糊匹配兜住，保留原文「麒麟 V10」等措辞。
- `02-Web与数据库/08-Nginx入门与安装.md` 中裸写的 `<h1>` 被主题当 HTML 解析吞掉、页面上不可见，改为行内代码，渲染后可见 `&lt;h1&gt;`。
- 侧边栏目录树的展开状态原先以位置序号（`__nav_4_2`）为 key，新建知识库或调整顺序后展开的不是同一组；改成分组指向的页面地址做 key，状态格式升到 `{"v":3,"open":[],"closed":[]}`，跨知识库互不干扰。
- `[hidden]` 被 `display:flex` 覆盖，本应折叠的面板仍然显示；在 `doc-tools.css` 为相关选择器补显式规则。
- 样式/脚本不带版本号时浏览器继续用旧缓存（改完看不到效果）；`mkdocs.yml` 里给 kb-nav、doc-tools、kb-cards 等资源加 `?v=日期` 版本参数。

### 优化

- 新增 `hooks/kb_cards.py`（首页卡片）、`hooks/heading_demote.py`（标题层级降级），`hooks/index_listing.py` 的 `<!-- SECTION-LIST -->` 让目录页自动列出子文档，`project/index.md` 不再手工维护列表。
- `project/index.md` 进度表补登 04、05 两行（此前 04 漏登记），状态按实际写：05 为「文档已完成」，未冒充实机验收。

### 说明

- 本版本不含代码改动，只有文档与站点构建配置；`mkdocs build --strict` 通过。
- mall 一篇中 Kafka、ZooKeeper 属**改造项**（mall 原生用 RabbitMQ + Logstash 直读），文中已逐处标注 `【改造】`，未混为项目原生依赖。

## v1.2.0 — 2026-12-01

### 移除
- **FTP 服务整体下线**：`ftp-share.service`、`/opt/ftp-share`（venv + pyftpdlib）、`/etc/ftp-share.env` 全部删除；21 端口与被动端口段 21200-21210 不再监听。
- 模板中的 `setup-ftp-share.sh`、`ftp-share.service`、`ftpd.py`、`deploy-mkdocs-ftp.sh` 一并移除。

### 新增
- **SMB 共享**取代 FTP：`[share]` → `docs/`，`valid users = @docs`，445/139，Windows 可「映射网络驱动器」。
- **`deploy-mkdocs-smb.sh`**：一键部署（用户组 → venv → 骨架 → systemd → SMB → 防火墙 → 验收）；samba 缺包只提示不自动 dnf。
- **`docs/ops/服务与账号总览.md`**：地址、端口、账号职责、权限边界、密码存放与轮换命令（密码脱敏；仓库为 public）。

### 修复
- `/srv/mkdocs` 属主被改为 `mkdocs:docs` 导致 sshd chroot 拒绝登录（`bad ownership or modes for chroot directory`），恢复 `root:root 755`。
- `mdftp` 的 SMB 密码与系统密码不一致，统一为同一值。
- `site/` 曾被 root 构建写入，导致 `mike deploy` 报 PermissionError，已恢复 `mkdocs:docs`。

### 安全
- 明文凭据只存 `/srv/mkdocs/CREDENTIALS.local.md`（600，root 独占），不入 git。
