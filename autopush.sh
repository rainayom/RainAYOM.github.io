#!/usr/bin/env bash
# 文档改动自动提交并发布到 GitHub Pages
# 由 mkdocs-autopush.timer 每 5 分钟触发；手工执行等价于立即同步一次。
set -euo pipefail

ROOT="${ROOT:-/srv/mkdocs/repo}"
VENV="${VENV:-/srv/mkdocs/.venv}"
ALIAS="${ALIAS:-latest}"
# 版本号与 git tag 对齐：v1.2.0 -> 1.2；显式传入 VERSION 时以传入值为准
if [[ -z "${VERSION:-}" ]]; then
  _tag="$(git -C "$ROOT" describe --tags --abbrev=0 2>/dev/null || true)"
  if [[ -n "$_tag" ]]; then
    VERSION="$(printf '%s' "$_tag" | sed -E 's/^v//' | cut -d. -f1,2)"
  else
    VERSION="1.0"
  fi
fi
# 固定 deploy key，避免 SSH_AUTH_SOCK 指向别的 agent 导致 fetch/push 报 publickey
if [[ -z "${GIT_SSH_COMMAND:-}" && -f /var/lib/mkdocs/.ssh/github_deploy2 ]]; then
  export GIT_SSH_COMMAND="ssh -i /var/lib/mkdocs/.ssh/github_deploy2 -o IdentitiesOnly=yes -o StrictHostKeyChecking=no"
fi
LOCK="${LOCK:-/var/lib/mkdocs/autopush.lock}"

export PATH="$VENV/bin:/usr/local/bin:/usr/bin:/bin"
export HOME="${HOME:-/var/lib/mkdocs}"

log() { printf '[%s] %s\n' "$(date +'%F %T')" "$*"; }
die() { printf '[err] %s\n' "$*" >&2; exit 1; }

[[ -d "$ROOT/.git" ]] || die "不是 git 仓库：$ROOT"
[[ -x "$VENV/bin/mike" ]] || die "缺少 mike：$VENV/bin/mike"

# 单实例，避免定时器与手工触发撞车
mkdir -p "$(dirname "$LOCK")"
exec 9>"$LOCK"
flock -n 9 || { log "已有实例在运行，跳过本次"; exit 0; }

cd "$ROOT"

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

# 1) 有无改动
if [[ -n "$(git status --porcelain)" ]]; then
  log "检测到改动，提交中"
  git add -A
  git commit -q -m "auto: $(date +'%F %T') 自动同步文档" || log "无实际变更，跳过提交"
else
  log "工作区干净，无新增改动"
fi

# 1.5) 先吸收远端（PR 合并 / 网页直接提交 都会让远端领先）
if git fetch -q origin main 2>/dev/null; then
  behind="$(git rev-list --count main..origin/main)"
  if [[ "$behind" -gt 0 ]]; then
    log "远端领先 $behind 个提交，rebase 同步"
    if ! git pull -q --rebase origin main; then
      log "rebase 冲突，保留本地修改，本轮跳过推送"
      exit 1
    fi
  fi
fi

# 2) main 是否领先远端
if git rev-parse --verify -q origin/main >/dev/null; then
  ahead="$(git rev-list --count origin/main..main)"
  if [[ "$ahead" -gt 0 ]]; then
    log "推送 main（$ahead 个提交）"
    git push -q origin main
  else
    log "main 与远端一致"
  fi
else
  log "远端 main 未知，直接推送"
  git push -q -u origin main
fi

# 3) 构建并发布版本，产出 gh-pages
log "mike deploy $VERSION -> $ALIAS"
if mike deploy --update-aliases "$VERSION" "$ALIAS" 2>&1 | tail -3; then
  mike set-default "$ALIAS" >/dev/null 2>&1 || true
  log "推送 gh-pages"
  git push -q origin gh-pages
  log "完成，Pages 约 1 分钟后更新：https://rainayom.github.io/"
else
  die "mike deploy 失败"
fi
