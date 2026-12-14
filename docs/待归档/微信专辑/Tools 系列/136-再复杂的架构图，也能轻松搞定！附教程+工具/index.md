---
title: "再复杂的架构图，也能轻松搞定！附教程+工具"
author: "民工哥技术之路"
date: 2022-05-11
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529950&idx=1&sn=b2d650d0b24cf0f19e91475d72c66f41&chksm=e91810c2de6f99d4895ec663edc7cb2255ed0f690bdcbd59835d5e1d900291455b193d355d50#rd
tags: [wechat]
---
## 前言

程序员不是专门写代码的吗，只要把代码写得足够优雅就行了呀，为什么还要画图？画好图呢？

![](assets/img_002.png)

没错！一图胜千言，对复杂问题进行分析分解，再通过图形化的表达方式，来描述业务或者技术上的逻辑，可以说事半功倍！今天作者就带大家认识一些常见的图、图的画法以及常用的画图工具。

## 思维导图

![](assets/img_003.png)

英文名称是The Mind Map，也叫做心智导图，脑图，心智地图，脑力激荡图，灵感触发图，概念地图，树状图，树枝图或思维地图。它是表达发散性思维的有效图形思维工具，它简单却又很有效，是一种实用性的思维工具。可用于会议记录、思路整理、测试用例、商业计划等。

## 流程图

![](assets/img_004.png)

以特定的图形符号加上说明，表示算法的图，称为流程图或框图。流程图的图形符号如下图所示：

![](assets/img_005.png)

## 时序图

![](assets/img_006.png)

时序图（Sequence Diagram），又名序列图、循序图，是一种UML交互图。时序图中包括的建模元素主要有：角色、对象、生命线、控制焦点、消息等等。

![](assets/img_007.png)

## 数据库ER图

![](assets/img_008.png)

E-R图也称实体-联系图(Entity Relationship Diagram)，提供了表示实体类型、属性和联系的方法，用来描述现实世界的概念模型，它是描述现实世界关系概念模型的有效方法。

![](assets/img_009.png)

## 数据库模型

- 概念模型：找到你开发设计的系统，业务层面核心的实体和关系，如上述E-R图。
- 逻辑模型：整理完善系统所有实体、实体间的关系，给实体添加字段属性。
- 物理模型：通过case工具（例如：powerdesigner）由逻辑模型自动生成物理模型（可生成不同数据库类型的DDL语句、数据字典）。

![](assets/img_010.png)

## 架构图

①业务架构

如下图所示某业务中台架构图：

![](assets/img_011.png)

②应用架构：它是对整个系统实现的总体上的架构，需要指出系统的层次、系统开发的原则、系统各个层次的应用服务。

![](assets/img_012.png)

③技术架构：技术架构是应接应用架构的技术需求，并根据识别的技术需求，进行技术选型，把各个关键技术和技术之间的关系描述清楚。技术架构解决的问题包括：纯技术层面的分层、开发框架的选择、开发语言的选择、涉及非功能性需求的技术选择等。

![](assets/img_013.png)

④部署图(deployment diagram，配置图)是用来显示系统中软件和硬件的物理架构。部署图中可以了解到软件和硬件之间的物理关系以及处理节点的组件分布情况。使用部署图可以显示运行时系统的结构，同时还传达构成应用程序的硬件和软件元素的配置和部署方式。

![](assets/img_014.png)

⑤网络拓扑图：是指用传输媒体互连各种设备的物理布局，就是用什么方式把网络中的计算机等设备连接起来。拓扑图给出网络服务器、工作站的网络配置和相互间的连接，它的结构主要有星型结构、环型结构、总线结构、分布式结构、树型结构、网状结构、蜂窝状结构等。

![](assets/img_015.png)

## 制图的关键

不是在于熟悉和熟练使用几种图形元素，而更在于，真正理解“模型”的意思和意义，通过合理的过程定义和图形使用，对复杂问题进行分析、解构后的结构化、逻辑化、专业化的表达和描述，反映出业务逻辑的处理过程和实现上的逻辑划分，是对复杂问题合理简化的结果。

![](assets/img_016.png)

## 画图软件推荐

###### Xmind

