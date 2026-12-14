---
tags:
  - admin-guide
---

# 面板页面开发：一个文件就是一个页面

面板从 v1.7.5 起按「微服务」的方式拆开：`server/web/panel.js` 只剩内核，所有页面都在 `server/web/pages/` 下，一个页面一个 js 文件。改一页不会影响别的页，加一页也不用动任何已有代码。

## 一个页面长什么样

新建 `server/web/pages/hello.js`：

```javascript
// @page key=hello title=你好 icon=👋 order=70 group=
function vHello(){
  V().innerHTML = `<div class="card"><h3>你好</h3>
   <div class="muted">这是新加的一页，别的页面完全没动过。</div></div>`;
}
kbRegister({ key:"hello", render: vHello });
```

刷新面板，顶栏就多出「👋 你好」。删掉这个文件，那一项就消失。

## 首行元信息

```
// @page key=hello title=你好 icon=👋 order=70 group=
```

| 字段 | 说明 |
| --- | --- |
| `key` | 唯一标识，也是脚本里注册用的 key |
| `title` | 顶栏/左侧栏显示的名字 |
| `icon` | 一个 emoji，缺省不显示 |
| `order` | 排序，越小越靠前（现有：运行监控 10、标签 30、备份 40、共享 50、存储 60） |
| `group` | 留空 = 顶栏一级页；`group=content` = 归到「内容中心」左侧栏 |
| `alias` | 可选，`alias=yq:语雀下载:🕊:23` 让同一个文件再出一个入口（key:标题:图标:排序） |

后端 `GET /api/panel/pages` 扫 `web/pages/*.js` 的首行下发清单，前端点进去时才 `import` 那一个文件（懒加载），所以页面多也不拖慢首屏。

## 页面里能直接用什么

内核 `panel.js` 里已经准备好的公共件，页面里直接用，不用再声明：

- `V()`：当前页面的内容容器，`V().innerHTML = ...` 就是往自己这块画。
- `api(path, opt)`：带认证的 fetch，返回 JSON/文本；失败直接抛 `Error`。
- `$`、`esc`、`toast`、`fmtB`、`confirm2`、`kbReader(title,html)`、`openArchived(path)`、`goPage(key[,sub])`。
- 下载相关的 `dlBusy/dlPill/dlBar/dlPoll`、`kbOpts()`（知识库下拉）、扩展桥 `extInstalled/extSyncToken` 等。

页面内部再拆函数是自由的，只要别把别人也在用的函数改名。**两个页面都要用的函数，往上提到 `panel.js`（内核），不要互相 import。**

## 页面内渲染的三条约定

1. **异步回来先看还在不在本页**：`await` 之后加一句 `if (TAB !== "hello") return;`（分组页用 `CTAB`），否则数据慢了会把内容画到你已经切走的页面上。
2. **不要整页重建做轮询**：日志、进度这类用「就地更新某个元素」，整页 `innerHTML` 重建会清掉用户刚输入的内容。
3. **写完就跑语法检查**：`node --check server/web/pages/hello.js`，部署脚本每次都会逐个检查。

## 现有页面

| 文件 | key | 位置 |
| --- | --- | --- |
| `overview.js` | overview | 顶栏 · 运行监控 |
| `tags.js` | tags | 顶栏 · 标签 |
| `backup.js` | backup | 顶栏 · 备份 |
| `share.js` | share | 顶栏 · 共享 |
| `storage.js` | storage | 顶栏 · 存储（Pages 容量扇形图 + 文档占用排查） |
| `docs.js` | docs | 内容中心 · 文档 |
| `files.js` | files | 内容中心 · 文件 |
| `download.js` | wx / yq | 内容中心 · 微信下载 / 语雀下载（一个文件两个入口） |
| `kb.js` | kb | 内容中心 · 知识库 |
| `collect.js` | collect | 内容中心 · 采集归档 |

## 部署

```bash
cd /srv/mkdocs/repo/server
node --check web/panel.js && for f in web/pages/*.js; do node --check "$f"; done
chown -R mkdocs:docs web
systemctl restart mkdocs-admin.service
```

面板地址 `http://<服务器>:8090/`，刷新后能看到新页面。`system/` 之外的代码改动走 `mkdocs-autopush-hourly` 全量发布才会进 gh-pages，面板本身不用发布。