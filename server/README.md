# 管理面板（server/）

`:8090` 的后台，Basic 认证，提供概览指标、文档编辑、标签、知识库、备份、GitHub 推送与发布日志。

**前后端已经拆开**：改界面只动 `web/`，改接口只动 `admin_server.py`，互不影响。

## 文件

| 文件 | 管什么 | 什么时候改 |
| --- | --- | --- |
| `admin_server.py` | HTTP 服务、鉴权、路由、各 `api_*` 业务逻辑 | 加接口、改数据口径 |
| `web/index.html` | 页面骨架：导航、各页 DOM | 加卡片、改结构 |
| `web/panel.css` | 全部样式（亮/暗主题、卡片、图表、弹窗） | 调外观 |
| `web/panel.js` | 全部交互：路由、图表、编辑、设置 | 改行为 |
| `mkdocs-admin.service` | systemd 单元（用户 mkdocs、加固、自动重启） | 改运行参数 |
| `install-service.sh` | 装单元 + 重启 + 打日志 | 部署 |

页面里不再有 Python 字符串，`__CFG_JSON__` 占位符也已去掉：

```
浏览器 → GET /            返回 web/index.html
       → GET /static/*    直接读 web/ 下的文件（免认证，只有静态资源）
       → GET /api/boot.js 注入 window.CFG（设置、当前账号），需要登录
       → GET /api/*       业务接口，需要登录
```

## 本地改完怎么上

```bash
# 后端
python3 -m py_compile server/admin_server.py
sudo systemctl restart mkdocs-admin

# 前端（不用重启，刷新页面即可，响应头是 no-store）
node --check server/web/panel.js     # 有 node 就查一下语法
curl -s -u admin:密码 http://127.0.0.1:8090/ | head
```

直接在服务器上改也行：文件属主是 `mkdocs:docs`，用 `sudo -u mkdocs vim server/web/panel.js`。

## 服务管理

```bash
sudo bash server/install-service.sh      # 首次安装或改了 .service
systemctl status mkdocs-admin
systemctl restart mkdocs-admin
journalctl -u mkdocs-admin -f            # 实时日志
journalctl -u mkdocs-admin --since "1 hour ago"
```

单元要点：

- `User=mkdocs`、`Group=docs`，工作目录 `/srv/mkdocs/repo`，端口来自 `ADMIN_PORT`。
- `Restart=always`，进程崩了 3 秒后自动起。
- `PrivateTmp`、`ProtectSystem=full`、`ProtectHome=read-only`，只放行 `/srv/mkdocs` 的写入。
- **不能开 `NoNewPrivileges`**：面板要用 sudo 启动 `mkdocs-autopush-hourly.service`，开了这个标志 sudo 会直接拒绝（历史上踩过一次，表现为「触发失败：sudo 已设置 no new privileges 标志」）。
- 日志进 journald：`journalctl -u mkdocs-admin`，不再自己写文件。

## 权限与账号

- 账号在 `/srv/mkdocs/backup/admin/users.json`（`salt` + `sha256(salt+密码)`），首次从 `admin.token` 初始化。
- 角色只有 `admin` / `viewer`，只读账号除改自己密码外所有写接口 403，备份下载也只给管理员。
- 密码改了立即生效，不需要重启。

## 常用接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/status` | 主机、文档、7 个服务、git、mike、磁盘、发布状态 |
| GET | `/api/history?from=&to=&max=` | 采样点，服务端降采样 |
| GET | `/api/pushlog?days=` | 历史发布日志（按一次发布聚合） |
| GET/POST | `/api/doc`、`/api/doc/new`、`/api/doc/delete` | 文档读写删 |
| GET/POST | `/api/settings` | 全局设置（`range`、`links`、`custom` 等） |
| POST | `/api/autopush` | 立即触发一次全量发布，同步等结果 |

## 浏览器扩展：一键抓当前所有标签

