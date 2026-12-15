#!/usr/bin/env bash
# 新机器一键安装（openEuler 24.03 / RHEL 系）——装出与 7.40 同构的节点
#   sudo bash kb-node-install.sh                 全新安装（默认 tag v1.5.4，从 codeload 拉源码）
#   sudo bash kb-node-install.sh --restore node-xxx.tar.gz
#                                                在装好的基础上灌入节点备份（单元口令/凭据/设置）
#   sudo bash kb-node-install.sh --tag v1.5.4 --no-build
set -euo pipefail
TAG=v1.5.4; RESTORE=""; BUILD=1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tag) TAG="$2"; shift 2 ;;
    --restore) RESTORE="$2"; shift 2 ;;
    --no-build) BUILD=0; shift ;;
    -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
    *) echo "未知参数 $1"; exit 1 ;;
  esac
done
[[ "${EUID:-$(id -u)}" -eq 0 ]] || { echo "请用 root 运行"; exit 1; }
PREFIX=/srv/mkdocs; REPO=$PREFIX/repo
log(){ printf '\033[32m[%s]\033[0m %s\n' "$(date +%H:%M:%S)" "$*"; }

log "1/9 依赖包"
dnf install -y -q tar gzip git python3-pip rsync samba samba-client nss-tools \
  libnetfilter_queue iptables >/dev/null

log "2/9 用户与组"
getent group docs >/dev/null || groupadd -g 1002 docs
getent group mdftp >/dev/null || groupadd -r -g 990 mdftp
id mkdocs >/dev/null 2>&1 || useradd -r -u 991 -g docs -G docs,systemd-journal -d /var/lib/mkdocs -s /bin/bash -M mkdocs
id mdftp  >/dev/null 2>&1 || useradd -r -u 990 -g mdftp -G docs -s /usr/sbin/nologin -M mdftp
id s302   >/dev/null 2>&1 || useradd -r -u 1000 -d /var/lib/Steamcommunity_302 -s /sbin/nologin -M s302
install -d -o mkdocs -g docs -m 2775 $REPO $REPO/docs
install -d -o mkdocs -g docs -m 0755 $PREFIX/backup $PREFIX/backup/admin
install -d -o mkdocs -g docs -m 0700 /var/lib/mkdocs

log "3/9 拉源码 $TAG（codeload，绕开 Release 直链）"
if [[ ! -f $REPO/VERSION ]]; then
  curl -fL --retry 3 -o /tmp/kb-src.tar.gz "https://codeload.github.com/rainayom/RainAYOM.github.io/tar.gz/refs/tags/$TAG"
  mkdir -p /tmp/kb-src && tar -xzf /tmp/kb-src.tar.gz -C /tmp/kb-src --strip-components=1
  rsync -a /tmp/kb-src/ $REPO/
  rm -rf /tmp/kb-src /tmp/kb-src.tar.gz
fi
echo "版本：$(cat $REPO/VERSION 2>/dev/null || echo unknown)"

log "4/9 Python 依赖（清华源）"
[[ -x $PREFIX/.venv/bin/python ]] || python3 -m venv $PREFIX/.venv
$PREFIX/.venv/bin/python -m pip install -q -i https://pypi.tuna.tsinghua.edu.cn/simple \
  -r $REPO/requirements.lock.txt

log "5/9 运维脚本与编辑器后端"
install -m 755 $REPO/deploy/kb-site-build /usr/local/bin/kb-site-build
install -m 755 $REPO/deploy/kb-smb /usr/local/sbin/kb-smb
install -m 755 $REPO/deploy/kb-autosync /usr/local/sbin/kb-autosync
install -m 755 $REPO/deploy/kb-inner-config /usr/local/bin/kb-inner-config 2>/dev/null || true
install -m 755 $REPO/server/editor_server.py $PREFIX/editor_server.py
[[ -d $PREFIX/editor-app/dist ]] || { mkdir -p $PREFIX/editor-app; cp -a $REPO/editor-app/. $PREFIX/editor-app/ 2>/dev/null || true; }

log "6/9 systemd 单元"
for f in $REPO/deploy/mkdocs-*.service $REPO/deploy/mkdocs-*.timer; do
  b=$(basename "$f")
  case "$b" in mkdocs-autopush*) continue ;; esac
  sed 's/^Environment=VERSION=.*/Environment=VERSION='"$(cat $REPO/VERSION)"'/' "$f" > /etc/systemd/system/"$b"
done
cat > /etc/tmpfiles.d/kb-site-build.conf <<'EOF2'
f /run/kb-site-build.lock 0664 root docs -
EOF2
systemd-tmpfiles --create /etc/tmpfiles.d/kb-site-build.conf

