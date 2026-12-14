---
title: "扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！"
author: "民工哥技术之路"
date: 2023-09-14
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543851&idx=1&sn=e2a87247a301536583b0ab7eac538810&chksm=e9184937de6fc021289bcdb0af9f0b92ee1512267c9add2f3b3db0261c2c9a6eee94bddcbd90#rd
tags: [wechat]
---
对于程序员（广义的）来说，追求一款好用、实用的可视化管理工具是必须的，因为，它不仅能大大方便你的操作，还能很大程度上提升工作效率。所以，今天，就给大家分享一下这几款 K8S 可视化管理工具。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_001.png)废话不多说，直接开干。

## KubeSphere

KubeSphere 愿景是打造一个以 Kubernetes 为内核的 云原生分布式操作系统，它的架构可以非常方便地使第三方应用与云原生生态组件进行即插即用（plug-and-play）的集成，支持云原生应用在多云与多集群的统一分发和运维管理。KubeSphere 也是一个多租户容器平台，提供全栈的 IT 自动化运维的能力，简化企业的 DevOps 工作流。KubeSphere 提供了运维友好的向导式操作界面，帮助企业快速构建一个强大和功能丰富的容器云平台。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_002.png)

- 官方: https://kubesphere.io/

运行以下命令以在现有 Kubernetes 集群上安装 KubeSphere：

```
kubectl apply -f https://github.com/kubesphere/ks-installer/releases/download/v3.4.0/kubesphere-installer.yaml
   
kubectl apply -f https://github.com/kubesphere/ks-installer/releases/download/v3.4.0/cluster-configuration.yaml
```

## Rancher

Rancher是一个开源软件平台，使组织能够在生产中运行和管理Docker和Kubernetes。使用Rancher，组织不再需要使用一套独特的开源技术从头开始构建容器服务平台。Rancher提供了管理生产中的容器所需的整个软件堆栈。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_003.png)它解决了在任何基础架构上管理多个Kubernetes集群的运营和安全挑战，同时为DevOps团队提供了用于运行容器化工作负载的集成工具。

- 官网: https://rancher.com/

安装

```
docker run --privileged -d --restart=unless-stopped -p 80:80 -p 443:443 rancher/rancher
```

![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_004.png)

## Lens

Lens 是为那些每天使用 Kubernetes 的人设计的 IDE。它可以探索和导航 Kubernetes 集群，而无需学习 kubectl 命令，实时检查实时统计信息、事件和日志流。

它将所有集群、服务、工作负载、工具、自动化和相关资源整合在一起，以便于访问。Lens 与 Prometheus 集成，可视化并查看资源使用指标的趋势，包括 CPU、内存、网络和磁盘，以及总容量、实际使用情况、请求和限制。每个 k8s 资源都会自动生成详细的可视化信息。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_005.png)Lens 带有 Helm 图表管理，允许发现和快速部署数千个公开可用的 Helm 图表并管理自己的存储库。浏览已安装的 Helm 图表及其修订版，只需单击一下即可升级。

Lens 是适用于 MacOS、Windows 和 Linux 操作系统的独立应用程序。

- 官网: https://k8slens.dev/

## K9S

k9s 是一个基于 curses 的全屏终端 UI 管理工具，可以与 Kubernetes 集群进行交互，可以观察系统资源，在各种资源之间切换，检查清单、日志、监控事件并执行 Pod 等，从而确保桌面空间不至于被大量终端窗格所占据。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_006.png)k9s 会以特定时间间隔监控 Kubernetes 资源，默认为 2 秒，并允许查看自己集群中的内容。它可以一目了然地提供了运行中 Pod、日志和部署的可视化视图，以及对 Shell 的快速访问。

- 官网: https://k9scli.io/![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_007.png)更多关于K9S工具的介绍可参阅往期文章：[Kubernetes 集群管理工具 K9S](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=2&sn=202da04302a9c2d1e14d709f3a833b06&chksm=e918ce9dde6f478b9b83c31898277473b747c6719bbbf81ad95350695201e619e4eb4379ead7&token=721573521&lang=zh_CN&scene=21#wechat_redirect)

## Shipyard

Shipyard 是一个基于 Web 的 Docker 管理工具，支持多 host，可以把多个 Docker host 上的 containers 统一管理；可以查看 images，甚至 build images；并提供 RESTful API 等等。Shipyard 要管理和控制 Docker host 的话需要先修改 Docker host 上的默认配置使其支持远程管理。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_008.png)

- 官网: https://shipyard-project.io/

## Kubernetic

