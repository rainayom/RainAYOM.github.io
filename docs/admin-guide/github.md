---
tags:
  - mkdocs
  - 发布
---

# 推送到自己的 GitHub：发布向导

页眉的 **🚀 推送到 GitHub** 是四步向导：仓库 → 认证 → Pages → Release。同一份配置也在 `⚙ 设置 → GitHub 发布` 里，两处改的是同一份数据（`settings.json` + `gh_token`），不会打架。

## 自动发布的两条定时线

| 单元 | 频率 | 范围 |
| --- | --- | --- |
| `mkdocs-autopush.timer` | 5 分钟 | 只提交文档，`git reset -- server` 把面板代码排除在外 |
| `mkdocs-autopush-hourly.timer` | 1 小时 | 全量，包含 `server/` 面板代码 |

只改文档时 5 分钟那条就会动；只改面板代码，5 分钟那条会跳过（`ahead=0` 且 `SKIP_BUILD=1`），等整点那条一起发。想立刻发就用概览页的「立即推送发布」，它触发的是 hourly 全量单元，同步等结果，约 28 秒。

两个 unit 都写死了 `Environment=VERSION=1.3`。这一步不能省：脚本默认版本是 `1.0`，一旦 unit 里没有 `VERSION`，定时任务就会把 `latest` 别名抢到 `1.0`，线上访问直接掉到旧版本。

<a id="step1"></a>

## 第 1 步：仓库与分支

字段怎么填，一句话版：

| 字段 | 填什么 | 例子 |
| --- | --- | --- |
| 仓库 | `用户名/仓库名`，不要带 `https://github.com/` | `rainayom/RainAYOM.github.io` |
| 发布分支 | mike 的部署分支 | `gh-pages` |
| Git 远端 | 以 `.git` 结尾 | `git@github.com:用户名/仓库.git` |
| Pages 地址 | 站点对外地址，结尾带 `/` | `https://rainayom.github.io/` |

- 换仓库时这四个字段一起改，再点「测试连接」看远端分支列表。测试跑的是 `git ls-remote --heads`，连不上会直接把 ssh 的报错原文返回（token 会被打码）。
- 分支千万不要填 `main`：mike 的构建产物推的是 `gh-pages`，填错会变成往源码分支里塞 HTML。

<a id="step2"></a>

## 第 2 步：认证

两种方式，二选一。

**SSH deploy key（推荐）**

1. 本地 `ssh-keygen -t ed25519 -f github_deploy -N ""`。
2. 公钥贴到仓库 `Settings → Deploy keys`，**务必勾 Allow write access**，否则只能读不能推。
3. 私钥放到服务器 `/var/lib/mkdocs/.ssh/`，`chown mkdocs:mkdocs`、`chmod 600`。
4. 向导里填私钥绝对路径。

**Personal Access Token**

1. GitHub `Settings → Developer settings → Tokens (classic)`，勾 `repo`（要发 Release 还得 `workflow` 视情况）。
2. 贴进向导的 Token 输入框，保存后写入 `backup/admin/gh_token`，权限 600。
3. Token 只写不读：页面上永远显示为空，需要换就直接填新的覆盖。

Token 的作用不只是推送：第 3 步的 Pages 和第 4 步的 Release 都走 GitHub API，没有 token 这两步做不了。

<a id="step3"></a>

## 第 3 步：Pages

点「检查并启用 Pages」，等价于 `POST /repos/{owner}/{repo}/pages`，把源指到 `gh-pages` 根目录。返回 409 说明早就开过了，不算失败。

也可以点旁边的链接去网页里手动配：`Settings → Pages → Source: Deploy from a branch → gh-pages / (root)`。首次开启后要等一两分钟才有内容，期间 404 是正常的。

<a id="step4"></a>

## 第 4 步：创建 Release

- 版本号形如 `v1.4.0`，允许 `v1.4.0-rc.1` 这种后缀。
- 标题留空则与版本号一致；说明支持 Markdown。
- 勾「预发布」会标成 prerelease，不会顶掉 latest release。
- 服务器上 `packaging/out/*.tar.gz` 里的离线包可以随 Release 上传，上传走 `upload_url`，文件名保持 `.tar.gz`。

创建成功会返回 Release 链接，直接点开就能看。

## token 在哪找

GitHub 右上头像 → **Settings** → 左侧最下面 **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**：

- Token name：`kbpanel-release`
- Expiration：7 天就够
- Repository access：**Only select repositories** → 选 `rainayom/RainAYOM.github.io`
- Permissions → Repository permissions → **Contents** 设为 **Read and write**（Metadata 会自动带上 Read）

生成后复制那串 `github_pat_...`（只显示一次）。

嫌麻烦也可以用 **Personal access tokens (classic)** → Generate new token (classic) → 勾一个 **`repo`** 就够。

## 发布前后该核对什么

```bash
cd /srv/mkdocs/repo
git status -s            # 工作区应干净
git log --oneline -3     # 提交信息是否符合预期
mike list                # 应看到 1.3 [latest]
git describe --tags --abbrev=0   # 当前 tag
```

线上验证：`https://rainayom.github.io/` 打开，右下角版本选择器应显示 `1.3 (latest)`。

<a id="trouble"></a>

## 常见故障

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 按钮报「已设置 no new privileges 标志」 | 服务单元里有 `NoNewPrivileges=yes`，sudo 提不了权 | 从 `mkdocs-admin.service` 删掉该行，`daemon-reload` 后重启 |
| 定时发布后线上变旧版 | unit 缺 `VERSION`，脚本按 1.0 发布 | 两个 autopush unit 都补 `Environment=VERSION=1.3` |
| `Permission denied (publickey)` | deploy key 没勾写入，或私钥权限不是 600 | 重新加 key、修权限属主 |
| API 返回 401 | token 过期或被撤销 | 重新生成，向导第 2 步覆盖 |
| API 返回 403 | token 缺 `repo` 权限 | 重新勾权限 |
| 409 | Pages 已启用 | 正常，无需处理 |

!!! warning "别把 token 写进仓库"
    Token 只存在 `backup/admin/gh_token`（600），`settings.json` 里只有「是否已配置」的状态，不会回显明文。提交前确认 `git status` 里没有 `gh_token`。