面板是网页，浏览器不允许网页去读别人的标签页（要 `tabs` 权限，只有扩展能拿），所以「一键抓当前所有标签」交给一个小扩展：点工具栏图标 → 列出当前窗口里全部语雀 / 公众号标签 → 「加入并下载」直接进面板「内容中心 → 采集归档」，落库后自动归档。

### 一行装

Windows（PowerShell 5.1+ / 7）：

```powershell
& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/server/web/ext/install-link-collector.ps1'))) -Api 'http://192.168.7.130:8090' -User 'admin' -Pass '你的密码'
```

macOS / Linux / WSL / Git Bash：

```bash
curl -fsSL https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/server/web/ext/install-link-collector.sh | bash -s -- --api http://192.168.7.130:8090 --user admin --pass '你的密码'
```

面板「采集归档」页顶部也有这两条命令，按当前面板地址和登录账号自动拼好，点「复制」即可。

不想敲命令也可以直接下包：面板「采集归档」页顶部有 **「⬇ 去 GitHub 下载扩展」** 按钮，下载 [link-collector.zip](https://github.com/rainayom/RainAYOM.github.io/raw/main/server/web/ext/link-collector.zip)（约 16 KB，含 4 个尺寸图标与安装说明），解压后在 `chrome://extensions` 选「加载已解压的扩展程序」指向 `link-collector` 目录，再在扩展 ⚙ 里填面板地址和账号。
面板内网也能直接取：`http://192.168.7.130:8090/static/ext/link-collector.zip`。

脚本做四件事：从 GitHub 拉 `server/web/ext/link-collector/` 的 `manifest.json`、`popup.html`、`popup.js`、`content.js` 到本地目录 → 把面板地址 / 账号写进 `config.json`（首次打开扩展就不用再填）→ 请求 `/api/links/ping` 探连通性 → 打开浏览器扩展页并把安装目录复制到剪贴板。

**最后一步必须手点**：浏览器不允许脚本代替你开启开发者模式或加载扩展。
`chrome://extensions`（Edge 是 `edge://extensions`）→ 右上角「开发者模式」→「加载已解压的扩展程序」→ 选中脚本打印的目录（默认 `~/kb-link-collector`，Windows 是 `%USERPROFILE%\kb-link-collector`）。

### 参数

| 参数 | 脚本 | 默认 | 说明 |
| --- | --- | --- | --- |
| `--api` / `-Api` | 两个都有 | `http://192.168.7.130:8090` | 面板地址，写进 `config.json` |
| `--user` / `-User` | 两个都有 | `admin` | 面板账号 |
| `--pass` / `-Pass` | 两个都有 | 空 | 面板密码；留空则装完在扩展 ⚙ 里填 |
| `--dir` / `-Dir` | 两个都有 | `~/kb-link-collector` | 安装目录，可装到 U 盘共用 |
| `--browser` / `-Browser` | 两个都有 | `chrome` | `chrome` / `edge` / `brave`，只影响最后打开哪个扩展页 |
| `--no-open` / `-NoOpen` | 两个都有 | 关 | 不自动打开浏览器（服务器上装的时候用） |

`config.json` 权限置 600（Windows 随用户目录 ACL）。换账号不用重装：点扩展里 ⚙ 改完「保存并测试」即可，凭据存在 `chrome.storage.local`。

### 扩展里能看到什么

- 打开就扫当前窗口：`扫到 N 个标签，其中 M 条语雀/公众号`，去重（`#锚点` 差异视为同一篇）。
- 每条默认勾选，可单独取消；右侧标来源（语雀 / 公众号）。
- 「加入待处理」只入清单；「加入并下载」接着调 `/api/links/download`，按来源分发到 `yuque_run` / `wechat_run`。
- 顶部 ⚙ 改面板地址、账号、密码，勾「含全部窗口」可以把所有窗口的标签一起扫。
- 「打开面板」直接跳 `http://…:8090/`。

### 不用登录：扩展令牌

扩展现在只认一个 32 位令牌，不用账号密码：

1. 面板「📊 运行监控 → 扩展连接」里给出「面板地址」和「扩展令牌」（默认打码，点 👁 显示，可复制、可重新生成）。
2. 扩展弹窗点 ⚙，把这两项贴进去，保存即连上。
3. 已经存过账号密码的老扩展，首次打开会自动用它们换一次令牌（`GET /api/ext/info`），之后只带 `X-KB-Token`。

令牌等同管理员权限，明文存在 `/srv/mkdocs/backup/admin/ext_token`（644）。换机器或怀疑泄露就在面板点「重新生成」，旧令牌立即作废。`/api/*` 的 401 不再带 `WWW-Authenticate`，扩展连不上只会提示报错，不会弹浏览器原生登录框。

### 面板与扩展联动（v1.1.0）

扩展带一个几十字节的 `content.js`，只在页面 `<html>` 上打一个标记 `data-kb-link-collector="1"`，不读内容、不发请求。面板据此判断「扩展装了没有」：

- **装了**：采集归档页顶部那张「⚡ 一键抓当前所有标签」引导卡自动收起成一行绿条（`扩展已装好：点工具栏 🗃 图标…`），右上角「展开 ▾」随时把安装命令放出来；未装则展开显示下载按钮与一行命令。
- **没装**：卡片保持展开，附带「商店搜索安装 / 去 GitHub 下载 / 看源码」三个按钮和 Windows / mac 两行命令。

采集归档的表格同时加了批量操作：

- 每行一个勾选框（已下载的置灰不可选，避免重复抓），表头一个**全选**（只作用于当前筛选出来的行）。
- 搜索框按 文档名称 / 地址 / 来源 实时过滤，右侧显示 `显示 N / M`；过滤时隐藏行的勾选会被清掉，保证「勾了的都是看得见的」。
- 搜索框右侧「⬇ 下载选中」批量提交 `/api/links/download`，每 4 秒轮询一次，全部落库后自动归档并刷新。

### 涉及接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/links/ping` | 扩展的「测试连接」，返回 `{ok, app, links, you}` |
| POST | `/api/links/add` | `{urls:"一行一个"}` → `{added:[], skipped:[]}` |
| POST | `/api/links/download` | `{url}` → 分发到语雀 / 公众号下载任务 |
| POST | `/api/links/archive` | `{urls:[], on:true}` → 移入 / 移出「已归档」 |

跨域：所有响应带 `Access-Control-Allow-Origin: *`，`do_OPTIONS` 直接回 204 并放行 `Authorization, Content-Type`；鉴权只走 `Authorization: Basic` 头（不用 cookie），所以不需要带凭据的 CORS。

### 排错

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 扩展里「连不上面板」 | 地址写错 / 8090 没开 / 跨网段 | 浏览器直接开 `http://IP:8090/` 试；`curl -u 账号:密码 http://IP:8090/api/links/ping` |
| 返回 401 | 密码错或含特殊字符被 shell 吃掉 | 用单引号包密码，或装完在 ⚙ 里重填 |
| 列表空但浏览器明明开着文章 | 域名不在白名单 | 只收 `yuque.com` 与 `mp.weixin.qq.com`；其他站点要改 `popup.js` 里的 `RE` |
| 采集完面板里没有 | 采集页没刷新 | 面板「采集归档」点「刷新」 |
| 装完图标不出现 | 没固定到工具栏 | 扩展页详情里「固定」，或点拼图图标 |
| 扩展装了但面板还显示「未检测到扩展」 | 页面是装扩展之前打开的，`content.js` 没注入 | 刷新面板页（`Ctrl+R`）；仍不行就在 `edge://extensions` 点一次「重新加载」 |

卸载：`chrome://extensions` 里移除扩展，再删掉安装目录即可，面板侧数据在 `links.json`，与扩展无关。
