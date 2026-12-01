# 变更日志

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