log "7/9 管理面板凭据（不存在才生成，恢复场景保留原有）"
if [[ ! -f $PREFIX/admin.token ]]; then
  printf 'admin:%s\n' "$(head -c 12 /dev/urandom | base64 | tr -d '/+=' | head -c 12)" > $PREFIX/admin.token
fi
chown root:docs $PREFIX/admin.token; chmod 640 $PREFIX/admin.token
echo "面板账号：$(cut -d: -f1 $PREFIX/admin.token)  密码见 $PREFIX/admin.token"

log "8/9 Samba 共享"
cat > /etc/samba/kb-shares.conf <<'EOF2'
[docs]
   path = /srv/mkdocs/repo/docs
   browseable = yes
   writable = yes
   valid users = mdftp
   force group = docs
   create mask = 0664
   directory mask = 2775
EOF2
grep -q 'include = /etc/samba/kb-shares.conf' /etc/samba/smb.conf || echo 'include = /etc/samba/kb-shares.conf' >> /etc/samba/smb.conf

log "9/9 启动服务"
chown -R mkdocs:docs $REPO $PREFIX/editor-app $PREFIX/editor_server.py $PREFIX/backup
systemctl daemon-reload
systemctl enable --now mkdocs-serve mkdocs-admin mkdocs-editor kb-autosync smb nmb >/dev/null 2>&1 || true
systemctl enable --now mkdocs-sitebuild.timer >/dev/null 2>&1 || true

if [[ -n "$RESTORE" && -f "$RESTORE" ]]; then
  log "恢复节点备份 $RESTORE"
  TMP=$(mktemp -d); tar -xzf "$RESTORE" -C "$TMP"
  cp -a "$TMP"/etc/systemd/system/. /etc/systemd/system/ 2>/dev/null || true
  cp -a "$TMP"/etc/samba/smb.conf "$TMP"/etc/samba/kb-shares.conf /etc/samba/ 2>/dev/null || true
  install -d -m 0700 /var/lib/samba/private
  cp -a "$TMP"/etc/samba/passdb.tdb /var/lib/samba/private/ 2>/dev/null || true
  cp -a "$TMP"/etc/sudoers.d/. /etc/sudoers.d/ 2>/dev/null || true
  cp -a "$TMP"/usr/local/bin/. /usr/local/bin/ 2>/dev/null || true
  chmod 755 /usr/local/bin/kb-* /usr/local/sbin/kb-* 2>/dev/null || true
  cp -a "$TMP"/mkdocs/. $PREFIX/ 2>/dev/null || true
  cp -a "$TMP"/var/lib/mkdocs/. /var/lib/mkdocs/ 2>/dev/null || true
  [[ -f "$TMP/root-ssh-id_ed25519" ]] && install -m 600 "$TMP/root-ssh-id_ed25519" /root/.ssh/id_ed25519
  chown -R mkdocs:docs /var/lib/mkdocs $PREFIX/backup
  # 302 加速通道：配置/规则/根证书（程序本体 76M 不在包内，需另行铺 app/versions/15.0.10）
  if [[ -d "$TMP/s302" ]]; then
    install -d -o s302 -g s302 -m 755 /var/lib/Steamcommunity_302 /run/s302/1000 2>/dev/null || true
    cp -a "$TMP"/s302/config.json /var/lib/Steamcommunity_302/ 2>/dev/null || true
    cp -a "$TMP"/s302/rules /var/lib/Steamcommunity_302/ 2>/dev/null || true
    cp -a "$TMP"/s302/caddy-storage /var/lib/Steamcommunity_302/ 2>/dev/null || true
    if [[ -f "$TMP/s302/s302-root-ca.crt" ]]; then
      install -m 600 "$TMP/s302/s302-root-ca.crt" /etc/pki/ca-trust/source/anchors/s302-root-ca.crt 2>/dev/null \
        && update-ca-trust extract >/dev/null 2>&1 || true
    fi
    chown -R s302:s302 /var/lib/Steamcommunity_302 2>/dev/null || true
    [[ -x /var/lib/Steamcommunity_302/app/versions/15.0.10/steamcommunity_302.cli ]] \
      && systemctl enable --now s302-1000 >/dev/null 2>&1 || true
  fi
  rm -rf "$TMP"
  systemctl daemon-reload
fi

[[ "$BUILD" == "1" ]] && bash /usr/local/bin/kb-site-build || true
IP=$(hostname -I | awk '{print $1}')
cat <<EOF

安装完成
  文档站   http://$IP:8000/
  面板     http://$IP:8090/   （账号 $(cut -d: -f1 $PREFIX/admin.token)）
  编辑器   http://$IP:8080/
  SMB      \\\\$IP\\docs    用户 mdftp
  构建日志 tail -f /tmp/site-build.log
EOF
