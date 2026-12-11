#!/usr/bin/env bash
# =============================================================================
# 运维知识库 · 容器化构建 / 启动 / 验收脚本
#
#   ./docker/build.sh              构建并启动（等价 up）
#   ./docker/build.sh up           构建并启动，等到健康再打印访问地址
#   ./docker/build.sh build        只构建镜像
#   ./docker/build.sh rebuild      无缓存重建（依赖大版本变动时用）
#   ./docker/build.sh restart      重启容器（改了 .env 用这个）
#   ./docker/build.sh verify       验收：四个端口 + /api/ver + 进程状态
#   ./docker/build.sh status       容器与进程状态
#   ./docker/build.sh logs [n]     跟踪日志（默认 80 行）
#   ./docker/build.sh down         停掉并移除容器（宿主机数据保留）
#   ./docker/build.sh shell        进容器 bash
#   ./docker/build.sh clean        连同镜像一起清掉
#
# 约定：脚本放在仓库根的 docker/ 下，仓库根需有 mkdocs.yml、docs/、
#       server/、Dockerfile、docker-compose.yml。
# =============================================================================
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

COMPOSE="docker compose"
IMAGE_DEFAULT="kb-site:1.7.1"
HEALTH_TIMEOUT="${HEALTH_TIMEOUT:-180}"

c_reset=$'\033[0m'; c_blue=$'\033[1;34m'; c_green=$'\033[1;32m'; c_red=$'\033[1;31m'; c_yellow=$'\033[1;33m'
say()  { printf '%s==>%s %s\n' "$c_blue" "$c_reset" "$*"; }
ok()   { printf '%s  ✓%s %s\n' "$c_green" "$c_reset" "$*"; }
warn() { printf '%s  !%s %s\n' "$c_yellow" "$c_reset" "$*"; }
die()  { printf '%s  ✗%s %s\n' "$c_red" "$c_reset" "$*" >&2; exit 1; }

# ---- .env 读取（不存在则从示例复制）
env_get() {  # env_get KEY DEFAULT
  local k="$1" d="${2:-}" v=""
  if [ -f .env ]; then
    v="$(grep -E "^${k}=" .env | tail -n1 | cut -d= -f2- || true)"
  fi
  printf '%s' "${v:-$d}"
}

container_running() {
  local name; name="$(env_get KB_CONTAINER kb-site)"
  docker ps --format '{{.Names}}' 2>/dev/null | grep -qx "$name"
}

port_listen() {  # 检查宿主机端口是否被占用（0 = 空闲）
  (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null && return 1 || return 0
}

preflight() {
  command -v docker >/dev/null 2>&1 || die "没有 docker，请先安装（deploy/install-docker.sh）"
  docker compose version >/dev/null 2>&1 || die "没有 docker compose 插件（v2）"
  [ -f mkdocs.yml ] && [ -d docs ] || die "请在仓库根执行：缺 mkdocs.yml 或 docs/"
  [ -f Dockerfile ] && [ -f docker-compose.yml ] || die "缺 Dockerfile / docker-compose.yml"

  if [ ! -f .env ]; then
    cp .env.example .env
    warn "已从 .env.example 生成 .env，先用默认参数启动；改完端口/口令后可 restart"
  fi

  # 端口冲突提前报；容器已经在跑时这些端口本来就是自己的，不再告警
  if ! container_running; then
    local s v e a busy=""
    s="$(env_get KB_SITE_PORT 8000)"; v="$(env_get KB_VERSIONS_PORT 8001)"
    e="$(env_get KB_EDITOR_PORT 8080)"; a="$(env_get KB_ADMIN_PORT 8090)"
    for p in "$s" "$v" "$e" "$a"; do
      if ! port_listen "$p"; then busy="$busy $p"; fi
    done
    if [ -n "$busy" ]; then
      warn "这些端口已被占用：$busy（本机旧 systemd 服务还在跑就先 stop，或在 .env 换端口）"
    fi
  fi

  if [ ! -f secrets/github_deploy2 ]; then
    warn "没有 secrets/github_deploy2，容器能跑但「一键发布 / 自动推送」推不到 GitHub"
  fi
  $COMPOSE config -q || die "docker-compose.yml 校验失败"
}

wait_healthy() {
  local name; name="$(env_get KB_CONTAINER kb-site)"
  say "等待容器健康（最多 ${HEALTH_TIMEOUT}s）"
  local i=0 st=""
  while [ "$i" -lt "$HEALTH_TIMEOUT" ]; do
    st="$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$name" 2>/dev/null || echo missing)"
    case "$st" in
      healthy) ok "容器健康"; return 0 ;;
      unhealthy) die "容器 unhealthy，看日志：$0 logs" ;;
      missing) die "容器没起来，看日志：$0 logs" ;;
    esac
    sleep 3; i=$((i+3))
    [ $((i % 30)) -eq 0 ] && printf '     … %ss（%s）\n' "$i" "$st"
  done
  die "等待健康超时（${HEALTH_TIMEOUT}s），看日志：$0 logs"
}

print_urls() {
  local host s v e a user
  host="$(hostname -I 2>/dev/null | awk '{print $1}')"; [ -n "$host" ] || host="127.0.0.1"
  s="$(env_get KB_SITE_PORT 8000)"; v="$(env_get KB_VERSIONS_PORT 8001)"
  e="$(env_get KB_EDITOR_PORT 8080)"; a="$(env_get KB_ADMIN_PORT 8090)"
  user="$(env_get ADMIN_USER admin)"
  echo
  printf '  %s站点%s       http://%s:%s\n'      "$c_green" "$c_reset" "$host" "$s"
  printf '  %s多版本%s     http://%s:%s\n'      "$c_green" "$c_reset" "$host" "$v"
  printf '  %s编辑器%s     http://%s:%s\n'      "$c_green" "$c_reset" "$host" "$e"
  printf '  %s管理面板%s   http://%s:%s   （用户 %s）\n' "$c_green" "$c_reset" "$host" "$a" "$user"
  echo
  printf '  面板口令：%s\n' "$(env_get ADMIN_PASS '（见 backup/admin/admin.token）')"
  printf '  自动推送：%s（AUTOPUSH_ENABLED=0 时关闭）\n' "$(env_get AUTOPUSH_INTERVAL 300)s"
  echo
}

