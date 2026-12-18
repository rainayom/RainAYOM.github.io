#!/usr/bin/env bash
# 文档改动自动提交并发布到 GitHub Pages
#   常规（每 5 分钟，AUTOPUSH_ALL=0）：只提交 server/ 之外的改动
#   每小时（AUTOPUSH_ALL=1）：连 server/ 面板代码一起提交
set -euo pipefail

ROOT="${ROOT:-/srv/mkdocs/repo}"
VENV="${VENV:-/srv/mkdocs/.venv}"
# 版本号：显式 VERSION 优先；其次仓库根 VERSION 文件（1.5.4）；最后取最近的 git tag（v1.5.2 -> 1.5）
if [ -z "${VERSION:-}" ] && [ -f "$ROOT/VERSION" ]; then
  VERSION="$(head -1 "$ROOT/VERSION" | tr -d '[:space:]')"
  [ -n "$VERSION" ] || VERSION=""
fi
if [ -z "${VERSION:-}" ]; then
  _tag="$(git -C "$ROOT" describe --tags --abbrev=0 2>/dev/null || true)"
  if [ -n "$_tag" ]; then
    VERSION="$(printf '%s' "$_tag" | sed 's/^v//' | cut -d. -f1,2)"
  fi
fi
VERSION="${VERSION:-1.5}"
ALIAS="${ALIAS:-latest}"
LOCK="${LOCK:-/var/lib/mkdocs/autopush.lock}"
ALL="${AUTOPUSH_ALL:-0}"

export PATH="$VENV/bin:/usr/local/bin:/usr/bin:/bin"
export HOME="${HOME:-/var/lib/mkdocs}"

log() { printf '[%s] %s\n' "$(date +'%F %T')" "$*"; }
die() { printf '[err] %s\n' "$*" >&2; exit 1; }

# 推送带重试：GitHub 时通时断，失败就记一笔跳过，别把整个单元标成 failed
push_retry() {   # $1=分支
  local br="$1" i
  for i in 1 2 3; do
    if git push -q origin "$br" 2>/tmp/autopush-push.err; then return 0; fi
    sleep 6
  done
  return 1
}

