# 发布说明

## v1.6.9 · GitHub Pages 内容拉回本地

### 新增

- **备份页「GitHub Pages 同步」卡片**：把线上 Pages 的文档拉回本机 `docs\`，以远端为准。
  - 「对比差异」：线上几篇几文件 / 本地几篇几文件 / 已一致 N / 将覆盖 N / 将新增 N / 本地独有 N，并列出前 10 个文件名。
  - 「从 Pages 拉取到本地」：先算差异 → 弹确认（带真实数字）→ 拍 `pre-pull` 快照 → 并发 6 线程逐个取文件（写 `.kbpart` 临时名再原子替换）→ 任一文件失败就整包回滚到快照 → 自动重建站点。
  - 只同步 `docs\` 文章，`mkdocs.yml` / `hooks` / `overrides` 一律不动；`docs\待归档` 两边都不碰。
  - **合并模式（默认）**：同名以远端为准覆盖、远端有的补齐，本地独有的文件一律保留。因为仓库 `.gitignore` 排除了 `*.assets`，线上没有一张图片，整目录覆盖会把本机 161 张图全删掉——所以默认不删。
  - 勾「同时清掉本地多余的文件」才把本地独有的移进 `data\_deleted\pull-<时间>\`（可捞回，不直删）。
- 接口：`/api/pages` 新增 `act=pull_diff`、`act=pull`（参数 `rebuild`、`clean`）。仓库/分支沿用设置页的 Pages 配置，源分支默认 `main`。

### 实测

- 线上 `docs/`（不含待归档）381 文件 / 112 篇，本地 378 文件 / 106 篇 → 覆盖 18、新增 189、本地独留 186；拉取 101 秒完成，`docs\` 变成 127 篇 / 567 文件，站点重建成功。
- 拉完出现 4 组同内容双份（本地扁平 `admin-guide\`、`地址与账号总览\`、`Shell脚本编程\` 与线上嵌套 `使用指南\管理面板\` 等），需要人工定一侧，面板不自动处置。

## v1.6.8 · 一键升级（面板内 + 脚本）

### 新增

- **设置页「版本与更新」卡片，只对管理员显示**（`role=viewer` 连接口都拿 403）。
  - 「检查更新」读仓库里的 `updates/latest.json`，显示远端版本、日期、更新内容、包大小；版本按数字逐段比较，`1.6.10 > 1.6.9`。
  - 「一键升级并重启」：下载 → 校验 `sha256` → 解包校验结构 → 备份旧 `app\`/`manual\` 到 `data\_appbak\upd-<版本>-<时间>` → 拉起独立升级进程（停旧、覆盖、启新、探活）→ 失败自动回滚。
  - 「升级日志」直接看 `data\update.log`，卡片上还会显示上一次升级的结果。
- **`一键更新.ps1`**（安装目录）：不打开面板也能升。`-Check` 只查不动；`-Token` 给私有仓库；`-Force` 同版本重装；`-Repo/-Path/-Branch` 换源。逻辑同面板，含 sha256 校验与回滚。
- **`发布更新.ps1`**（维护者）：改版本号 → 打包 `kbconsole-<ver>.zip` → 生成 `updates/latest.json` → 传 GitHub。
- 升级只覆盖 `app\`、`manual\`、`README.md`、`RELEASE.md`；`docs\`、`data\`、`backups\`、`site\`、`mkdocs.yml`、`hooks\`、`overrides\` 一律不动。

### 修

- 前端启动其实从没调用过 `loadMe()`，导致按角色隐藏/只读态一直没生效；改成 `applyRole()` 在启动和账号弹窗两处都调。
- 国内访问 `raw.githubusercontent.com` 经常 502，取文件改成三条通路：GitHub API `Accept: application/vnd.github.raw` → API 元数据里的 `download_url` → 镜像。
## v1.6.7 · GitHub 同步（远端为主）

### 新增

- **「从 GitHub 同步（远端为主）」**，入口在备份页「远程备份」卡片的工具条上；远程列表每一行也多了「整库同步」，可以指定某个包。
  - 不填名字就取仓库里最新的一个 `kb-backup-*.zip`。
  - 先出**差异预览**：远端几篇几文件 / 本地几文件 / 完全相同几个 / **将删除 N 个**（本地多出来的，最多列 12 个）/ **将补入 N 个**（远端有本地没有），确认后才动手。
  - 确认后：拍 `pre-sync` 快照 → 远端包整体覆盖 `docs`（本地多出的文件随之消失，不是静默保留）→ `mkdocs.yml` / `hooks` / `overrides` 一并按远端覆盖 → 自动重建站点。
  - `docs\待归档` 不在远端包里，**原样保留**；要动它仍走 `arc-` 包那条路。
  - 下过的包留在 `backups\`，同一份（大小一致）第二次比对直接复用，不重复下载。
- 接口：`act=sync_preview`（差异）、`act=sync`（执行，`rebuild` 默认 true）；`restore_backup` 加了 `snap=False`，同步时只拍一张快照，不再叠一张 `pre-restore`。

### 安全

- 包内出现 `docs/../../x` 这类非预期路径直接拒绝，不动本地。
- 覆盖不是删除：被替掉的整份现状都在 `pre-sync-日期.zip`（本地备份列表里可见，一键「恢复」即回滚）。
- 同步是**单向**的：本地改动不会回流到 GitHub，要上传仍点「立即备份并上传」。
## v1.6.6 · 用户管理（多账号 + 只读）

### 新增

- **账号体系**：`data\users.json` 存多账号，口令只留 `salt + sha256`，不落明文。
  - 首次启动用 `data\admin.token` 里的账号自动初始化一次，老装机箱升级上来密码不用重设。
  - 角色两档：**管理员**（可读写）和 **只读**（能看概览、文档、标签、知识库、备份列表、共享、存储，所有写操作被服务端拒绝，回「只读账号不能做这个操作，需要管理员」）。
  - 禁用 / 启用、重置密码、删除；**至少保留一个可登录的管理员**，且不能禁用或删除自己。
  - 管理员改自己的密码会同时刷新 `admin.token` 和 `安装信息.txt`，交付给别人时密码仍然对得上。
- **顶栏右上角 👤 入口**（显示当前用户名，只读账号标题带提示），点开一个弹窗：
  - 改我自己的密码（原密码 + 新密码，至少 6 位，改完自动重新登录）；
  - 用户表：用户 / 角色 / 状态 / 创建时间 + 重置密码 · 禁止登录 · 删除（自己那行按钮是灰的）；
  - 添加用户：用户名（2–24 位字母数字或 `. _ -`）、初始密码、角色下拉。
- 新接口：`GET /api/users`、`POST /api/users`（`act=add|delete|toggle|reset`）；`/api/me` 增加 `role`。
- 前端 `api()` 对 4xx 现在会把服务端 `error` 原文抛出来，只读账号点写按钮能看到具体原因，不再只显示"失败"。

### 说明

- 面板仍是单个 `app/panel.html`。设置页里原来的「改密码」还留着，走的是同一套账号口令。
- 浏览器用的是 HTTP Basic，改完密码需要重开页面输新口令（缓存不会自动更新），安装信息里也写了这一点。

## v1.6.5 · 知识库页（docs 一级目录）

### 新增

- **内容中心 › 📚 知识库**，口径与 Linux 版一致：知识库 = `docs\` 下的一级目录（跳过 `images`/`javascripts`/`stylesheets`/`待归档`）。
  - 一个表：名称（带 `.pages` 里的 `title`）、篇数（含子目录）、字数、索引页 / 导航方式、最近更新。
  - 顶部合计：`7 个库 · 103 篇 · 903,272 字`。字数口径与 Linux 相同——去掉 front-matter 后的非空白字符数。
  - **新建**：填目录名和导航标题，自动写 `index.md`（带 `tags`）和 `.pages`（只写 `title:`，不写死 nav，让 awesome-pages 自动收录新文档，`build --strict` 不会报错）。
  - **重命名**：整个目录搬过去，父级 `.pages` 里的引用同步改，目录内 `.pages` 的 `title` 若是旧名也一起改。
  - **删除**：移入 `data\_deleted\kb-日期-名字\`，并把导航引用摘掉（否则 `build --strict` 会报页面缺失）。
  - **打开**：直接跳到「文件」页并进到该目录。
- 新接口：`GET /api/kb`、`POST /api/kb/new|rename|delete`。
- 顺手把文件页里的 `prompt()` 换成统一的输入弹窗（样式跟面板一致，不再弹浏览器原生框）。

### 说明

- 面板仍是单个 `app/panel.html`。内容中心现在是：文档 / 文件 / 知识库 / 语雀同步 / 微信专辑 / 友链，跟 Linux 侧栏顺序一致。

## v1.6.4 · 日志脱敏 + 文件管理

### 修掉

- **日志里出现明文口令**（`账号：admin:xxxx`）。现在三处都堵上了：写日志时按 `admin:…`、`密码：…`、`password=`/`token=` 模式脱敏；读日志（面板「最近输出」「日志」页）二次脱敏；启动时把已有的 `data\panel.log` 洗一遍，并记一行「已清理历史日志中的 N 行口令」。控制台打的那行账号同样只留 `admin:••••••`。

### 新增

- **内容中心 › 文件**（Linux `files` 页的单库版）：
  - 面包屑逐级点回去、`↑` 上一级；目录在前，目录后面标 `(N 篇)`，文件给大小与修改时间。
  - 单击选中（Ctrl/Shift 多选）、双击进目录、双击 md 直接跳到文档页编辑。
  - 行末 `⋯` 菜单：下载 / 下载为 zip / 重命名 / 移动到…（下拉选目录，不用手打路径）/ 删除。
  - 工具条：新建文件夹 · 上传文件（多选，逐个传，失败单独提示）· 下载当前目录（打包 zip）· 刷新。
  - **重命名和移动会顺手修 `mkdocs.yml` 里的 nav 引用**，导航不会点成 404；删除进 `data\_deleted\<时间戳>\`，保留原相对路径，不动线上站点。
- 新接口：`GET /api/fs`、`GET /api/fs/download`（文件原样 / 目录 zip）、`POST /api/fs/mkdir|rename|move|delete|upload`（上传走原始二进制体 + `X-Filename`，不解 multipart）。

### 说明

- 仍是单个 `app/panel.html` 承载全部界面，没有拆多文件。
- Linux 的双栏「跨知识库搬文」这里退化成单栏 + 「移动到…」下拉选目录，因为 Windows 版只有一个知识库。

## v1.6.3 · 面板界面与 Linux 版对齐（仍是一个 panel.html）

### 变化

- **顶栏照 Linux 版重排**：`📊 运行监控 / 📚 内容中心 / 🏷 标签 / 💾 备份 / 🔗 共享 / 📦 存储`，emoji 图标 + 圆角药丸按钮，选中态浅蓝底蓝边（暗色为深灰底），间距/字号/圆角与 Linux `panel.css` 一致（`5px 11px` / `6px` / `13px`）；日志和设置挪到右侧当按钮，跟 Linux 一样不占顶栏。
- **「内容中心」做成左侧栏**：文档 🗂 / 语雀同步 🕊 / 微信专辑 💬 / 友链 🔗 收进左栏，右侧内容区切换，记住上次看过哪一页（`kb.sub`）；窄屏自动折成横向。
- **新增「共享」页**：SMB 状态、共享名、UNC、账号、密码（可显可复制）、目录、本机各网卡的可访问地址，一键 创建/修复 · 关闭 · 桌面建入口 · 打开连接向导。
- **新增「存储」页**：文档源 / 站点产物 / 本地备份 / 待归档 四项占用与文件数，横向占比条 + 合计，附口径说明（待归档不进包、site 可重建）。
- 新接口 `GET /api/storage`（各目录体积与 md 篇数）。
- 顶栏地址栏里带 `#` 的老习惯保留：`#doc`、`#wx`、`#bak` 之类直接落到对应页。