一款非常实用的商业思维导图软件，应用全球最先进的Eclipse RCP 软件架构，全力打造易用、高效的可视化思维软件，强调软件的可扩展、跨平台、稳定性和性能，致力于使用先进的软件技术帮助用户真正意义上提高生产率。https://www.xmind.cn/

![](assets/img_017.png)

###### Process On

是一个在线协作绘图平台，为用户提供强大、易用的作图工具。优点是在线支持协作，模板比较丰富，缺点是必须登录才可以使用。免费版仅支持 9 个文件。https://www.processon.com/

![](assets/img_018.png)

## Draw.io

一款免费的跨平台绘图工具。可以创建流程图、组织架构图、UML、ER图、泳道图、网络拓朴图、思维导图等等。内置丰富的模板和控件库供挑选使用，还可以导入组件。支持Google Dirve，One Drive， Dropbox和本地存储，支持将流程图导出为多种格式，比如 pdf/svg/html 等，提供 Chrome 插件。https://app.diagrams.net/

![](assets/img_019.png)

## Microsoft Visio

它提供各行业和角色的丰富用例、强大的合作伙伴工具和服务并与 Microsoft 365 和 Microsoft Teams 无缝集成，了解它如何帮助你拓展业务。为客户提供轻松创建专业图表并快速做出决策所需的工具。

![](assets/img_020.png)

## OmniGraffle

Mac os系统上一款功能强大的绘图软件，可提供绘制图表，如：树状结构表，流程表，页面编排等等，您还可以用OmniGraffle来规划电影或者戏剧剧本的情节走向，绘制公司的组织图，并显示一个专案所需要的步骤。

![](assets/img_021.png)

> *来源：toutiao.com/article/7083474108260237832/*

![](assets/img_022.png)

![](assets/img_023.png)

[跟 Xshell 说再见！推荐这款免费的终端工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529947&idx=1&sn=0455406133f4cb33c59af8bf238cf79e&chksm=e91810c7de6f99d18759832e5a7f184550ae8058436608f23013b2c2b2592ec1b701a62ad54e&scene=21#wechat_redirect)

[Linux 远程桌面管理工具！功能真心强大](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529907&idx=1&sn=1ffca2337356ebba668a1c05f8cd53ee&chksm=e91810afde6f99b920a6d1cf6df3ca339d46ba63d44940fe3706b0a904b3a8fa524512a56e9a&scene=21#wechat_redirect)

[100%国产芯+操作系统！国产 PC 批量上市](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529902&idx=1&sn=f6dd714b210de274a5150a517cd1ef1d&chksm=e91810b2de6f99a4c9f87c28dfc46f83153aefbce8bc6d9c28700b9881f44002b456f44e648b&scene=21#wechat_redirect)

[再也不用记密码！无密码认证时代将要到来](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529889&idx=1&sn=05f8b985a355a495622b1d6e2b0a839b&chksm=e91810bdde6f99ab264bc19613b2fb7d2e0ebc34de6be7d4673478ff6f8b0deb3dfad4cae536&scene=21#wechat_redirect)

[腾讯可视化, 低代码生成器，正式开源！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529835&idx=1&sn=f55e799d7cbda96a4a4d131f0e5638cd&chksm=e9181077de6f99612ea58a4d124965549dcd828739576d0c531dbd03692798fbd582be752320&scene=21#wechat_redirect)

[Linux 新系统正式发布，易用性开始向 Windows 看齐！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529821&idx=1&sn=ee51a368ab1404f31ec9186e2847c24a&chksm=e9181041de6f995721bdaf0c714c118c64e58e0b89e8e62e8ce41f281832d0d83f51b2dcc86d&scene=21#wechat_redirect)

[彻底取代网盘！一个 APP 管理所有文件](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529809&idx=1&sn=8abce375e7235776622aa82c484124de&chksm=e918104dde6f995bac9ba858efc5649961aeb0d89e137f61be92fd47f07b3bd260279ef1df0e&scene=21#wechat_redirect)

[Redis 7.0 正式发布，新增近 50 个新命令，真的学不动了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529947&idx=2&sn=7c8f32fcdbe355fe900b1a8499036603&chksm=e91810c7de6f99d1b62a033c7f7111a5bdf743bb8c94ece75edb69ca67a221433f7bef2b1cc5&scene=21#wechat_redirect)

![](assets/img_024.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