# $1 比 $2 大时返回 0（按版本号自然序）
ver_gt() {
  [[ -z "$2" ]] && return 0
  [[ "$1" == "$2" ]] && return 1
  [[ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" == "$1" ]]
}

# 1.5.32 -> 1.5.33
bump_patch() {
  python3 - "$1" <<'PYEOF'
import sys
parts = sys.argv[1].strip().split(".")
while len(parts) < 3:
    parts.append("0")
parts[-1] = str(int(parts[-1]) + 1)
print(".".join(parts))
PYEOF
}

[[ -d "$ROOT/.git" ]] || die "不是 git 仓库：$ROOT"
[[ -x "$VENV/bin/mike" ]] || die "缺少 mike：$VENV/bin/mike"

# 单实例，避免定时器与手工触发撞车
mkdir -p "$(dirname "$LOCK")"
exec 9>"$LOCK"
flock -n 9 || { log "已有实例在运行，跳过本次"; exit 0; }

cd "$ROOT"

# 任务进度上报：面板「进度」页显示发布百分比 / 阶段 / 详细日志（kb-job 写 /run/kbjob/）
JOB=/usr/local/bin/kb-job
KB_JOB_ID=""
if [[ -x "$JOB" ]]; then
  KB_JOB_ID="$("$JOB" start publish "发布到 GitHub Pages（$VERSION）" \
      --site=https://rainayom.github.io/ --panel=progress 2>/dev/null || true)"
fi
export KB_JOB_ID
DONE_FLAG=0
job() { if [[ -n "${KB_JOB_ID:-}" ]]; then "$JOB" "$@" 2>/dev/null || true; fi; }
# 早退（无改动 / 推送失败跳过）也要给任务收尾，不能一直挂成「进行中」
_finish() {
  _st=$?
  [[ "$DONE_FLAG" == "1" ]] && return 0
  if [[ "$_st" -eq 0 ]]; then job done "本轮无需发布，已跳过"; else job fail "发布中断（退出码 $_st）"; fi
}
trap _finish EXIT
job set 5 "检查文档改动"

# 0) 新文档自动补标签（幂等：已带 tags 的文件不动，无新文件时几毫秒返回）
if [[ -x "$VENV/bin/python" && -f "$ROOT/tools/autotag.py" ]]; then
  if ! "$VENV/bin/python" "$ROOT/tools/autotag.py" "$ROOT/docs" >/tmp/autotag.log 2>&1; then
    log "autotag 执行失败，详见 /tmp/autotag.log"
  elif grep -q '新增标签 0 个' /tmp/autotag.log; then
    log "标签无需补全"
  else
    log "已为新文档补标签：$(grep -c '^\[tag\]' /tmp/autotag.log) 个"
  fi
fi

job set 15 "收集改动"

# 1) 有无改动（常规模式排除 server/）
SKIP_BUILD=0
KEEP_VERSIONS=3     # Pages 保留的版本数（不含 latest 别名）
COMMITTED=0        # 本轮是否真的产生了一次提交（决定要不要重建站点）
if [[ -n "$(git status --porcelain)" ]]; then
  git add -A
  if [[ "$ALL" == "1" ]]; then
    log "全量模式：server/ 一并提交"
  else
    git reset -q -- server 2>/dev/null || true
    log "常规模式：server/ 不进本次提交"
  fi
  if git diff --cached --quiet; then
    log "本次只有 server/ 改动（面板代码随发布手工提交），跳过构建"
    SKIP_BUILD=1
  else
    log "检测到改动，提交中"
    if [[ "$ALL" == "1" ]]; then
      git commit -q -m "auto: $(date +'%F %T') 自动同步（含面板 server/）" && COMMITTED=1 || log "无实际变更，跳过提交"
    else
      git commit -q -m "auto: $(date +'%F %T') 自动同步文档" && COMMITTED=1 || log "无实际变更，跳过提交"
    fi
  fi
else
  log "工作区干净，无新增改动"
fi

# ---- 改动类型：文档更新 vs 功能改动 ----
# 只有 docs/ 下的 .md 与图片算「文档更新」。
# 其余（hooks/、deploy/、mkdocs.yml、docs/javascripts、docs/stylesheets、server/、tools/ 等）
# 一律算「功能改动」。文档更新沿用已发布版本原地覆盖，不新增 release。
CHG_LIST="$(git show --pretty=format: --name-only HEAD 2>/dev/null | sed '/^$/d' || true)"
DOC_ONLY=1
if [[ -z "$CHG_LIST" ]]; then
  DOC_ONLY=0
else
  while IFS= read -r _f; do
    [[ -z "$_f" ]] && continue
    case "$_f" in
      docs/*.md|docs/*.png|docs/*.jpg|docs/*.jpeg|docs/*.gif|docs/*.webp|docs/*.svg|docs/*.pdf) ;;
      *) DOC_ONLY=0; break ;;
    esac
  done <<< "$CHG_LIST"
fi
[[ "$DOC_ONLY" == "1" ]] && log "本轮改动只有文档和图片" || log "本轮含功能改动（脚本 / 样式 / 配置等）"

job set 30 "推送代码到 GitHub"

# 2) main 是否领先远端
AHEAD=0
if git rev-parse --verify -q origin/main >/dev/null; then
  AHEAD="$(git rev-list --count origin/main..main)"
  if [[ "$AHEAD" -gt 0 ]]; then
    log "推送 main（$AHEAD 个提交）"
    if ! push_retry main; then
      log "推送 main 失败：GitHub 连不上，本轮跳过（改动留在本地，下一轮自动重试）"
      exit 0
    fi
  else
    log "main 与远端一致"
  fi
else
  log "远端 main 未知，直接推送"
  if ! push_retry main; then
    log "推送 main 失败：GitHub 连不上，本轮跳过（改动留在本地，下一轮自动重试）"
    exit 0
  fi
fi

job set 40 "检查是否需要重新发布"

# 3) 只有「确实有新东西」才构建：HEAD 变了、版本号变了、或本轮刚提交过
#    以前只要工作区干净也会往下走，白白 mike deploy 一遍（一次 15~45 秒）
STATE="${BUILD_STATE:-/var/lib/mkdocs/last-build.json}"
HEAD_NOW="$(git rev-parse HEAD)"
LAST_HEAD=""; LAST_VER=""
if [[ -f "$STATE" ]]; then
  LAST_HEAD="$(python3 - "$STATE" <<'PYEOF' 2>/dev/null || true
import json,sys
try:
    print(json.load(open(sys.argv[1])).get("head",""))
except Exception:
    print("")
PYEOF
)"
  LAST_VER="$(python3 - "$STATE" <<'PYEOF' 2>/dev/null || true
import json,sys
try:
    print(json.load(open(sys.argv[1])).get("version",""))
except Exception:
    print("")
PYEOF
)"
fi
NEED=0
[[ "$COMMITTED" == "1" ]] && NEED=1             # 本轮刚提交过文档/标签
[[ "$HEAD_NOW" != "$LAST_HEAD" ]] && NEED=1     # 别人（手工/别的任务）提交过
[[ "$VERSION" != "$LAST_VER" ]] && NEED=1       # 版本号变了，要重发
if [[ "$NEED" == "0" ]]; then
  log "无改动、版本未变（HEAD ${HEAD_NOW:0:7} / $VERSION），跳过构建"
  exit 0
fi

# 4) 构建并发布版本，产出 gh-pages
HEAD_NOW="$(git rev-parse HEAD)"
job set 50 "构建 Pages（mike deploy）"
# mike 没有进度输出：50%→88% 按时间慢爬，真正结束以命令返回为准，靠 _TICK 文件刹车
_TICK="/tmp/autopush-tick.$$"
: >"$_TICK"
( _p=52; while [[ -f "$_TICK" && "$_p" -le 88 ]]; do sleep 5; [[ -f "$_TICK" ]] || break; job set "$_p" "构建 Pages（mike deploy）"; _p=$((_p+2)); done ) &
_TICKPID=$!
# 目标版本：文档更新 → 覆盖 latest 指向的版本；功能改动 → VERSION（必要时 patch+1）
CUR_VER="$("$VENV/bin/mike" list 2>/dev/null | awk '/\[latest\]/{print $1; exit}')"
POOL_VER="$("$VENV/bin/mike" list 2>/dev/null | awk '{print $1}' | grep -vx latest | sort -V | tail -1)"
RELEASE=1
if [[ "$DOC_ONLY" == "1" ]]; then
  TARGET="${CUR_VER:-${POOL_VER:-$VERSION}}"
  RELEASE=0
  log "文档更新：原地覆盖版本 $TARGET，不新增 release"
else
  if ver_gt "$VERSION" "${POOL_VER:-}"; then
    TARGET="$VERSION"
    log "功能改动：按 VERSION 发布 $TARGET"
  else
    TARGET="$(bump_patch "${POOL_VER:-$VERSION}")"
    echo "$TARGET" >"$ROOT/VERSION"
    log "功能改动：版本 ${POOL_VER:-?} -> $TARGET（新 release）"
    git add VERSION 2>/dev/null || true
    git commit -q -m "chore(release): 升版本到 $TARGET" 2>/dev/null || true
    push_retry main || log "VERSION 提交推送失败，下一轮重试"
  fi
fi
VERSION="$TARGET"

if [[ "$RELEASE" == "1" ]]; then
  log "mike deploy $VERSION -> $ALIAS（新版本）"
else
  log "mike deploy $VERSION（覆盖当前版本）"
fi
if { if [[ "$RELEASE" == "1" ]]; then mike deploy --update-aliases "$VERSION" "$ALIAS"; else mike deploy "$VERSION"; fi; } 2>&1 | tail -3; then
  rm -f "$_TICK"; kill "$_TICKPID" 2>/dev/null || true
  job set 80 "版本已生成，清理旧版本"
  mike set-default "$ALIAS" >/dev/null 2>&1 || true
  # Pages 只保留最新 3 个版本（latest 是当前版本的别名，不单独计数）
  mapfile -t _vers < <("$VENV/bin/mike" list 2>/dev/null | awk '{print $1}' | grep -vx 'latest' | sort -V)
  if (( ${#_vers[@]} > KEEP_VERSIONS )); then
    for ((_i=0; _i<${#_vers[@]}-KEEP_VERSIONS; _i++)); do
      _old="${_vers[$_i]}"
      if "$VENV/bin/mike" delete --push "$_old" >/dev/null 2>&1; then
        log "清理旧版本 $_old（只留最新 $KEEP_VERSIONS 个）"
      else
        log "清理旧版本 $_old 失败"
      fi
    done
  fi
  job set 90 "推送 gh-pages"
  log "推送 gh-pages"
  if push_retry gh-pages; then
    mkdir -p "$(dirname "$STATE")" 2>/dev/null || true
    printf '{"head":"%s","version":"%s","at":"%s"}\n' "$HEAD_NOW" "$VERSION" "$(date +'%F %T')" >"$STATE" 2>/dev/null || true
    chown mkdocs:docs "$STATE" 2>/dev/null || true
    log "完成，Pages 约 1 分钟后更新：https://rainayom.github.io/"
    # 8000 端口是 site/ 静态目录，跟着重建一次（原来靠 20 分钟的 sitebuild 定时器，现已并入这里）
    if [[ -x /usr/local/bin/kb-site-build ]]; then
      setsid /usr/local/bin/kb-site-build >/dev/null 2>&1 </dev/null &
      log "已触发本地站点重建（8000）"
      job done "发布完成，Pages 约 1 分钟生效；本地站点正在重建"
      DONE_FLAG=1
    fi
  else
    log "推送 gh-pages 失败：GitHub 连不上，部署已留在本地，下一轮重试"
    exit 0
  fi
else
  rm -f "$_TICK"; kill "$_TICKPID" 2>/dev/null || true
  die "mike deploy 失败"
fi