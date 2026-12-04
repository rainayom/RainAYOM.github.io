---
tags:
  - kylin
  - v10
  - jf2152
---

# 第41课 kubectl与YAML实战

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— kubectl 必会命令 → YAML 结构 → Namespace → Dashboard（第 41 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件10/11《Kubernetes云计算平台实战》（1.36.x）

## 一、实战篇：kubectl 必会命令（带输出解读）

```bash
kubectl get nodes -o wide          # -o wide 多出 IP/OS/运行时/版本列
kubectl get pods                   # 当前 ns 的 Pod；-A 全命名空间
kubectl get pods -w                # -w 实时监控状态变化(发布时盯着)

kubectl describe pod nginx-abc123
#  Events: 段是排错金矿——Scheduled/ pulled / Started / Error 全在这

kubectl logs nginx-abc123 -f       # 容器日志；多容器加 -c 容器名
kubectl exec -it nginx-abc123 -- bash   # 进容器(等价 docker exec)

kubectl apply -f deploy.yaml       # 声明式创建/更新(改了再 apply 即可)
kubectl delete -f deploy.yaml
```

| Pod 状态词 | 含义 | 第一反应 |
| --- | --- | --- |
| Running | 正常 | 无 |
| Pending | 没调度成功 | describe 看资源不足还是没调度到节点 |
| ImagePullBackOff | 镜像拉不下来 | 镜像名/仓库/secret 对不对 |
| CrashLoopBackOff | 起来就崩反复重启 | logs 看崩因（配置错/端口占） |

## 二、原理篇：YAML 资源清单结构（五段式）

apiVersion: apps/v1          # ① API 版本（资源类型决定） kind: Deployment             # ② 资源类型 metadata:                    # ③ 名字与标签   name: web   labels: app: web spec:                        # ④ 期望状态（你声明的）   replicas: 3   selector:     matchLabels: app: web    # 选择器：管哪些 Pod   template:                  # Pod 模板     metadata: labels: app: web    # 必须与 selector 匹配!     spec:       containers:       - name: nginx         image: nginx:latest         ports: - containerPort: 80 status:                      # ⑤ 实际状态（K8s 填，只读）

- selector 与 template.labels 不一致是最常见 YAML 错——Deployment 找不到自己管的 Pod。写完先 kubectl apply 报错也别慌，describe 看事件。

## 三、实战篇：Namespace 与补全

```bash
kubectl create namespace dev
kubectl get pods -n dev        # 资源隔离单位：不同ns互不可见
kubectl config set-context --current --namespace=dev   # 默认切到dev

# 命令补全（效率神器）
dnf install -y bash-completion
echo 'source <(kubectl completion bash)' >> ~/.bashrc && source ~/.bashrc
```

## 四、使用篇：Dashboard 可视化

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/dashboard/v2.7.0/aio/deploy/recommended.yaml
kubectl -n kubernetes-dashboard create token admin-user   # 生成登录 token
# 生产建议 Service 暴露方式走 Ingress+认证，勿直接 NodePort 裸奔
```

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| apply 报 validation error | 字段缩进/版本不匹配 | 对五段式逐段查；apiVersion 抄官方 |
| get pods 一直是 Pending | 资源不够/没节点可调度 | describe 看 Events 里 FailedScheduling 原因 |
| exec 报 container not running | 容器崩了当然进不去 | 先 logs 查崩溃原因 |
| 命令打不全 | 没装补全 | bash-completion + completion bash |

## 进阶篇：create vs apply / 输出格式 / label / dry-run

### kubectl create/apply 与输出格式

| 写法 | 区别 | 场景 |
| --- | --- | --- |
| create -f | 不存在才建，存在就报错 | 一次性创建 |
| apply -f | 声明式：有则更新无则创建（推荐） | 配置进 Git 反复 apply |
| -o yaml / -o json | 导出资源完整定义 | 备份现网资源：get deploy -o yaml > bak.yaml |
| -o wide / -o name | 宽列 / 只输出名字（脚本友好） | 写自动化脚本 |

```bash
kubectl get deploy web -o yaml > web-bak.yaml    # 把现网配置导出来做备份/模板
kubectl run test --image=nginx --dry-run=client -o yaml > pod.yaml
# dry-run 假跑一遍并导出 YAML —— 不会写清单时先这样生成再改，效率翻倍
```

### label 与资源选择（一切按标签）

```bash
kubectl get pods --show-labels            # 看标签
kubectl label pod web-abc env=prod --overwrite   # 打/改标签
kubectl get pods -l env=prod              # 按标签过滤
kubectl get pods -l 'env in (prod,test)'  # 集合选择器
# Service/Deployment 靠 selector 找 Pod——标签是 K8s 的“通讯录”
```

## 七、原理篇：kubectl 与 apiserver 的交互（请求是怎么发出去的）

kubectl 只是一个 HTTPS 客户端，它把命令翻译成 REST 请求发给 apiserver。凭证从哪来？~/.kube/config 文件（即 kubeconfig）：

```bash
# kubeconfig 三要素（读懂它 = 懂 kubectl 怎么连集群）
cat ~/.kube/config
clusters:        # 连哪个集群（地址 + CA 证书）
users:           # 用什么身份（客户端证书或 token）
contexts:        # 把“集群+身份+默认ns”组合成场景，current-context 指当前用哪个

