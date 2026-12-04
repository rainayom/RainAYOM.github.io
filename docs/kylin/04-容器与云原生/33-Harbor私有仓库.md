---
tags:
  - kylin
  - v10
  - jf2152
---

# 第33课 Harbor私有仓库

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— 背景 → 组件原理 → 部署 → 项目与用户 → 推拉实战（第 33 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件7《实战Docker企业虚拟化技术》

## 一、概念篇：为什么要有私有仓库

| 痛点 | 私有仓库价值 | 类比 |
| --- | --- | --- |
| 公司镜像不能放公网 Hub | 内网 Harbor 集中托管 | 自家保险柜 |
| 拉取 Hub 太慢 | 内网秒拉，带宽省内网 | 本地便利店 |
| 镜像来源不可控（安全） | 漏洞扫描/签名/审计 | 入库先安检 |
| 跨机器分发靠 save 搬硬盘 | push/pull 一条命令 | 快递变管道 |

- 轻量方案 docker registry（第 30 课配过 5000 端口）只管存取；企业级用 Harbor：多租户/权限/扫描/UI 全有。

## 二、原理篇：Harbor 六大组件

| 组件 | 职责 |
| --- | --- |
| core | 核心 API，处理请求与鉴权 |
| registry | 镜像真实存储（底层 registry，含存储驱动） |
| jobservice | 后台任务：复制/垃圾回收/扫描 |
| trivy adapter | 镜像漏洞扫描引擎 |
| database/redis | 用户/项目/审计数据 |
| nginx(portal) | 统一入口 80/443 |

## 三、部署篇：docker compose 一键起

```bash
# 1) 装 compose 插件（第28课已随 docker-ce 装好，验证：）
docker compose version

# 2) 下载离线安装包（官网 releases 的 harbor-offline-installer）
tar xzf harbor-offline-installer-v2.x.tgz && cd harbor
cp harbor.yml.tmpl harbor.yml
vim harbor.yml
   hostname: 192.168.7.50        # 访问地址（IP 或域名）
   http.port: 80                    # 实验用 HTTP；生产必须 https 段配证书
   harbor_admin_password: Harbor@123

# 3) 安装（自带并启动全套容器）
./install.sh
docker compose ps                  # 十来个容器全 Up 才算成
```

## 四、使用篇：UI 管理项目与用户

浏览器 http://192.168.7.50  账号 admin ① 项目管理 -> 新建项目 jfedu (访问级别：私有) ② 用户管理 -> 建 dev 账号；项目里把 dev 加为开发者(可推可拉) ③ 日志审计页可看谁 push/pull 了什么

| Harbor UI 功能地图（先认路，用起来才快） | 入口位置 | 干什么用 |
| --- | --- | --- |
| 项目 | 左侧菜单 | 建项目、看镜像列表、触发扫描、配额保留策略 |
| 用户管理 | 系统管理 | 建账号、停用账号、改密码 |
| 复制管理 | 系统管理 | 配主从同步规则（第 14 节） |
| 垃圾清理 | 系统管理 | 手动触发 GC 释放磁盘 |
| 日志审计 | 左侧菜单 | 查谁在什么时间推/拉了什么镜像 |
| 配置管理 | 系统管理 | 认证方式（本地/LDAP）、扫描器设置 |

## 五、实战篇：推送与拉取（对着敲）

```bash
# 推送端（128）
docker login 192.168.7.50 -u admin -p Harbor@123
docker tag nginx:latest 192.168.7.50/jfedu/nginx:v1   # 镜像名必须带仓库前缀!
docker push 192.168.7.50/jfedu/nginx:v1

# 拉取端（129/130，daemon.json 已加 insecure-registries）
docker login 192.168.7.50 -u dev -p Dev@12345
docker pull 192.168.7.50/jfedu/nginx:v1
docker run -d --name t1 -p 8081:80 192.168.7.50/jfedu/nginx:v1
```

- 两个高频坑：① 镜像名不带仓库前缀 → push 去 Hub 报 denied；② 未加 insecure-registries → HTTPS 证书报错 x509。都对应到第 28 课的 daemon.json。

## 六、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| push 报 unauthorized | 没 login / 项目权限不够 | 重新 login；项目里给开发者角色 |
| push 报 x509 证书错误 | HTTP 仓库被当 HTTPS 访问 | daemon.json 加 insecure-registries 后 restart |
| UI 打不开 | install.sh 没跑完/端口占用 | docker compose ps 看哪个容器挂；80 端口让位 |
| 磁盘暴涨 | 废弃镜像层堆积 | UI 垃圾回收 GC；jobservice 周期清理 |

