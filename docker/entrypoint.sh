#!/usr/bin/env bash
# =============================================================================
# 容器启动前的准备：目录、git 身份、SSH 部署密钥、面板口令
# 之后 exec 到 supervisord
# =============================================================================
set -euo pipefail

export HOME="${HOME:-/var/lib/mkdocs}"
export MK_HOME="${MK_HOME:-/srv/mkdocs}"
export REPO_DIR="${REPO_DIR:-$MK_HOME/repo}"
export BACKUP_DIR="${BACKUP_DIR:-$MK_HOME/backup/admin}"
export TOKEN_FILE="${TOKEN_FILE:-$BACKUP_DIR/admin.token}"
export TZ="${TZ:-Asia/Shanghai}"

mkdir -p "$HOME" "$BACKUP_DIR" "$BACKUP_DIR/_deleted" /var/log/kb "$REPO_DIR/docs" /run
chmod 755 "$BACKUP_DIR" 2>/dev/null || true

# ---- git：容器内以 root 跑，仓库属主来自宿主机（uid 1000 之类），必须白名单
# 系统级写一份，保证 sudo 重置 HOME 后（面板「一键发布」走 sudo）依然生效
git config --system --add safe.directory "$REPO_DIR" 2>/dev/null || true
git config --system --add safe.directory '*' 2>/dev/null || true
git config --system user.name  "${GIT_USER_NAME:-kb-autopush}" 2>/dev/null || true
git config --system user.email "${GIT_USER_EMAIL:-kb-autopush@localhost}" 2>/dev/null || true
git config --global --add safe.directory "$REPO_DIR" 2>/dev/null || true
git config --global --add safe.directory '*' 2>/dev/null || true
git config --global user.name  "${GIT_USER_NAME:-kb-autopush}"
git config --global user.email "${GIT_USER_EMAIL:-kb-autopush@localhost}"
git config --global --get init.defaultBranch >/dev/null 2>&1 || git config --global init.defaultBranch main
# sudo 后的进程 HOME 变成 /root，这里补一份同样的配置
if [ -d /root ]; then
  HOME=/root git config --global --add safe.directory '*' 2>/dev/null || true
  HOME=/root git config --global user.name  "${GIT_USER_NAME:-kb-autopush}" 2>/dev/null || true
  HOME=/root git config --global user.email "${GIT_USER_EMAIL:-kb-autopush@localhost}" 2>/dev/null || true
fi

# ---- SSH 部署密钥（面板里硬编码 /var/lib/mkdocs/.ssh/github_deploy2）
SSH_DIR="$HOME/.ssh"
mkdir -p "$SSH_DIR"
chmod 700 "$SSH_DIR" 2>/dev/null || true
# 没有 config 就补一份，指向部署密钥（挂载为只读时跳过写入）
if [ -f "$SSH_DIR/github_deploy2" ] && [ ! -f "$SSH_DIR/config" ]; then
  cat > "$SSH_DIR/config" 2>/dev/null <<'EOF' || true
Host github.com
  HostName github.com
  User git
  IdentityFile ~/.ssh/github_deploy2
  IdentitiesOnly yes
  StrictHostKeyChecking accept-new
EOF
fi
if [ -f "$SSH_DIR/github_deploy2" ]; then
  chmod 600 "$SSH_DIR/github_deploy2" 2>/dev/null || true
  [ -f "$SSH_DIR/config" ] && chmod 600 "$SSH_DIR/config" 2>/dev/null || true
  # 系统级 known_hosts：sudo 之后 HOME 变成 /root 也能校验主机
  mkdir -p /etc/ssh && ssh-keyscan -t rsa,ecdsa,ed25519 github.com >> /etc/ssh/ssh_known_hosts 2>/dev/null || true
  ssh-keyscan -t rsa,ecdsa,ed25519 github.com >> "$SSH_DIR/known_hosts" 2>/dev/null || true
  chmod 644 /etc/ssh/ssh_known_hosts 2>/dev/null || true
  # 面板「一键发布」走 sudo，HOME=/root：把同一套密钥链过去
  mkdir -p /root/.ssh && chmod 700 /root/.ssh
  for f in config github_deploy2 known_hosts; do
    [ -e "$SSH_DIR/$f" ] && ln -sf "$SSH_DIR/$f" "/root/.ssh/$f"
  done
  echo "[kb] 已加载 GitHub 部署密钥（push 到 origin 可用）"
else
  echo "[kb] 未发现部署密钥 secrets/github_deploy2：面板可读文档，但「一键发布 / 自动推送」无法 push 到 GitHub"
fi

# ---- 面板 HTTP Basic 口令：首行 user:pass
if [ ! -s "$TOKEN_FILE" ]; then
  if [ -n "${ADMIN_USER:-}" ]; then
    printf '%s:%s\n' "$ADMIN_USER" "${ADMIN_PASS:-}" > "$TOKEN_FILE"
    chmod 600 "$TOKEN_FILE"
    echo "[kb] 已写入面板口令（用户 ${ADMIN_USER}）"
  else
    printf 'admin:%s\n' "$(head -c 18 /dev/urandom | base64 | tr -d '/+=' | cut -c1-16)" > "$TOKEN_FILE"
    chmod 600 "$TOKEN_FILE"
    echo "[kb] 未提供 ADMIN_USER/ADMIN_PASS，已生成随机口令：$(cat "$TOKEN_FILE")"
  fi
fi

# ---- 采集开关 / 令牌等文件由面板首次访问时自动创建，无需预置
echo "[kb] repo=$REPO_DIR backup=$BACKUP_DIR  time=$(date '+%F %T %Z')"
exec "$@"