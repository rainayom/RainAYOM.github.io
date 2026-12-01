# 运维知识库

用 Markdown 写运维笔记，MkDocs Material 渲染成站；浏览器里直接编辑、Windows 映射盘批量改，改动由 systemd timer 自动提交并发布到 GitHub Pages。

**一条链路**：`docs/*.md` → MkDocs Material 构建 → `mike` 多版本 → `gh-pages` → Cloudflare/Pages 对外。

| 入口 | 地址 | 说明 |
| --- | --- | --- |
| 线上站点 | <https://rainayom.github.io/> | `latest` → `1.2`（历史版本 `/1.0/`） |
| 本机站点 | `http://<服务器IP>:8000` | `mkdocs-serve` 实时预览，改完刷新即见 |
| 多版本视图 | `http://<服务器IP>:8001` | `mike serve`，可切历史版本 |
| 网页编辑器 | `http://<服务器IP>:8080` | md-editor-v3，保存即写仓库 |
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
overrides/               模板覆盖
editor/                  网页编辑器前端（Vue3 + md-editor-v3）
server/editor_server.py  编辑器后端（零依赖标准库）
packaging/               打源码包 / 离线包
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

Releases 里有两种包：

- `ops-kb-<版本>-offline.tar.gz`：**完全离线可装**，自带全部 Python wheels + 编辑器构建产物 + systemd 单元；
- `ops-kb-<版本>-source.tar.gz`：纯源码，自行打包或二次开发。

```bash
tar xzf ops-kb-<版本>-offline.tar.gz
cd ops-kb-<版本>-offline
sudo bash install.sh              # 默认装到 /srv/mkdocs，用户 mkdocs
sudo bash install.sh --help       # 其它参数（--prefix / --with-versions）
```

装完访问 `http://<IP>:8000`（站点）与 `http://<IP>:8080`（编辑器），全程不需要联网。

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
packaging/build-bundles.sh 1.2.0  # 打源码包与离线包到 packaging/out/
```

打 tag 后在 Releases 挂资产，命名固定为 `ops-kb-<版本>-{source,offline}.tar.gz`。

**版本号规则**：tag `vX.Y.Z` → 站点版本 `X.Y`。`autopush.sh` 与 `deploy.sh` 都用
`git describe --tags --abbrev=0` 推导，不再硬编码；显式传 `VERSION=2.0` 可临时覆盖。

```bash
git tag -a v1.3.0 -m "..." && git push origin v1.3.0   # 打完 tag，下一轮 timer 自动发 1.3
```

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

## License

仅供个人学习与内部运维使用，引用请注明出处。
