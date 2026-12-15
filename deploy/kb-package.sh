#!/usr/bin/env bash
# 打「管理面板 + 站点程序」包，放到 packages/ 与 GitHub
#   sudo bash kb-package.sh           # 生成 ops-kb-panel-<ver>-<date>.tar.gz
set -euo pipefail
VER=$(cat /srv/mkdocs/repo/VERSION 2>/dev/null | tr -d '[:space:]')
DATE=$(date +%Y%m%d-%H%M)
OUT=/srv/mkdocs/repo/packages
NAME="ops-kb-panel-$VER-$DATE"
mkdir -p "$OUT"; rm -rf /tmp/pkg && mkdir -p "/tmp/pkg/$NAME"
R=/srv/mkdocs/repo
cp -a "$R/server" "$R/deploy" "$R/tools" "$R/mkdocs.yml" "$R/VERSION" "$R/requirements.txt" "/tmp/pkg/$NAME/" 2>/dev/null || true
[[ -f "$R/requirements.lock.txt" ]] && cp -a "$R/requirements.lock.txt" "/tmp/pkg/$NAME/"
cp -a /srv/mkdocs/editor-app "/tmp/pkg/$NAME/editor-app" 2>/dev/null || true
cp -a /srv/mkdocs/editor_server.py "/tmp/pkg/$NAME/" 2>/dev/null || true
cat > "/tmp/pkg/$NAME/README.md" <<EOF2
# 运维知识库面板包 $VER（$DATE）

内容：server/（8090 面板）、deploy/（安装与运维脚本）、editor-app（8080 编辑器产物）、
tools/、requirements*.txt、VERSION。

安装：解到 /srv/mkdocs/repo（保留 docs/），然后
\`\`\`bash
sudo bash deploy/kb-node-install.sh --no-build     # 首次
sudo bash deploy/kb-upgrade.sh                     # 已有节点升级
\`\`\`
EOF2
tar -C /tmp/pkg -czf "$OUT/$NAME.tar.gz" "$NAME"
rm -rf /tmp/pkg
ls -1t "$OUT"/ops-kb-panel-*.tar.gz | tail -n +6 | xargs -r rm -f
chown -R mkdocs:docs "$OUT"
echo "已生成 $OUT/$NAME.tar.gz（$(du -h "$OUT/$NAME.tar.gz" | awk '{print $1}')），等 autopush 推到 GitHub packages/"
