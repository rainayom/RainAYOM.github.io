---
title: "Kubernetes v1.33 版本要来了！新特性一览"
author: "民工哥技术之路"
date: 2025-04-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247569256&idx=1&sn=08fd8f741f8eb655df8ca141c2493db4&chksm=e919aa74de6e2362c41655ce0439e6c5d4bac0c7f3a9bc00e92d476720d43d6b9ed3cc72eec8#rd
tags: [wechat]
---
Kubernetes v1.33 作为最新版本，引入了多项重要特性和改进，旨在提升集群的安全性、可扩展性和运维效率。

## 安全增强

**用户命名空间（User Namespaces）默认启用**

自 v1.25 Alpha、v1.30 Beta 阶段后，v1.33 将此特性升级为稳定版。用户命名空间通过隔离 Pod 的用户和组 ID，显著减少容器逃逸攻击的风险，增强集群安全性。

**EndpointSlices API 取代 Endpoints API**

EndpointSlices 自 v1.21 稳定后，v1.33 将弃用 Endpoints API，以支持双栈网络等新特性，简化大规模端点管理。

## 可扩展性改进

**Pod 资源就地更新**

通过 KEP-1287，v1.33 支持动态调整 Pod 的 CPU 和内存资源，无需重启 Pod。此特性使无状态应用能够在运行时垂直扩展，提升资源利用率。

**DRA ResourceClaim 设备状态升级**

ResourceClaim 的 `devices` 字段从 Alpha 升级为 Beta，允许驱动程序报告设备状态（如网络接口的 MAC 地址、IP 地址），增强可观测性和故障排查能力。

## 运维优化

**结构化命名空间删除**

KEP-5080 引入结构化命名空间删除流程，确保资源删除顺序符合逻辑和安全依赖关系，避免因删除顺序不当导致的资源泄漏或安全漏洞。

**Kubectl 删除确认**

类似于 Linux 的 `rm -i`，v1.33 为 `kubectl delete` 命令添加交互式确认选项，防止误删重要资源。

## 性能与稳定性

**NFTables 模式达到 GA**

Kube-proxy 的 NFTables 模式从 Beta 升级为 GA，解决 iptables 模式在大型集群中的性能瓶颈，提升网络处理效率。

**Pod 就地更新（In-Place Pod Updates）**

KEP-1287 的 Beta 版本允许在不重启 Pod 的情况下更新容器资源，减少因资源调整导致的服务中断。

## 其他改进

**Windows Pod 网络支持撤回**

由于 Containerd 的未预期行为及替代方案的出现，v1.33 移除了对 Windows Pod 主机网络的支持。

**有序命名空间删除**

通过强制执行结构化删除顺序，确保在删除 Pod 之前先删除依赖资源（如 ConfigMap、Secret），避免安全漏洞或意外行为。

## 弃用与移除

**弃用 `status.nodeInfo.kubeProxyVersion` 字段**

该字段自 v1.31 起被弃用，v1.33 将完全移除，因其值不准确且默认禁用。

**移除 Windows Pod 的主机网络支持**

由于存在未预期的 containerd 行为，v1.33 将完全移除对 Windows Pod 主机网络的支持。

## 总结

Kubernetes v1.33 通过引入用户命名空间、EndpointSlices API 和结构化命名空间删除等特性，显著提升了集群的安全性和运维效率。同时，就地资源更新和 NFTables 模式的 GA 进一步增强了可扩展性和性能。这些改进使 Kubernetes 更适合大规模生产环境，为云原生应用提供了更强大的支持。
