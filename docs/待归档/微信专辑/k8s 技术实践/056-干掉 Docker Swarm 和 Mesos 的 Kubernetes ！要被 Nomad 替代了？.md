---
title: "干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？"
author: "民工哥技术之路"
date: 2022-10-12
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533619&idx=1&sn=d90efc4432622b25a3af964e483792a5&chksm=e918212fde6fa8394cf4908660a077aaab71c7b7fef9549d3b9b2ee4a94701d36d1b49dab1c8#rd
tags: [wechat]
---
根据目前的市场状况，大多数人都同意 Kubernetes（又名“K8s”）赢得了容器编排之战，战胜了 Docker Swarm 和 Mesos 等替代品。但在 K8s (2014) 的同一时间还有另一个编排项目，那就是 HashiCorp 的 Nomad。(2015)

Kubernetes 由 Google 孵化并得到持续的社区支持，实际上是容器编排的理想之选。然而，Kubernetes 并不是适用于所有用例的解决方案。正如许多开发人员提到新功能的复杂性一样，开发人员将疑虑和安全错误配置视为实施的潜在障碍。并不是说这些问题无法克服，但大多数用户承认 `Kubernetes` 固有的复杂性使得平台的`入门`和`安全`变得相当混乱。

## Nomad 到底是什么？

Nomad 是Hashicorp的一个编排工具，允许用户部署和管理不同类型的应用程序，例如：

- 支持容器
- 支持传统的应用程序栈。
- 支持微服务应用程序。
- 支持批量应用。

从上面看，Nomad 看起来像这样![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_002.png)

使 Nomad 有用的是一组丰富的 API：

- 帮助我们自动化部署、应用程序扩展和升级。
- 使开发人员能够直接管理部署。
- 自动管理故障。

隐藏节点管理等复杂细节，让用户只选择启动和运行应用程序所需的内容。如前所述，Docker 是受支持的，但是任何类型的应用程序都可以在需要的任何类型的操作系统上使用（Linux、Windows、BSD 和 OSX 都支持）。可以创建集群，添加来自不同数据中心和不同区域的节点。

最后，Nomad 是一个高度`可扩展`的工具，它`允许用户超越标准`扩展概念的限制。

## 为什么是 Nomad？

Nomad 和 Kubernetes 的主要区别在于 `Nomad` 更加`通用`和`轻量级`。Nomad 可以像一个简单的任务调度程序一样工作，也可以根据项目规范承担更重的编排角色。Nomad 是由 HashiCorp 生产的补充工具组成的套件的一部分：

- Terraform，用于快速基础设施开发
- Consul，用于自动服务网络
- Vault，Hashicorp 的 secrets 管理工具

## 比较

Kubernetes 是一个端到端的容器编排平台，它依赖于各种松散耦合组件的动态生态系统。

Nomad 在架构上要简单得多，但提供了与强大的协调器相同的功能。这两个平台有相同点，也有异同点，具体请往下看。

## 相同点

Kubernetes 和 Nomad 都是为容器编排和支持类似用例而构建的开源工具。因此，两者都具有许多共同特征：

![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_003.png)

## 差异点

尽管这两个平台都适用于容器编排，但 Nomad 和 Kubernetes 有一些根本区别：

![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_004.png)

## 优缺点

![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_005.png)

## 选择哪一个？

![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_006.png)

## 结论

Kubernetes 是一个独立的编排工具，具有许多内置服务，可提供运行基于容器的应用程序所需的所有功能。它有庞大及时响应的社区支持，提供丰富的工具包和大量开箱即用的解决方案。但是，手动设置很困难，并且仅针对容器化应用程序而设计。

相比之下，`Nomad 易于安装和操作`，因为它只专注于集群管理。它还支持各种类型的工作负载，但它提供的功能有限，需要安装第三方工具来解决 Kubernetes 默认实现的任务。

如果您的应用程序需要额外的功能，并且您愿意花时间学习该工具，那么 Kubernetes 可能是更好的选择。但是，如果您更喜欢没有附加功能的更简单的工作流程，那么 Nomad 可能适合您的应用程序。

最终，您选择哪种工具取决于您的用例以及您在生产周期中实施该工具的能力。从来`没有一种工具适合所有人`，所以在做出决定时，请务必考虑上述因素。

*链接：https://vinothkumar-p.medium.com/is-nomad-taking-over-kubernetes-70d7418d3464*

![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_007.png)

![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_008.png)

[推荐一款 Shell 装逼神器，已开源！网友：直呼 666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533618&idx=1&sn=c0e5c71bc36a75cc898428b17b6476ed&chksm=e918212ede6fa838b8d7b5394ed22b3e4f8af8619f4da2138090b84242f582c77142805b2a58&scene=21#wechat_redirect)

[别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533605&idx=1&sn=86b157b5becb7896b9a102cf8a4fae26&chksm=e9182139de6fa82fd84bfdfe0140200902bde21104784af28e17719327244fdc3c9d1d97c3f0&scene=21#wechat_redirect)

[不会这 9 种常用的软件工具！你敢说你会网络安全？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533576&idx=1&sn=9172b806e84188b39f053760d1e3dd93&chksm=e9182114de6fa80278542671fdd245e57abfe4cf3ed10d7ca9dea70ac9075b25a17886b29db3&scene=21#wechat_redirect)

[5年工作经验，Docker几种网络模式都说不清，你敢信？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533557&idx=1&sn=d17a4c8e65d5ac2fe3b8d9c6c2fd149c&chksm=e91826e9de6fafffafa5f03fcb58806f654dd4c3a3f30b5ff115ea091063931a9d2bd0e05b1f&scene=21#wechat_redirect)

[这是要起飞？打破网盘下载限制！110Mb/s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533541&idx=1&sn=9c3da109596e1ca796d269477f0f3c9d&chksm=e91826f9de6fafef3ad45555fb1bfcf570cef44b09b578be310d9aa9b3f18af0fbaa64bcc5f2&scene=21#wechat_redirect)

[2022 年最佳 15 款监控工具！你不可错过](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533521&idx=1&sn=a445d07935703a2584d8ee6d661ab2c6&chksm=e91826cdde6fafdbaea1124ac27985c3d0d35e974064dcd7b9e55feacacaa1802561f007957e&scene=21#wechat_redirect)

[面试被问了几百遍的QPS、TPS、RT ！你还不清楚？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533474&idx=1&sn=5d714dcfab64f941343898adb311eb54&chksm=e91826bede6fafa81b75aaa9642b132f5be30f67a118ff773f97fd9849ccb83bceb1ff268b43&scene=21#wechat_redirect)

![](056-干掉 Docker Swarm 和 Mesos 的 Kubernetes ！要被 Nomad 替代了？/img_009.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