Kubernetic 是一个强大的 kubernetes IDE,可以实时查看kubernetes集群状态,Pod实时日志，集群故障等，可以更方便快捷地使用你的集群，从根本上提高工作效率和业务迭代速度。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_009.png)

- 官网: https://kubernetic.com/![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_010.png)

## Grafana

一款监控和可视化工具，Grafana也可以与K8S集成，提供对集群的可视化展示。通过Grafana的仪表盘功能，你可以创建和定制自己的K8S集群监控视图。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_011.png)

- 官网: https://grafana.com/![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_012.png)![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_013.png)

## Kuboard

Kuboard 是一款专为 Kubernetes 设计的免费管理界面，兼容 Kubernetes 版本 1.13 及以上。Kuboard 每周发布一个 beta 版本，最长每月发布一个正式版本，经过两年的不断迭代和优化，已经具备多集群管理、权限管理、监控套件、日志套件等丰富的功能，并且有 1000+ 的企业将 Kuboard 应用于其生产环境。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_014.png)Kuboard 自 2019年8月发布第一个版本以来，得到了众多用户的认可，目前已经获得了 10000+ GitHub Star。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_015.png)![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_016.png)

- 官网: https://github.com/eip-work/kuboard-press

## Kubevious

Kubevious (https://github.com/kubevious/kubevious) 是一个开源的 Kubernetes Dashboard，但是和我们主流的 Dashboard 却不太一样，可以说非常有特色，他将应用程序相关的所有配置都集中在一起，这可以大大节省操作人员的时间，其实这都不是最主要的，主要的是他具有一个 TimeMachine（时光机）功能，允许我们回到之前的时间去查看应用的错误信息。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_017.png)

- 官网: https://kubevious.io/

## Octant

官方解释：A web-based, highly extensible platform for developers to better understand the complexity of Kubernetes clusters.基于Web的高度可扩展平台，供开发人员更好地了解Kubernetes集群的复杂性。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_018.png)作为一款开源的K8S可视化工具，Octant提供了简洁而功能丰富的用户界面，支持自定义插件和扩展，助你更好地查看和管理K8S集群。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_019.png)

- 官网: https://octant.dev/

## Kontena Lens

Kontena Lens是Kubernetes的智能仪表板。作为控制Kubernetes唯一需要的管理系统。它可免费用于Mac OS，Windows和Linux操作系统。应用程序启动后，将在界面中看到所有相关集群的列表。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_020.png)对于确实需要每天处理Kubernetes的用户来说，它是功能最强大的IDE。可以确保正确设置和配置集群，并且可以更轻松、更快速地使用集群，并从根本上提高生产率和业务速度。

Kontena Lens IDE主要功能包括可以一次管理多个集群，实时可视化集群状态，提供内置终端;安装非常简单，因为它是独立的应用程序;支持Kubernetes RBAC。经过测试可处理集群中近25000个Pod。

## Loodse Kubermatic

Kubermatic能够为其提供统一的管理界面，用于跨AWS、微软Azure、谷歌云等云平台和本地基础架构管理Kubernetes集群。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_021.png)Kubermatic几分钟即可帮助企业建立基础架构。安装后，管理员可以开始使用它根据应用程序需求来扩大或缩小集群，创建新集群并实施数据保护配置。该平台具有高可用性模式，该模式允许Kubernetes环境自动从中断中恢复。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_022.png)

- 官网: https://www.kubermatic.com/

## Portainer

Portainer 是一个轻量级的管理界面，可以让您轻松地管理不同的 Docker 环境（Docker 主机或 Swarm 集群）。Portainer 提供状态显示面板、应用模板快速部署、容器镜像网络数据卷的基本操作、事件日志显示、容器控制台操作、Swarm 集群和服务等集中管理和操作、登录用户管理和控制等功能。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_023.png)功能十分全面，基本能满足中小型单位对容器管理的全部需求。

- Portainer: https://www.portainer.io/![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_024.png)

## Weave Scope

Weave Scope 用于监控、可视化和管理 Docker 以及 Kubernetes。

Scope 提供了至上而下的集群基础设施和应用的完整视图，用户可以轻松对分布式的容器化应用进行实时监控和问题诊断,以确保容器应用程序的稳定性和性能，通过查看容器上下文的度量/标记，以及原数据，在容器内部的进程之间可以轻松的确定运行服务消耗最多CPU/内存资源的容器，![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_025.png)

- 官网: https://www.weave.works/oss/scope/

Weave Scope 这个项目会自动生成容器之间的关系图，方便理解容器之间的关系，也方便监控容器化和微服务化的应用。![](059-扔掉 K8S Dashboard，来试试这几款吊炸天的可视化管理工具，吹爆！/img_026.png)
