---
title: "Kubernetes v1.35 Timbernetes（世界树） 来了！垂直扩容、KYAML 优化、废弃 cgroup v1 和 ipvs，更稳定、更安全、更易运维"
author: "民工哥技术之路"
date: 2025-12-29
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247574799&idx=1&sn=bd9060750ae8ec4415410924d5fe66be&chksm=e919c013de6e4905c333b284f1ebf107aa45bca02f7bf6714d3d9afc2805377d22febcba8d7f#rd
tags: [wechat]
---
Kubernetes v1.35: Timbernetes (The World Tree Release) 来了！

Kubernetes v1.35（Timbernetes）是一个在稳定性、安全性和运维效率上实现全方位升级的重要版本，尤其适合大规模生产环境及AI/ML、混合云等复杂场景，但需关注废弃功能迁移要求。

## 核心优势

解决生产级痛点，提升资源利用率！

#### 无中断资源调整（Pod资源原地更新GA）

允许动态调整Pod的CPU/内存资源，无需重启容器，解决有状态应用和批处理任务的扩缩容中断问题。

提升资源利用率，简化开发流程，尤其适合AI训练、大数据分析等高密度计算场景。

#### 原生Pod证书与工作负载身份（Beta）

kubelet自动生成密钥、请求证书并轮换，无需依赖外部控制器（如cert-manager）。

简化服务网格和零信任架构部署，降低安全通信成本。

#### 智能流量分发（PreferSameNode/PreferSameZone）

Service新增节点级路由偏好，优先调度本地端点，同区路由更名为`PreferSameZone`，层级区分更清晰。

减少跨节点/跨区域流量，降低延迟，提升边缘计算和区域化部署效率。

#### 动态资源分配（DRA稳定版）

支持GPU/FPGA等硬件资源的灵活划分和复用，例如将单块GPU动态分配为多个逻辑设备。

硬件资源利用率提升30%-50%，降低TCO，适配AI训练、HPC等场景。

## 安全加固

减少攻击面，强化权限控制！

#### 废弃cgroup v1，强制cgroup v2

旧Linux发行版节点需升级，否则kubelet无法启动。

统一控制组层级，提升资源隔离能力，为现代特性（如NUMA优化）奠定基础。

#### 废弃kube-proxy ipvs模式，推荐nftables

简化代码库，减少技术债务，支持新网络功能。提升负载均衡性能，降低维护成本。

#### 受限模拟（Constrained Impersonation，Alpha）

细化RBAC权限，支持“模拟身份仅执行特定操作”（如查看日志而非全量管理）。符合最小权限原则，减少安全风险。

## 运维效率

自动化与可观测性升级！

#### Job API托管机制（GA）

允许外部控制器（如MultiKueue）同步Job状态，实现多集群调度的清晰委托。简化跨集群任务管理，提升大规模批处理效率。

#### 组件可观测性升级

`/flagz`与`/statusz`端点支持JSON格式输出，方便自动化监控与合规审计。减少日志解析成本，提升故障排查效率。

#### kubelet重启稳定性优化

修复容器状态重置问题，重启后健康Pod保持`Ready`状态。避免流量中断，提升服务可用性。

## 废弃与迁移：需提前规划

#### Ingress NGINX退役

2026年3月后停止维护。建议迁移至Gateway API，需提前测试兼容性。

详细可参考：

#### containerd 1.x支持终结

v1.35是最后支持版本，后续需升级至2.0+。通过`kubelet_cri_losing_support`指标检测集群，制定升级计划。

#### Windows Server 2022支持终止

迁移至Windows Server 2025或Linux容器。

![](085-Kubernetes v1.35 Timbernetes（世界树） 来了！垂直扩容、KYAML 优化、废弃 cgroup/img_002.jpeg)

## 适用场景与推荐

#### 推荐场景

- 大规模生产环境（需高可用、强安全、自动化运维）。
- AI/ML训练（动态资源分配、无中断扩缩容）。
- 混合云/多集群部署（Job托管、跨云资源池化）。
- 边缘计算（节点级流量分发、资源隔离）。

#### 谨慎场景

- 依赖旧版组件（如cgroup v1、ipvs、containerd 1.x）的集群需提前迁移。
- 对稳定性要求极高的生产环境，建议先在测试集群验证Alpha功能（如Gang调度）。

## 结语

Kubernetes v1.35 以「生产级稳定性」与「资源效率革命」为核心，通过无中断资源调整、原生工作负载身份、动态硬件分配等特性，为大规模云原生部署提供了更精细的调度能力与更强的安全基线。

![](085-Kubernetes v1.35 Timbernetes（世界树） 来了！垂直扩容、KYAML 优化、废弃 cgroup/img_003.other)

同时，废弃旧版组件（如 cgroup v1、ipvs）的强制升级，虽需用户提前规划迁移路径，但长远看将显著降低运维复杂度。

无论是 AI 训练、边缘计算还是混合云场景，v1.35 都为 Kubernetes 的下一个十年奠定了坚实基础——更高效、更安全、更易运维。
