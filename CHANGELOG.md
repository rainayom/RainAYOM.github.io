# 变更日志

## 1.5.21 · 概览「改动」行溢出修复（2026-12-16）

- 「最近提交与自动发布日志」里的「改动：…」行遇到长文件名不折行，直接顶出卡片右边框；改为可折行（`word-break:break-all`）。
- git 输出统一 `core.quotepath=false`（/etc/gitconfig），中文文件名不再变成 `\344\275\277…` 八进制串，列表更短更好读。
- 面板版本 1.7.43。

## 1.5.20 · 全屏点空白关闭 + 检查更新先出窗口（2026-12-16）

- 全屏弹层 `#ovFullPage`（检查结果 / 服务与定时器全量 / 全站自检 / 资源明细）统一支持**点击窗口外空白直接关闭**，`Esc` 与「✕ 关闭」不变；卡片放大（`#zoombg`）此前已支持。
- 点「检查更新」时先把「版本与更新」窗口显示出来（标题 + 骨架条 + 正在检查提示），再请求 `/api/versions` 填充，避免等待期间没有任何反馈。
- 面板版本 1.7.42。

## 1.5.19 · 「版本更新说明」独立成页（2026-12-16）

- 原「服务地址与账号总览」正文 719 行，6.4~6.22 版本说明与 1~8 节混排、7/8 节被夹在中间。现拆为 `版本更新说明.md`（6.4~6.22 共 19 节，按功能上线顺序）与精简后的总览（1~8 节，152 行）。
- 总览开头加指路链接；`.pages` 与 `.kborders.json` 收录新页；6.16 标题格式与其它节统一。
- 面板版本 1.7.41。

## 1.5.18 · Pages 只保留最新 3 个版本（2026-12-16）

- `autopush.sh` 增加 `KEEP_VERSIONS=3`：每次 `mike deploy` 成功后自动清理更老的版本目录，`latest` 是当前版本别名、不占名额。
- 一次性清理 gh-pages：删除 `1.5.14` / `1.5.13` / `1.5.12` / `1.5.11` / `1.3`，保留 `1.5.17(latest)` / `1.5.16` / `1.5.15`。
- 面板版本 1.7.40。

## 1.5.17 · 备份保留策略统一为「只留新的」（2026-12-16）

- 新增 `kb-backup-prune` + `kb-backup-prune.timer`（每 6 小时，两站都装）：整库快照留最新 2 份、对端快照每个留 1 份、`admin/*.tar.gz` 按类型留 docs/conf/full 6 份、pre-restore/pre-upgrade 3 份、arc 2 份。
- 面板侧轮转收紧：`KEEP_BACKUPS` 15→6，pre-restore/pre-upgrade 5→3，`ARC_KEEP` 3→2。
- 一次性清理：主站 `/srv/mkdocs/backup` 13G → 7.0G，备站 11G → 3.6G；磁盘占用主站 21G → 15G、备站 17G → 9.8G。
- 全部 13 个备份包 `gzip -t` 通过，此前的损坏包 `kb-pre-upgrade-vm_7_40-20261215-1113.tar.gz` 已不存在。
- 面板版本 1.7.39。

## 1.5.16 · 内网 8000 不再复制「待归档」：构建 117s → 17s（2026-12-16）

- `kb-inner-config` 默认直接复用 `mkdocs.yml` 的 `exclude_docs`，内网站点与 Pages 内容一致。
- 之前为了让 8000 能浏览 `docs/待归档`（975MB / 9000+ 文件）会清空 `exclude_docs`，单次构建 117 秒、`site/` 1.2GB；现为 17 秒、46MB，html 页面数不变（114）。
- 待归档原文仍可通过 SMB `\\192.168.7.40\docs\待归档` 与面板「存储」页访问。
- 需要临时整站浏览待归档：`KB_INNER_INCLUDE_ARCHIVE=1 /usr/local/bin/kb-inner-config && bash /usr/local/bin/kb-site-build`。
- 面板版本 1.7.38。

## 1.5.15 · 镜像同步按需重建（备站不再每 2 分钟空构建）（2026-12-16）

- `kb-mirror-sync` 第 3 步加"站点是否已最新"判定：对端 `site/` 比所有 `docs/*.md` 和 `mkdocs.yml` 都新时不再触发 `kb-site-build`，只记 `构建=uptodate`。
- 之前每 2 分钟无条件重建，`kb-site-build` 用 flock 串行排队，备站会堆出 2~4 个等待进程，持续占 CPU。
- 面板版本 1.7.37。

## 1.5.14 · 自检异常置顶、清掉两个空转定时器、备站不再误报备份新鲜度（2026-12-16）

### 修复

- **全站自检列异常项置顶**：右侧「全站自检」原来按服务/定时器原始顺序列，异常项混在中间要滚动找。
  现在异常项一律排到最前（`sort` 稳定，同状态保持原顺序），恢复后自动回到原来位置；全屏视图同步生效。
- **备站「备份新鲜度」不再报假异常**：备站不承担备份（文档包由主站打、再由镜像同步），本地没有
  `kb-*.tar.gz` 属正常。自检按角色判定，备站该项直接显示「跳过本项」，不再长红。
- **右上角红色提示残留已停用单元**：`mkdocs-autopush-hourly.timer`、`mkdocs-sitebuild.timer` 已停用，
  但自检仍把它们算「单元异常」，右上角常驻「2 个单元异常」。这次连 unit 文件一起移除。

### 变更

- **移除两个空转定时器**：`mkdocs-autopush-hourly.timer`、`mkdocs-sitebuild.timer` 及其 service 文件
  从 `/etc/systemd/system/` 删除（原文件已备份到 `backup/admin/units-removed-<时间>/`，回退只需拷回
  + `systemctl daemon-reload`）。发布统一走 `mkdocs-autopush.timer` 一条路径，站点重建由
  `autopush.sh` 成功后触发 `kb-site-build`，备站由 `kb-mirror-sync` 在对端触发重建。
  移除后定时器从 9 个变 7 个，自检 23/23 全通过。

## 1.5.13 · 备份自动可恢复性校验 + 备份来源归一 + 发布构建去重（2026-12-16）

### 新增

- **备份打完自动体检**：每次生成备份（文档 / 配置 / 文档+配置 / 待归档 / 恢复前 / 升级前）后立刻跑一遍
  可恢复性校验，结论写进同名 `.json` 的 `verify` 字段，并追加到 `backup/admin/backup_verify.json`
  （保留最近 100 条）。面板「备份与容灾」新增「可恢复性」列：`✔ 已校验` / `✘ 校验失败` + 时间，
  悬停看失败项与说明；「立即备份」成功的提示也带校验结论。
- 校验项：压缩包可打开、顶层路径在白名单内、有清单、篇数与清单一致、解包后 md 能按 UTF-8 读、
  没误带待归档。待归档包常有 1GB，只做浅校验（不解包），其余包解包逐篇读。

### 修复

- **旧包顶层路径被误判「不安全」**：早期 `tar czf x.tar.gz .` 打的包成员名都带 `./` 前缀，顶层被算成
  `.`，校验报错、面板恢复也直接拒绝。现在成员名统一规范化后再判顶层。
- **升级前包被误当文档备份**：`kb-pre-upgrade-*` 实际是升级前的**代码仓**快照（含 `server/`、`windows/`、
  `hooks/` 等，不含 `docs/`）。现在单独判定为「代码仓快照（不含 docs）」，恢复时明确提示只能手工解包回滚代码。
- **备份来源与分类全覆盖**：`kb-backup-normalize` 把 6 个历史无来源包改名迁入 `backup/admin/` 并补 sidecar
  （其中 `…1113` 压缩包已损坏，照样标红归档）；历史包的 `kind` 按文件名纠正，缺校验记录的补跑浅校验。
- **s302 加速通道重启后整块挂掉**：`s302-1000.service` 以 `User=s302` 跑，`/run` 是 tmpfs，重启后
  `mkdir /run/s302/1000: permission denied` 无限重启；而 `/etc/hosts` 把 github.com 全指到 127.0.0.1，
  于是整机 GitHub 不可达（发布、推送、Release 全失败）。unit 加 `RuntimeDirectory=s302` 修好。

### 优化

- **发布构建去重**：5 分钟 `mkdocs-autopush`、每小时 `mkdocs-autopush-hourly`、20 分钟 `mkdocs-sitebuild`
  三条构建路径合并为一条「有改动才构建」。`autopush.sh` 用 `/var/lib/mkdocs/last-build.json` 记
  `{head, version}`，HEAD 与 VERSION 都没变就跳过 `mike deploy`（省掉每 5 分钟一次 15~45 秒的白构建）；
  发布成功后自动后台触发 `kb-site-build` 重建 8000 端口静态站点。两个重复定时器已 `disable --now`。
- **修掉"每轮仍在构建"的真 bug**：`autopush.sh` 里 `SKIP_BUILD` 默认是 `0`，被当成了「本轮已提交」，
  于是工作区干净时也照样 `mike deploy` 一遍。改成显式 `COMMITTED` 标记后，无改动时 2 秒内退出
  （日志：`无改动、版本未变（HEAD xxxx / 1.5.13），跳过构建`）。
- **修掉 unit 里写死的 `Environment=VERSION=1.5.4`**：此前每次发布都部署成 `1.5.4` 并把 `latest` 指过去，
  现在版本号只认仓库根 `VERSION` 文件。

## 1.5.12 · 服务/定时器列表定高 10 行 + 自动刷新不再重排（2026-12-16）

### 修改