## 七、生态篇：镜像仓库方案对比（选型先看这张表）

私有仓库不止 Harbor 一家。选型时按团队规模和需求对号入座，面试被问“为什么选 Harbor”时就能答出层次：

| 方案 | 定位 | 优点 | 局限 |
| --- | --- | --- | --- |
| docker registry | 官方极简仓库（单容器即可跑） | 一条命令起，占资源极少 | 无 UI/无权限/无扫描，只管存取 |
| Harbor | 企业级私有仓库（CNCF 毕业项目） | UI/多租户/角色权限/漏洞扫描/复制齐全 | 组件多，资源要求高一点 |
| Nexus | 多格式制品库（jar/pip/镜像通吃） | 一个平台管所有制品 | 容器扫描等容器特性弱于 Harbor |
| GitLab 内置 Registry | 代码平台自带镜像仓库 | 与 CI/CD 流水线无缝集成 | 仓库管理能力简单 |

- 一句话选型：只想存取镜像用 registry；要权限、审计、扫描、复制就上 Harbor；公司已在用 Nexus 管开发制品可以顺带管镜像。

## 八、原理篇：组件逐个深挖与一次 push/pull 的完整链路

第 2 节的组件表是“花名册”，这里讲每个组件在真实请求里干了什么——排错时知道该去看哪个组件的日志。

#### docker push 一条命令背后的七步

```bash
# docker push 192.168.7.50/jfedu/nginx:v1
# ① docker 客户端向 core 发认证请求（账号密码换成 token）
# ② core 校验身份+项目权限：你能不能往 jfedu 项目推？
# ③ 审批通过，core 告诉 docker 把各层 blob 上传到 registry
# ④ registry 收下每层文件，写进后端存储（本地目录或对象存储）
# ⑤ registry 把“镜像清单（manifest）”登记入库
# ⑥ 若项目开了自动扫描：jobservice 调 trivy adapter 逐层扫漏洞
# ⑦ core 记审计日志：谁、什么时间、推了什么
```

#### 排错时看谁的日志

| 故障现象 | 嫌疑组件 | 看日志命令（容器名按实际改） |
| --- | --- | --- |
| login/push 报 401/403 | core（认证鉴权） | docker logs harbor-core |
| 上传/下载卡住、层丢失 | registry（存储） | docker logs harbor-registry |
| 扫描任务一直转圈 | jobservice/trivy | docker logs harbor-jobservice |
| 页面打不开/502 | portal/nginx 入口 | docker logs harbor-portal |

## 九、部署篇：前置检查与 harbor.yml 参数详解

./install.sh 之前把三件事查清楚，能把 80% 的部署失败提前拦下来：

| 前置项 | 检查命令 | 最低要求 |
| --- | --- | --- |
| 磁盘 | df -h /data | ≥ 40GB（镜像会越存越多） |
| 内存 | free -h | ≥ 4GB（组件多，2GB 会卡死） |
| 端口 | ss -lntp \| grep -E ':80\|:443' | 80/443 未被占用（nginx 起不来最常见原因） |
| docker/compose | docker compose version | 第 28 课装 docker-ce 时已自带 |

| harbor.yml 关键参数 | 含义 | 注意 |
| --- | --- | --- |
| hostname | 访问地址（IP 或域名） | push/pull 的地址就是它，定了别乱改 |
| http.port / https.port | 服务端口 | 实验 80；生产 443+证书 |
| harbor_admin_password | admin 初始密码 | 部署后 UI 可改；改配置需重跑 install.sh |
| data_volume | 数据根目录 | 默认 /data，镜像全在这，备份主目标 |
| database.password | 内部 PostgreSQL 密码 | 组件间通信用，别与 admin 密码混用 |

```bash
# 改了 harbor.yml 之后重新生效的方式：
./install.sh                    # 重跑安装（数据不丢，会按新配置重建容器）
docker compose down && ./install.sh   # 彻底重建的写法
```

## 十、权限篇：项目与角色权限详解

Harbor 的权限模型就一句话：先把人建成用户，再把用户以某种角色拉进项目，权限只在这个项目里有效。角色是关键：