cmd_build() {
  preflight
  local img; img="$(env_get KB_IMAGE "$IMAGE_DEFAULT")"
  say "构建镜像 $img（首次约 3-6 分钟：装 mkdocs 依赖 + 编译编辑器前端）"
  docker build -t "$img" . || die "构建失败"
  ok "镜像就绪：$(docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}' | grep -F "$img" | head -1)"
}

cmd_up() {
  preflight
  say "构建并启动"
  $COMPOSE up -d --build
  wait_healthy
  local name; name="$(env_get KB_CONTAINER kb-site)"
  say "容器内进程"
  docker exec "$name" supervisorctl -c /etc/supervisor/supervisord.conf status || true
  print_urls
}

cmd_rebuild() {
  preflight
  say "无缓存重建（依赖变动时用，耗时较长）"
  $COMPOSE build --no-cache
  $COMPOSE up -d
  wait_healthy
  print_urls
}

cmd_restart() { preflight; say "重启容器（重读 .env）"; $COMPOSE up -d; wait_healthy; print_urls; }
cmd_down()    { preflight; say "停止并移除容器"; $COMPOSE down; ok "已停止（docs/、backup/、secrets/ 都还在）"; }
cmd_status()  {
  preflight
  $COMPOSE ps
  echo
  docker exec "$(env_get KB_CONTAINER kb-site)" supervisorctl -c /etc/supervisor/supervisord.conf status 2>/dev/null \
    || warn "容器未运行"
  echo
  docker inspect --format '健康：{{if .State.Health}}{{.State.Health.Status}}{{else}}-{{end}}  启动于：{{.State.StartedAt}}' \
    "$(env_get KB_CONTAINER kb-site)" 2>/dev/null || true
}

cmd_logs() {
  local n="${1:-80}"
  $COMPOSE logs -f --tail "$n"
}

cmd_shell() { docker exec -it "$(env_get KB_CONTAINER kb-site)" bash; }

cmd_clean() {
  preflight
  $COMPOSE down --rmi all -v 2>/dev/null || $COMPOSE down
  ok "容器与镜像已清理（宿主机数据未动）"
}

cmd_verify() {
  preflight
  local s v e a user pass code fails=0
  s="$(env_get KB_SITE_PORT 8000)"; v="$(env_get KB_VERSIONS_PORT 8001)"
  e="$(env_get KB_EDITOR_PORT 8080)"; a="$(env_get KB_ADMIN_PORT 8090)"
  user="$(env_get ADMIN_USER admin)"; pass="$(env_get ADMIN_PASS '')"

  check() {  # check 名称 url [用户:口令]
    local name="$1" url="$2" auth="${3:-}" code
    if [ -n "$auth" ]; then
      code="$(curl -s -m 8 -o /dev/null -w '%{http_code}' -u "$auth" "$url" || echo 000)"
    else
      code="$(curl -s -m 8 -o /dev/null -w '%{http_code}' "$url" || echo 000)"
    fi
    if [ "$code" = "200" ]; then ok "$name  $code  $url"; else printf '%s  ✗%s %s  %s  %s\n' "$c_red" "$c_reset" "$name" "$code" "$url"; fails=$((fails+1)); fi
  }

  say "端口验收"
  check "站点"   "http://127.0.0.1:$s/"
  check "多版本" "http://127.0.0.1:$v/"
  check "编辑器" "http://127.0.0.1:$e/"
  check "面板"   "http://127.0.0.1:$a/" "$user:$pass"

  say "接口验收"
  local ver
  ver="$(curl -s -m 8 -u "$user:$pass" "http://127.0.0.1:$a/api/ver" || true)"
  case "$ver" in
    *'"ok": true'*) ok "/api/ver  $ver" ;;
    *) printf '%s  ✗%s /api/ver  %s\n' "$c_red" "$c_reset" "${ver:-无响应}"; fails=$((fails+1)) ;;
  esac
  local st
  st="$(curl -s -m 10 -u "$user:$pass" "http://127.0.0.1:$a/api/status" || true)"
  case "$st" in
    *'"services"'*) ok "/api/status 有响应（服务/文档/mike 数据齐全）" ;;
    *) printf '%s  ✗%s /api/status 无响应\n' "$c_red" "$c_reset"; fails=$((fails+1)) ;;
  esac

  say "进程验收"
  docker exec "$(env_get KB_CONTAINER kb-site)" supervisorctl -c /etc/supervisor/supervisord.conf status || true

  echo
  if [ "$fails" -eq 0 ]; then ok "全部通过"; else die "$fails 项未通过"; fi
}

case "${1:-up}" in
  up)      cmd_up ;;
  build)   cmd_build ;;
  rebuild) cmd_rebuild ;;
  restart) cmd_restart ;;
  down)    cmd_down ;;
  status)  cmd_status ;;
  logs)    cmd_logs "${2:-80}" ;;
  shell)   cmd_shell ;;
  clean)   cmd_clean ;;
  verify)  cmd_verify ;;
  -h|--help|help)
    sed -n '2,22p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    ;;
  *) die "未知子命令：$1（用 $0 help 看用法）" ;;
esac