# 多集群切换实战（以后你一定会遇到）：
kubectl config get-contexts                 # 列出所有场景
kubectl config use-context prod-cluster     # 切到生产集群
kubectl config set-context --current --namespace=dev   # 只改默认ns
```

| kubeconfig 段 | 内容 | 类比 |
| --- | --- | --- |
| clusters | apiserver 地址 + CA 根证书 | 去哪个小区 |
| users | 客户端证书 / token 凭证 | 用什么钥匙 |
| contexts | cluster + user + 默认 namespace | 完整出行方案 |
| current-context | 当前生效的场景 | 现在用哪套方案 |

- 调试利器：kubectl get pods -v=8 可看到真实 HTTP 请求与响应头——排查认证/权限问题时把日志级别开到 6~8，一眼看清“卡在哪一步”。

## 八、辨析篇：命令式 vs 声明式对照演练（同一个部署两种做法）

| 任务 | 命令式（快但不留档） | 声明式（留档可复现） |
| --- | --- | --- |
| 部署 nginx | kubectl create deployment web --image=nginx | 写 deploy.yaml 再 apply |
| 暴露服务 | kubectl expose deployment web --port=80 | 写 svc.yaml 再 apply |
| 扩副本 | kubectl scale deployment web --replicas=5 | 改 YAML replicas 再 apply |
| 改镜像 | kubectl set image ... | 改 YAML image 再 apply |
| 删资源 | kubectl delete deploy web | kubectl delete -f deploy.yaml |

- 使用建议：临时调试/学习实验用命令式快进快出；生产变更一律声明式（YAML 进 Git）。命令式的每个动作都可翻译成 YAML——kubectl create deployment --dry-run=client -o yaml 就是这个翻译器。

## 九、语法篇：YAML 细节逐例（踩坑高发区）

YAML 本身只有几条规则，但“规则少、错法多”。下面四个例子覆盖 90% 的新手翻车现场，照着敲一遍胜过看十遍：

```bash
# 例1：缩进只许空格（2格起步），Tab 一旦出现必报错
spec:                    # 顶格
  containers:            # 缩进2格（属于 spec）
  - name: nginx          # 列表项与上一级对齐也常见（- 是缩进标记）

# 例2：一个文件多个资源，用 --- 分隔
kind: Deployment
---
kind: Service
# apply -f 一次全建，CI/CD 场景的标准姿势

# 例3：冒号后必须有空格；值带冒号/特殊符号要加引号
image: "nginx:1.29"     # 不加引号易被误解析
message: "hello: world"

# 例4：锚点与引用——一段配置复用多处（大清单减重复）
resources: &res
  limits: { cpu: "500m", memory: 512Mi }
containers:
- name: app
  resources: *res        # 引用上面定义的整段