- **卡片高度与 10 行对齐**：常驻服务、定时器任务两张列表固定为「10 行」的高度（行高 40px + 间隙），
  服务只有 7 个也不再塌成半截，单元多了在列表里滚动，或点右上角 ⛶ 全屏看全部；右侧「全站自检」
  列同高（`#scBox` 定高滚动），三列视觉齐平。
- **行内右侧不再被长 unit 名撑爆**：网格改为 `状态点 / 名称+短标识+标签 / 时间 / 检查`，
  unit 名去掉 `mkdocs-` 前缀与 `.service` `.timer` 后缀、最多 110px，且与中文名重复时直接不显示；
  完整 unit 名放进行 `title`，鼠标停一下即可看。
- **异常项置顶包含「systemd 已 failed 但还没手动检查」的单元**：排序判定由「只看 `ok`」改为
  「检查缓存 + `failed_units`」双源，服务/定时器两列都把异常放最前。
- **自动刷新不再重排列表**：`/api/status` 的 5 秒刷新原来是重写整段 `innerHTML`（顺序被重排、
  滚动位置被清零、正在看的那一行被顶走）。现在改为就地打补丁（只改状态点、标签、上次检查时间），
  DOM 不动、顺序不动、滚动不动，检查结果更不会被刷没；只有「单元增删」才整块重绘并还原滚动位置。
- **检查完不跳位**：单个「检查」只更新本行，不重排；点「全部检查」跑完才按异常在前重排一次，
  且把滚动位置还原，等于「检查完回到原来的地方」。

### 版本

- `VERSION` 1.5.12，面板 1.7.33。

## 1.5.11 · 明亮主题显示修复（2026-12-16）

### 修复

- **明亮（白色）主题下按钮、下拉框变纯黑块、文字看不见**：`panel.css` 里几十条主题覆盖规则写成了
  `body[data-theme=light],body[data-theme=blue] .btn{…}`。这个选择器在逗号左侧只命中 `body` 本身，
  `.btn` 等后缀只在 `blue` 分支生效，因此 **light 主题下所有覆盖规则整体失效**：按钮沿用暗色主题的
  `#222836` 深底，文字又是 `--fg` 的深色，结果就是黑底黑字的黑块。
- 现已把 50 条规则全部展开为 `body[data-theme=light] X,body[data-theme=blue] X` 的正确形式，
  覆盖 `.btn`（含 `pri/danger/hover/disabled`）、`nav button.on`、`select`、`input`、`textarea`、
  `.tag`、`.list`、`tr:hover`、`.toast`、`.hint`、`.tmenu`、`.ctip`、`.dlhead` 等。
- 验证：明亮主题下运行监控、备份与容灾、内容中心、标签、共享 5 个页面共 1129 个控件中
  **深色控件 0 个**；暗色主题仍是深底浅字，浅蓝主题不受影响。
- 面板版本 **v1.7.32**。
- **样式改了却看不到（第二个隐患）**：`/static/panel.css` 原来带 `Cache-Control: max-age=3600`，
  浏览器会拿着旧样式一小时，即使服务端已修好也还是黑块。现在 `/static/` 下的 `.css` / `.html`
  改为 `no-cache` + `ETag`：每次普通刷新只做一次 304 校验（几十字节），改完样式立刻生效，不必按
  `Ctrl + F5`。JS 的 URL 自带 `?v=面板版本`，仍按 1 小时强缓存。


## 未发布 — 2026-12-09（扩展 v1.4.1：书签整理可补做、可见）

- 「📁 从浏览器收藏夹导入」卡新增 **🧹 整理书签** 按钮：把清单里所有「已下载」条目对应的书签一次性挪进 `书签栏 / 已归档文档 / 微信|语雀`，以前下载的历史条目也能补做。
- 进「采集归档」页时自动补做一次（同一页面只跑一次），历史上漏挪的书签不用手点。
- 「加入并下载」后自动盯进度：全部下载完 → 归档 → 挪书签，一条龙。
- 书签匹配放宽：先按完整地址对，对不上再用去掉 `?参数` / `#锚点` / 末尾斜杠的地址对（语雀、公众号常带 utm 尾巴）。
- 失败不再静默：没装扩展、扩展未响应（旧版本）、书签里找不到对应条目，都会在页面上给出具体提示，并在收藏夹卡标题后显示 `扩展 vX.Y.Z`，版本低于 1.4.1 直接提示去重载。

## 未发布 — 2026-12-09（扩展 v1.4.0：归档后自动挪书签）

- **文档下载归档后自动整理书签**：条目进「已归档」时，浏览器里对应的那条书签被移动到 `书签栏 / 已归档文档 / 微信`（公众号）或 `书签栏 / 已归档文档 / 语雀`；两个子目录不存在会自动创建。
- 已经在「已归档文档」下的书签不会重复搬（返回 `already: true`）；没被收藏过的链接不动，只提示「N 条本来没收藏」。
- 触发点三处：批量「⬇ 下载选中」全部落库后、单条「下载」完成后、以及手动点「归档」时。
- 逻辑放在扩展后台 `background.js`（`chrome.bookmarks.create/move`），面板通过 `content.js` 传 `archiveMarks` 消息；假 `chrome.bookmarks` 单测通过：语雀/微信各归位、md 不动、重跑幂等。

## 未发布 — 2026-12-09（扩展 v1.3.0：收藏夹搬进面板页）

- **采集归档页新增「📁 从浏览器收藏夹导入」卡**：检测到扩展就出现，点「读取收藏夹」→ 文件夹下拉（带子树条数）/ 搜索框 / 勾选 / 全选 / 「加入待处理 · 加入并下载」，读的是本机书签。
- **扩展加后台脚本 `background.js`**（`chrome.bookmarks` 只有后台能读）与 `content.js` 桥接：面板页 `postMessage` → 内容脚本 → 后台读书签 → 回给页面，面板侧收在 `#clMk`；扩展版本 1.3.0。
- **令牌自动下发**：面板页打开时把「地址 + 令牌」推给扩展并存进 `chrome.storage`，用户彻底不用手填；扩展弹窗不再提示「还没填令牌」。
- 面板读收藏夹后按 URL 去重，`.md` / 普通网页只做记录，语雀 / 公众号可直接下载。
- 实测：本机 Edge 书签 833 条，文件夹下拉最大为 `书签栏 789 / tools 187 / 国际服 150 / Linux 130`，`.md` 命中 3 条。

## 未发布 — 2026-12-09（扩展 v1.1.0：装没装一眼看出）

- **扩展加 `content.js` 就绪探针**：只在 `<html>` 上写 `data-kb-link-collector="1"`，不读页面内容、不发请求。面板据此判断扩展是否已装。
- **装了扩展 → 引导卡自动收起**：采集归档页顶部那张「⚡ 一键抓当前所有标签」变成一行绿条，只留一句「扩展已装好：点工具栏 🗃 图标」，右上角「展开 ▾ / 收起 ▲」可随时翻出安装命令，状态记在 `localStorage`；没装则保持展开并显示「未检测到扩展」。
- **采集归档表格加批量操作**：每行勾选框（已下载的置灰）、表头全选（只作用于筛选结果）、按名称/地址/来源实时搜索并显示「显示 N / M」、搜索框右侧「⬇ 下载选中」批量提交下载，全部落库后自动归档。
- 引导卡补「商店搜索安装」入口（Edge 加载项商店），分发 zip 改为含 4 个尺寸图标（6 KB → 16 KB）。

## 未发布 — 2026-12-09（容器部署脚本）

- **新增 `deploy/install-docker.sh`**：一个脚本覆盖三种装法——`--mode repo`（dnf 源）、`--mode binary`（官方静态包）、`--mode offline`（本地 rpm 或 tgz，全程断网），装完自动合并写 `daemon.json` 并做验证，支持 `--dry-run` / `--uninstall [--purge]`。
- **知识库新增文档**「Docker 部署脚本：在线 / 二进制 / 离线一键安装」，含离线包制作、参数表、断网实测记录与踩坑（同版本 rpm 约束、阿里云静态镜像滞后、`--nogpgcheck`）。
- 手册「Docker 部署与运维手册」末尾补「一条命令装完」指引。
- **手册 2.5「源码编译安装」重写**：按麒麟篇第 28 课的组织方式改为 7 步实操（清场 → 依赖 → Go → 取源码 → 编译 → 装二进制与 systemd 单元 → 编译客户端与验证），补报错对照表与回滚步骤。

## 未发布 — 2026-12-09（面板）

- **新增浏览器扩展「知识库链接采集器」**：一键抓当前窗口所有语雀/公众号标签 → 面板「采集归档」，支持一键加入并下载。配 `server/web/ext/install-link-collector.sh`（mac/Linux/WSL）与 `.ps1`（Windows）一行安装脚本，可带 `--api/--user/--pass/--dir/--browser` 参数。
- **面板接口放开跨域**：所有响应带 `Access-Control-Allow-Origin: *`，新增 `OPTIONS` 预检（204）与 `GET /api/links/ping`，鉴权仍走 Basic 头。
- **修复 `mkdocs-autopush.service` 失败**：`.git/objects` 下存在 root 属主的松散对象目录，`git add` 报「权限不足，无法在仓库对象库中添加对象」，已 `chown -R mkdocs:docs .git` 并验证对象写入。
- 采集归档页顶部加「一键抓当前所有标签」引导卡，命令按当前面板地址与账号自动生成，可一键复制。

- **「语雀」「微信」两页合一为「下载」一页**：顶部一条统一页眉，左右两个状态胶囊实时显示「空闲 / 下载中 · 篇数与耗时 / 上次成功或失败」；下方左右并排「语雀」与「微信公众号」两张表单卡，窄屏自动堆叠为单列。
- **下载中不再整页重绘**：改为每 2.5 秒就地更新日志、状态胶囊与公众号进度条，已输入的链接不会被刷掉；两边可同时进行、互不干扰。
- 公众号进度条、目标目录常显、失败态红色标识补齐。
- **窄屏布局优化**：宽度不足 1180px 时页头改为两行（标题与工具一行、导航一行横向滚动），不再出现导航按钮竖排把正文挤下去；620px 以下隐藏时钟、压缩按钮。