| 项目角色 | 能做什么 | 对应公司里的谁 |
| --- | --- | --- |
| 项目管理员 (Maintainer) | 推拉镜像 + 管成员/扫漏洞/删镜像 | 项目负责人 |
| 开发者 (Developer) | 推拉镜像 | 开发/运维上线人员 |
| 访客 (Guest) | 只能拉取（公开项目） | 只读人员、测试 |
| 受限访客 (Limited Guest) | 只能拉 top 公开镜像 | 外部人员、审计 |

- 公开 vs 私有项目：私有项目 pull 也要 login 认证；公开项目任何人可 pull 但 push 仍需权限。生产建议全私有，公开项目只放内部通用基础镜像。

```bash
# 新建项目与授权的操作路径（UI 操作，写在实验报告里）：
# ① 项目管理 -> 新建项目 jfedu -> 访问级别：私有
# ② 用户管理 -> 新建用户 dev / Dev@12345
# ③ 进入 jfedu 项目 -> 成员 -> 新增成员：dev -> 角色：开发者
# ④ 用 dev 登录验证：能看到项目、能拿到推拉权限
```

## 十一、规范篇：镜像 tag 命名规范（团队协作的地基）

仓库一多人用，命名不规范就是灾难：满屏 latest，谁也不知道哪个镜像能上线。团队要提前约定 tag 规则：

| tag 风格 | 示例 | 适用 |
| --- | --- | --- |
| 版本号 | 192.168.7.50/jfedu/nginx:1.27 | 基础镜像、正式版本 |
| 版本号+构建号 | .../jfedu/myapp:v1.0.0-b42 | CI/CD 自动构建的应用镜像 |
| 环境标签 | .../jfedu/myapp:prod / :test | 同一版本分发到不同环境 |
| 日期标签 | .../jfedu/myapp:20260401 | 每日构建归档 |

- latest 的陷阱：latest 只是“默认标签”，不保证是最新版，还经常被覆盖。生产 pull 一律带明确版本号，禁止在部署清单里裸用 latest。

```bash
# 规范的完整推镜像流程（三步：tag -> push -> 核对）
docker tag nginx:1.27 192.168.7.50/jfedu/nginx:1.27
docker push 192.168.7.50/jfedu/nginx:1.27
docker search 无用，UI 里核对：项目 jfedu -> 仓库 nginx -> 标签 1.27
```

## 十二、安全篇：trivy 漏洞扫描实践（Harbor 的安检门）

Harbor 内置 trivy 扫描器，能给项目里每个镜像出“体检报告”。基础镜像选得老，报告会一屏红——这正是它提醒你的价值。

```bash
# UI 操作：项目 -> 镜像 -> 勾选 -> 扫描（或 SCANNERS 里设为推送时自动扫）
# 命令行验证某一镜像的扫描结论（可选）：
curl -u admin:Harbor@123 \
  http://192.168.7.50/api/v2.0/projects/jfedu/repositories/nginx/artifacts/1.27 \
  | python3 -m json.tool | grep -A3 scan
```

| 漏洞等级 | 含义 | 处理建议 |
| --- | --- | --- |
| Critical 严重 | 可远程利用、影响巨大 | 必须换基础镜像或升级组件 |
| High 高危 | 有明确攻击面 | 尽快修复，上线前阻塞 |
| Medium/Low | 影响有限 | 排期修复，记录台账 |
| Unknown/Negligible | 基本无影响 | 忽略，说明理由 |

- 治理思路：修复漏洞几乎总是“换更新的基础镜像重新 build”，而不是在旧镜像上打补丁。所以公司会约定：基础镜像每季度统一升级一轮，全部业务镜像重新构建。

```bash
# 把扫描结果接进 CI 的典型策略（思路示意）
# 1. Jenkins/GitLab CI 构建镜像后 push 到 Harbor
# 2. 调 Harbor API 查该 artifact 的扫描结论
# 3. 结论里有 Critical 或 High -> 流水线直接失败，阻止部署
# 4. 全绿 -> 允许把该版本 tag 部署到测试/生产环境
# 配套管理手段：项目开启“推送即扫描”，扫描器锁定为 trivy
```

## 十三、进阶篇：HTTPS 部署 / 机器人账号 / 仓库复制

### 企业认证对接：账号从哪来

| 认证方式 | 说明 | 适用 |
| --- | --- | --- |
| 数据库本地认证（默认） | UI 里手工建用户 | 教学环境、小团队 |
| LDAP/AD 对接 | 复用公司域账号登录 Harbor | 中大型企业（IT 统一管账号） |
| OIDC 单点登录 | 对接统一身份平台，一处登录处处可用 | 已有 SSO 的公司 |