```

| YAML 易错点 | 症状 | 预防 |
| --- | --- | --- |
| 用了 Tab 缩进 | 报 found character that cannot start any token | 编辑器设置 Tab=4空格/粘贴后检查 |
| 冒号后没空格 | 字段解析失败 validation error | 统一 key: value 带空格 |
| 列表缩进不齐 | 报 unexpected indentation | 对齐参照上下级 |
| 数字/布尔被当字符串 | replicas: "3" 报类型错 | 数值与 true/false 不加引号 |

## 十、结构篇：五段式逐字段深挖（每段都有讲究）

| 字段 | 必填? | 要点 |
| --- | --- | --- |
| apiVersion | 是 | 由资源类型决定：核心组 v1；分组资源 组名/版本（apps/v1、batch/v1） |
| kind | 是 | 资源类型（Pod/Deployment/Service...），大小写敏感 |
| metadata.name | 是 | 集群内唯一标识（同类型同 ns 内唯一），改不了要删了重建 |
| metadata.namespace | 否 | 不写默认 default；ns 是隔离边界 |
| metadata.labels | 强烈建议 | 自由的键值对，一切选择器的基础 |
| metadata.annotations | 否 | 备注性键值对（工具写入配置、说明信息），不用于选择 |
| spec | 是 | 你声明的期望状态——用户只负责这一段 |
| status | 禁写 | 系统填的实际状态，手写会被忽略（只读） |

- 忘字段了怎么办：kubectl explain deployment.spec.template.spec.containers——层级参数点开即可，比翻文档快；explain pod.spec.containers.resources 更是配额速查手册。

## 十一、输出篇：-o 输出字典（脚本化的钥匙）

| 输出格式 | 给什么 | 典型用途 |
| --- | --- | --- |
| -o wide | 多列信息（IP/节点/镜像） | 人工快速查看 |
| -o yaml / json | 资源完整定义 | 备份现网配置、做模板 |
| -o name | 仅资源名（deployment.apps/web） | 管道传给下一条命令 |
| -o jsonpath=... | 按路径取字段 | 脚本里精确提取（如取 Pod IP） |
| -o custom-columns=... | 自定义表头与列 | 做个性化报表 |

```bash
# jsonpath 实例（面试/脚本常用三条）：
kubectl get pods -o jsonpath='{.items[*].metadata.name}'      # 所有 Pod 名
kubectl get pods -o jsonpath='{.items[*].status.podIP}'        # 所有 Pod IP
kubectl get nodes -o jsonpath='{.items[0].status.addresses[0].address}'

# custom-columns 实例：
kubectl get pods -o custom-columns=NAME:.metadata.name,IP:.status.podIP,NODE:.spec.nodeName
```

## 十二、效率篇：dry-run 生成 + 三板斧分工 + 插件

### 不会写 YAML？让 K8s 替你写

```bash
# 生成 Deployment 清单（不真跑）
kubectl create deployment web --image=nginx --replicas=3 \
  --dry-run=client -o yaml > deploy.yaml
# 生成 Service 清单
kubectl expose deployment web --port=80 --type=NodePort \
  --dry-run=client -o yaml > svc.yaml
# 生成 Pod 清单
kubectl run nginx --image=nginx --dry-run=client -o yaml > pod.yaml
# --dry-run=client 只在本地校验不发请求；server 则发到 apiserver 验证
```

### get / describe / explain 三板斧分工

| 命令 | 回答什么问题 | 什么时候用 |
| --- | --- | --- |
| kubectl get | 有什么、什么状态（列表概览） | 先看全局，快速扫状态列 |
| kubectl describe | 这个资源发生了什么（详情+Events） | 状态不对时看事件时间线 |
| kubectl explain | 这个字段什么意思（字段说明书） | 写 YAML 查字段结构 |
| kubectl logs | 容器里打印了什么 | 应用层错误看日志 |

### 自动补全与 krew 插件管理器

```bash
# 补全三件套（必装，效率翻倍）
dnf install -y bash-completion
echo 'source <(kubectl completion bash)' >> ~/.bashrc
echo 'alias k=kubectl' >> ~/.bashrc && echo 'complete -o default -F __start_kubectl k' >> ~/.bashrc
source ~/.bashrc      # 之后 k get<TAB>、deploy<TAB> 全自动

# krew：kubectl 的“应用商店”（了解即可）
#   kubectl krew install tree   → kubectl tree deploy/web 看资源血缘
#   kubectl krew install neat   → kubectl neat -f pod.yaml 清理冗余字段
```

## 十三、规范篇：label 打标体系（企业怎么管资源）

| 推荐标签键 | 示例值 | 作用 |
| --- | --- | --- |
| app / app.kubernetes.io/name | web、api | 标识应用本体 |
| env | dev / test / prod | 环境区分（最常用过滤） |
| version | v1.2.0 | 灰度发布对照 |
| team / owner | backend | 问题找人（排障直呼其名） |
| app.kubernetes.io/managed-by | helm / kubectl | 标明管理工具来源 |

```bash
# 打标与改标（--overwrite 才能覆盖已有值）
kubectl label pod web-abc env=prod --overwrite
kubectl label pod web-abc team-        # 减号=删除标签