## v1.5.10（2026-12-15）

### 修复

- **自动发布失败 `Nav entry "待归档" not found`**：`kb-docorder` 之前只按目录名排除，根键实际是 `.`，导致 `待归档` 仍被写进根 `.pages`。现在 `sync/apply/check/all_dirs` 全部识别 `mkdocs.yml` 的 `exclude_docs`，根目录（`""`/`.`）统一过滤，遍历时直接剪枝排除树；顺序检查、站点构建、`mike deploy` 均恢复正常（实测构建约 14 秒，发布全程约 34 秒）。
- **全站自检“主备镜像同步”误报“还没跑过”**：自检里把已是 `backup/admin` 的 `BACKUP` 又拼了一层 `admin`，实际读取 `backup/admin/admin/mirror.json`。改为 `BACKUP/mirror.json`；同样问题的 `link_skip.json` 路径一并修正，并自动迁移旧文件。自检恢复 **25/25**。

### 新增 / 优化

- **监控页全屏交互调整**：
  - 常驻服务、定时器、全站自检每张卡片**右上角只保留一个全屏入口**；自检不再每项一个按钮，改为点击条目标题行看该项全屏日志。
  - 从全屏总表进入单个服务/定时器后，详情窗口底部新增 **「← 返回整体服务/定时器窗口」**；自检详情支持「← 返回全部自检」。
- **待归档同步改为 1 小时一次**：新增 `kb-arc-sync.service/.timer`（`OnCalendar=hourly`），专门把 `docs/待归档/` 增量镜像到备站；5 分钟主镜像 `kb-mirror-sync` 排除该大目录，减少高频扫描与 IO 争抢。日志 `/var/log/kb-arc-sync.log`，定时器可在面板直接检查。
- **发布与刷新性能**：
  - `/api/status` 缓存 20s → 60s，后台保活扫描 40s → 60s，减少每轮对 7900+ 图片与 `ps/journalctl` 的扫描；命中缓存约 2ms。
  - 定时站点重建 `mkdocs-sitebuild.timer` 10 分钟 → 20 分钟，降低与 `mike deploy` 抢 CPU/IO。
  - `kb-docorder` 扫描直接跳过 `exclude_docs` 目录树，顺序同步更快。
- 面板版本 **v1.7.31**。


