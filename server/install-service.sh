#!/bin/bash
# 安装 / 更新管理面板的 systemd 单元
set -eo pipefail
cd "$(dirname "$0")"

if [ "$(id -u)" -ne 0 ]; then
  echo "需要 root：sudo bash install-service.sh"
  exit 1
fi

install -m 644 mkdocs-admin.service /etc/systemd/system/mkdocs-admin.service
systemctl daemon-reload
systemctl enable mkdocs-admin >/dev/null 2>&1 || true
systemctl restart mkdocs-admin
sleep 1
systemctl --no-pager --lines=0 status mkdocs-admin || true
echo "---- 最近日志 ----"
journalctl -u mkdocs-admin -n 8 --no-pager -o cat || true