# 选择器速查（过滤的艺术）：
kubectl get pods -l env=prod                    # 等值
kubectl get pods -l 'env in (prod,test)'        # 集合
kubectl get pods -l 'env!=dev'                  # 不等于
kubectl get pods -l env=prod --show-labels      # 顺带看全部标签
```

- annotate 与 label 的区别：label 用于选择器（会被 K8s 逻辑消费）；annotate 是纯备注（如滚动更新的 kubernetes.io/change-cause 记录本次改了什么，rollout history 会显示）。

- 查现网 YAML 而不落盘：kubectl get deploy web -o yaml | less —— 大文件先管道 less 翻阅，确认后再重定向保存，避免覆盖手上的模板。

- 写 YAML 的心法：先想资源“叫什么、归谁管（selector）、要什么状态（spec）”三件事，再动手——90% 的 YAML 错误都出在 selector 与 labels 对不上、缩进层级想错这两处。

- kubectl delete -f 与 apply -f 配套用：YAML 文件就是资源的“户口本”，建改删都凭文件走，删了文件里有的、留着文件里没有的——环境永远能从 Git 复原。

## 工具篇：写 YAML 的趁手兵器（编辑器与校验）

| 工具 | 用途 | 推荐指数 |
| --- | --- | --- |
| VS Code + Kubernetes/YAML 插件 | 字段补全、缩进提示、schema 校验 | 人人必装 |
| vim + yaml 插件（服务器上） | 快速小改现网清单 | 运维必备 |
| yamllint | 命令行查缩进/格式问题 | CI 里挂一道保险 |
| kubectl neat（krew） | 清理导出 YAML 的冗余字段 | 做模板时好用 |
| yq | 命令行改 YAML（类 jq） | 脚本批量改配置 |

```bash
# 编辑器建议两件事（一劳永逸）：
#   ① Tab 键自动转空格；② 保存即跑 YAML schema 校验

# yamllint 快速上手：
pip3 install yamllint
yamllint deploy.yaml        # 指出哪行缩进/格式有问题

# yq 改字段（脚本神器）：
yq -i '.spec.replicas = 5' deploy.yaml
kubectl apply -f deploy.yaml
```

- 工具链不能替代理解：插件补全帮你少打字，但五段式结构和 selector 匹配逻辑必须刻在脑子里——面试会问，故障时更需要。

## 附录A：Namespace 配额与默认值（团队共用集群的规矩）

```bash
# ResourceQuota：给 ns 立总量天花板（防止一个组吃光集群）
apiVersion: v1
kind: ResourceQuota
metadata: { name: dev-quota, namespace: dev }
spec:
  hard:
    requests.cpu: "4"          # 组内 Pod 的 requests 总和上限
    requests.memory: 8Gi
    limits.cpu: "8"
    limits.memory: 16Gi
    pods: "20"                 # 最多 20 个 Pod

# LimitRange：给 ns 内没写 requests/limits 的 Pod 自动补默认值
kind: LimitRange
spec:
  limits:
  - type: Container
    default: { cpu: 500m, memory: 512Mi }        # 默认 limits
    defaultRequest: { cpu: 100m, memory: 128Mi } # 默认 requests
```

- 联合效果：配额管“总共能用多少”，LimitRange 管“单个 Pod 至少声明多少”——两者配套，团队共用集群才不会互相挤爆。

## 附录B：kubectl 报错速查字典（10 条最常见的）

| 报错 | 含义 | 第一动作 |
| --- | --- | --- |
| connection refused :8080 | 没 kubeconfig 凭证 | 拷贝 admin.conf 到 ~/.kube/config |
| You must be logged in ... 401 | 认证失败 | 换有效证书/token |
| ... is forbidden 403 | 有身份没权限（RBAC） | 查 RoleBinding |
| no such host | 地址写错/DNS 不通 | 核对 kubeconfig 的 server |
| Unable to connect to server: x509 | 证书问题 | 续期或同步时间 |
| the server could not find the requested resource | apiVersion 写错 | kubectl api-resources 核对 |
| error validating data | 字段/类型/缩进错 | explain 查字段；查 Tab |
| object is being deleted | 资源删除卡住 | 看 finalizer，必要时 patch 移除 |
| forbidden: namespace quota exceeded | 超出 ns 配额 | 删无用资源或申请扩配额 |
| error: unable to recognize file | 文件编码/BOM 问题 | 另存为 UTF-8 无 BOM |

## 附录C：本课动手任务单（五个任务连着做一遍）

```bash
# 任务1：dry-run 生成 → apply → 验证（体会声明式闭环）
kubectl create deploy web --image=nginx --replicas=2 --dry-run=client -o yaml > web.yaml
kubectl apply -f web.yaml && kubectl get pods -w

