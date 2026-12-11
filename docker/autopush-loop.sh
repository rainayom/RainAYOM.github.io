#!/usr/bin/env bash
# =============================================================================
# 自动推送循环（替代 systemd timer）
#   $1 间隔秒数（默认 300）   $2 是否连 server/ 一起提交（0/1）
# 输出统一写到 /var/log/kb/autopush.log，面板日志区和 systemctl list-timers 都读它
# =============================================================================
set -uo pipefail

INTERVAL="${1:-300}"
ALL="${2:-0}"
ROOT="${REPO_DIR:-/srv/mkdocs/repo}"
LOG="${AUTOPUSH_LOG:-/var/log/kb/autopush.log}"
STAMP="${AUTOPUSH_STAMP:-/var/log/kb/autopush.last}"
NEXT="${AUTOPUSH_NEXT:-/var/log/kb/autopush.next}"

mkdir -p "$(dirname "$LOG")" /var/lib/mkdocs
touch "$LOG"

log() { printf '[%s] %s\n' "$(date '+%F %T')" "$*" >> "$LOG"; }

log "[loop] 启动：每 ${INTERVAL}s 检查一次（AUTOPUSH_ALL=$ALL）"
if [ "${AUTOPUSH_ENABLED:-1}" = "0" ]; then
  log "[loop] AUTOPUSH_ENABLED=0，自动推送已关闭，本循环空转"
  exec sleep infinity
fi
# 首次启动稍等，别和 mkdocs 初次构建抢 CPU
sleep "${STARTUP_DELAY:-20}"

while :; do
  date +%s > "$NEXT.tmp" 2>/dev/null || true
  printf '[%s] [loop] ---- 本轮开始（ALL=%s）----\n' "$(date '+%F %T')" "$ALL" >> "$LOG"
  AUTOPUSH_ALL="$ALL" \
  VERSION="${AUTOPUSH_VERSION:-}" \
  ALIAS="${AUTOPUSH_ALIAS:-latest}" \
  ROOT="$ROOT" \
  VENV="${VENV:-/usr/local}" \
  HOME="${HOME:-/var/lib/mkdocs}" \
  LOCK="${AUTOPUSH_LOCK:-/var/lib/mkdocs/autopush.lock}" \
    bash "$ROOT/autopush.sh" >> "$LOG" 2>&1
  rc=$?
  date +%s > "$STAMP" 2>/dev/null || true
  [ $rc -ne 0 ] && log "[loop] autopush.sh 退出码 $rc（不致命，继续下一轮）"
  log "[loop] 下一轮 ${INTERVAL}s 后"
  sleep "$INTERVAL"
done