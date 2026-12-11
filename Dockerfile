# syntax=docker/dockerfile:1.7
# =============================================================================
# 运维知识库（MkDocs + 管理面板 + 网页编辑器）单镜像
#
# 构建上下文 = 仓库根目录（与 mkdocs.yml、docs/、server/ 同级）
#   docker build -t kb-site:1.7.1 .
# 或直接用 docker compose up -d --build
# =============================================================================

############################  1. 前端：网页编辑器  ############################
FROM node:20-alpine AS editor
ARG NPM_REGISTRY=https://registry.npmmirror.com
WORKDIR /build
COPY editor/package.json editor/package-lock.json ./
RUN npm config set registry "$NPM_REGISTRY" \
 && npm ci --no-audit --no-fund
COPY editor/ ./
RUN npm run build

############################  2. 运行时镜像  ##################################
FROM python:3.12-slim

ARG PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
ARG APT_MIRROR=

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_INDEX_URL=${PIP_INDEX_URL} \
    TZ=Asia/Shanghai \
    NO_MKDOCS_2_WARNING=1 \
    MK_HOME=/srv/mkdocs \
    REPO_DIR=/srv/mkdocs/repo \
    VENV_DIR=/usr/local \
    BACKUP_DIR=/srv/mkdocs/backup/admin \
    TOKEN_FILE=/srv/mkdocs/backup/admin/admin.token \
    DOCS_DIR=/srv/mkdocs/repo/docs \
    DIST_DIR=/srv/mkdocs/editor-app/dist \
    HOME=/var/lib/mkdocs \
    ADMIN_PORT=8090 \
    EDITOR_PORT=8080 \
    REPO_OWNER=rainayom \
    REPO_NAME=RainAYOM.github.io \
    AUTOPUSH_INTERVAL=300 \
    AUTOPUSH_VERSION= \
    AUTOPUSH_ALIAS=latest

# 运行依赖：git / ssh / supervisor / 时区 / sudo（面板的「一键发布」用 sudo -n systemctl）
RUN if [ -n "$APT_MIRROR" ]; then \
        sed -i "s|deb.debian.org|$APT_MIRROR|g; s|security.debian.org|$APT_MIRROR|g" /etc/apt/sources.list.d/debian.sources 2>/dev/null || true; \
    fi \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
        git openssh-client ca-certificates tzdata supervisor util-linux sudo curl procps \
 && rm -rf /var/lib/apt/lists/* \
 && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

WORKDIR /srv/mkdocs/repo

# Python 依赖（锁定版本，仅 MkDocs 一套，不含面板依赖——面板是纯标准库）
COPY requirements.lock.txt /tmp/requirements.lock.txt
RUN pip install -r /tmp/requirements.lock.txt

# 站点源码
COPY . /srv/mkdocs/repo

# 编辑器构建产物（vite base='./'，可直接静态托管）
COPY --from=editor /build/dist /srv/mkdocs/editor-app/dist

# 容器内 systemd 兼容层（把面板的 systemctl / journalctl 调用映射到 supervisor）
COPY docker/bin/systemctl /usr/local/bin/systemctl
COPY docker/bin/journalctl /usr/local/bin/journalctl
RUN chmod +x /usr/local/bin/systemctl /usr/local/bin/journalctl \
 && ln -sf /usr/local/bin/systemctl /usr/bin/systemctl \
 && ln -sf /usr/local/bin/journalctl /usr/bin/journalctl

COPY docker/supervisord.conf /etc/supervisor/supervisord.conf
COPY docker/entrypoint.sh /usr/local/bin/kb-entrypoint
COPY docker/autopush-loop.sh /usr/local/bin/kb-autopush-loop
RUN chmod +x /usr/local/bin/kb-entrypoint /usr/local/bin/kb-autopush-loop

# 目录与权限（运行期挂载卷覆盖）
RUN mkdir -p /srv/mkdocs/backup/admin /var/lib/mkdocs /var/log/kb \
 && git config --global --add safe.directory /srv/mkdocs/repo

EXPOSE 8000 8001 8080 8090

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD curl -fsS -o /dev/null http://127.0.0.1:8000/ || exit 1

ENTRYPOINT ["/usr/local/bin/kb-entrypoint"]
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/supervisord.conf"]