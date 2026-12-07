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