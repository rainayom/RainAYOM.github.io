#!/usr/bin/env bash
# 升级到 GitHub 上的最新发布（保留本机 docs/、备份、凭据）
#   sudo bash kb-upgrade.sh            # 自动取最新 tag
#   sudo bash kb-upgrade.sh v1.5.4     # 指定 tag
#   sudo bash kb-upgrade.sh --check    # 只检查有没有新版本
set -euo pipefail
REPO=/srv/mkdocs/repo
API=https://api.github.com/repos/rainayom/RainAYOM.github.io/releases/latest
want=$([[ "${1:-}" == --check || -z "${1:-}" ]] && echo "" || echo "$1")
latest=$(curl -fsSL "$API" | python3 -c 'import json,sys;print(json.load(sys.stdin)["tag_name"])')
cur=$(cat "$REPO/VERSION" 2>/dev/null || echo unknown)
echo "当前 $cur / 最新 $latest"
[[ "${1:-}" == "--check" ]] && exit 0
TAG=${want:-$latest}
[[ "$TAG" == "$cur" && "${FORCE:-0}" != "1" ]] && { echo "已是最新，退出（FORCE=1 可强制重装）"; exit 0; }

tmp=$(mktemp -d)
curl -fL --retry 3 -o "$tmp/src.tar.gz" "https://codeload.github.com/rainayom/RainAYOM.github.io/tar.gz/refs/tags/$TAG"
tar -xzf "$tmp/src.tar.gz" -C "$tmp" --strip-components=1
echo "备份当前代码（不含 docs）"
tar -C "$REPO" --exclude 'docs' --exclude 'site' --exclude '.git' -czf "/srv/mkdocs/backup/pre-upgrade-$(date +%Y%m%d-%H%M).tar.gz" .
rsync -a --exclude 'docs/' --exclude 'site/' --exclude 'site-pub/' --exclude '.git/' --exclude 'backups/' --exclude 'node-backups/' "$tmp/" "$REPO/"
echo "$TAG" | sed 's/^v//' > "$REPO/VERSION"
chown -R mkdocs:docs "$REPO"
mkdir -p /srv/mkdocs/.venv && /srv/mkdocs/.venv/bin/python -m pip install -q -i https://pypi.tuna.tsinghua.edu.cn/simple -r "$REPO/requirements.lock.txt"
systemctl daemon-reload
systemctl restart mkdocs-serve mkdocs-admin mkdocs-editor kb-autosync
for f in "$REPO"/deploy/mkdocs-*.service; do
  b=$(basename "$f"); case "$b" in mkdocs-autopush*) continue;; esac
  sed 's/^Environment=VERSION=.*/Environment=VERSION='"$(cat "$REPO/VERSION")"'/' "$f" | diff -q - "/etc/systemd/system/$b" >/dev/null 2>&1 || \
  sed 's/^Environment=VERSION=.*/Environment=VERSION='"$(cat "$REPO/VERSION")"'/' "$f" > "/etc/systemd/system/$b"
done
systemctl daemon-reload
bash /usr/local/bin/kb-site-build
rm -rf "$tmp"
echo "升级到 $TAG 完成；回滚用 /srv/mkdocs/backup/pre-upgrade-*.tar.gz 覆盖 $REPO（不含 docs）"
