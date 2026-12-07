# 运维知识库

用 Markdown 写运维笔记，MkDocs Material 渲染成站；浏览器里直接编辑、Windows 映射盘批量改，改动由 systemd timer 自动提交并发布到 GitHub Pages。

**一条链路**：`docs/*.md` → MkDocs Material 构建 → `mike` 多版本 → `gh-pages` → Cloudflare/Pages 对外。

当前版本 **v1.3.0**（站点版本 `1.3`，`latest` 指向它）。

| 入口 | 地址 | 说明 |
| --- | --- | --- |
| 线上站点 | <https://rainayom.github.io/> | `latest` → `1.3`（历史版本 `/1.2/`、`/1.0/`） |
| 本机站点 | `http://<服务器IP>:8000` | `mkdocs-serve` 实时预览，改完刷新即见 |
| 多版本视图 | `http://<服务器IP>:8001` | `mike serve`，可切历史版本 |
| 网页编辑器 | `http://<服务器IP>:8080` | md-editor-v3，保存即写仓库 |
| 管理面板 | `http://<服务器IP>:8090` | 服务与推送状态、文档/标签/知识库管理、整库备份（Basic 认证） |
| SMB 共享 | `\\<服务器IP>\share` | 映射为网络驱动器，直接改 md 与图片 |
| 使用指南 | [docs/guide.md](docs/guide.md) | 部署、日常、排障 |
| 变更记录 | [CHANGELOG.md](CHANGELOG.md) | 各版本差异 |
| 发布包 | [Releases](https://github.com/rainayom/RainAYOM.github.io/releases) | 源码包 / 离线包 |

> 表中 `<服务器IP>` 指部署机的实际地址（内网 `192.168.x.x` 这类），端口固定 8000 站点、8001 多版本、8080 编辑器。

## 三种改文档的方式

1. **网页编辑器**（改一两篇最快）：`:8080` 打开 → 选文件 → 编辑 → 保存，后台 timer 5 分钟内自动提交发布。
2. **SMB 映射盘**（批量、带图）：Windows 资源管理器「映射网络驱动器」填 `\\<服务器IP>\share`，拖文件进去即可；写入落在 `/srv/mkdocs/repo/docs`。
3. **git**（协作、可回滚）：clone 后改，提交走 PR；仓库已配 deploy key 与 `autopush.sh`，本地提交也能直接推。

> 图片必须放在 `docs/` 目录内（MkDocs 只收 `docs_dir` 里的静态资源），推荐 `docs/images/` 或就近的 `.assets/` 目录。

## 特性

| 能力 | 说明 |
| --- | --- |
| 三态主题 | 跟随系统 / 亮 / 暗，选择记在 `localStorage` |
| 文档内容主题 | 6 套（md-editor、github、vuepress、mk-cute、smart-blue、cyanosis），明暗各一套 |
| 代码配色 | 8 套 pygments 主题，默认 One Dark |
| 代码块 | 深色卡片 + 语言标签 + 「复制代码」+ 折叠 + 行号 |
| 搜索 | 居中弹窗，`Ctrl+K` 唤起，支持标题/正文/标签过滤 |
| 评论 | 基于 GitHub Discussions 的自建评论区 |
| 编辑入口 | 所有者直写仓库，其他人 fork → PR |
| 网页编辑器 | 单预览、28 项工具栏、导出 PDF、未保存拦截 |
| 管理面板 | `:8090` 单文件零依赖（标准库）：服务/推送状态、手动触发发布、文档编辑、标签重命名、整库备份 |
| 多版本 | mike 管理版本与 `latest` 别名，版本号跟随 git tag |
| 文件共享 | Samba `[share]` → `docs/`，`@docs` 组读写 |
| 自动发布 | `mkdocs-autopush.timer` 每 5 分钟：autotag → commit → rebase → push → `mike deploy` |
| 首页目录 | hook 扫描全部 md 生成分类索引，新增文件自动收录 |

## 目录

```text
mkdocs.yml               站点配置（主题 / 插件 / hooks / 资源）
requirements.txt         mkdocs-material、awesome-pages、mike
deploy.sh                一键脚本：bootstrap / serve / build / deploy / release
autopush.sh              自动提交并发布（timer 调用，也可手工执行）
CHANGELOG.md             版本变更
deploy/                  systemd 单元 + 离线安装脚本
hooks/                   首页目录、标签、代码语言
tools/                   autotag（补标签）、fix_headings（标题修正）
overrides/               模板覆盖
editor/                  网页编辑器前端（Vue3 + md-editor-v3）
server/editor_server.py  编辑器后端（零依赖标准库）
server/admin_server.py   管理面板后端（零依赖标准库，:8090）
packaging/               打源码包 / 离线包（build-bundles.sh）
requirements.txt         依赖区间（mkdocs-material / awesome-pages / mike）
requirements.lock.txt    依赖精确版本（37 个包，离线包与服务器 venv 按它装）
docs/                    正文、样式、脚本、图片
  ops/                   运维专题（服务与账号总览等）
  guide.md               使用指南
```

## 部署（在线）

```bash
git clone git@github.com:rainayom/RainAYOM.github.io.git
cd RainAYOM.github.io
./deploy.sh bootstrap          # 建 .venv 并装依赖
./deploy.sh serve              # 本地预览 0.0.0.0:8000

# 常驻服务
sudo cp deploy/mkdocs-serve.service deploy/mkdocs-versions.service \
        deploy/mkdocs-editor.service /etc/systemd/system/
sudo cp deploy/mkdocs-autopush.service deploy/mkdocs-autopush.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now mkdocs-serve mkdocs-versions mkdocs-editor mkdocs-autopush.timer

# 编辑器前端（首次或改过前端后）
cd editor && npm ci && npm run build
```

## 部署（离线）

两种包，按需要选：

**A. 整机部署包（Releases 里下载）** —— 全新机器从零装一套完整站点。

- `ops-kb-<版本>-offline.tar.gz`：**完全离线可装**，自带全部 Python wheels + 编辑器构建产物 + systemd 单元，当前为 `1.3.0`；
- `ops-kb-<版本>-source.tar.gz`：纯源码，自行打包或二次开发。

```bash
tar xzf ops-kb-1.3.0-offline.tar.gz
cd ops-kb-1.3.0-offline
sudo bash install.sh              # 默认装到 /srv/mkdocs，用户 mkdocs
sudo bash install.sh --help       # 其它参数（--prefix / --with-versions）
```

装完访问 `http://<IP>:8000`（站点）与 `http://<IP>:8080`（编辑器），全程不需要联网。

**B. 只补依赖的轻包** —— 机器上已有仓库，只是装不上 Python 依赖（内网 / 无 pip 源）。

`mkdocs-offline-wheels-<版本>.tar.gz`（约 26MB）只含 37 个 whl + 安装脚本，不含站点内容：

```bash
tar xzf mkdocs-offline-wheels-1.3.0.tar.gz
cd mkdocs-offline-wheels-v1.3.0
./install-offline.sh /srv/mkdocs/.venv     # 目录不存在会自动建 venv
```

装完 `mkdocs`、`mike` 版本与线上一致（1.6.1 / 2.2.0），可直接 `mkdocs build --strict`。

> **前置条件**：Python **3.11**、x86_64。openEuler 24.03 LTS 自带 3.11，直接可用；麒麟 V10 默认 3.7，这套 cp311 轮子装不上，需按 `--platform manylinux2014_x86_64 --python-version 37` 另出一套。全套 whl 是二进制轮子（PyYAML、watchdog 为预编译版），目标机不需要 gcc，也不需要联网。

## 管理面板（:8090）

`server/admin_server.py`，单文件、只用 Python 标准库，常驻内存约 30MB，无 npm、无外部 CDN。

| 页签 | 能做什么 |
| --- | --- |
| 概览 | 文档总数/字数、推送状态（本地改动、ahead/behind）、autopush 上次运行与下次触发、mike 版本、各服务 active 状态、磁盘、失败单元提示 |
| 文档 | 全库 md 列表（可搜索）、在线编辑保存、新建、删除（进回收站 `backup/admin/_deleted/`） |
| 标签 | 扫描 front-matter 统计每个标签的篇数，点击标签名可全局重命名 |
| 知识库 | 新建 / 重命名 / 删除知识库（自动建 `index.md` 与 `.pages`，改父级导航引用）、篇数与字数统计、一键跳到该库加文档 |
| 备份/恢复 | 一键打包 `docs/ + mkdocs.yml + hooks/ + overrides/ + requirements*`（不含 site、.git），可下载/删除；任意备份可一键恢复，恢复前自动快照 `pre-restore-*`（可回滚），也支持上传外部 `.tar.gz` 备份包 |
| 外观 | 明/暗切换（配色沿用默认强调色），存在浏览器 `localStorage` |

```bash
systemctl status mkdocs-admin            # 服务单元 deploy/mkdocs-admin.service
cat /srv/mkdocs/admin.token              # Basic 认证凭据（600，仅 mkdocs 可读）
ls -lh /srv/mkdocs/backup/admin/         # 备份产物
```

- 鉴权是 HTTP Basic，账号在 `/srv/mkdocs/admin.token`（格式 `admin:密码`），**不要提交到仓库**。
- 所有**删除**动作都是两次确认：文档删除、备份包删除、知识库删除（知识库还会移入回收站并从 `.pages` 摘下引用，避免 `build --strict` 报缺失）。
- 知识库 = `docs/` 下的一级目录。新建时只写 `.pages` 的 `title`，不写死 `nav`，让 awesome-pages 自动收录新增文档；重命名会同步父级 `.pages` 的引用，但**文档内的站内链接不会自动改写**。
- 面板以 `mkdocs` 身份运行，写文件天然是 `mkdocs:docs`；「立即推送发布」通过 sudo 白名单只放行 `systemctl start mkdocs-autopush.service` 这一条。
- **恢复的安全设计**：恢复前一定先打一份 `pre-restore-<时间>.tar.gz` 快照（保留 5 份），恢复过程先解到 `/tmp` 并校验成员路径（禁 `..`、禁绝对路径）、校验顶层只允许 `docs/ mkdocs.yml hooks/ overrides/ requirements*`，两层确认后才覆盖；默认只恢复 `docs/`，选择「全部恢复」才会连配置一起覆盖。恢复完建议点「立即推送发布」重建站点。
- 备份保留：常规 `kb-*` 留 15 份、快照 `pre-restore-*` 留 5 份、上传包 `up-*` 不自动清。
- 端口 8090 直接对外，内网使用；如需走 nginx 反代，加一个 `location /admin/ { proxy_pass http://127.0.0.1:8090/; }` 即可。

## 文件共享（SMB）

FTP 已下线（v1.2.0 起），统一用 Samba：

```ini
[share]
   path = /srv/mkdocs/repo/docs
   valid users = @docs
   write list = @docs
   force group = docs
```

Windows 映射：资源管理器 → 右键「此电脑」→ 映射网络驱动器 → `\\<服务器IP>\share`，账号 `mdftp`。改完等下一个 timer 周期自动发布，急用就手工跑 `./autopush.sh`。

## 发布流程

```bash
./deploy.sh deploy                # 版本号自动取最近 tag，别名 latest
./autopush.sh                     # 立即同步一次（等价于定时器跑一轮）
packaging/build-bundles.sh 1.3.0  # 打源码包与离线包到 packaging/out/
```

打 tag 后在 Releases 挂资产，命名固定为 `ops-kb-<版本>-{source,offline}.tar.gz`。

**版本号规则**：tag `vX.Y.Z` → 站点版本 `X.Y`。`autopush.sh` 与 `deploy.sh` 都用
`git describe --tags --abbrev=0` 推导，不再硬编码；显式传 `VERSION=2.0` 可临时覆盖。

```bash
git tag -a v1.3.0 -m "..." && git push origin v1.3.0   # 打完 tag，下一轮 timer 自动发 1.3
```

> **顺序很重要**：`autopush.sh` 在启动时读一次 `git describe`，所以 **tag 必须先打好再触发发布**。若先跑 autopush、后打 tag，日志里会是 `mike deploy 1.2 -> latest`（旧版本号），站点不会新增 `/1.3/`。补发一次即可：
> `VERSION=1.3 ALIAS=latest ./autopush.sh`，发完用 `mike list` 核对（应为 `1.3 [latest]`）。

## 账号与凭据

- 机器上的账号：`root`（运维）、`mkdocs`（服务运行，nologin）、`mdftp`（SMB 共享账号）。
- **所有明文密码只存服务器 `/srv/mkdocs/CREDENTIALS.local.md`（600，root 独占），不入 git。**
- 共享密码改一次要写两处（系统库 + Samba 库），否则会出现「SSH 能登、SMB 报 `NT_STATUS_LOGON_FAILURE`」。
- 仓库是 public，任何提交前先自查：`grep -rniE "passwd|password|secret" --include=*.md docs/`。

## 排障

| 现象 | 原因与处理 |
| --- | --- |
| 编辑器报 `bad ownership or modes for chroot directory` | `/srv/mkdocs` 必须是 `root:root 755`，被改成 `mkdocs:docs` 就会拒登 |
| `mike deploy` 报 `PermissionError ... site/` | `site/` 被非 mkdocs 用户写过，`chown -R mkdocs:docs site` |
| SMB 登录失败 `NT_STATUS_LOGON_FAILURE` | Samba 用独立 `passdb.tdb`，改密码要同时 `chpasswd` 与 `smbpasswd` |
| 21 端口还在监听 | FTP 已下线，查 `systemctl list-units \| grep ftp` 有无残留单元 |
| 新插件不生效 | 装完依赖必须重启 `mkdocs-serve`，热重载不会加载新插件 |
| 图片 404 | 图片不在 `docs_dir` 内，或用了软链 |
| 首页文档数不对 | awesome-pages 与手写 `nav` 互斥，启用后不要写 `nav` |
| `mike deploy` 发成了旧版本号 | tag 打得比 autopush 晚，`git describe` 取到上一个 tag；补跑 `VERSION=1.3 ./autopush.sh`，`mike list` 核对 |
| `/1.3/` 报 404、`/1.2/` 正常 | mike 尚未部署该版本，或 gh-pages 推送后 Pages 还在构建（约 1 分钟） |
| 离线装依赖报 `not a supported wheel` | 目标机不是 Python 3.11 / x86_64；cp311 轮子不能跨版本用，需另出对应版本套件 |
| 站点上出现 `xxx.md.bak` | `docs/` 里有备份文件被当静态资源打包，备份应放 `/srv/mkdocs/backup/` 而不是 `docs/` |
| 定时器每 5 分钟失败、日志 `status=203/EXEC` | 脚本可执行位被改掉（如 `chmod 664 autopush.sh`），`chmod 775 autopush.sh` 后 `systemctl reset-failed mkdocs-autopush.service` |
| 管理面板打不开 / 401 | 服务没起：`systemctl restart mkdocs-admin`；401 是密码不对，看 `/srv/mkdocs/admin.token` |
| 管理面板看不到 autopush 日志 | `mkdocs` 不在 `systemd-journal` 组，`usermod -aG systemd-journal mkdocs` 后重启面板 |

## License

仅供个人学习与内部运维使用，引用请注明出处。