## 1.5.9 · 运行监控改版 + 主备资源明细 + 浅蓝主题（2026-12-15）
- **服务/定时器列表**：两个卡片各限 10 行高度（约 410px）超出滚动，卡片不再被服务数量撑到半屏；每行固定 `状态点 / 名称+unit+状态 / 上次检查 / 检查` 四列网格，「检查」永远贴最右，名字再长也不会换行错位。
- **检查结果全屏**：点「检查」不再就地挤出一小段，而是整屏弹层展示结论、详情、检查时间与最近 journal 日志（沿用 v1.5.8 的 `======` 分隔与红黄绿着色），底部可「重新检查 / 全部检查一遍」；卡片右上角新增 ⛶ 全屏列出该卡片全部单元与状态。
- **异常优先展示**：检查失败或 systemd 处于 failed 的单元自动置顶标红，并在页面右上角弹出「⚠ N 个单元异常」浮窗，点一项直接打开对应单元的全屏详情；`failed_units` 增加 `systemctl is-failed` 复核，不再把刚跑完的 oneshot 误报成失败。
- **趋势图三分线**：「服务可用趋势」改为常驻服务在线 / 定时器在线 / 总共在线三条线，历史采样新增 `so/sn/to/tn` 字段（老数据缺失时自动只画已有线）。
- **资源明细（📊 明细）**：`host` 采集补齐 CPU 型号、物理核/线程、当前与最高频率、每核占用、负载三值、内存 Cached/Buffers/Available、Swap、各挂载点容量与 inode、CPU 占用最高的进程；新增 `failed_res[]` 记录异常单元的主 PID、线程数、RSS、累计 CPU、退出码、重启次数与命令行。前端分组全屏展示。
- **自动刷新只刷数据**：5/30/60 秒自动刷新改为原地更新（数字、列表、曲线），已展开的检查结果、已打开的弹层都不再被冲掉；手动 ↻ 仍整页重绘。
- **主题**：右上角主题按钮换成下拉（明亮 / 暗色 / 浅蓝），新增浅蓝配色（浅蓝底 `#e9f3fd`、蓝灰分隔线），跟随 `kb_ui` 本地保存。
- 文档新增 6.14「运行监控改版」；面板 1.7.30。
## 1.5.8 · 文章目录规范 + 面板日志统一配色（2026-12-15）
- **文章目录规范（#1）**：新增工具 `kb-layout`（`check` / `fix [--root 子目录]`）。规范是「一篇正文 = 同级 `<编号-标题>.md` + 同名文件夹只放图片」，改正此前把正文写成 `<目录>/index.md`、正文与图片混层的写法。`fix` 会把 `index.md` 搬到同级、给指向目录内图片的相对链接补 `X/` 前缀、目录空了就删掉，改前逐篇备份到 `backup/layout-<时间>/`。
- **全库整改**：`kb-layout fix` 已把 163 篇 `待归档/微信专辑/**` 的文章从 `X/index.md` 搬到同级 `X.md`（备份 `/srv/mkdocs/backup/layout-20261215-163248`），全部为纯文字无图文章；`kb-docorder` 顺序表随后按编号自然重排（14 个目录被刷新），左侧导航与右侧表格仍保持同一顺序。
- **下载即规范**：`server/vendor/wechat_album.py`（含 `windows/app/` 同名文件）在落地流程里新增 `_fix_layout()`，下载完自动跑 `kb-layout fix --root <本次专辑目录>`，新文章不再需要事后人工整理。
- **面板日志统一格式（#2）**：新增 `kbLogHTML(lines)` / `kbLogPaint(el,lines)` 两个前端工具函数——**首尾各一条 `======================` 分隔线**，逐行判色：错误（错误/失败/异常/error/fail/traceback/denied/✗/❌）标红、警告（警告/注意/跳过/重试/超时/warn/⚠）标黄、成功（成功/完成/已推送/已备份/已同步/运行正常/ok/✔/✅）标绿，其余常态色，深浅主题分别调过对比度。
- **覆盖范围**：`download.js` 的语雀/网页/公众号专辑/正文清理/去水印五个日志块、`overview.js` 的推送日志与单元检查 journal 与全站自检逐项日志、`kbfiles.js` 的打包/同步日志、`mirror.js` 的主备镜像日志、`panel.js` 的历史推送日志与一键升级进度，全部改用统一渲染（不再直接写 `textContent`）。
- **文档**：使用指南新增 6.12（文章目录规范：规则、`kb-layout` 用法、备份位置、下载器自动执行）、6.13（面板日志统一格式与配色）；变更记录补一行。
- 版本号：`VERSION` 1.5.8，面板 1.7.29。
## 1.5.7 · 目录顺序统一 + 图片去水印 + 运行监控自检（2026-12-15）
- **左侧导航与右侧表格同源排序**：新增唯一顺序源 `.kborders.json`（207 个目录、1200+ 条目，放仓库根目录）与工具 `kb-docorder`（`sync` 收新文件按 mtime 追到末尾 / `apply` 按序重写全部 `.pages` / `move` 单条上下或置顶置底或移到指定文档前后 / `check` 一致性自检）。`kb-site-build` 改为 `kb-inner-config → kb-pages-fix → kb-docorder sync → kb-docorder apply → mkdocs build`，因为 `kb-pages-fix` 会补 `- ...` 兜底，必须在它之后再写顺序；`hooks/index_listing.py` 的 DOC-LIST / SECTION-LIST 也读同一份顺序表。结果：左边标题顺序 = 右边 001/002 编号顺序，新文章自动排最后。
- **面板右键调序**：内容中心文档列表右键 →「上移 / 下移 / 移到最前 / 移到最后 / 查看目录顺序 / 打开线上页面」；「查看目录顺序」弹层列出目录全部条目，每行带 ↑↓ 并可「移到这之前 / 之后」。接口 `GET /api/doc/order`、`POST /api/doc/order/move`，改完后台触发站点重建。
- **图片去水印（新）**：`kb-watermark` 用模板匹配替代"右下角有浅灰文字就抹掉"——模板按图宽等比多档缩放，在底部 30% 做**梯度图归一化互相关**，候选位置再用按笔画密度取分位数二值化的 Dice 复核；只清模板笔画覆盖的像素并用窗口内中位色填平，周围正文不动。单张用例实测水印消失、正文完整，时间戳/按钮边框不再误伤。
- **下载即去水印**：`server/vendor/wechat_album.py` 在写目录主页前调 `kb-watermark clean --dir <本次专辑目录>`（工具缺失或目录不在 `docs/` 下静默跳过），新下载图片落地即无水印。
- **面板去水印卡片**：下载页新增「🧽 图片去水印（公众号水印）」，可扫描已有图片 / 扫描并清理 / 刷新，4 秒轮询进度与命中样例；接口 `GET /api/watermark`、`POST /api/watermark`。
- **运行监控拆分服务与定时器**：概览页「运行监控」分成「常驻服务」（`N/N 运行正常`）与「定时器任务」（`N/N 定时运行 · 下次时间`）两张卡，每行一个「检查」按钮，点开即跑 `systemctl show` + `journalctl -n 15` 并把结论与日志展开在该行；两张卡各有「全部检查一遍」。
- **新增全站自检**：一格格小框，覆盖每个 service/timer 单体检、`hooks/` 全部 `py_compile` 与 `mkdocs.yml` 挂载数、`kb-docorder check` 顺序一致性、站点 8000 与面板 8090 HTTP（401/403 记为正常）、GitHub 302 通道、SMB 同步、主备镜像、备份新鲜度（48h 内有 docs/full）、磁盘 <92%；每框带 `<details>检查日志`。接口 `POST/GET /api/selfcheck`、`POST /api/unit/check`，状态写 `backup/admin/selfcheck.json`。
- **文档**：使用指南新增 6.9（显示顺序与右键调序）、6.10（图片去水印与下载自动清理）、6.11（服务/定时器分区检查与全站自检）。
- 面板 1.7.28。
## 1.5.6 · 备份自带来源与类型 + 恢复前可校验（2026-12-15）
- **备份包自带来源**：整库快照改名 `kb-<类型>-<主机>-<时间>.tar.gz`，类型区分 `docs`（知识库文档）/ `conf`（站点配置）/ `full`（文档+配置）/ `arc`（待归档）/ `pre-restore`（恢复前快照）/ `pre-upgrade`（升级前快照）。文件名一眼看出「哪台机器、备了什么」。
- **双份清单**：每个包旁边有同名 `.json`（来源 IP + 主机名 + 主备角色、内容范围、md 篇数与文件数、保留份数、说明）；包内第一个成员是 `BACKUP-MANIFEST.json`，拷到 U 盘或发到别的机器也认得出。
- **新增「校验」按钮**（`POST /api/backup/verify`）：解包到临时目录做体检——能否打开、顶层路径是否安全、有无清单、md 是否都能 UTF-8 读、篇数与清单是否一致、`mkdocs.yml` 是否像配置、待归档包是否只含待归档且未混进正式文档。只读，不动仓库，返回逐项结果。
- **「立即备份」改下拉**：文档+配置 / 仅知识库文档 / 仅站点配置，默认文档+配置；面板列表新增「类型」（彩色徽章）与「来源」（IP + 主机名）两列，「内容」列显示「N 篇 · M 文件」，表下加六类图例说明。
- **待归档备份统一命名** `kb-arc-<主机>-<时间>.tar.gz`，同样带清单，面板可直接恢复（只覆盖 `docs/待归档`，正式文档不动）。
- **定时目录备份加 `source.json`**：`backup/kb/<时间>/` 里除 `manifest.json` 外再写一份 `source.json`，写明 host、ip、主备角色、`md_docs`/`md_archive`，以及每个 `.tar.zst` 的中文含义（前端 / 文档 / 待归档 / 后端配置）；推 SMB 时一起带过去，Windows 里打开就知道是谁备的。
- **恢复能力实测**：`kb-docs-*` 恢复后正式文档回到 115 篇、`docs/待归档` 原样保留；`kb-arc-*` 恢复后待归档回到 893 篇、正式文档不再变动；每次恢复前自动生成 `kb-pre-restore-*` 可回滚；恢复后站点重建 exit=0、首页 200。
- 面板 1.7.27。
## 1.5.5 · Windows 一键安装/更新 + 面板版本检查（2026-12-15）
- **修「新文档不进列表/导航」**：章节首页的「当前收录 N 篇」改为构建时按真实篇数生成（`hooks/index_listing.py`），`<code>SECTION-LIST</code>` 列表照旧自动扫描；`kb-site-build` 构建前调用 `kb-pages-fix`，按列表项缩进给缺 `- ...` 的 `.pages` 补齐（错误的列首写法会被纠正），新建/拖入的 md 不用再手工改导航。
- **新增 `windows/kb-bootstrap.ps1`**：一条命令（CMD / PowerShell 均可）完成「测 GitHub 连通性 → 不通就拉起 steamcommunity_302 → 认本机进程与安装目录 → 没装自动装、装了直接升级 → 输出地址/账号/密码并写结果 JSON」。全程 `[n/8]` 步骤与下载进度条，结果落 `data\bootstrap-<时间>.json` 与 `C:\ProgramData\KBConsole\bootstrap-last.json`。
- **面板「版本与更新」**：右上角头像红点提示有更新；弹窗分 Linux（面板/站点，显示 `当前 → 最新`、落后提交与提交标题、一键升级）与 Windows（`windows/VERSION → latest.json`、notes、下载与一键命令）两块。新增 `GET /api/versions`、`GET/POST /api/upgrade`、`kb-self-upgrade.service`（备份 → stash → ff/rebase → 重启 → autosync 重建）。面板 1.7.26。
- **备份与容灾**：整库快照 / 文件备份 / 镜像同步三页并为一个分组，各自标清用途、产物与保留份数。
- **Windows 目录收拢**：`updates/latest.json` → `windows/updates/`，升级包 → `windows/dist/`，浏览器扩展 → `windows/ext/`，全量安装包 → `windows/packages/`；客户端与面板默认目录改 `windows/updates` 并保留 `updates` 旧路径兜底，老机器不掉线。
- **发布脚本**：`发布更新.ps1` 现在同时产出升级包、`latest.json`、全量安装包与 `installer.json`（安装包只留最新一份），并自动同步 `updates/` 兼容镜像。
- **文档**：使用指南新增 6.6（备份三分组）、6.7（版本检查与一键升级）、6.8（Windows 一键安装/更新）。
## 1.5.4 · 面板服务清单去重（2026-12-14）
- 由 timer 驱动的 oneshot 服务（sitebuild / autopush / autopush-hourly / log-rotate）不再单独占一行，只显示 timer，状态为「定时运行」，正跑时「运行中」。
- 面板从 15 行降到 11 行，无「待触发」空行；核实 4 个 timer 与 5 个常驻服务全部在用，未删任何单元。
- 面板 1.7.16。
## 1.5.4 · 备份拆分（2026-12-14）
- 「立即备份」排除 `docs/待归档`：整包 972 MB → 23 MB，15 份保留不再吃满磁盘。
- 新增「待归档单独备份」：`arc-YYYYmmdd-HHMMSS.tar.gz`，只打 `docs/待归档`，保留 3 份，恢复只覆盖该目录，正式文档不受影响。
- 恢复主库时先把 `docs/待归档` 挪开、恢复完搬回，避免「整目录重建」把未归档内容删掉。
- 面板 1.7.15，备份页类型新增「待归档」。
## 2026-12-14 · GitHub 通道交给 Steamcommunity 302 + 导航/站点自动同步收尾
- **删除 `kb-gh-ip` 全套**（脚本、`kb-gh-ip.timer`/`service`、`/etc/sudoers.d/kb-admin-gh`、`/var/lib/mkdocs/gh-ip.json`）。
  改为由本机 `s302-1000.service`（Steamcommunity 302 v15）把 `github.com` / `api` / `codeload` / `raw` / `objects` / `rainayom.github.io`
  解析到 `127.0.0.1:443`，由内置 Caddy 反代加速；实测 `curl https://github.com/` 200（1.5s）、`api.github.com` 200（0.6s）、`git ls-remote` 与 `git push --dry-run` 均正常。
- 面板「备份」页的线路卡改成 **302 通道状态**（本机 443 连通 + `s302-1000.service` 是否 active），不再调用已删除的优选脚本；
  拉远程失败时会自动 `systemctl restart s302-1000.service`。面板 1.7.14。
- **修站点偶发只剩几百个文件**：`kb-site-build` 现在自己 `flock`，`mkdocs-sitebuild.timer` 与 `kb-autosync` 同时触发时只跑一个，
  不再出现两个构建同时写 `site.tmp`、换站换出半成品的情况（现 1006 个 html / 9246 个文件）。
- **修 autosync 与构建锁自锁**：`kb-site-build` 自己持 `flock -w 600` 排队，`kb-autosync` 不再套第二层锁（同一文件双层锁会把自己锁死，表现就是「新建目录后页面一直 404」）；构建失败保留待重建标记，下一轮自动重试。实测新建文件夹约 110 秒页面 200、删除约 105 秒 404。
- **8000 换多线程服务** `kb-serve.py`：HTML 一律 `no-cache`（改完 8 秒重建好，刷新即见新页面），css/js/图片 1 小时缓存，HTTP/1.1 长连接。
- **左侧导航自动生成**：docs 下 13 个 `.pages` 统一补 `- ...`，新拖进来的目录不用再手改导航；新建文件夹仍自动补 `index.md`（模板带 `<!-- KB-CARDS -->`，子目录/文章卡片自动列出），
  并收紧规则：`img`/`assets`/`images`/`stylesheets` 这类素材目录和「文章同名图片夹」不再被塞索引页。
## 2026-12-14 · GitHub 线路优选改为真实请求探测
- 原来只测 TLS 握手：握手能过但请求挂死的线路也会被选中，`git push` 依旧卡 21 秒报 `Couldn't connect to server`。
  现在每个候选 IP 都要真发一次 HTTPS 请求并读到状态行，**响不出来的直接淘汰**。
- 探测时**校验证书域名**：证书对不上的镜像（实测出现过 `no alternative certificate subject name`）不再入选。
- `api.github.com` 拆出独立 IP 池（`140.82.112.5/.113.5/.114.5/.116.5/.121.5/.6` 与 `20.27.177.116`/`20.205.243.168`/`4.237.22.38`）：
  之前复用 `github.com` 的 `.3` 拿到的是网页前端，API 一律 404，Release 也就发不出去。