# 任务2：改 YAML 副本数到 4，再 apply，观察只多了 2 个 Pod 的变化
kubectl apply -f web.yaml && kubectl get deploy web

# 任务3：三板斧各打一遍
kubectl get deploy web -o wide
kubectl describe deploy web | tail -8      # 看最近 Events
kubectl explain deploy.spec.replicas

# 任务4：jsonpath 提取演练
kubectl get pods -o custom-columns=NAME:.metadata.name,IP:.status.podIP,NODE:.spec.nodeName

# 任务5：标签体系演练
kubectl label deploy web env=lab team=jfedu --overwrite
kubectl get deploy -l env=lab --show-labels
```

| 任务 | 练到什么 | 验收标准 |
| --- | --- | --- |
| dry-run 生成+apply | 声明式工作流 | Pod 全 Running |
| 改副本再 apply | YAML 即真相 | 副本数与文件一致 |
| 三板斧 | get/describe/explain 分工 | 能说清三者区别 |
| jsonpath 提取 | 脚本化取字段 | 输出带 IP 与 NODE 列 |
| 标签体系 | 打标与过滤 | -l 过滤结果正确 |

- 任务单的意义：kubectl 是肌肉记忆型技能——五个任务连做三遍，速度自然出来；只看不敲，考完就忘。

## 十五、面试篇：kubectl 与 YAML 12 问

| 面试题 | 参考答案要点 |
| --- | --- |
| kubectl 与 apiserver 怎么通信？ | HTTPS REST；凭证在 kubeconfig（clusters/users/contexts） |
| create 与 apply 区别？ | create 只创建（存在报错）；apply 声明式建+改，适合反复执行 |
| YAML 五段式？ | apiVersion/kind/metadata/spec/status；status 系统填只读 |
| selector 与 template.labels 关系？ | 必须一致；不一致控制器找不到/不接管 Pod |
| Tab 缩进会怎样？ | YAML 报错；只能用空格 |
| 一个文件多个资源？ | --- 分隔，apply 一次全建 |
| -o yaml 有什么用？ | 导出资源完整定义，用于备份与模板 |
| jsonpath 取 Pod IP？ | kubectl get pods -o jsonpath='{.items[*].status.podIP}' |
| describe 里最值钱的部分？ | Events——资源一生的事件时间线，排错第一现场 |
| dry-run 的两种模式？ | client 本地校验；server 发到 apiserver 走完整校验 |
| label 与 annotate 区别？ | label 可被 selector 选择消费；annotate 仅备注不参与选择 |
| namespace 作用与切换？ | 资源隔离分组；config set-context --current --namespace=xx |
| 多集群怎么管理？ | kubeconfig 存多份 context，kubectl config use-context 切换；或 KUBECONFIG 环境变量合并 |
| kubectl 报 403 排查思路？ | 身份对但权限缺：看 Role/RoleBinding 绑定与 ns 范围，-v=8 看被拒的具体请求 |

## 十五、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 命令五连 | get/describe/logs/exec/apply |
| YAML 五段 | apiVersion/kind/metadata/spec/status |
| 排错三板斧 | get 状态 → describe Events → logs |
| NS | -n 指定，资源按 ns 隔离 |
| kubeconfig | clusters+users+contexts，use-context 切集群 |
| dry-run | 不会写 YAML 就先生成再改，client/server 两种模式 |
| -o 字典 | wide 看 / yaml 存 / name 管道 / jsonpath 抠字段 |
| 打标体系 | app/env/version/team 四件套，selector 一切的基础 |
| explain | 字段说明书：kubectl explain pod.spec 逐级点开 |

口诀：get 看单 describe 详，logs exec 查现场；YAML 五段记心上，selector 标签要对上；Pending 看 Events，CrashLoop 先看 log。kubeconfig 三段定乾坤，dry-run 生成效率高；jsonpath 抠字段，label 打标走天下。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
