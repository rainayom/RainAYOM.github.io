#!/usr/bin/env bash
# 知识库链接采集器 · 浏览器扩展一键安装（Linux / macOS / WSL / Git Bash）
#
# 用法：
#   curl -fsSL https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/server/web/ext/install-link-collector.sh \
#     | bash -s -- --api http://192.168.7.130:8090 --user admin --pass '你的密码'
#
# 参数：
#   --api   URL     面板地址（默认 http://192.168.7.130:8090）
#   --user  NAME    面板账号（默认 admin）
#   --pass  PASS    面板密码（默认空，留空则装完在扩展里填）
#   --dir   DIR     安装目录（默认 ~/kb-link-collector）
#   --browser B     chrome | edge | brave（仅用于最后自动打开扩展页）
#   --no-open       不自动打开浏览器
#   -h, --help      显示本帮助
set -euo pipefail

REPO_RAW="https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/server/web/ext/link-collector"
FILES="manifest.json popup.html popup.js"
API="http://192.168.7.130:8090"
USER_NAME="admin"
PASS=""
DIR="$HOME/kb-link-collector"
BROWSER=""
OPEN=1

while [ $# -gt 0 ]; do
  case "$1" in
    --api)     API="${2:-}"; shift 2 ;;
    --user)    USER_NAME="${2:-}"; shift 2 ;;
    --pass)    PASS="${2:-}"; shift 2 ;;
    --dir)     DIR="${2:-}"; shift 2 ;;
    --browser) BROWSER="${2:-}"; shift 2 ;;
    --no-open) OPEN=0; shift ;;
    -h|--help) sed -n '2,20p' "$0" 2>/dev/null || true; exit 0 ;;
    *) echo "未知参数：$1（--help 看用法）" >&2; exit 2 ;;
  esac
done

command -v curl >/dev/null 2>&1 || { echo "缺少 curl，请先安装" >&2; exit 1; }

echo "→ 安装目录：$DIR"
mkdir -p "$DIR"
for f in $FILES; do
  echo "  下载 $f"
  curl -fsSL "$REPO_RAW/$f" -o "$DIR/$f" || { echo "下载 $f 失败" >&2; exit 1; }
done

# 把面板地址与账号写进 config.json，扩展首次打开就不用再填
python3 - "$DIR/config.json" "$API" "$USER_NAME" "$PASS" <<'PY' 2>/dev/null || \
cat > "$DIR/config.json" <<JSON
{"api": "$API", "user": "$USER_NAME", "pass": "$PASS"}
JSON
import json, sys
json.dump({"api": sys.argv[2], "user": sys.argv[3], "pass": sys.argv[4]},
          open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PY
chmod 600 "$DIR/config.json" 2>/dev/null || true

# 轻量自检：面板是否可达
if curl -fsS -m 5 -u "$USER_NAME:$PASS" "$API/api/links/ping" >/dev/null 2>&1; then
  echo "→ 面板连通正常：$API"
else
  echo "! 面板暂时连不上（$API）。扩展能装，但点采集会失败，稍后确认地址/账号。"
fi

echo
echo "文件已就位：$DIR"
echo
echo "最后一步（浏览器安全机制，脚本不能代点）："
echo "  1) 打开  chrome://extensions  （Edge 用 edge://extensions，Brave 用 brave://extensions）"
echo "  2) 右上角打开「开发者模式 / Developer mode」"
echo "  3) 点「加载已解压的扩展程序 / Load unpacked」，选中：$DIR"
echo "  4) 之后把要采集的语雀/公众号文章在浏览器里打开，点工具栏的「🗃 链接采集」→「加入并下载」"
echo

if [ "$OPEN" = "1" ]; then
  case "${BROWSER:-}" in
    chrome) U="chrome://extensions" ;;
    edge)   U="edge://extensions" ;;
    brave)  U="brave://extensions" ;;
    *)      U="chrome://extensions" ;;
  esac
  if command -v xdg-open >/dev/null 2>&1; then xdg-open "$U" >/dev/null 2>&1 || true
  elif command -v open >/dev/null 2>&1; then open "$U" >/dev/null 2>&1 || true
  fi
  echo "（已尝试打开 $U，并复制了目录路径，粘贴到「选择文件夹」里即可）"
fi

if command -v xclip >/dev/null 2>&1; then
  printf '%s' "$DIR" | xclip -selection clipboard 2>/dev/null || true
elif command -v pbcopy >/dev/null 2>&1; then
  printf '%s' "$DIR" | pbcopy 2>/dev/null || true
fi