- 实测：优选后 `git ls-remote`、`git push`、`api.github.com` 首次即通。
## 2026-12-14（SMB 改动自动同步：文件夹即页面）
- **新增常驻服务 `kb-autosync`**：每 5 秒轻扫 `docs/`（只看目录和 md/图片 mtime），SMB 里新增、移动、改名、删除文档后，去抖 8 秒自动触发 `kb-site-build` 原子重建，8000 页面 8–15 秒内更新；构建用 `flock` 串行，和原来的 10 分钟定时器不冲突。
- **文件夹即页面**：通过 SMB 新建的空文件夹会自动生成 `index.md`（带 `tags` 与 H1），导航里立刻出现；删除文件夹后页面与导航一起消失。文章图片文件夹（同级有 `文章名.md`）不会被误塞索引页。
- **SMB 写权限修好**：`docs/` 全库目录统一 `2775`（setgid + 组可写）、文件 `664`，`mdftp` 可以在任意子目录里新建/拖拽/删除，不再出现 `Permission denied`。
- **面板知识库实时**：`/api/kb` 读的是磁盘实时目录，SMB 改完刷新面板即可看到新库/新页面。
## 2026-12-14（文章目录统一 + GitHub 加速换 UsbEAm 池）
- **文章目录统一成「文章名.md + 同名文件夹放图片」**：语雀的 `X.md + X.assets/`、微信/网页的 `X/index.md + X/assets/` 全部转成 `X.md + X/`，正文图片引用同步改写成 `X/img_001.png`。一次性迁移 712 篇、7888 张图，站点与面板阅读页均已验证（页面 200、图片 200）。
- **下载链路同步改造**：`wechat_md` / `wechat_album` / `yuque_md` / `web_md` 以及扩展直传 `web_upload` 都按新布局落盘；面板「整理」按钮（`normalize_docs`）方向反转，旧目录再点一次即可归位。
- **专辑目录主页链接跟着改**：`X/index.md` → `X.md`，24 个专辑首页已批量修正。
- **GitHub 线路候选池换成 UsbEAm Hosts Editor 的 GitHub 规则 IP**：`kb-gh-ip` 的 `github.com / codeload / api` 候选改为羽翼城整理的全球节点（52.x / 13.x / 140.82.x / 192.30.x / 20.x 等 26 个），仍按 TLS 握手耗时挑最快写 `/etc/hosts`，每 30 分钟自动重测。本轮实测 `github.com → 140.82.121.4`、`api → 140.82.121.4`。
- **推送恢复稳定**：换池后 autopush 连续两次自动提交并推送成功（main `f56a5c49`），gh-pages 已随之发布 `1.5.4`。
## 2026-12-14（GitHub 线路自动优选 + 面板首屏/内存优化）
- **自动测速优选 GitHub 线路**：新增 `deploy/kb-gh-ip`（装到 `/usr/local/sbin/kb-gh-ip`）+ `kb-gh-ip.timer` 每 30 分钟跑一次。并发探测 `github.com`、`codeload.github.com`、`api.github.com`、`raw.githubusercontent.com`、`objects.githubusercontent.com`、`rainayom.github.io` 的候选 IP（内置表 + `api.github.com/meta` 官方段），按 TLS 握手耗时挑最快的写进 `/etc/hosts` 的标记块，替换旧的手工固定 IP。实测把 `github.com` 切到 20.27.177.113（约 270ms）。
- **「刷新远程列表」不再干等 21 秒**：`git fetch` 超时从 600s 压到 25s，并加低速断线参数；失败时后台自动触发一次线路优选并提示「10 秒后再点刷新」。远程列表结果加 60 秒缓存，手动刷新走 `?force=1`。实测冷启动 0.9s（原来直接 21s 报错）、命中缓存 1ms。
- **首屏提速**：`/api/status` 冷启动从 1.5s 降到 0.7s（待归档 892 篇不再逐篇读正文算字数，图片/占用改由「存储」页精确统计）；静态 JS/CSS 走 gzip（`panel.js` 从 ~60KB 压到 19.7KB），并保留 1 小时浏览器缓存。
- **内存优化**：概览趋势图把 7 天约 1 万点抽稀到 400 点再画（只影响渲染，鼠标悬停仍读原值），单页 SVG 路径与 DOM 明显变轻。
- **图片快很多**：`/api/asset` 加 ETag + `max-age=86400`，回看同一篇文档时图片直接 304 不再重下；正文 `<img>` 统一加 `loading="lazy" decoding="async"`，长文档先把视口里的图加载出来。
- 备份页新增「GitHub 线路」一行：显示当前使用的 IP 与握手耗时、上次优选时间，旁边一个「测速优选」按钮可手动重测。
- 面板版本 **1.7.11**，`panel.js?v=20261214c`。
## 2026-12-14（面板口径与稳定性：文档=不含待归档、待归档独立、地址跟随主机、推送失败不标红）
- **文档统计口径拆分**：`docs` 只算正常文档（现 110 篇 / 23 MB），`待归档/` 另算一块（892 篇 / 981 MB，图片 7943 张）。首页「文档总数」、概览「文档占用趋势」都改成不含待归档，趋势采样也换新口径。
- **待归档在「存储」页单独管理**：`/api/docs/size` 返回值新增 `arc`，知识库表与「docs 合计」都把 `待归档` 摘出去；存储页多一块「待归档（内网 8000，不进 GitHub Pages）」，显示篇数、合计、正文、图片、文件数。
- **地址不再写死 7.130**：存储页「待归档（8000）」按钮和它的悬浮提示改成读 `location.hostname`，换服务器 IP 后按钮自动跟着变；面板采集白名单的默认值也改成当前主机。
- **推送失败不再把单元标成 failed**：`autopush.sh` 的 `git push` 改成 3 次重试，网络确实不通时打印「本轮跳过，下一轮自动重试」并正常退出（退出码 0），改动留在本地等下一轮；此前 GitHub 网络抖动会让 `mkdocs-autopush.service` / `-hourly` 反复进 failed 状态，概览显示 8/10。
- 面板版本升到 **1.7.10**，`panel.js?v=20261214b`，避免浏览器拿旧前端。
## 2026-12-14（SMB 共享恢复 + 面板读日志权限）
- **重装 samba 并重建共享**：7.40 迁移时 samba 没跟着装回来，面板「共享」页报 `缺少 /usr/local/bin/kb-smb`。已 `dnf install samba samba-client`，重建 `mdftp`（uid 990、`/sbin/nologin`、入 `docs` 组，系统库与 Samba 库密码统一为同一值），执行 `deploy/install-smb-helper.sh` 装回 `/usr/local/sbin/kb-smb` 与 sudoers 规则，建 `[docs]` 共享 → `/srv/mkdocs/repo/docs`（`valid users = mdftp`、`read only = no`、`force group = docs`、`create mask 0664`、`directory mask 2775`）。`smb`/`nmb` 已 `enable --now`；Windows 实测 `\\192.168.7.40\docs` 可读写，新建文件属主 `mdftp:docs`。
- **面板「历史推送日志」修复**：以 `mkdocs` 身份读 journal，报 `No journal files were opened due to insufficient permissions`。已 `usermod -aG systemd-journal mkdocs` 并重启 `mkdocs-admin`，现在能正常列出发布记录。
- **服务趋势重新计入 smb**：`smb.service` 装回后按 `_unit_exists()` 逻辑自动回到服务清单，现为 **10/10 在线**。
- **地址收口到 7.40**：`地址与账号总览` 的 SMB / SFTP / SSH 三行、`使用指南/index.md`、`管理面板/archive.md` 里的 `192.168.7.130` 全部改为 `192.168.7.40`，SMB 共享名由 `share` 改为 `docs`；`/srv/mkdocs/CREDENTIALS.local.md` 同步更新。
## 2026-12-14（发布版本收敛 + 面板服务清单按实际装机过滤）
- **gh-pages 只留两个版本**：原来堆了 `1.2 / 1.3 / 1.5 / 1.5.2 / 1.5.4`，而 `latest` 还指向 `1.3`，所以线上 `https://rainayom.github.io/1.5.4/` 是 12-08 的旧快照，跟内网 7.40 不一致。已 `mike deploy 1.5.4 --update-aliases latest` 并用 `mike delete` 删掉 `1.2 / 1.5 / 1.5.2`，`versions.json` 现在只有 **1.5.4（latest）+ 1.3**。
- **版本号改为读仓库 `VERSION` 文件**：两个 autopush 单元原来写死 `Environment=VERSION=1.3`，于是每次发版都往 1.3 目录里写。现在单元里删掉该变量，`autopush.sh` 按「显式 VERSION → 仓库根 `VERSION`（当前 1.5.4）→ 最近 tag」的顺序取值，发下一版只要改 `VERSION` 文件。
- **面板「服务可用趋势」按实际装机过滤**：`smb.service`、`nginx.service` 是 7.130 时代装过的，7.40 上根本没装，一直显示成两个红点（9/11 在线）。`admin_server.py` 的 `FIXED_SERVICES` 现在会先判断 unit 文件是否存在，不存在就不列；装回来又会自动出现。现在显示 9/9 全绿。
## 2026-12-14（使用指南重组 + Tools 系列专辑入库）
- **导航重组**：`docs/guide.md` 改为 `docs/使用指南/index.md`，`docs/admin-guide/` 改为 `docs/使用指南/管理面板/`，`docs/地址与账号总览/` 改为 `docs/使用指南/地址与账号总览/`，新增 `docs/使用指南/.pages` 固定顺序。一级导航不再单列「管理面板」「地址与账号总览」。面板里「手册」「看说明」链接同步改到 `latest/使用指南/管理面板/`，`panel.js` 版本号升到 `20261214a`。
- **Tools 系列专辑入库**：7.130 故障时中断的 269 篇在 7.40 重下完成，落到 `待归档/微信专辑/Tools 系列`，实收 **268 篇**（第 109 篇「再见 VPN！下一代内核级虚拟网络神器来了」原文已删除，抓不到正文）。专辑总览重生成：**17 本 · 868 篇**。
- 下载器的断点续传依赖专辑目录下的 `.album.json`，这份在 7.130 崩溃时没写出，所以本次是覆盖式从头重下；第二次运行靠新生成的 `.album.json` 只补了 10 篇失败的。
- **顺手**：`gen_album_index.py` 从 `/tmp` 挪进仓库 `scripts/gen_album_index.py`，换机器不用再找。
## 2026-12-14（服务器迁移：192.168.7.130 → 192.168.7.40）
- **7.130 整机故障**，`/srv` 已全量拷贝到 7.40 的 `/root/srv/srv`，原样还原到 `/srv/mkdocs`（5.1 GB）。按文件里记的属主重建了 `mkdocs`（uid 991）与 `docs`（gid 1002），权限不变。
- **脚本与单元重新落地**：`kb-inner-config`、`kb-site-build`（原子构建到 `site.tmp`、成功才换 `site`）、`kb-log-rotate` 三个脚本按 12-11 的最终版本重建；systemd 单元恢复为 `mkdocs-serve`(8000 静态) / `mkdocs-admin`(8090) / `mkdocs-editor`(8080) / `mkdocs-sitebuild.timer`(每 10 分钟) / `kb-log-rotate.timer`(每天 00:10) / `mkdocs-autopush{,-hourly}.timer`。
- **站点地址改到新机器**：内网配置生成器、`mkdocs.local.yml`、面板 `settings.json` 的链接都改成 `http://192.168.7.40:8000/`；文档里 6 个带端口的旧地址（`guide.md`、`地址与账号总览/服务与账号总览.md`、Docker 手册、`admin-guide/*`）一并替换。7.130 的主机清单描述没有改动。
- **GitHub 推送改走 token**：7.130 的部署私钥在 `/var/lib/mkdocs/.ssh`，不在 `/srv` 里，没随备份过来。改用 `backup/admin/gh_token` 的 HTTPS 方式（系统级 `url.insteadOf` + `credential.helper store`，凭据放 `/var/lib/mkdocs/.git-credentials`），面板 `settings.json` 的 `github.auth` 由 `ssh` 改 `token`。已实测 main 与 gh-pages 都能推送。
- **验证**：8000 首页 / 待归档 / 微信专辑、8090 面板、8080 编辑器全 200；面板 v1.7.9 的状态缓存生效（`/api/status` 约 2 毫秒）；docs 925 篇、站点 886 MB。
- **收尾**：7.130 故障时正在下的「Tools 系列」专辑（269 篇，已完成 190 篇）在 7.40 上续传，下完合入 `待归档/微信专辑` 并重生成专辑总览。
## 未发布 — 2026-12-11（面板 v1.7.9：微信下载落点固定在待归档）
- **整本专辑下载不再问目标库**：专辑卡的「目标知识库」下拉换成固定文案「待归档/微信专辑（不进正式库、不同步 Pages）」，前端把 `dest` 写死，避免手选成 `Linux运维/_清洗验证3` 这类目录，把同一本专辑下出两份（本次 Openstack 就是这样重复的）。
- **单篇/批量导入回到默认**：上次若记在非「待归档」目录下，进页面自动回到 `待归档/微信文章`，仍可临时改。
- 清理了重复的 `docs/Linux运维/_清洗验证3/企业级云计算平台 Openstack`（19 篇，已移入回收站 `backup/admin/_deleted/dup-osc-20261211-171424/`），专辑总览刷新为 16 本 600 篇并重建 8000 站点。
- 面板版本 1.7.9。
## 未发布 — 2026-12-11（面板 v1.7.8：页面先出骨架再填数据，运行监控从 3 秒降到毫秒）
- **`/api/status` 加缓存**：这个接口要遍历 `docs/` 统计篇数体积、再串行跑几次 `git`/`systemctl`，实测 2.7–2.9 秒，是「运行监控」慢的主因。改成 20 秒缓存 + 持锁计算（预热线程和用户请求同时来也只算一遍），并加 `_status_warmer` 后台线程：15 分钟内有人用过面板就每 40 秒刷一次缓存。实测 `/api/status` 由 2.76 s 降到 **0.002 s**。
- **骨架屏**：`overview.js` 先把导航、跳转按钮、4 张 KPI 卡框、图表框画出来（灰色流光占位），再把 `/api/status`、`/api/hist`、`/api/ext/info` **三个接口并行**请求填进去——原来是 status 与 hist 串行、再 `await` ext，任何一个慢整页就白屏。
- **子页面也有骨架**：`panel.core.js` 新增 `sklPage(title,icon)`，切到还没加载过脚本的页面时先渲染标题 + 占位卡，脚本到位后替换；另加 `prefetchPages()`，首页空闲时按顺序 `prefetch` 其余页面脚本，第二次点页面不再等网络。
- 骨架屏只在首次进入时显示，定时静默刷新（`SILENT`）不闪。
- 面板版本 1.7.8。
## 未发布 — 2026-12-11（面板 v1.7.7：下载进度/实时速度 + 按天日志 + 清除按钮）
- **实时速度与已下体积**：三个下载任务（语雀 / 公众号单篇 / 公众号专辑）的状态接口新增 `bytes`、`bps`、`phase` 三个字段。服务端每 10 秒统计一次目标目录体积，与上次做差取指数平滑值当速度；进度条右侧直接显示「下载中 · 已下 501.7 MB · 115 KB/s」，阶段会在「读取目录 / 下载中 / 收尾」之间切换。
- **刷新页面不丢**：任务状态、日志、进度一直由 `backup/admin/job_state.json` 落盘，页面刷新或面板重启后照样显示上次的任务；只有点「清除记录」或重新发起任务才会重置。
- **新增「清除」按钮**：三张下载卡都在「刷新」右边加了橙色虚线按钮（专辑卡叫「清除记录」），点一下二次确认后只清界面上的日志/进度/结果，**已下载的文件一个都不动**；任务正在跑时按钮自动禁用并提示「任务进行中，结束后才能清除」。
- **下载日志按天存**：所有下载输出改为写 `backup/admin/logs/<kind>-YYYYMMDD.log`（`wechat` / `album` / `yuque`），跨天自动换文件，写满也不截断（界面只显示最近 300 行）。
- **日志自动打包**：`kb-log-rotate.timer` 每天 00:10 把非当天的 `.log` 压成 `.log.gz`，整月的再打成一个 `download-logs-YYYY-MM.tar.gz`，只保留最近 6 个月；老的 `wechat.log`、`wechat_album.log`、`yuque.log` 已就地 gzip。
- 面板版本 1.7.7。
## 未发布 — 2026-12-11（面板 v1.7.6：内网站收敛成一个站 + 归档不重复 + 1 GB 口径）
- **只留一个内网站**：`http://192.168.7.130:8000/` 同时显示正式知识库和待归档，独立的 8010 归档站整套删掉（service / timer / 目录）。文档只有 `docs/` 一份，两份构建配置（`mkdocs.yml` 给 Pages 排除待归档，内网配置自动生成）互不影响。
- **8000 改成静态站 + 原子构建**：`mkdocs serve` 在 500+ 篇、200 MB 图的规模下每次重建吃满单核、构建期间端口不监听（实测 2 分钟以上 000），换成 `python3 -m http.server` 服务 `site/`，另配 `mkdocs-sitebuild.timer` 每 10 分钟构建一次。构建先输出到 `site.tmp`，成功才整体替换 `site`——构建期间页面照常可看，构建失败保留上一版。
- **内网配置改自动生成** `kb-inner-config`：由 `mkdocs.yml` 去掉 `exclude_docs` 生成 `.mkdocs.inner.yml`（`INHERIT` 是合并而非覆盖，手写排除项总被父配置带走）。踩坑记录：`exclude_docs` 的 pattern 会匹配任意层级，写 `微信专辑/` 会把 `待归档/微信专辑` 一起排掉，469 篇直接消失——所以内网配置只写绝不命中的 `__never_match__/**`。
- **归档不再重复**：删掉 `docs/微信专辑 -> 待归档/微信专辑` 软链（下载进程已在用新路径），站点里只剩 `待归档/微信专辑/` 一个入口，旧的 `/微信专辑/` 返回 404。
- **下载直接落待归档**：`wechat_album.py` 批量下载改为先落 `docs/.incoming/<album_id>`，整本下完再 `rsync` 进 `docs/待归档/微信专辑/`——避免构建时撞上正在写的图片而整站构建失败（`FileNotFoundError: assets/img_001.png`）。
- **Pages 配额按 1 GB**：`PAGES_LIMIT` 默认由 1.8 GB 改为 1.0 GB（`PAGES_LIMIT_GB` 可覆盖），扇形图与「剩余」按 1 GB 算。待归档参与备份（`docs` 整棵树打包含 `待归档/`），但不进 Pages。
- **重复文章清理**：按正文归一化 sha1 判重 540 篇（0 组重复），按标题归一化查到 4 组同名、其中 2 组真重复，较短的两篇连同目录移入回收站 `backup/admin/_deleted/dup-20261211-161146/`，并把这些文章在专辑目录页里的链接去掉。
- 存储页右上按钮由「归档站 :8010」改为「📦 待归档（8000）」。
- **公网不再出现待归档入口**：`index_listing` / `tags_json` 按 `site_url` 判断，公网构建时首页文档目录、标签索引都跳过 `待归档/`（内网 8000 照常列出），线上 `微信专辑`、`微信文章` 两个入口彻底消失，点旧地址直接 404。
- **公网产物与内网站点分目录**：`mkdocs.yml` 的 `site_dir` 改为 `site-pub`，内网配置显式用 `site`。此前 mike 发布时会 `Clean site directory` 把 8000 的站点清成公网版（归档全没了），现在两边互不覆盖。
- **首页不再列下载中转目录**：`index_listing` 跳过任何以 `.` 开头的路径段，`docs/.incoming/…` 不会出现在公网首页的文档目录里变成死链。
- 面板版本 1.7.6。
## 未发布 — 2026-12-11（面板 v1.7.5：页面拆成「微服务」+ 存储容量扇形图 + 待归档知识库）
- **面板拆页**：原来的单文件 `web/panel.js`（2200 行）拆成内核 `panel.js`（路由/主题/设置/下载轮询/公共工具）+ `web/pages/*.js` 十个独立页面（overview、docs、files、wx、yq、kb、tags、backup、share、collect、storage）。每个页面自己一个文件、自己注册，改一页不会碰到别的页；语法检查逐个 `node --check`。
- **加页面不用改别人**：新增 `web/pages/xxx.js`，首行写 `// @page key=title= icon= order= group=`（`group=content` 归到「内容中心」左侧栏，留空则进顶栏），后端 `/api/panel/pages` 扫描下发，前端按需 `<script>` 懒加载。同一文件可带 `alias=key:标题:图标:排序` 出第二个入口（语雀/微信下载就是这么共用一个文件）。
- **新增「存储」页**：GitHub Pages 容量环形图（配额默认 1 GB，可用环境变量 `PAGES_LIMIT_GB` 改），分段显示 gh-pages 各版本目录实占 + 剩余配额；下方是 docs 占用排查——按知识库列出合计/正文/图片/文档数占比条，再按目录列 Top 40（点目录名直接在面板里看正文）。
- **新接口**：`GET /api/panel/pages`（页面清单）、`GET /api/pages/size`（`git ls-tree gh-pages` 统计，2 分钟缓存）、`GET /api/docs/size?root=&top=`（按知识库/目录统计 md 与图片，2 分钟缓存）、`GET /api/doc/html?path=`（markdown 渲染成 HTML）、`GET /api/asset?path=`（docs 内图片等原文件，防越界）。
- **新增「待归档知识库」`docs/待归档/`**：`微信专辑`、`微信文章`、`网页下载` 全部移入，`mkdocs.yml` 用 `exclude_docs` 整目录排除，**不构建、不发布、不占 Pages 配额、不进搜索/标签**；在 `docs/待归档/index.md` 写清规则（要公开就从这里移到正式知识库）。面板里照旧能浏览、编辑、阅读。
- **下载默认落到待归档**：专辑/单篇/网页下载的默认目标目录改为 `待归档/微信专辑`、`待归档/微信文章`、`待归档/网页下载`，面板「正文净化」的默认目录同步。
- **归档文档面板内阅读**：文档页给归档路径加「归档·不发布」徽标，按钮从「线上预览」变「本地阅读」，用 `/api/doc/html` 渲染正文、图片走 `/api/asset`，站点里 404 的归档文章也能直接看。
- 面板版本 1.7.5。
## 未发布 — 2026-12-11（面板 v1.7.4：正文净化 + 一键去重 + 任务续显 + 暗色修复）
- **正文净化 `server/vendor/doc_clean.py`（新增，纯标准库）**：`scan / clean / dedupe` 三个子命令。删掉每篇的引流头部（「戳下方名片，关注并星标」「回复 1024 获取 2TB 学习资源」「👉体系化学习：…」这类整段导航链接）、尾部广告（「来源：…」之后的推荐阅读/推荐号/二维码/广告图/短广告句），以及行内夹带的「微信搜索公众号…回复：1024」；删完顺手清掉 `assets/` 里不再被引用的图片。
- **下载即净化**：`wechat_md.convert()` 落盘前调用 `clean_text()` + `purge_assets()`，新抓的单篇/专辑文章入库就是干净的，不用事后补跑。
- **已清理存量**：`docs/微信专辑` 147 篇就地清理，删 2544 行、756 张广告图，体积 99MB → 29MB；重跑幂等（第二次只动 4 篇 3 行）。清理前备份在 `backup/微信专辑-清洗前-20261211-144921.tgz`。
- **面板「🧹 正文净化」卡片**：「内容中心 → 微信下载」页新增——目标目录（默认 `微信专辑`）、`扫描` / `一键清理`，重复段落框（默认「大家好，我是民工哥」）、`扫描重复` / `全部删除`；结果区显示「共 N 篇 / 命中 M 篇 / 删 X 行 Y 图 / 释放 Z」。后端 `POST /api/docs/clean`，目标目录越界直接拒绝。
- **一键去重**：同一段落在文内出现 2 次以上，只留第一处，其余连行删除；对代码块内内容不动。
- **刷新/重开面板能接回任务**：下载状态每 1.5 秒落盘 `backup/admin/job_state.json`（起止各强制写一次），面板启动时读回快照，`running` 一律置 false 并标 `resumed`；只要任务还在跑，打开面板自动跳到「微信下载」页，日志、进度、进度百分比、目标目录全部还原，标签页标题显示 `⏳ 公众号下载中 34/147`。
- **暗色模式修白底**：`input` 没写 `type` 的（如「不采集的站点」）此前落到浏览器默认白底 + 浅灰字；改为除 checkbox/radio/file/range/color 外统一深底浅字，补 `::placeholder` 颜色、`--hover` 变量、`.clstate.pz` 暗色底；逐页（采集归档/微信下载/文档/运行监控/设置弹窗）核对无白底残留。
- **专辑编号修 bug**：部分专辑接口不返回 `pos_num`，导致所有篇目落成 `000-标题` 互相覆盖、`.album.json` 只剩 1 条。改为缺编号时按抓取顺序补 `001/002/…`；已下载的 MySQL/PostgreSQL 两本用 `server/vendor/repair_album.py` 就地重编号并重建目录主页。
- **专辑总览自动生成**：新增 `server/vendor/gen_nav.py`，扫描 `docs/微信专辑/*/.album.json` 重写总览 `index.md`（专辑/公众号/篇数表）与 `.pages` 导航，新增专辑不再需要手工加 nav。
- 面板版本 1.7.4。
## 未发布 — 2026-12-11（面板 v1.7.2：公众号「专辑」整本下载 + 目录主页）
- **新增 `server/vendor/wechat_album.py`**：粘贴公众号专辑链接（`mp.weixin.qq.com/mp/appmsgalbum?...&album_id=...`）即可整本下载。专辑页加 `&f=json` 直接拿结构化列表，`continue_flag=1` 时用上一页最后一条的 `begin_msgid` + `begin_itemidx` 翻页（一页 10 篇）；条目按 `msgid + itemidx` 去重。
- **一篇一个目录**：`docs/<知识库>/<专辑名>/NNN-标题/index.md` + 同级 `assets/`，编号取专辑里的 `pos_num`，标题重名不会撞目录；正文仍复用 `wechat_md.convert()`，标题层级/代码块/表格/图片本地化全部保留。
- **自动生成目录主页**：`<专辑名>/index.md` 顶部是统计表（公众号 / 篇数 / 总字数 / 图片数 / 最近更新），下面 147 行表格逐篇链接；另外写 `.album.json` 存增量状态。
- **断点续传**：已存在 `index.md` 的篇目直接跳过，重跑只补新增与失败项；限速 `--delay`、失败重试两次，被风控拦到时记录到失败列表继续下一篇。
- **面板入口**：`POST /api/wechat/album`、`GET /api/wechat/album/status`；「文档下载 → 微信公众号」卡片下新增「📚 整本专辑」区（链接框、进度条、实时日志、与单篇共用目标知识库下拉）。面板版本 1.7.2。
- 首个实测专辑：[Linux 系统常用命令](https://rainayom.github.io/1.3/%E5%BE%AE%E4%BF%A1%E4%B8%93%E8%BE%91/Linux%20%E7%B3%BB%E7%BB%9F%E5%B8%B8%E7%94%A8%E5%91%BD%E4%BB%A4/)（民工哥技术之路），147 篇 / 83.1 万字 / 983 张图 / 99MB，全部成功。
## 未发布 — 2026-12-10（扩展 v1.5.2：修掉扩展页「错误」提示）
- 现象：`edge://extensions` 里「知识库链接采集器」出现 **错误** 按钮，服务工作进程显示「不活动」。
- 原因：扩展目录里的文件已经换成 1.5.0/1.5.1，但浏览器里还挂着旧的 content script。旧脚本所在标签页的 `chrome.runtime` 已失效，`chrome.runtime.sendMessage(...)` 与 `chrome.storage.local.get(...)` 直接抛 `Extension context invalidated`，被 Edge 记成扩展错误。
- 修法（`content.js`）：新增 `sendBg()` 统一包装后台消息——先判 `chrome.runtime.id`，用 `chrome.runtime.lastError` 吸收失败，异常一律转成 `{ok:false,error:"扩展已更新，请刷新本页"}` 回给面板，不再往控制台抛错；`getCfg()` / `markSent()` 也加了 try/catch，扩展重载瞬间只安静返回空配置。
- 顺带：面板「采集归档」拿到 `ok:false` 时会显示「扩展没响应：…刷新本页」，不再只是无反应。
- 扩展版本 1.5.2；重载后版本号会从 1.5.0 变成 1.5.2，可据此确认重载生效。
## 未发布 — 2026-12-10（扩展 v1.5.1：采集白名单 + 文档标题可点开）
- **白名单：服务器自己的站点不再被采集**。面板「采集归档」粘贴框下面新增一行 `🚫 不采集的站点`，默认 `192.168.7.130, localhost, 127.0.0.1`，可改成域名（含子域）、`*.example.com` 或整段地址前缀。三层都拦：扩展嗅探直接跳过（`content.js` / `popup.js` 的标签页与收藏夹列表也会过滤）、面板「从浏览器收藏夹导入」过滤、后端 `/api/links/add` 与 `/api/links/download`、`/api/web/upload` 一律拒绝（错误信息：「这条在白名单里，不采集」）。
- **白名单存在服务器**：`backup/admin/link_skip.json`，接口 `GET /api/links/skip` 读、`POST /api/links/skip {hosts:"a, b"}` 写；面板打开时把这份列表随令牌一起下发给扩展（`kbSkip`），两边口径不会跑偏；扩展弹窗设置里也能直接改（「不采集的站点，逗号分隔」）。
- **归档文档标题可点开**：采集归档表格里，只要这条已经下载（有 `path`），文档名称变成链接，点一下新标签打开本机站点页面 `http://<面板域名>:8000/<文档目录>/`，末尾带 `↗`；没下载的仍是纯文字。
- 扩展版本 1.5.1。
## 未发布 — 2026-12-10（扩展 v1.5.0：浏览网页自动嗅探 → 采集归档）
- **打开网页就自动嗅探**：命中 GitHub 的 `.md`、`raw.githubusercontent` 原文、任意 `.md` 结尾的地址、语雀、公众号，或者带文章容器、正文 ≥1200 字且有标题的内页，扩展自动把这条链接送进「采集归档 → 待处理」，右下角弹一条提示（9 秒消失，带「打开采集归档 →」）；同一地址只送一次（本地记最近 800 条）。
- **`.md` / GitHub 文档走浏览器直传**：服务器连 GitHub 时好时坏，扩展改为在浏览器里取到 Markdown 原文，`POST /api/web/upload` 直接落盘成 `docs/网页下载/<标题>/index.md`（front matter 带 `source:`），采集归档里立刻显示「已下载」，不用再点下载。浏览器取不到原文才回退成「只记链接」。
- **普通网页可转 Markdown**：新增 `server/vendor/web_md.py`（零依赖标准库），GitHub 链接换 raw、仓库首页取 README，其余抓 HTML → 选正文（article > main > 正文类容器 > body）→ 转 Markdown（标题/段落/列表/代码块/引用/链接/图片/表格，跳过导航与页脚）。产物同样是 `<目标目录>/<标题>/index.md`。
- **后端新增网页任务**：`POST /api/links/download` 对 `md / 网页` 走 `web_run`（串行、日志 `backup/web.log`），`GET /api/web/status` 看进度；GitHub 直连失败自动换 jsdelivr 镜像重试。
- **面板放开限制**：采集归档里所有未下载条目都能点「下载」，批量下载不再只挑语雀/公众号；提示文案改为「语雀 / 公众号 / .md / 普通网页都能收：网页会抓正文转成 Markdown」。
- 扩展版本 1.5.0（`manifest` 新增 `host_permissions`，供后台取 Markdown 原文）。
- `server/vendor/web_md.py` 顺带修掉与模块级 `WEB`（静态目录变量）撞名的问题，网页任务状态改用 `WEBJOB`。
## 未发布 — 2026-12-09（扩展 v1.2.0：免登录 + 收藏夹导入）
- **扩展不用再登密码**：新增扩展令牌（`X-KB-Token`，32 位十六进制，存 `backup/admin/ext_token`）；面板新增「扩展连接」卡（地址 / 令牌掩码 + 👁 显示 + 复制 + 重新生成）。`/api/*` 的 401 去掉 `WWW-Authenticate`，扩展连不上只报错，不再弹浏览器原生登录框。
- **老扩展自动换令牌**：已存账号密码的扩展首次打开会调 `GET /api/ext/info` 换一个令牌存本地，之后只带令牌；该接口对只读账号只返回地址，不给令牌。
- **新增「浏览器收藏夹」来源**：`manifest` 加 `bookmarks` 权限，弹窗顶部两个模式胶囊（当前标签页 / 浏览器收藏夹），收藏夹模式可按文件夹筛选、关键字搜索、全选，批量送入「待处理」清单。
- **链接类型放宽**：`.md` → `md`、其他 http(s) → `网页`，只做记录不下抓；`语雀 / 公众号` 仍可直接下载。
- 采集归档页支持勾选 + 全选 + 搜索 + 批量下载。

## v1.5.4 — 2026-12-08

- **不再周期性闪 PowerShell 黑框**：所有 `subprocess` 调用（powershell / git / taskkill / netstat）统一加 `CREATE_NO_WINDOW`；面板 30 秒一次的 SMB 状态探测不再建控制台窗口。
- **托盘「退出」不再无响应**：退出时挂 0.4 秒强退线程再 `icon.stop()`，绕开 pystray 在 Windows 上偶发的消息循环卡死。
- **快捷方式以管理员身份运行**：安装时给三个 `.lnk` 写 `AppCompatFlags\Layers = ~ RUNASADMIN`，SMB 相关操作不用再手动提权。
- **修复「连接知识库共享」未安装**：`install.ps1` 改为 UTF-8 with BOM（5.1 按 GBK 读会让中文文件名判断失效，导致 hta 不拷贝、桌面入口不建）；`share-client` 不再从包内排除；共享入口不再依赖是否启用 SMB。

## v1.5.3 — 2026-12-08

> Windows 控制台修复版：解决「退出程序后再点桌面快捷方式起不来」。

- **快捷方式丢参数**：`install.ps1` 的 `New-Shortcut` 形参是 `-ArgLine`，调用写成 `-Args` 被 PowerShell 静默吞掉，生成的快捷方式只有 `pythonw.exe` 没有脚本路径，双击等于空跑。已改为 `-ArgLine` 并加 `[Alias("Args")]` 兜底。
- **单实例互斥**：`Local\KBConsole_kbpanel` 命名互斥量，重复点击只打开已有面板。
- **僵尸进程自愈**：启动探测 `8090`，无响应的 `taskkill` 清理后再绑定，避免端口漂到 8091。
- **退出彻底**：`server_close()` + `os._exit()`，端口立即释放。
- **启动失败可见**：异常落 `data\boot.log` 并弹窗。
- **面板监听 `0.0.0.0`**：老配置 `127.0.0.1` 自动升级，局域网可访问 `:8090`。
- **`history.json` 写入重试**：修 `os.replace` 占用导致的 `PermissionError`。

## v1.5.2 — 2026-12-08

> 主题是「面板补齐 + 平台分家」：语雀下载、SMB 共享向导、GitHub 远程备份三块功能进面板，Windows 与 Linux 源码分目录存放。

### 新增

- **面板「语雀」页**：粘贴语雀公开链接（`yuque.com` 单篇或整本知识库）一键下载为 Markdown，落到 `docs/<目标目录>`，每篇一个目录 + `index.md` + `assets/`；下载完自动统一图片路径与文件名，日志实时滚动，可看篇数、耗时、历史。
- **面板「共享」页（SMB 向导）**：列出 / 新建 / 删除共享，写入 `/etc/samba/kb-shares.conf`，自动 `mkdir` + `chown root:docs` + `chmod 2775` + `testparm` + `reload`。配套新增 `deploy/kb-smb`（助手）与 `deploy/install-smb-helper.sh`（装到 `/usr/local/sbin` 并写 sudo 白名单，只放行这一个命令）。
- **备份页「传到 GitHub」**：备份包 copy 进仓库 `backups/` → commit → 推送上游 main；「远程备份」卡列出远端已有备份并支持一键拉取恢复（拉下来 → 本地落盘 → `pre-restore` 快照 → 覆盖 `docs/`）。认证优先面板配置的 token 走 https，其次 deploy key 走 ssh。
- **标签页「文档标签」逐篇编辑**：原来只能全局重命名，现在可以按篇增删标签并写回 front-matter。
- **Windows 版源码并入仓库 `windows/`**：与根目录的 Linux 版分开放，README 里两套形态分工写清。

### 修复

- **语雀 md 的图片在站点里显示不出来**，三个叠加原因：①静态服务器用未 `unquote` 的 `self.path` 拼文件系统路径，中文目录永远判不存在、把请求重写成 `/index.html`（表现是图返回 200 但内容是 HTML）；②md 渲染成 `/X/` 而图片写 `X.assets/`，相对路径少一层；③单篇下载未目录化。三处已改，另加 `hooks/assets_path.py` 兜历史文档。Linux 站点实测图片返回 `200 image/jpeg`。
- **SMB 新建共享提示成功但配置没变**：`mkdocs-admin.service` 的 `ProtectSystem=full` 让 `/etc` 只读，写入 EROFS 却因脚本没有 `set -e` 继续输出成功。已在 `ReadWritePaths` 放行 `/etc/samba/kb-shares.conf`，并让 `kb-smb` 写完做 `grep` 校验、失败即退出非 0。
- **远程备份在只有 443 出网的环境下失败**：原 `git fetch` 走 ssh 被网络打断，改为按配置生成远端 URL（token 时 https 带凭据）、fetch 后统一用 `FETCH_HEAD`，错误信息做凭据脱敏。
- 老 `[share]` 段从 `/etc/samba/smb.conf` 迁到 `/etc/samba/kb-shares.conf`，`smb.conf` 只留 `include`，避免两处定义打架。

### 变更

- `deploy/mkdocs-admin.service` 同步到线上实际单元：补 `ProtectSystem=full`、`ProtectHome=read-only`、`ReadWritePaths`。
- 版本号统一为 **1.5.2**，Windows 与 Linux 同一 tag，Release 资产按平台命名。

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