### 说明

- **仍然只有一个前端文件** `app/panel.html`，没有拆成 Linux 那种 `panel.js + pages/*.js` 多文件；改样式只动这一个文件，装机包里也只有它一份。
- 界面里没有「镜像同步」（那是 Linux 上 mike 多版本专属），其余与 Linux 版同名同位。

## v1.6.2 · 友链清单（Linux 版 collect/links 的收链接部分）

### 新增

- **面板新增「友链」页**，数据在 `data\links.json`、白名单 `data\links_skip.json`（不进备份包）：
  - 批量粘链接入队，自动识别 **语雀 / 公众号 / md / 网页** 四类，规范化（去引号、去尾斜杠）后查重，白名单命中的单独回显为「拦下」。
  - **「已落库」不靠人工标记**：扫 `docs\` 下所有 md 的 front-matter `source:` 和正文里的语雀/公众号地址，命中即算已下载，带出文档路径与标题；索引缓存 30 秒。
  - **下载分发**：语雀走 `Yuque` 任务，公众号按有无 `album_id` 走 `WxTask`（专辑/单篇），单条排队、批量自动等前一条跑完；md/网页明确提示"Windows 版没有网页抓取"。
  - 归档 / 取消归档 / 删除、全选归档「已落库」、全选删除；统计行显示 总数 / 待处理 / 已归档 / 已落库 / 选中。
  - 白名单按域名（含子域）、`*.` 通配、整段地址前缀匹配，空名单拒绝保存；默认 `localhost`、`127.0.0.1`、`192.168.127.14`。
- 新接口：`GET /api/links`、`POST /api/links`（`act=add|archive|delete|skip|download`）。
- 新增手册 `manual\09-友链.md`。

### 说明

- **只搬了友链**，Linux 版的浏览器扩展采集（`/api/collect/*`、link-collector 扩展、扩展令牌、采集暂停开关）没有移植，`act=download` 遇到网页类型会直说。
- 版本号 1.6.1 → 1.6.2。

## v1.6.1 · 备份恢复对齐 Linux 版（待归档拆包 + 校验 + 回滚快照）

### 新增

- **待归档不进日常备份**：`make_backup()` 默认跳过 `docs\待归档`（微信专辑那类内容，体积大且天天变），新增「连 docs\待归档 一起打包」勾选与「打包 待归档」按钮，产物为独立的 `arc-*.zip`，只留 3 份；主包留 15 份，`pre-restore` 留 5 份。
- **恢复前快照**：每次恢复自动先打一张 `pre-restore-*.zip`，恢复错了直接拿它再恢复一次即可回滚。
- **恢复时待归档原样保留**：`docs\待归档` 先搬到 `data\_restore_keep`，恢复完再放回；若包内自带 `待归档`，以包为准，快照里多出来的新文件补进去、不覆盖。
- **「校验」按钮**：只看不落盘，列条目数、md 篇数、顶层目录，并标出非预期顶层；恢复与上传都走同一套校验（顶层只允许 `docs`、`mkdocs.yml`、`hooks`、`overrides`、`site`；成员不得以 `/` 开头或含 `..`）。
- **「上传恢复包」**：直接收 zip 和 Linux 版打包的 `tar.gz`（按文件头识别），收下即入库、可校验、可恢复。
- **`mode=all` 恢复**：除 docs 外还可一并覆盖 `mkdocs.yml`、`hooks`、`overrides`。
- 新接口：`act=archive|inspect|restore_archive`、`POST /api/backup/upload`（原始二进制体）。
- 手册 `manual\07-备份与恢复.md` 重写。

### 修复

- **同一秒连打两个包会互相覆盖**：文件名原来只精确到秒，现在冲突时自动加 `-2`、`-3` 后缀（`kb-backup` 与 `arc-` 都一样）。
- **包内带 `待归档` 时会被嵌套成 `待归档\_restore_keep\`**：改为合并补齐，不再嵌套。

## v1.6.0 · 复现 Linux 版的微信专辑能力

### 新增

- **面板新增「微信专辑」页**（对应 Linux 版「下载中心」里的微信两块）：
  - **整本专辑下载**：粘 `mp.weixin.qq.com/mp/appmsgalbum?...&album_id=...`，一次抓完整个专辑。产物 `docs\待归档\微信专辑\<专辑名>\`：`index.md` 目录主页（公众号 / 篇数 / 总字数 / 图片 / 最近更新 + 每篇一行链接）、`001-标题.md`、`001-标题\` 图片、`.pages` 导航、`.album.json` 增量状态；重跑只补新增。
  - **单篇 / 多篇**：一行一个 `mp.weixin.qq.com/s/...`，最多 20 篇，正文自动去广告段、修中英文空格、代码块转 fenced。
  - 进度条读脚本的 `[3/4] (n/m)`，日志实时滚（`data\wechat_album.log` / `data\wechat_articles.log`），记录留最近 20 次，跑完可自动 `mkdocs build`。
- **随包新增三个下载器**：`app\vendor\wechat_album.py`、`wechat_md.py`、`doc_clean.py`（纯标准库，与 Linux 版同一份源码）。
- **新增接口**：`GET /api/wechat?kind=album|articles`、`POST /api/wechat/start|stop|clear`，与语雀同步同一套「子进程 + 实时日志」模型。
- 新增手册 `manual\08-微信专辑.md`。

### 说明

- 专辑默认落在 `待归档/`，与 Linux 版一致；备份仍会把 `待归档` 一并打包（Windows 版没有 Linux 那套「排除待归档」逻辑）。
- 版本号 1.5.4 → 1.6.0。

## v1.5.4 · 管理员运行 + 不再闪黑框 + 托盘退出修好

### 修复

- **隔一会儿桌面闪一个 PowerShell 黑框**：`smb_state`、`smb_apply`、`smb_shortcuts`、`git_publish`、`taskkill` 这些子进程调用都没带 `CREATE_NO_WINDOW`。控制台程序从 `pythonw` 里启动时自己会新建一个控制台窗口；面板在后台每 30 秒轮询一次 SMB 状态，就会周期性地闪一下。已统一补 `creationflags=CREATIONFLAGS`（`0x08000000`），`CREATIONFLAGS` 也提到常量区，避免定义在调用点之后。
- **托盘「退出」点了没反应**：`pystray` 的 `icon.stop()` 在 Windows 上偶尔送不到消息循环，主线程永远等不到返回，进程挂着不退。现在退出时先挂一个 0.4 秒后 `os._exit(0)` 的兜底线程，再调 `icon.stop()`，无论 stop 是否卡住进程都会结束。

### 变更

- **快捷方式改为「以管理员身份运行」**：安装时给桌面、开始菜单、安装目录三个 `.lnk` 写 `HKCU\...\AppCompatFlags\Layers` = `~ RUNASADMIN`，双击弹 UAC 提权。这样 SMB 建共享、开 445 防火墙不用再单独「以管理员运行」一次。

- **修复「连接知识库共享」没装进安装目录**：`install.ps1` 之前是无 BOM 的 UTF-8，而 `install.bat` 用 Windows PowerShell 5.1 执行它，5.1 按 GBK 解码 → `连接知识库共享.hta` 这个中文文件名字符串变乱码 → `Test-Path` 恒为假，于是既不拷贝也不建桌面入口。现在全部 `.ps1` 统一存为 UTF-8 with BOM；`tools\make-package.ps1` 打包前自动补 BOM 并校验 `.hta`、`share-client` 是否存在；`share-client` 不再从包里排除（`tools\make-hta.ps1` 要读它重建 hta）；共享入口的创建也从「仅在启用 SMB 时」改为「只要 hta 存在就建」，`-NoSmb` 装机也有桌面「运维知识库（共享编辑）」。

## v1.5.3 · 修复：退出程序后再点快捷方式起不来

### 修复

- **桌面快捷方式丢参数**：`install.ps1` 里 `New-Shortcut` 的形参叫 `-ArgLine`，调用处却写成 `-Args`。PowerShell 把 `-Args` 当未知参数静默吞掉，脚本路径 `D:\KBConsole\app\kbpanel.py` 根本没写进快捷方式，双击只是启动了一个空的 `pythonw.exe` 立刻退出——所以「安装时能起来、之后点图标起不来」。改为 `-ArgLine`，并给函数加 `[Alias("Args")]` 兜底。
- **重复点击会起第二份**：新增命名互斥量 `Local\KBConsole_kbpanel`，已在运行时只打开已有面板，不再叠加进程。
- **残留进程占端口**：启动时探测 `8090`，能连上但拿不到响应的僵尸进程直接 `taskkill` 清掉再绑定，不再因为旧进程把面板挤到 8091。
- **退出不彻底**：`admin.shutdown()` 后补 `server_close()`，末尾 `os._exit()` 强退，端口立刻释放。
- **`pythonw` 静默失败**：顶层异常写入 `data\boot.log` 并弹窗提示，不再「点了没反应」。
- **`history.json` 写入报 `PermissionError`**：`os.replace` 被其它句柄占用时重试 4 次，临时文件名带 PID 避免多实例互踩。

### 变更

- **面板默认监听 `0.0.0.0`**：局域网可直接访问 `http://<本机IP>:8090/`；老配置里的 `127.0.0.1` 启动时自动升级（想锁本机可设环境变量 `KB_KEEP_LOCALHOST=1`）。

## v1.5.2 · 语雀图片修复 + 标签 + GitHub 备份

### 修复

- **中文目录下的图片和附件全部打不开**：静态服务器拿未解码的 `self.path` 去拼文件系统路径，`%E8%AF%AD…` 这类中文目录永远判为不存在，于是把请求改写成 `/index.html`，表现为「图片返回 200，但内容是 HTML」。改为先 `unquote` 再判存在，找不到时回 404 页面。
- **Markdown 里的相对图片路径少一层**：`X.md` 被渲染成 `/X/`，正文写 `X.assets/a.png` 会多请求一层目录。新增 mkdocs hook `hooks/assets_path.py`，构建时把 `X.assets/` 抬成 `../X.assets/`。
- **语雀单篇下载没有目录化**：`X.md` + `X.assets/` 现在会自动整理成 `X/index.md` + `X/assets/`，正文引用同步改写。只作用于语雀导入目录，不动手写的文档树。
- **面板内 `mkdocs build` 偶发卡死**：改用输出重定向到 `data\_build.log` 再读取，无控制台进程里不再挂住；异常也会返回可读错误而不是断开连接。

### 新增

- **标签页**：读全库 front-matter `tags`，左侧标签云（带篇数，点一下筛选），右侧文档列表逐篇显示标签并「改标签」。写入时保留 front-matter 其余字段，没有 front-matter 就新建；`GET/POST /api/tags`。
- **备份页**：
  - **备份到 GitHub**：填 `owner/repo`、分支、目录（默认 `backups`）和 token，把 `docs`、`mkdocs.yml`、`overrides`、`hooks` 打成一个 zip 用 Contents API 传上去，**不用装 Git**。可选「连 `site` 产物一起打包」。
  - **远程备份**：列出仓库备份目录里的 zip，一键「拉取并恢复」。
  - **本地备份**：列表、立即打包、恢复、删除，产物在安装目录 `backups\`。
  - **恢复流程**：现有 `docs` 先整体挪到 `data\_deleted\docs_before_restore_时间戳`，再解压覆盖，最后自动重建站点。
- **语雀下载补一个「修资源路径」动作**：`fix_assets`，把指定子目录（默认 `语雀下载`）的历史文档重新目录化并改写引用，用于修老数据。

### 校验

- 空目录 `D:\kb3` 全链路实测：`/api/tags` 返回 106 篇 / 63 个标签；`POST /api/tags` 写入 `["测试标签","opencode"]` 后立刻可读，还原为空同样成功；本地备份产出 `kb-backup-20261208-111551.zip`（24.4 MB / 383 文件），`restore` 回填 373 个文件并自动重建成功；无 token 时 `push` 返回「缺少 GitHub Token…」而不是异常。
- 用户现网 `D:\KBConsole`：`/语雀下载/opencode体验/` 四张图全部 `200 image/png`（99 KB），面板 `/api/tags`、`/api/backup` 正常，页面已带「标签」「备份」两个页签。

### 已知限制

- GitHub 备份需要一次 token（`repo` 权限），没有 token 时上传、远程列表不可用，本地备份与恢复不受影响。
- 只有单分支单版本，不做增量；每次都是全量 zip，文档上千篇时上传会慢。

---

## v1.5.1 · SMB 共享默认开启 + 共享连接向导

### 新增

- **安装默认创建 SMB 共享**：不再需要选 `/smb`，`install.bat` 默认 SMB=1，只装站点纯浏览时用 `/nosmb`。
- **共享专用账号**：安装时创建本地账户 `KBUser`（随机 14 位字母数字密码），共享名固定 `KB`，指向 `<安装目录>\docs`。账号密码写进 `data\smb.json` 与安装目录 `安装信息.txt`，升级安装复用旧密码，别人已建的映射不会断。
- **共享连接向导** `连接知识库共享.hta`（包根与安装目录各一份）：单文件 HTA，双击即用，目标机器不用装任何东西。本机/其他服务器切换；本机自动列出 IPv4（多网卡可点选切换）；共享名、账号、密码从 `安装信息.txt` 自动填充；按钮「连接并打开 / 映射到 Z: 盘 / 断开 / 复制路径 / 重新读取本机账号」；状态区三态配色，失败直接给出 `net use` 原因。
- **两个入口快捷方式**：桌面「运维知识库（共享编辑）」双击拉起向导；「此电脑 → 网络位置」新增「运维知识库 (IP)」，双击直达 `\\IP\KB`。
- **面板共享管理**：`GET /api/share` 返回地址/账号/密码/共享是否存在；动作 `smb_repair`（创建或修复共享）、`smb_shortcut`（重建桌面与网络位置入口）、`share_client`（打开向导）；托盘菜单加「共享连接向导」；面板启动 3 秒后若共享缺失自动补一次。
- **前端**：概览「访问入口」卡新增共享地址、共享账号、共享密码（显示/复制）、连接向导（打开向导 / 重建入口）四行；设置页共享区改为「创建 / 修复共享」「重建桌面与网络位置入口」「关闭共享」。
- **防火墙**：只对「域 / 专用」网络放行 TCP 445，规则名 `KB Console SMB`，不留公网入口。

### 修复

- 安装脚本取 IP 时会拿到 VMware 虚拟网卡（10.240.0.1），改为 `Get-NetIPConfiguration` 取有默认网关且在用的网卡，再兜底按关键字过滤虚拟网卡，最后才退回机器名。
- 面板进程内调用 PowerShell 拿不到 stdout（`capture_output` 永远空串），改为脚本把结果写入临时文件后由 Python 读取；失败时能区分「需要管理员」并给出操作指引。
- 升级安装共享仍指向旧目录：检测到 `Path` 与新 `docs` 不一致时先删后建。

### 已知限制

- 创建共享需要管理员权限，普通权限下按钮会提示「以管理员重启控制台」。
- 向导是 HTA，用 IE7 兼容模式渲染（加 `X-UA-Compatible: IE=edge` 会让整块脚本不执行），因此只做纯色头部与表格布局，无圆角与渐变。
- 网络位置入口写在用户级 `%APPDATA%\Microsoft\Windows\Network Shortcuts`，显示在「此电脑」下方的网络位置区；「网络」节点里那条 `\\IP\KB` 是 SMB 浏览发现的，需要开启网络发现。

### 校验

- 空格子目录 `D:\kb3`（38000/38080）非管理员安装通过：向导 hta、manual、桌面临捷方式、`安装信息.txt`（IP 192.168.127.14）均正确。
- 提权执行建共享脚本返回 `KB_SMB_OK`；`Get-SmbShare KB` → `D:\kb3\docs`，`KBUser` 启用，ShareAccess 含 Everyone 与 KBUser；`\\192.168.127.14\KB` 可列举出 `admin-guide` 等目录。
- `net use \\192.168.127.14\KB <密码> /user:KBUser` 成功，可读写子目录。
- `/api/share` 返回 `exists=true`、`unc=\\192.168.127.14\KB`、`user=KBUser`；`smb_shortcut` 生成桌面 lnk（`mshta.exe "…\连接知识库共享.hta"`）与网络位置 lnk（`\\192.168.127.14\kb`）。
- 向导界面实测：本机 IP 自动填充、KBUser 与密码自动填充、连接并打开可进共享目录。

---

## v1.5.0 · Windows 控制台

把 Linux 上那套「MkDocs 站点 + 管理面板 + SMB + 定时发布」装进 Windows：托盘图标常驻，点两下就能看知识库和后台。

### 新增

- **语雀同步（新页签）**：管理面板新增「语雀同步」一页，把 rainayom/yuque-md 的 yuque_md.py 内置进包；贴公开知识库或单篇文档地址即可整库拉取，下载完自动同步进 docs/（可选自动重建站点）。进度条按「已处理/总篇数」推进，yuque_md 的 stdout 逐行实时显示在网页终端里，另有同步历史与日志下载。
- **明暗主题切换**：页头右上角一键切换，整套配色改为 CSS 变量（图表坐标轴、悬停浮层、编辑器、日志区都跟着变），选择记在 localStorage，首次进入跟随系统偏好。
- **install.bat 安装向导**：双击即菜单（一键 / 在线 / 离线 / 自定义 / 卸载 / 提权重开），也支持 `/auto`、`/dir:`、`/siteport:`、`/smb`、`/nostart` 等参数静默装。默认装到 **D:\KBConsole**，无 D 盘自动换 E:/F:/G:。
- **自带完整知识库**：`docs\` 直接是线上 1.3 版全套（104 篇、222 张图），含使用指南、管理面板、Linux/Kylin/Shell/Docker 等专题；`mkdocs.yml`、`overrides\`、`hooks\` 一并带上，装完首屏即可读，构建 105 个页面。
- **面板「访问入口」卡**：概览第一块显示站点地址、面板地址、账号、密码，密码可显示明文与一键复制（HTTP 局域网下用 `execCommand` 兜底）。
- **安装信息落地**：安装结束在安装目录写 `安装信息.txt`（本机/局域网地址、账号、明文密码、密码文件、常用操作、日志与手册路径），面板「访问入口 → 安装信息 → 下载」可随时导出（`GET /api/info`，需 Basic 认证）；改端口或改密码后自动刷新。
- **托盘图标**：打开站点 / 打开面板 / 文档目录 / 重建站点 / 立即发布 / 自动发布 / SMB 共享 / 开机自启 / 日志 / 退出。
- **一键安装**：`install-online.ps1` 自动找 Python、建 venv、装 `pystray`、`Pillow`、`mkdocs-material`、`mkdocs-awesome-pages-plugin`，生成站点、建快捷方式、拉起托盘。
- **离线安装**：`install-offline.ps1` 使用包内嵌入式 Python 3.12 与预装依赖（38 个 wheel），全程不联网，适合内网与客户现场。
- **管理面板**：概览（CPU/内存/磁盘/文档 + 三张趋势图）、文档树编辑、日志、设置（端口、默认范围、自动发布、SMB、自定义指标、改密码）。
- **图表交互**：悬停十字线与半透明读数浮层、卡片 `⛶` 放大、分区折叠、1 小时～7 天范围切换。
- **服务状态**：知识库站点、管理面板、自动发布、SMB 共享、MkDocs 构建五项，中文名与实现名并排显示。
- **SMB 共享**：一键把 `docs\` 共享成 `\\本机\KB`，需管理员权限；无权限时给出 `net share` 兜底命令。

### 目录与数据

默认安装到 `D:\KBConsole`（无 D 盘自动顺延），不需要管理员：

```
app\      kbpanel.py（托盘 + 静态站点 + 面板）、panel.html、vendor\yuque_md.py
runtime\  Python（在线为 venv，离线为嵌入式）
docs\     完整知识库 Markdown 与图片（SMB 共享目录）
overrides\ hooks\ mkdocs.yml   主题覆盖与构建钩子
site\     构建产物
data\     config.json、admin.token、history.json、panel.log、yuque.json、yuque.log、_deleted\
yuque\    语雀下载暂存（同步进 docs 后只保留最近 4 次）
```

### 与 Linux 版的差异

- 服务管理不再是 systemd，改由托盘进程托管；定时发布改为进程内线程（默认 300 秒）。
- 指标采集走 Win32 API（`GetSystemTimes` / `GlobalMemoryStatusEx`），不开子进程。
- 不带 mike 多版本，单版本静态站；不带只读账号体系，单管理员 + Basic 认证。
- GitHub 发布只做 `git add/commit/push`，Pages 构建交给仓库自己的流水线。

### 安装

```bat
install.bat            :: 双击，输入 1 即一键安装
install.bat /auto      :: 或命令行静默
```

装完托盘右键 → 打开管理面板，概览「访问入口」直接给地址与账号，密码也可看 `data\admin.token`（`admin:密码`）。

### 已知限制

- 仅 Windows 10/11 x64，未在 ARM64 上验证。
- 创建 SMB 共享需要管理员；普通权限下按钮会提示以管理员重跑。
- 安装路径含中文可用，但个别 Python 组件对非 ASCII 路径敏感，建议默认目录。
- 离线包约 110MB（含完整文档与图片），首次安装复制运行时要 1～2 分钟；后续启动即用。
- Windows 版不带 mike 多版本，`mkdocs.yml` 里已去掉 mike 插件，其余主题、导航、钩子与线上一致。

### 校验

- `install.bat /auto /dir:D:\kb-test /siteport:38000 /adminport:38090 /nostart /noshortcut` 在干净目录装完：站点 200、面板 200、`mkdocs build` 通过，产物 105 页。
- 离线运行时自检 `import mkdocs, material, pystray, PIL` 通过，MkDocs 1.6.1。
- 托盘模式启动无异常，日志无「托盘启动失败」。
- 面板接口：`/api/status`（含 `access` 地址与账号）、`/api/history`、`/api/settings`、`/api/docs`、`/api/me`、`/api/logs` 全部 200。
- 前端在 Edge 无头模式下渲染正常：访问入口卡、KPI、三张图、服务列表、日志卡均有内容。