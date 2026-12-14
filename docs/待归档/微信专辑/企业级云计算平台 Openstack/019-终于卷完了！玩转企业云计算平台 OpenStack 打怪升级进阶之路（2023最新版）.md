---
title: "终于卷完了！玩转企业云计算平台 OpenStack 打怪升级进阶之路（2023最新版）"
author: "民工哥技术之路"
date: 2024-01-10
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548395&idx=3&sn=6f5a87dbb8e70c54343c3ab5a6bed68c&chksm=e91858f7de6fd1e1d4b2b9c48dc88a30c83e10dcb625214406ea6b43fa53145d4bc6144ac71c#rd
tags: [wechat]
---
在这之前，我们相继卷完了：关系型数据库[**MySQL**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537464&idx=2&sn=e1c3aab270ee81d045584a10dcbe788b&chksm=e9183624de6fbf3255c6810f3c572ee4ea411d65bccf19c61e4ff98f32faf809e1f92a774618&scene=21#wechat_redirect) 、 NoSQL 数据库 [**Redis**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539081&idx=2&sn=d7bf6e87400b2d4dce5190ec806be5fc&chksm=e9183c95de6fb583be78d4a3c2a0f5eb6b0d5afba4e1ac3d25ac51d1828e89504c9cb88f18cb&scene=21#wechat_redirect)、 [**MongoDB**](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539639&idx=2&sn=e0a951c1736df69d96b8164c7f46b2a0&chksm=e9183eabde6fb7bd0b696114b51aa304a4f568a2ec022314fece4fe90d5705f3c4885b77ced5&token=1121588473&lang=zh_CN&scene=21#wechat_redirect) 、搜索引擎 [**ElasticSearch**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247540366&idx=2&sn=ac6fabde6f37563aa7937014ad710823&chksm=e9183b92de6fb284cd2028d0089a2bd9684f78be79706a6b887eb307ab19e75715fe2858e36a&scene=21#wechat_redirect) 、[**大数据 Hadoop**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541429&idx=2&sn=2f619e137836b2c15d251ad0b1314455&chksm=e91847a9de6fcebfe7bbad64740603d5782b68e4e16b7e2f1234ea9190dd34f8c5fd2cb040b2&scene=21#wechat_redirect) 框架、[**PostgreSQL** 数据库](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542039&idx=2&sn=8e1e47e525f888024d8a2b12f2b77f85&chksm=e918400bde6fc91d6507359b0175f54b3023f449fe339df4f0393736767bc47b00cf76ad67be&scene=21#wechat_redirect)、消息中间件 [**Kafka**](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect)、分布式协调中间件 [**Zookeeper**](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543638&idx=2&sn=e3a7cc360ce55d6203124f9578f61e64&chksm=e9184e4ade6fc75c57f4a2af6b9d5c85b8bfd8515445e9f609e043823d72299bcf262da9e34b&token=1331684306&lang=zh_CN&scene=21#wechat_redirect)、消息中间件 [**RabbitMQ**](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544472&idx=2&sn=5bb548e4ba63fcdad7cc319283922462&chksm=e9184b84de6fc292c66a825828488be111d8ec70cbe76eb5194e456e28ff2255c4ad71ca326d&token=277564220&lang=zh_CN&scene=21#wechat_redirect)、构建企业级[**监控平台**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546137&idx=2&sn=3e17c1501c35f5c7e947eec1115eb048&chksm=e9185005de6fd913bbc9ea8e76ad3ac59591ca52b9b4f8be733b91deeeff142da4c092a46f07&scene=21#wechat_redirect)、企业[**常用应用与服务**](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546828&idx=2&sn=345d1426b6dc8e5cb7c0d7e873de3388&chksm=e91852d0de6fdbc65cacef20310ac82fa5cfdf3bae2895a69bc718dfc8b9831e03b0776bd4ef&token=600742423&lang=zh_CN&scene=21#wechat_redirect)、**[**企业集群运维管理**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547493&idx=2&sn=ce67be50cfffbce06ac18a93447f4533&chksm=e9185f79de6fd66f6dfcea6ead25c29a807242df4d544478ed7367cd1c88d1e0225a6d3c1c41&scene=21#wechat_redirect)**等这些系列的知识体系。

今天，我们又卷完了另一个系列：**玩转企业云计算平台 OpenStack 服务**。

![](019-终于卷完了！玩转企业云计算平台 OpenStack 打怪升级进阶之路（2023最新版）/img_001.png)

## 云计算简介

#### 概念

狭义的理解，云计算是分布式计算的集中，可以将一个复杂的计算任务分解后分配给“云”上的多台设备上。目前，在广义上讲，云计算是一种全新的概念，而不是一种全新的技术。所谓“云计算”，就是把计算资源、存储资源、网络资源等抽象为一个“云”，并且能够对外提供服务。之所以说云计算不是全新的技术，就是因为这种“云”的实现没有使用全新的技术，而是将之前的技术进行了整合，最终退出的一项互联网网络服务。

#### 云计算分类

按照云计算提供的服务不同进行分类，云计算可以分为以下三类：

###### IaaS

所谓IaaS，即Infrastructure as a Service，基础设置即服务，云计算提供者向用户提供的是虚拟化的资源，比如计算资源、存储资源、网络资源等等。用户所能够使用的也是这些虚拟化的资源。阿里云、腾讯云、亚马逊云等云服务提供商的虚拟机服务即属于这种。

###### PaaS

所谓PaaS，即Platform as a Service，平台即服务，云计算提供者向用户提供的是一个平台，比如一个开发编译环境，PaaS主要面向的是开发者。在各大云服务提供上的基础上，有些服务提供上会在提供虚拟机的基础上，帮助我们来安装一系列的环境，在这种情况下勉强可以算是PaaS。

###### SaaS

所谓SaaS，即Software as a Service，软件即服务，云计算提供者向用户提供的是应用软件或者是应用服务。我们常见的百度网盘就可以算作这种。

云计算上述三种服务提供方式的区别如下图所示：
![](019-终于卷完了！玩转企业云计算平台 OpenStack 打怪升级进阶之路（2023最新版）/img_002.png)在上图中，黑色部分为云服务提供上需要部署的设备或应用，红色部分为购买云服务的企业或者个人需要部署的设备或应用。

#### 云计算特点

云计算具有以下特点：

###### 动态可扩展

云计算使用虚拟化技术，突破了应用底层架构与上层服务之间的联系，因此支持动态扩展集群。

###### 按需部署

借助虚拟化技术，云计算可以按照用户需求给用户提供不同的服务，提供不同级别的运算、存储、网络等资源。

###### 灵活性高

云计算集群通常兼容性比较好，可以支持大部分的硬件、操作系统。

###### 可靠性高

因为云计算服务的提供依靠的是服务器集群，因此避免了服务器单点故障。一台服务器一旦出现故障，那么该服务器上的应用可以在管理控制平台的操作下转移至其他的服务器，从而不会影响服务的正常提供。

###### 性价比高

云计算可以将运算、存储和网络等资源统一管理、统一分配、按需供给，用户只需要购买相应的服务即可，而不需要购买昂贵的大型服务器。

## Openstack简介

OpenStack是由一系列具有RESTful接口的Web服务所实现的，是一系列组件服务集合。Openstack 是一个云平台管理的项目，我们可以使用Openstack来构建一个私有云架构，并提供IaaS的云服务。Openstack包含三大项：计算、网络和存储。其主要目标是简化资源的配置和管理，把计算、网络和存储资源抽象成虚拟资源池，并根据需要对外提供服务。

Openstack官网网址为：https://www.openstack.org/，其首页如下所示：![](019-终于卷完了！玩转企业云计算平台 OpenStack 打怪升级进阶之路（2023最新版）/img_003.png)

[玩转企业云计算平台系列（一）：OpenStack 基础入门](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547507&idx=2&sn=389d393ea184f62fede318a86fd8b239&chksm=e9185f6fde6fd679359e7791b4e84d6ed01a1c8ce8785a24bcf4fe8e9af0ea51ea23a3d97e43&scene=21#wechat_redirect)

[玩转企业云计算平台系列（二）：Openstack 基础环境部署](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547590&idx=2&sn=e7006ec77b12f8cca2bf28a18b19448e&chksm=e9185fdade6fd6cc4a4e7019a063b3fb1dadf2908b08d64e1ae2dbace4a0b80e09df8c172fec&scene=21#wechat_redirect)

[玩转企业云计算平台系列（三）：Openstack 身份认证服务 Keystone](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547643&idx=2&sn=9aa65650b5157b556d2ec71f7f4d415c&chksm=e9185fe7de6fd6f15589f5130893b9c41e89aa957724670a670fe5c67fa10836d09cb9f3bb6b&scene=21#wechat_redirect)

[玩转企业云计算平台系列（四）：Openstack 镜像服务 Glance](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547682&idx=2&sn=62037003d749de0eae416d12bd966022&chksm=e9185e3ede6fd7285920ea5918de823eec0b04ac025f0b5fa4e920647e400b5dab2a032a2125&scene=21#wechat_redirect)

[玩转企业云计算平台系列（五）：Openstack 计算服务 Nova](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547740&idx=2&sn=03e69aed20d191b25999933b67aa8dab&chksm=e9185e40de6fd756ad52a9d055414458c4ecf40092bf96517d50d9d8f57dd5912e77ca257b3c&scene=21#wechat_redirect)

[玩转企业云计算平台系列（六）：Openstack 网络服务 Neutron](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547993&idx=2&sn=14f3777b7601d58eed2c869c771ed72b&chksm=e9185945de6fd05371983b99a8f9135bd590512fa319e01371c079764166ab9a49c4aa102b9b&scene=21#wechat_redirect)

[玩转企业云计算平台系列（七）：Openstack 控制面板服务 Horizon](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548092&idx=2&sn=5e0335bfa6f9c5e5e559a5a3f8108c79&chksm=e91859a0de6fd0b6e837d87ddd3f3a83df275bf31f9c2ec6ed2a9c24e819f4bb695e954748fe&scene=21#wechat_redirect)

[玩转企业云计算平台系列（八）：Openstack 块存储服务 Cinder](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548135&idx=2&sn=2ba41a36727189b43a3828f09b8b5b32&chksm=e91859fbde6fd0eda1b0e30a816e4325aa941bf90be8b90e36ec3dfc3db44068d22dd7066514&scene=21#wechat_redirect)

[玩转企业云计算平台系列（九）：Openstack 对象存储服务 Swift](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548159&idx=2&sn=5c41a02ceaab2c9ca174bfc9eab07fca&chksm=e91859e3de6fd0f5bce36680357c7d83b6015914e3525badb3d71b0ca207055bbfe5d9dfd822&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十）：Openstack 基础组件使用介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548232&idx=2&sn=3fcf5b850efce6bb4aeba57e05f41c2f&chksm=e9185854de6fd142ba0e29e5836fe562d1fe19314634c55ac47bd12377d561b32f6fb0efe575&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十一）：Openstack 编排服务 Heat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548254&idx=2&sn=f130daa3358aede3c6e24155d3e33f55&chksm=e9185842de6fd154c73cbc7677c6247731690210e925e0b8ae7c2511796629b57af8d42cf021&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十二）：Openstack 文件共享服务 Manila](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548255&idx=2&sn=519d68e6f82643ce0f217c1b2656d4e3&chksm=e9185843de6fd1550cf019b2ad190a1efcd6e91d3c2732f10629f5c3c21ebc2ad20906b6e90f&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十三）：Openstack 容器管理服务 Zun](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=2&sn=9f2440a883f5a3f376412fb7d493d7da&chksm=e91858b0de6fd1a6e444a077740a486e6655169e070ddd832e4a0c095a8358feb19ea7e378bc&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十四）：Openstack 密钥管理服务 Barbican](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=3&sn=5ca485c70b58d65dad30d2f081d4df33&chksm=e91858b0de6fd1a630f6b48cf9a53980898914a9aaf0be8329335a3c8816a758c7e9c85f8b98&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十五）：Openstack 计费服务 Cloudkitty](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=4&sn=80f4a6a64332eeb26c41a26b1feb6b05&chksm=e91858b0de6fd1a63b280d0bf12a112d40e28d8aa0412e9216dad543a11c70e3596684131711&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十六）：Openstack Telemetry 系统架构](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=5&sn=08afd576364485e394cc62487ba463e3&chksm=e91858b0de6fd1a65f98b71ebcdae8ea99b86aeb1a040caf21717a167315be3e5c77b8cf3bdb&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十七）：Openstack 大数据项目 Sahara](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=6&sn=12ee07b7e323ee4fa5db40e403a7b12a&chksm=e91858b0de6fd1a6367c608a9e60e2cda3823385bc75e4e47b6ef76ec58f608be70b4ce51c10&scene=21#wechat_redirect)

[玩转企业云计算平台系列（十八）：Openstack 部署常见问题及解决方案](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=7&sn=fe1d3aac46e84873e04c8a47968ebd75&chksm=e91858b0de6fd1a63862d149642dac05d732e60ecd5ca4ac8c9859c8d450361605e8143b9f0d&scene=21#wechat_redirect)

## Openstack优势

模块松耦合：与其他开源软件相比，OpenStack模块分明。添加独立功能的组件非常简单。有时候，不需要通读整个OpenStack的代码，只需要了解其接口规范及API使用，就可以轻松地添加一个新的模块

组件配置较为灵活：OpenStack也需要不同的组件。但是OpenStack的组件安装异常灵活。可以全部都装在一台物理机上，也可以分散至多个物理机中，甚至可以把所有的结点都装在虚拟机中。

二次开发容易：OpenStack发布的OpenStack API是Rest-full API。其他所有组件也是采种这种统一的规范。因此，基于OpenStack做二次开发，较为简单。而其他3个开源软件则由于耦合性太强，导致添加功能较为困难。

兼容性：OpenStack兼容其他公有云，方便用户进行数据迁移。

可扩展性：模块化设计，可以通过横向扩展，增加节点、添加资源。

更多关于云计算服务 Openstack 系列的学习文章，请参阅：[企业云计算平台 Openstack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)，本系列持续更新中。
