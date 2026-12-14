---
title: "浅谈 Kubernetes 在生产环境中架构"
author: "民工哥技术之路"
date: 2019-07-26
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489834&idx=3&sn=d9f85332d775bf8fa3b4992cf6c290a6&chksm=e91b7c36de6cf520f75fbd6f730126f5031c56b7ddd2e8c6e15b25dafc1d804cc7a524adfdb1#rd
tags: [wechat]
---
每天**10点**为你分享不一样的干货

**注意：**本文，只是笔者针对Kubernetes生产环境运行的一些关于架构设计和实现方案的总结，内容很粗糙，同时也会不断完善。

作者：徐超

原文：https://xuchao918.github.io/

首先，我们来梳理下Kubernetes生产架构，其设计适用于绝大多数环境。如下图所示

在该架构中，我们可以将其分为四层，如下：

- Client层：即Kubernetes集群外部用户、客户端等；
- 服务访问层：即由Traefik ingress实现服务发现、负载均衡和路由规则定义等；
- 业务应用层：即基于Kubernetes平台构建和运行企业业务应用，如CI/CD持续集成、微服务项目、监控告警和日志管理、私有镜像仓库等服务；
- 基础设施层：即由Kubernetes容器管理平台和Ceph数据持久化存储等系统组成的基础设施服务。

下面，我们分别来谈谈各层的具体实现方案。

**Kubernetes平台**

- 部署管理：Kubernetes平台除了直接使用公有云如阿里云、AWS等云服务提供商的K8s服务外，我们还可以自己部署和管理等，如使用Kubespray工具。
- 网络通信：在容器和容器之间、容器和主机网络方面，可以使用Calico或Flannel等方案。
- HA高可用：Kubernetes节点分为Master和Node两种类型节点，前者负责运行集群相关的控制管理服务，而后者负责运行Pod容器。在多Node节点模式下，由于Kubernetes Pod具有天然的容灾冗余HA高可用实现，因此，我们并不需要关心Node节点的HA高可用，而只需关心Master节点的HA即可，Master节点的HA高可用，通过多Master节点+HAProxy方案实现即可。从Kubernetes 1.12版本起，kube-proxy服务默认使用ipvs实现，取消了之前的iptables。这有助于提升K8s大规模集群环境下的性能和稳定性。
- Docker和操作系统优化：在生产环境中，Docker和操作系统版本应当使用较新的release版本。并且，主机操作系统应当做一定程度的优化配置，如关闭swap内存交换分区，预留一定的CPU核数和内存资源给宿主机使用等。

**Ceph/NFS数据存储**

Kubernetes平台的数据持久化存储，可以使用Ceph、NFS等存储方案。其中，Ceph适用于有其技术背景或大容量存储需求的公司；而NFS适用于存储容量需求相对较小，无专业存储技术背景的公司。

### **业务应用层**

- 镜像管理：使用Harbor私有镜像仓库服务；
- 日志管理：使用Elasticsearch、Filebeat 和 Kibana技术栈；
- 监控告警管理：使用Cadvisor、Prometheus和Grafana技术栈；
- 微服务架构：使用Service Mesh服务网格中的Istio方案；
- Devops：使用Gitlab、Jenkins等持续集成工具；
- 单体应用：无状态类服务使用deployment，有状态类服务则使用Statefulset，如果关联的服务较多且复杂则使用Helm。
- 规划好Namespace：应当做到每个namespace专属用于某类型的应用，如monitor namespace统一管理诸如监控告警和日志管理方面的pod、service、pvc、ingress等资源。这样，可以较为方便的管理和区分K8s上的各种应用。

### **服务访问层**

外部客户端访问K8s集群内的服务、负载均衡和路由规则定义使用Traefik Ingress实现。此外，应当实现Ingress服务HA高可用，可以想象在K8s集群中，大量的出入口流量都进过Ingress，其负载是非常大的，其重要程度不言而喻，因此实现HA就非常重要。ingress controller节点（无论是基于nginx还是traefik实现）应当至少为2个节点，并在这些节点上，部署Keepalived和HAproxy共同维护一个VIP地址，将其提供给ingress使用。

架构如下图所示

![](023-浅谈 Kubernetes 在生产环境中架构/img_003.png)

在该架构中，Ingress节点一般使用独立的服务器，即只做将集群外部流量接入到集群内部。除了使用external Ip来暴露ingress的Service到集群外部，还可以使用hostNetwork，如果是公有云，还可以使用LoadBalance。这样Ingress Controller将监听节点的80和443端口，通过热备的形式部署多个ingress节点，并在每个节点上部署Keepalived，多个节点共同维护一个VIP，实现Ingress服务的高可用。

如上图所示，部署两个ingress节点172.16.10.11和172.16.10.12。公网ip映射或转发到内网的VIP地址172.16.10.10上（如果VIP本身是公网IP则可以不用转发）。ingress controller的副本数replicaCount为2，将被调度到node1和node2这两个节点上。同时，使用pod反亲和性禁止ingress pod调度在同一个节点上。

▲

END

关注**民工哥技术之路**微信公众号，在后台回复关键字：**1024 或 2048**，可以获取一份最新整理的技术干货。

[![](023-浅谈 Kubernetes 在生产环境中架构/img_004.png)](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489174&idx=1&sn=48de6de3d9f2814c5fdd6910ad311ae3&chksm=e91b738ade6cfa9c8f381ab16539cec178e3d21af3ac1a078f1a5745888c12f9634f9406f0a0&scene=21#wechat_redirect)

**- MORE | 往期精彩文章 -**

- [慌的一批！新手妹子一个命令把公司服务器数据删没了...](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489813&idx=1&sn=426b74588ad7b019dc9c8f86b1ff7d6d&chksm=e91b7c09de6cf51ff5c7c7c379af3f5c9d04365629d461205fc89b1feedb8d3ec7f61c592802&scene=21#wechat_redirect)
- [推荐 2 款超牛逼、炫酷、实用的Docker管理工具！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489798&idx=1&sn=7996426d140655dbf5f791a5c2cc7e88&chksm=e91b7c1ade6cf50cfda7fc4ffd5d00fe469b315949bd488ede822d562af2eed7ad0931462f6f&scene=21#wechat_redirect)
- [玩转 Tomcat 配置必备的 10 个小技巧！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489819&idx=2&sn=6031b9570fb98c4c73059f218b6ef4a1&chksm=e91b7c07de6cf511a78b0e3ff67770c71cc2db4579a50c1a2d7bacff345bb34a6d4bfe53ac82&scene=21#wechat_redirect)
- [大数据(生于2006，卒于2019)已死！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489794&idx=1&sn=acf1a0f7a3b42a7b098235b1457f9994&chksm=e91b7c1ede6cf5081155822f9765f23dbb16772e0e252ceb1ea4c1b014d09a5b600d65d22da7&scene=21#wechat_redirect)
- [小米通报内部贪腐，两员工已开除并被公安机关拘捕！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489790&idx=1&sn=319c2fa8c61395226a5dbfd20a80ba8a&chksm=e91b7de2de6cf4f4a0734590f14d2ed38dad782703542e65c5e807b37448e368a365b1d74faa&scene=21#wechat_redirect)
- [关不掉，新版微信这功能引用户怨声载道.](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489774&idx=1&sn=3e0cbcf6db945af1d338963527ee40c8&chksm=e91b7df2de6cf4e473a56104a184e447733387c0ad95d35724b19239d88877db2812886b1a99&scene=21#wechat_redirect)
