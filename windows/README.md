# 运维知识库 · Windows 控制台

把原来跑在 openEuler 上的「MkDocs 站点 + 管理面板 + SMB 共享 + 定时发布」搬到 Windows：一个托盘图标常驻任务栏，右键就能开知识库和后台管理，依赖、站点、服务一次装好。

**版本 1.6.1** · 支持 Windows 10 / 11（x64）· 在线安装 / 离线安装两套

## 一分钟装完

解压后**双击 `install.bat`**，按 1 回车就是默认一键安装（包里有离线运行时就离线装，否则在线装）：

```
[1] 一键安装      [4] 自定义安装（目录/端口/SMB）
[2] 在线安装      [5] 卸载（保留文档数据）
[3] 离线安装      [6] 彻底卸载
                  [7] 以管理员身份重开（建 SMB 共享用）
```

默认装到 **D:\KBConsole**（没有 D 盘自动用 E:/F:/G:，都没有才退回 `%LOCALAPPDATA%\KBConsole`）。面板、站点普通用户即可；**SMB 共享默认创建**，这一步需要管理员（没权限时面板里可一键补建）。

不想交互就直接带参数：

```bat
install.bat /auto
install.bat /auto /dir:E:\KBConsole /siteport:8080 /adminport:8090
install.bat /auto /nosmb
install.bat /uninstall
install.bat /?
```

装完 `docs\` 里就是线上 1.3 版的全套内容（104 篇，使用指南、管理面板、各专题都在），首屏即可读，不用自己准备文档。

装完任务栏右下角出现托盘图标，浏览器自动可用：

| 入口 | 地址 | 说明 |
| --- | --- | --- |
| 知识库站点 | `http://127.0.0.1:8000/` | 静态产物 `site/`，构建后即时可见 |
| 管理面板 | `http://127.0.0.1:8090/` | 概览（含地址与账号）/ 文档 / 日志 / 设置 |
| SMB 共享 | `\\<本机IP>\KB` | 指向 `docs/`，**默认开启**，账号 `KBUser`，密码见安装信息 |

装完安装目录里会生成一份 **`安装信息.txt`**（UTF-8），把本机/局域网地址、账号、明文密码、密码文件位置、**SMB 共享地址与 KBUser 账号密码**、常用操作、日志与手册路径全写在里面，装机交付或贴给同事直接看这份就够。面板「访问入口」里也有个「下载」按钮可以随时重新导出，端口或密码调整后文件会自动同步更新。

## 托盘能干什么

右键图标：

- **打开知识库站点 / 打开管理面板**：默认左键也是开站点
- **文档目录 / 数据目录**：直接定位到 `docs/`、`data/`
- **重建站点**：跑 `mkdocs build`，把 Markdown 变成页面
- **立即发布到 GitHub / 自动发布（5 分钟）**：需要先配好 git 远端
- **SMB 共享**：建或删 `\\本机\KB`，勾选状态就是当前状态
- **共享连接向导**：直接打开 `连接知识库共享.hta`，给同事连共享用
- **开机自启**：写 `HKCU\...\Run`，不用管理员
- **查看日志 / 关于 / 退出**

## 面板里有什么