### 生产必须上 HTTPS（harbor.yml 的 ssl 段）

```bash
# 准备证书（内网自签或正式证书，放 /data/cert/）
cp harbor.jfedu.net.crt /data/cert/
cp harbor.jfedu.net.key /data/cert/
vim harbor.yml
#   https:
#     port: 443
#     certificate: /data/cert/harbor.jfedu.net.crt
#     private_key: /data/cert/harbor.jfedu.net.key
./install.sh    # 重跑安装启用 https；客户端 docker login https 直接通
```

### 机器人账号与 CI/CD 对接

```bash
# UI：项目 -> 机器人账户 -> 新建（自动生成一串 token）
# 用途：Jenkins/GitLab CI 推镜像不需要真人账号，权限只限本项目、可设过期时间
docker login 192.168.7.50 -u 'robot$jfedu-ci' -p <token>
```

### 跨机房复制（两套 Harbor 自动同步）

```bash
# UI：复制管理 -> 新建规则：源项目 jfedu/ -> 目标仓库(另一套 Harbor) -> 触发：事件驱动
# 主机房 push，灾备机房自动有镜像 —— 容灾演练时直接拉
```

## 十四、容灾篇：主从复制与跨机房同步详解

生产机房一旦故障，镜像拉不下来业务就恢复不了。Harbor 的复制功能让两套 Harbor 自动互相同步，天然就是容灾方案。

| 触发方式 | 行为 | 适合 |
| --- | --- | --- |
| 手动触发 | 点一次同步一次 | 初次全量搬迁 |
| 定时触发 | 按 cron 周期同步 | 每日归档备份 |
| 事件驱动（推规则用） | push 成功立即同步过去 | 主从实时热备（最常用） |
| 事件驱动（拉规则用） | 定期从上游拉新版本 | 代理公共镜像站 |

```bash
# 配置路径（UI）：复制管理 -> 新建规则
#   名称：jfedu-to-bj   模式：Push-based（推送）
#   源资源：项目 jfedu/ 全部仓库
#   目标：新建 Registry -> 填对端 Harbor 地址+账号密码
#   触发模式：事件驱动   带宽限制：如 50Mbps（高峰别占满专线）
# 配好后：主机房 docker push 成功的瞬间，北京机房自动出现同名镜像
```

- 主从方向怎么选：推（Push-based）适合“主站生产、分站只读”的备份模型；拉（Pull-based）适合“上游更新、下游跟进”的分发模型。两套 Harbor 互为主从可以配双向，但要小心互相覆盖。

- 容灾演练怎么做才算过：① 断开主机房（或指向灾备 Harbor 地址）；② 业务节点改 pull 灾备仓库的镜像验证可得；③ 恢复后把演练期间新增镜像反向同步回来。全程写入演练报告，这才是真容灾而不是纸面容灾。

## 十五、运维篇：备份与恢复（灾备演练必考）

Harbor 的数据分两摊：/data 下的镜像文件 + 数据库里的元数据（项目/用户/审计）。备份要两摊一起拿，恢复时两摊一起还，否则对不上账。

| 备份对象 | 位置 | 说明 |
| --- | --- | --- |
| 镜像层数据 | /data/ 下 registry 相关目录 | 体积大头，rsync 定期同步 |
| 元数据（项目/用户） | 内部 PostgreSQL（/data/database） | 停服务时一致性好，或用 pg_dump |
| 配置文件 | harbor.yml + 证书文件 | 重建环境的图纸 |
| secret 密钥 | /data/secretkey 等 | 丢了数据库密文解不开，必须同备份 |

```bash
# 备份（建议停窗口期执行，保证一致性）
cd harbor && docker compose down
tar czf /backup/harbor-data-$(date +%F).tgz /data /root/harbor/harbor.yml
docker compose up -d

# 恢复到新机器（装好 docker+compose 后）
tar xzf harbor-data-2026-04-01.tgz -C /      # 还原 /data 与 harbor.yml
cd harbor && ./install.sh                    # 按原配置重建
docker compose ps                            # 全 Up + UI 能登录 = 恢复成功
```

