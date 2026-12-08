#!/bin/bash
# 安装 / 更新 SMB 共享助手：root 执行一次即可
#   bash deploy/install-smb-helper.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
DEST=/usr/local/sbin/kb-smb
SUDO=/etc/sudoers.d/kb-admin-smb

[ "$(id -u)" = "0" ] || { echo "请用 root 执行"; exit 1; }

install -m 0755 -o root -g root "$HERE/kb-smb" "$DEST"

# 面板以 mkdocs 用户运行，只放行这一个脚本
echo 'mkdocs ALL=(root) NOPASSWD: /usr/local/sbin/kb-smb' > "$SUDO"
chmod 0440 "$SUDO"
visudo -c -f "$SUDO" >/dev/null

# 首次初始化共享清单文件并挂进 smb.conf
if [ ! -f /etc/samba/kb-shares.conf ]; then
  echo "# 由 kb-smb 管理，勿手工编辑" > /etc/samba/kb-shares.conf
  chmod 0644 /etc/samba/kb-shares.conf
fi
grep -q 'include = /etc/samba/kb-shares.conf' /etc/samba/smb.conf || \
  sed -i '0,/^\[global\]/s//[global]\n        include = \/etc\/samba\/kb-shares.conf/' /etc/samba/smb.conf

cp -a /etc/samba/smb.conf "/etc/samba/smb.conf.bak.$(date +%Y%m%d%H%M)" 2>/dev/null || true
testparm -s >/dev/null
systemctl reload smb 2>/dev/null || systemctl restart smb 2>/dev/null || true

echo "已安装 $DEST"
echo "测试：sudo -u mkdocs sudo -n /usr/local/sbin/kb-smb list"