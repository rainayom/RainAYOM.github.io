# 运维知识库

用 Markdown 写运维笔记，MkDocs Material 渲染成站；浏览器里直接编辑、Windows 映射盘批量改，改动由 systemd timer 自动提交并发布到 GitHub Pages。

**一条链路**：`docs/*.md` → MkDocs Material 构建 → `mike` 多版本 → `gh-pages` → Cloudflare/Pages 对外。

当前版本 **v1.5.5**（站点版本 `1.5.2`，`latest` 指向它）。

**两套部署形态，源码在本仓库分开存放**：

| 平台 | 源码位置 | 形态 | 说明 |
| --- | --- | --- | --- |
| Linux | 仓库根目录（`server/ deploy/ docs/ …`） | MkDocs + systemd 常驻服务 | `/srv/mkdocs`，端口 8000/8001/8080/8090 |
| Windows | [`windows/`](windows/) | 单文件 Python 面板 + 本地 MkDocs | `D:\KBConsole`，端口 8000/8090，无 systemd、无 sudo |

| 入口 | 地址 | 说明 |
| --- | --- | --- |
| 线上站点 | <https://rainayom.github.io/> | `latest` → `1.5.2`（历史版本 `/1.5/`、`/1.3/`、`/1.2/`） |
| 本机站点 | `http://<服务器IP>:8000` | `mkdocs-serve` 实时预览，改完刷新即见 |
| 多版本视图 | `http://<服务器IP>:8001` | `mike serve`，可切历史版本 |
| 网页编辑器 | `http://<服务器IP>:8080` | md-editor-v3，保存即写仓库 |
| 管理面板 | `http://<服务器IP>:8090` | 服务与推送状态、文档/标签/知识库、语雀下载、共享向导、备份与 GitHub 远程备份（Basic 认证） |
| SMB 共享 | `\\<服务器IP>\share` | 映射为网络驱动器，直接改 md 与图片 |
| 使用指南 | [docs/guide.md](docs/guide.md) | 部署、日常、排障 |
| Windows 手册 | [windows/README.md](windows/README.md) | Windows 版安装与使用 |
| 变更记录 | [CHANGELOG.md](CHANGELOG.md) | 各版本差异 |
| 发布包 | [Releases](https://github.com/rainayom/RainAYOM.github.io/releases) | Windows / Linux 分平台资产 |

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
| 管理面板 | `:8090` 单文件零依赖（标准库）：服务/推送状态、手动触发发布、文档编辑、标签、整库备份、语雀下载、SMB 共享向导、备份推到 GitHub |
| 语雀导入 | 粘贴语雀公开链接（单篇 / 整本知识库）一键下载成 md，每篇一个目录 + `index.md` + `assets/`，图片路径自动修正 |
| 公众号导入 | 单篇批量（≤20 篇）抓成 md；「专辑」整本下载：先取全量目录再逐篇下载，自动生成目录主页，已下载的自动跳过 |
| 多版本 | mike 管理版本与 `latest` 别名，版本号跟随 git tag |
| 文件共享 | Samba 共享写到 `/etc/samba/kb-shares.conf`，面板里新建/删除，自动建目录与权限 |
| 远程备份 | 备份包 commit 到仓库 `backups/` 并推送 GitHub，任意机器 clone 后可直接拉取恢复 |
| 自动发布 | `mkdocs-autopush.timer` 每 5 分钟：autotag → commit → rebase → push → `mike deploy` |
| 首页目录 | hook 扫描全部 md 生成分类索引，新增文件自动收录 |
| Windows 一键装/升 | `windows/kb-bootstrap.ps1`：测 GitHub 连通性 → 不通拉 302 → 认进程与安装目录 → 没装就装、装了升级 → 输出地址账号密码并写结果 JSON |

## 目录

```text
mkdocs.yml               站点配置（主题 / 插件 / hooks / 资源）
requirements.txt         依赖区间（mkdocs-material / awesome-pages / mike）
requirements.lock.txt    依赖精确版本（37 个包，离线包与服务器 venv 按它装）
deploy.sh                一键脚本：bootstrap / serve / build / deploy / release
autopush.sh              自动提交并发布（timer 调用，也可手工执行）
CHANGELOG.md             版本变更
deploy/                  systemd 单元 + 安装脚本
  kb-smb                 SMB 共享助手（root 执行，面板经 sudo 白名单调用）
  install-smb-helper.sh  安装上面的助手并写 /etc/sudoers.d/kb-admin-smb
Dockerfile               容器镜像：node 编前端 → python 跑五个进程
docker-compose.yml       单服务、四端口、三卷（代码 / 备份 / 密钥）
README-docker.md         容器部署手册（迁移、验收、排障）
docker/build.sh          容器构建脚本：build / up / verify / logs / down
docker/entrypoint.sh     启动前准备（git 白名单、SSH 密钥、面板口令）
docker/supervisord.conf  五个进程（admin / site / editor / versions / autopush×2）
docker/bin/systemctl     systemd 兼容层，让面板在容器里照样读状态、触发发布
hooks/                   首页目录、标签、代码语言、语雀图片路径
tools/                   autotag（补标签）、fix_headings（标题修正）
overrides/               模板覆盖
editor/                  网页编辑器前端（Vue3 + md-editor-v3）
server/editor_server.py  编辑器后端（零依赖标准库）
server/admin_server.py   管理面板后端（零依赖标准库，:8090）
server/vendor/yuque_md.py  语雀下载器（只依赖 bs4）
server/web/              面板前端（index.html / panel.css / panel.js）
packaging/               打源码包 / 离线包（build-bundles.sh）
docs/                    正文、样式、脚本、图片
  ops/                   运维专题（服务与账号总览等）
  guide.md               使用指南
windows/                 Windows 版整套东西都在这里（源码 / 手册 / 安装包 / 更新清单）
  app/kbpanel.py         Windows 面板主程序（站点 + 面板，单文件）
  app/panel.html         面板前端
  app/vendor/yuque_md.py 语雀下载器
  kb-bootstrap.ps1       一键引导：连通性 → 302 加速 → 探测/安装/升级 → 结果 JSON
  install.bat / install.ps1   安装（在线 / 离线）
  一键更新.ps1           机器上的在线升级入口
  发布更新.ps1           维护者出包：改版本 → 打包 → 写清单 → 传 GitHub
  updates/latest.json    客户端与面板都读的更新清单
  updates/installer.json 全量安装包清单（path / file / sha256）
  packages/              全量安装包 kbconsole-installer-<版本>.zip（只留最新）
  dist/                  升级包 kbconsole-<版本>.zip（git 忽略，留最近 5 个）
  ext/                   浏览器扩展 Link Collector
  tools/make-package.ps1 打 online / offline 包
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

`deploy.sh` 会自动找虚拟环境：依次探测仓库内 `.venv`、`/srv/mkdocs/.venv`、`$HOME/.venv`，命中带 `bin/mkdocs` 的那个就用；想指定别的目录就 `VENV=/path/.venv ./deploy.sh deploy 1.5.4 latest`。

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

## 部署（Docker 容器）

不想装 Python / Node、或者要把整套环境一条命令搬到另一台机器时走这条路：**一个镜像、一个容器、五个进程**，systemd 单元全部由容器内 supervisor 接管。完整手册见 [README-docker.md](README-docker.md)。

```bash
cp .env.example .env                                  # 端口 / 面板口令 / 推送间隔
mkdir -p secrets && cp ~/.ssh/id_ed25519 secrets/github_deploy2 && chmod 600 secrets/github_deploy2
./docker/build.sh                                     # 构建 + 启动 + 等健康 + 打印地址
./docker/build.sh verify                              # 四端口 + /api/ver + 进程状态
```

| 命令 | 作用 |
| --- | --- |
| `./docker/build.sh` | 构建并启动，等到 `healthy` 再打印访问地址 |
| `./docker/build.sh verify` | 验收：8000 / 8001 / 8080 / 8090 + `/api/ver` + 五个进程 |
| `./docker/build.sh status` / `logs` / `shell` | 容器状态、跟踪日志、进容器 |
| `./docker/build.sh restart` / `down` / `clean` | 重读 `.env` 重启、停容器、连镜像清理 |

容器内：`admin`(8090)、`site`(8000)、`editor`(8080)、`versions`(8001)、`autopush`/`autopush-hourly`（300s / 3600s）。面板的「服务状态」「一键发布」「下次触发」通过 `docker/bin/systemctl` 兼容层读 supervisor 与 `autopush.log`，所以面板代码无需改动，界面与裸机部署完全一致。

已知差异：面板的 CPU/内存读容器 cgroup（不是整机）；SMB 共享向导依赖宿主机 sudo 与挂载，容器内不可用。迁移与回滚步骤见手册第八节。

## 管理面板（:8090）

`server/admin_server.py`，单文件、只用 Python 标准库，常驻内存约 30MB，无 npm、无外部 CDN。

| 页签 | 能做什么 |
| --- | --- |
| 概览 | 文档总数/字数、推送状态（本地改动、ahead/behind）、autopush 上次运行与下次触发、mike 版本、各服务 active 状态、磁盘、失败单元提示 |
| 文档 | 全库 md 列表（可搜索）、在线编辑保存、新建、删除（进回收站 `backup/admin/_deleted/`） |
| 标签 | 扫描 front-matter 统计每个标签的篇数，点击标签名可全局重命名；下方「文档标签」表可逐篇增删标签并写回 front-matter |
| 知识库 | 新建 / 重命名 / 删除知识库（自动建 `index.md` 与 `.pages`，改父级导航引用）、篇数与字数统计、一键跳到该库加文档 |
| 语雀 | 粘贴语雀公开链接（`yuque.com` 单篇或整本），下载到 `docs/<目标目录>`，实时日志、进度、篇数与耗时；完成后自动统一图片路径与文件名 |
| 公众号 | 单篇批量：一行一个（最多 20 篇），抓到 `docs/<知识库>`，每篇 `标题/index.md` + `assets/`；**专辑**：粘贴带 `album_id` 的专辑链接，先读全量目录再逐篇下载，生成 `专辑名/index.md` 目录主页，断点续传 |
| 共享 | SMB 共享向导：列出当前共享、新建（自动建目录、`root:docs`、`2775`、`testparm`、`reload`）、删除；写入 `/etc/samba/kb-shares.conf` |
| 备份/恢复 | 一键打包 `docs/ + mkdocs.yml + hooks/ + overrides/ + requirements*`（不含 site、.git），可下载/删除；任意备份可一键恢复，恢复前自动快照 `pre-restore-*`（可回滚），也支持上传外部 `.tar.gz`；另有「传到 GitHub」把备份推到仓库 `backups/`，并从远程列表一键拉取恢复 |
| 外观 | 明/暗切换（配色沿用默认强调色），存在浏览器 `localStorage` |

**远程备份怎么走**：`传入 GitHub` 会在仓库里生成 `backups/<包名>.tar.gz` 并 commit 推送（默认上游就是本仓库 main），新机器 `git clone` 后即可在「远程备份」卡里看到同一份列表，点「下载并恢复」= 从远端取包 → 本地落盘 → 自动 `pre-restore` 快照 → 覆盖 `docs/`。认证优先用面板「推送到 GitHub」里配的 token（走 https），没配 token 时用服务器上的 deploy key（ssh）。130 这台机器对外只有 443，token 方式是主路径。

**语雀图片为什么以前是坏的**：三个叠加原因——静态服务器拿未 `unquote` 的 `self.path` 拼文件系统路径，中文目录永远判不存在、把请求改写成 `index.html`（表现是图返回 200 但内容是 HTML）；md 渲染到 `/X/` 而图片写 `X.assets/`，相对路径少一层；单篇下载未目录化。现在下载即「一篇一目录 + `index.md` + `assets/`」，`hooks/assets_path.py` 兜住历史文档的路径改写。

**公众号专辑是怎么下的**：专辑页（`mp.weixin.qq.com/mp/appmsgalbum?...&album_id=...`）在地址后加 `&f=json` 就直接返回结构化列表；`continue_flag=1` 时用上一页最后一条的 `begin_msgid` + `begin_itemidx` 翻页，一页 10 篇。条目按 `msgid + itemidx` 去重（同一条推文的不同图文 idx 不同，只按 msgid 去重会漏），编号取 `pos_num`，所以标题重名也不会撞目录。产物是 `docs/<知识库>/<专辑名>/NNN-标题/index.md` 加同目录 `assets/`，最后统一重写 `专辑名/index.md`（统计 + 逐篇表格）与 `.album.json`（增量状态），中途断了重跑只补缺的那几篇。单篇链接请用上面的批量导入，专辑链接必须有 `album_id` 才会走这条路径。

```bash
systemctl status mkdocs-admin            # 服务单元 deploy/mkdocs-admin.service
cat /srv/mkdocs/admin.token              # Basic 认证凭据（600，仅 mkdocs 可读）
ls -lh /srv/mkdocs/backup/admin/         # 备份产物
```

- 鉴权是 HTTP Basic，账号在 `/srv/mkdocs/admin.token`（格式 `admin:密码`），**不要提交到仓库**。
- 所有**删除**动作都是两次确认：文档删除、备份包删除、知识库删除（知识库还会移入回收站并从 `.pages` 摘下引用，避免 `build --strict` 报缺失）。
- 知识库 = `docs/` 下的一级目录。新建时只写 `.pages` 的 `title`，不写死 `nav`，让 awesome-pages 自动收录新增文档；重命名会同步父级 `.pages` 的引用，但**文档内的站内链接不会自动改写**。
- 面板以 `mkdocs` 身份运行，写文件天然是 `mkdocs:docs`；两条 sudo 白名单：`systemctl start mkdocs-autopush.service`（立即发布）与 `/usr/local/sbin/kb-smb`（共享向导）。
- **共享向导的前置**：`sudo bash deploy/install-smb-helper.sh` 装 `kb-smb` 到 `/usr/local/sbin` 并写 `/etc/sudoers.d/kb-admin-smb`。共享段统一放 `/etc/samba/kb-shares.conf`，`smb.conf` 里用 `include` 引入；旧的 `[share]` 段已迁进去。
- **服务单元必须放行配置文件**：`mkdocs-admin.service` 有 `ProtectSystem=full`，`/etc` 只读，必须 `ReadWritePaths=/srv/mkdocs/backup /srv/mkdocs/repo /etc/samba/kb-shares.conf`，否则新建共享会「提示成功但没落盘」（`kb-smb` 现在写入后会校验，失败直接报错）。
- **恢复的安全设计**：恢复前一定先打一份 `pre-restore-<时间>.tar.gz` 快照（保留 5 份），恢复过程先解到 `/tmp` 并校验成员路径（禁 `..`、禁绝对路径）、校验顶层只允许 `docs/ mkdocs.yml hooks/ overrides/ requirements*`，两层确认后才覆盖；默认只恢复 `docs/`，选择「全部恢复」才会连配置一起覆盖。恢复完建议点「立即推送发布」重建站点。
- 备份保留：常规 `kb-*` 留 15 份、快照 `pre-restore-*` 留 5 份、上传包 `up-*` 不自动清；推到 GitHub 的包在仓库 `backups/` 下，不进 `.gitignore`，按需在面板里删本地即可。
- 端口 8090 直接对外，内网使用；如需走 nginx 反代，加一个 `location /admin/ { proxy_pass http://127.0.0.1:8090/; }` 即可。

## 文件共享（SMB）

FTP 已下线（v1.2.0 起），统一用 Samba。共享定义都放在 `/etc/samba/kb-shares.conf`，由面板「共享」页维护，`smb.conf` 里只要一行 `include = /etc/samba/kb-shares.conf`：

```ini
[share]
   path = /srv/mkdocs/repo/docs
   valid users = @docs
   write list = @docs
   force group = docs
```

新建一个共享（例如给某个知识库单独开一个盘）：面板「共享」→ 填名字（字母数字 `. _ -`，1~32 位）→ 选用户 → 新建。助手会自动做 `mkdir -p docs/<名字>`、`chown root:docs`、`chmod 2775`、`testparm`、`systemctl reload smb`，失败会直接报错而不是假装成功。

命令行等价操作：

```bash
sudo /usr/local/sbin/kb-smb list
sudo /usr/local/sbin/kb-smb add <名字> docs/<路径> 0 mdftp
sudo /usr/local/sbin/kb-smb del <名字>
```

Windows 映射：资源管理器 → 右键「此电脑」→ 映射网络驱动器 → `\\<服务器IP>\<共享名>`，账号 `mdftp`。改完等下一个 timer 周期自动发布，急用就手工跑 `./autopush.sh`。

## Windows 版（`windows/`）

同一套知识库的 Windows 形态，不依赖 systemd、sudo、Samba，装完双击就能用：

- **形态**：`app/kbpanel.py` 一个进程同时提供站点（`:8000`）与管理面板（`:8090`），内置 MkDocs 构建与 StaticServer，`runtime\pythonw.exe` 自带解释器，免装 Python。
- **功能对齐**：文档编辑、标签（含逐篇改标签）、知识库管理、本地整库备份 / 恢复、语雀下载、备份推到 GitHub 指定仓库。
- **安装**：`install.bat`（在线）或 `install-offline.ps1`（离线包，含 runtime）；装到 `D:\KBConsole`，配置在 `data\`，凭据在 `data\admin.token`。
- **打包**：`tools/make-package.ps1` 出 `KBConsole-<版本>-online.zip`（不含 runtime，约 23MB）与 `-offline.zip`（含 runtime，约 102MB）。

### 一条命令装或升（推荐）

面板「版本与更新」里 Windows 卡片有「复制一键安装/更新命令」，粘到 **CMD 或 PowerShell** 回车就行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "iwr -UseBasicParsing 'https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/windows/kb-bootstrap.ps1' -OutFile $env:TEMP\kb-bootstrap.ps1; & $env:TEMP\kb-bootstrap.ps1"
```

脚本 `windows/kb-bootstrap.ps1` 的顺序：测连通性（github / raw / api / jsDelivr）→ 全不通就用本机 `steamcommunity_302` 加速（没有则去官网发布页取包拉起，最多等 90 秒）→ 查 `kbpanel.py` 进程与 8000/8090 端口 → 按 `-Dir`、进程目录、`data\bootstrap.json`、常见路径找安装目录 → 没装就下 `windows/packages/` 的全量包装（校 sha256，跑 `install.bat /auto`），装了就走 `一键更新.ps1` → 打印地址、账号、密码、端口与更新结果，并写 `data\bootstrap-<时间>.json` 与 `C:\ProgramData\KBConsole\bootstrap-last.json`。

常用参数：`-CheckOnly`（只体检）、`-Dir D:\KBConsole`、`-NoUpdate`、`-Skip302`、`-SitePort/-AdminPort`、`-Force`。

```powershell
# 从源码直接跑（已装 MkDocs 的机器）
.\runtime\python.exe app\kbpanel.py        # 站点 :8000，面板 :8090
```

## 发布流程

```bash
./deploy.sh deploy                # 版本号自动取最近 tag，别名 latest
./autopush.sh                     # 立即同步一次（等价于定时器跑一轮）
packaging/build-bundles.sh 1.5.2  # 打源码包与离线包到 packaging/out/
```

打 tag 后在 Releases 挂资产，**按平台分开命名**：

| 资产 | 平台 | 说明 |
| --- | --- | --- |
| `KBConsole-<版本>-windows-online.zip` | Windows | 源码 + 依赖，不含 Python 运行时 |
| `KBConsole-<版本>-windows-offline.zip` | Windows | 含 `runtime`，完全离线 |
| `ops-kb-<版本>-linux-source.tar.gz` | Linux | 纯源码（仓库根目录那套） |
| `ops-kb-<版本>-linux-offline.tar.gz` | Linux | 含 wheels + 编辑器产物，全新机器可离线装 |

**版本号规则**：tag `vX.Y.Z` → 站点版本 `X.Y`。`autopush.sh` 与 `deploy.sh` 都用
`git describe --tags --abbrev=0` 推导，不再硬编码；显式传 `VERSION=2.0` 可临时覆盖。

```bash
git tag -a v1.5.2 -m "..." && git push origin v1.5.2   # 打完 tag，下一轮 timer 自动发 1.5
```

> 推 tag 会触发 `.github/workflows/release.yml`：自动创建 Release 并把 `windows/` 与 Linux 源码打成 zip 挂上去（用内置 `GITHUB_TOKEN`，不需要额外 PAT）。离线大包（含 runtime / wheels）本地手动传。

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
| 新建共享「成功」但没写进配置 | 面板服务被 `ProtectSystem=full` 限制 `/etc` 只读，确认 `ReadWritePaths` 里有 `/etc/samba/kb-shares.conf` |
| 共享建好但 Windows 里看不到 | `testparm -s` 校验 → `systemctl reload smb`；`smbclient -L localhost -N` 能列出来才算生效 |
| 语雀下载报 `缺少 bs4` | 面板用的 venv 里没有 beautifulsoup4：`/srv/mkdocs/.venv/bin/pip install beautifulsoup4` |
| 语雀图片 `/xxx/` 返回 200 却是 HTML | 旧静态服务器的路径未 unquote，中文目录命中不了就回退 `index.html`；升级到 1.5.2 并重启 `mkdocs-serve` |
| 管理面板看不到 autopush 日志 | `mkdocs` 不在 `systemd-journal` 组，`usermod -aG systemd-journal mkdocs` 后重启面板 |

## License

仅供个人学习与内部运维使用，引用请注明出处。