| 恢复后验证清单（逐项打勾才算完） | 验证方法 |
| --- | --- |
| 服务全部 Up | docker compose ps 十来个容器无 Restarting |
| UI 可登录 | 浏览器访问，admin 密码可用 |
| 项目与用户在 | 项目列表、用户列表与备份前一致 |
| 镜像可拉取 | 任选一个 docker pull 回业务机 |
| 推权限正常 | 用 dev 账号推一个小镜像验证 |
| 复制规则生效 | 推一个镜像看对端是否同步 |

## 十六、运维篇：磁盘治理——垃圾回收 GC 与存储后端

仓库用久了磁盘必涨：反复 push 同名镜像、删了 tag 但层还挂着、扫描缓存堆积。Harbor 的应对分两层：日常 UI 清理 + 周期性垃圾回收。

| 磁盘动作 | 在哪做 | 说明 |
| --- | --- | --- |
| 删除单个 tag/仓库 | UI 项目页 | 删的只是引用，底层 blob 还在 |
| 保留策略（Retention） | 项目 -> 标签保留规则 | 如只保留每仓库最近 10 个版本，自动清老的 |
| 垃圾回收 GC | UI 系统管理 -> 垃圾清理 | 真正释放无引用的镜像层，建议停写窗口执行 |
| 配额管理 | 项目 -> 配额 | 给每个项目限磁盘上限，防单项目吃光 |

```bash
# 命令行执行 GC（要进 jobservice 容器）
docker exec -it harbor-jobservice /bin/sh
# 或直接用 UI：系统管理 -> 垃圾清理 -> 立即清理（勾选删除未引用的 artifacts）

# GC 前先看大文件都在哪（镜像层真实存放点）：
du -sh /data/* 2>/dev/null | sort -rh | head -5
```

- 存储后端可扩展：registry 的存储默认在本机 /data，也可以改成 S3/MinIO/Ceph 等对象存储——磁盘从此不再受单机限制，这也是大厂的标准做法。配置在 harbor.yml 的 storage_service 段。

| GC 执行检查清单（照着打勾） | 为什么 |
| --- | --- |
| 提前通知团队停止 push | GC 期间写入可能产生新的不一致 |
| 先记 docker system df 基线 | 执行后对比，确认释放了多少 |
| UI 或命令触发 GC | 系统管理 -> 垃圾清理 -> 立即清理 |
| 确认任务完成日志 | jobservice 日志出现 GC 完成记录 |
| 复查 df 与 UI 仓库列表 | 镜像都能正常拉取才算成功 |
| 把 GC 固化成低峰期例行任务 | 每月一次，防止磁盘温水煮青蛙 |

## 十七、实战篇：一次完整的项目上线协作流（多角色串演）

把本课所有知识点串成一条真实的工作流，按角色走一遍，你对 Harbor 的理解就完整了：

```bash
# 【开发机】构建并推送（开发者角色）
docker build -t 192.168.7.50/jfedu/myapp:v1.0.0-b42 .   # 第30课 Dockerfile
docker login 192.168.7.50 -u dev -p Dev@12345
docker push 192.168.7.50/jfedu/myapp:v1.0.0-b42

# 【Harbor UI】自动扫描 + 复制到灾备（管理员）
#   扫描结果 Critical=0 才放行；复制规则把镜像同步到灾备 Harbor

# 【生产节点】只拉不推（访客角色即可）
docker login 192.168.7.50 -u readonly -p 'Read@12345'
docker pull 192.168.7.50/jfedu/myapp:v1.0.0-b42
docker run -d --name app -p 8080:8080 \
  --restart unless-stopped 192.168.7.50/jfedu/myapp:v1.0.0-b42
```

| 环节 | 负责人 | 用到的能力 |
| --- | --- | --- |
| 构建打 tag 推送 | 开发/CI | tag 规范 + login + 项目开发者权限 |
| 扫描与放行 | 安全/管理员 | trivy 报告解读 + 阻断策略 |
| 灾备同步 | 运维 | Push-based 事件驱动复制 |
| 生产拉取部署 | 运维 | 访客权限 + docker run |
| 磁盘与配额 | 运维 | 保留策略 + GC + 项目配额 |

## 十八、报错篇：push/pull 状态码速查（排错先对号）