- **概览**：CPU、内存、磁盘、文档篇数四个数；服务可用趋势、资源占用趋势、文档占用趋势三张图；最近日志。图能悬停读数、右上角 `⛶` 放大、整段可折叠。**访问入口卡**列站点/面板地址、账号、密码，以及 **共享地址、共享账号、共享密码、连接向导** 四行。
- **文档**：左侧 `docs/` 目录树，右侧 Markdown 编辑器，保存写真实文件，删除进 `data\_deleted` 回收站。
- **语雀同步**：贴一个公开的语雀知识库或单篇文档地址，下载 → 自动同步进 `docs/` → 重建站点。带进度条与实时日志（`yuque_md` 的每行输出直接滚在网页上），历史留最近 20 次。下载的单篇会自动整理成 `文档名/index.md` + `文档名/assets/`，图片不会错位。页面右上角可切换**明/暗主题**。
- **微信专辑**：贴公众号「专辑」页地址（地址里带 `album_id`），整本抓下来：`docs\待归档\微信专辑\<专辑名>\index.md` 目录主页（公众号 / 篇数 / 总字数 / 图片 / 最近更新 + 每篇一行链接）、`001-标题.md` 单篇、`001-标题\` 图片，`.album.json` 记增量状态，重跑只补新增。同页还有**单篇 / 多篇**：一行一个链接，最多 20 篇。两者都带进度条、实时日志、最近 20 次记录，跑完可选自动重建站点。
- **标签**：读全库 front-matter 的 `tags`，标签云带篇数，点一下筛选；每篇文档行末「改标签」，多个用逗号分隔，写入时保留 front-matter 其它字段。
- **备份**：分三种包——`kb-backup-*`（docs、mkdocs.yml、overrides、hooks，**默认不含 `docs\待归档`**，留 15 份）、`arc-*`（只装 `待归档`，留 3 份）、`pre-restore-*`（每次恢复前自动拍的现场快照，留 5 份）。填好 GitHub 仓库、分支、目录和 token 后可以直接传到指定仓库的 `backups/`，换机器拉下来一键恢复（走 GitHub API，**不用装 Git**）。恢复前可「校验」包内容（条目数、md 篇数、顶层目录、可疑路径），非约定顶层或含 `..` 的包直接拒收；恢复时待归档原样保留，恢复完自动重建站点。「上传恢复包」收 zip，也收 Linux 版打的 tar.gz。
- **日志**：`data/panel.log` 尾部 500 行，构建、发布、共享、报错都在这。
- **设置**：端口、默认时间范围、自动发布开关与间隔、SMB 名称、自定义指标（最多 4 条）、改密码；共享区可「创建 / 修复共享」「重建桌面与网络位置入口」「关闭共享」。

## 目录结构

```
KBConsole\
├─ app\            kbpanel.py（托盘+站点+面板）、panel.html、vendor\（yuque_md / wechat_album / wechat_md / doc_clean）
├─ runtime\        Python（离线是嵌入式，在线是 venv）
├─ docs\           Markdown 与图片，SMB 共享的就是这里
├─ site\           构建产物，静态服务器读它
├─ hooks\          kb_cards.py（卡片）、tags_json.py（生成 tags.json）、assets_path.py（修相对图片路径）
├─ backups\        本地备份 zip，GitHub 备份也从这里取
├─ data\           config.json、admin.token、history.json、panel.log、yuque.*、wechat_album.*、wechat_articles.*、_deleted\
├─ yuque\          语雀下载暂存（跑完就复制进 docs\，只留最近 4 次）
├─ mkdocs.yml      站点配置，可换成你自己的仓库配置
├─ 连接知识库共享.hta  共享连接向导（双击即用，局域网任意机器都能跑）
└─ 安装信息.txt    地址/账号/密码/共享信息，面板可下载
```

## 和 Linux 版的差别

**两套源码完全分开**：Windows 版在本目录 `windows-kb-panel\`，Linux 版在 `linux-kb-panel\`，脚本、服务单元、路径约定各自独立，改一边不影响另一边。下表只列能力差异。

| 能力 | Linux 版 | Windows 版 |
| --- | --- | --- |
| 服务管理 | systemd 单元 7 个 | 进程内组件 + 托盘，不再依赖 systemd |
| 指标采集 | `/proc` + `systemctl` | `GetSystemTimes` / `GlobalMemoryStatusEx`，不开子进程 |
| 定时发布 | 两个 systemd timer | 进程内线程，间隔可调（默认 300 秒） |
| SMB | samba | `New-SmbShare`，指向 `docs/`，安装时默认创建 |
| 多版本（mike） | 有 | 无，单版本静态站 |
| 用户体系 | admin + 只读账号 | 单管理员 + Basic 认证 |
| 语雀同步 | 面板内任务 | 同左，面板「语雀同步」页 |
| 微信专辑 / 单篇 | 面板「下载中心」 | 1.6.0 起同左，面板「微信专辑」页 |

要连回原来那台 Linux 服务器，把 `docs/` 换成仓库里的 `docs/`、`mkdocs.yml` 换成仓库那份即可；面板本身不依赖那台机器。

## 卸载

```powershell
.\uninstall.ps1           # 停进程、删快捷方式，保留文档与数据
.\uninstall.ps1 -Purge    # 连安装目录一起删，会二次确认
```

详细步骤见 [manual/01-安装.md](manual/01-安装.md)、[manual/02-使用.md](manual/02-使用.md)、[manual/03-排障.md](manual/03-排障.md)、[manual/04-语雀同步.md](manual/04-语雀同步.md)、[manual/05-共享编辑.md](manual/05-共享编辑.md)、[manual/06-标签.md](manual/06-标签.md)、[manual/07-备份与恢复.md](manual/07-备份与恢复.md)。

## 自己打离线包

```powershell
.\tools\build-offline.ps1     # 解嵌入式 Python + 展开 wheels 到 offline\runtime
.\tools\make-package.ps1      # 生成 dist\ 下的在线包与离线包 zip
```