| HTTP 状态码 | 典型报错 | 根因 | 解决 |
| --- | --- | --- | --- |
| 401 | unauthorized: authentication required | 没 login 或 token 过期 | docker login 重新认证 |
| 403 | denied: requested access to the resource is denied | 项目权限不够（访客想 push） | 让管理员把角色升为开发者 |
| 404 | not found: repository ... not found | 项目/镜像名拼错 | 核对镜像名前缀与项目名大小写 |
| 413 | blob upload invalid / too large | 配额满了或层超限 | 项目配额调大；清理旧镜像腾空间 |
| x509 | certificate signed by unknown authority | HTTP 仓库被按 HTTPS 校验 | 客户端 insecure-registries 加白名单 |

```bash
# 一个万能定位姿势：加 -D 看调试输出，错误发生在哪一步一目了然
docker -D login 192.168.7.50
docker -D push 192.168.7.50/jfedu/nginx:v1
# 再配合第 8 节“看谁的日志”：core 报权限、registry 报存储
```

## 十九、面试题篇（本课题目精讲）

- Q1 Harbor 和 docker registry 的区别？——registry 只是存取镜像的最小实现；Harbor 在其上补齐了企业能力：UI、多项目多租户、角色权限、trivy 漏洞扫描、跨实例复制、审计日志，且是 CNCF 毕业项目。

- Q2 docker push 报 unauthorized 一般是什么原因？——① 没 docker login；② 账号在目标项目里只是访客（无推权限）；③ 项目是私有的而镜像名前缀项目不对。逐项核对 login、项目名、角色。

- Q3 为什么镜像名必须带仓库地址前缀？——docker 按“仓库地址/项目/镜像名:标签”路由 push/pull；不带前缀默认走 Docker Hub。私有仓库的一切推拉都从改 tag 开始。

- Q4 Harbor 的漏洞扫描怎么落地到流程？——项目开启推送时自动扫描；CI/CD 流水线 push 后查询扫描结果，存在 Critical/High 就阻断发布，推动换新基础镜像重新构建。

- Q5 两套 Harbor 怎么做容灾？——复制管理配 Push-based 事件驱动规则，主站 push 即时同步到灾备站；灾备站日常只读，演练时业务节点直接指向灾备站拉镜像即可。

- Q6 Harbor 备份要备哪些东西？——/data 目录（镜像+数据库+secretkey）、harbor.yml 与证书。只备镜像不备数据库会丢项目/用户/权限信息，只备数据库则镜像层缺失，必须成对备份。

- Q7 Harbor 的镜像存储怎么突破单机磁盘限制？——harbor.yml 的 storage_service 段可把 registry 后端从本地目录切到 S3/MinIO/Ceph 等对象存储，容量与可靠性随集群水平扩展，这是大厂标准做法。

- Q8 怎么防止仓库磁盘被历史镜像撑爆？——三件套：项目配额限上限、标签保留策略自动清旧版本、周期性垃圾回收 GC 释放无引用层；再配合 du 监控 /data 增长趋势。

- Q9 Harbor 部署后第一件该做的事是什么？——改默认 admin 密码、按第 28 课把所有客户端的 insecure-registries/证书配齐、建项目并完成一次完整的 tag-push-pull 闭环验证，三步走完才算交付。

- Q10 为什么说 Harbor 能审计“谁动了镜像”？——每次 login/push/pull 都记入日志审计库，UI 里按项目/操作者/时间检索；配合机器人账号，CI 推镜像也有独立身份，出问题能追到具体流水线。

- Q11 镜像签名（内容信任）解决什么问题？——防止镜像在传输或仓库里被篡改：push 端用私钥签名，pull 端校验签名后才接受；内网高安全场景开启，常规教学环境了解概念即可。

- Q12 Harbor 挂了但机器没挂，容器业务会受影响吗？——不影响已运行的容器（镜像已在本地），只影响新镜像的 pull 和 CI 的 push。这也是为什么生产部署节点会预拉常用镜像，仓库故障不至于阻断扩容。

- Q13 面试官问“Harbor 的核心价值是什么”，怎么答？——第一存得下（企业镜像集中托管+存储后端可扩展），第二管得住（项目/角色/配额/审计），第三扫得出（trivy 漏洞扫描+复制容灾）。三条讲完基本满分。

## 二十、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 部署 | harbor.yml 改 hostname/密码 → ./install.sh |
| 推拉前提 | 镜像名带仓库前缀 + login + insecure 配置 |
| 权限 | 项目私有 + 角色分配 |
| 运维 | compose ps 看容器，GC 清磁盘 |

口诀：私有仓库保险柜，install 脚本一键起；tag 带前缀才推对，insecure 免证书拦；项目权限先配好，push pull 两端验。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
