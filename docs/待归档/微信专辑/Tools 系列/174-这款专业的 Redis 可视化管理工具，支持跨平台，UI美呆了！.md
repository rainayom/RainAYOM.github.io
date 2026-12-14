---
title: "这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！"
author: "民工哥技术之路"
date: 2022-12-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534799&idx=1&sn=00831f6c8a4f28958f1fa60bf214ad5d&chksm=e9182dd3de6fa4c57065d4f61ccd88e5b197892b19348ced8dc5ffee10e21c155b85d30bec0d#rd
tags: [wechat]
---
## 介绍

Redis至今没有一款非常专业的可视化管理客户端，就算之前介绍过的几款也是差强人意，有些时候满足不了我们的需求，而今天本文要介绍的是另一款值得推荐的Redis可视化客户端，以下大多数通过截图的方式来展示这款软件！

这款产品也是跨平台的，目前已经支持Windows和MacOS，理论支持Linux（尚未经过测试），方便不同平台开发者们使用！本软件出自@可乐onefineday之手！

![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_002.png)

## 相关技术栈

- UI：
- 后端：

PS：后续规划会将后端替换成Go，来减少内存消耗和安装包大小

## 相关特性

###### 列表

针对大数据量做了列表优化，前端分片加载，百万数据量无压力渲染， 对比redisplus来说要还用很多![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_003.png)

###### 全功能控制台

支持官方95%命令的全功能控制台，可以不用再ssh登录到服务器上面敲命令了，完美替换品![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_004.png)

###### 导出导出功能

面向开发者，特别推出导出导出等特色功能，可谓是非常贴心了![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_005.png)

###### 支持SSH、单机、集群

支持ssh 单机、集群 ，不少类似的开源软件都支持度也相对欠缺。![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_006.png)

###### 自动监测单机还是集群

录入连接不需要考虑是否集群单机，系统会自动识别是单机还是集群

###### JSON类型检测

string类型的数据，如果被检测出来是json类型的 将格式化展示，提交的时候会进行json格式校验，并压缩。![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_007.png)

###### 搜索功能

所有列表——关键字搜索，都是即时搜索节约时间![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_008.png)

###### 基本的增删改查功能

既然是可视化的管理工具，自然少不了增删改查，以及刷新功能

###### 软件设置

目前软件的设置功能稍微欠缺，但也已经在开发的路上了，会在不久推出，作者也希望大家能给出建设性的意见来完善软件仍然存在的问题，下面简单展示下将会推出的偏好设置，这也比诸多redis可视化工具完善的地方，会在不久后推出！![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_009.png)![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_010.png)![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_011.png)

###### 基于Electron

软件是基于Electron，Electron是现代大多数人构建跨平台软件应用的首选，其基于HTML、CSS、JavaScript构建桌面应用，能提供更好的UI界面设计，目前软件还存在不完善的地方，作者也会继续开发，力求做到一个易用、好用且好看的Redis可视化工具，以便于给诸多开发者同行们提供更好的体验！![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_012.png)

## 总结

好用的软件千千万，好用的Redis客户端管理软件可真不多，本文向大家介绍了这样一款综合其他同类软件优点，又扩展了一些特色功能的RedisViewer，如果你有类似的需求不妨尝试下这款工具，或许能带给你一些惊喜！后续技术栈的替换也会给软件带来更好的体验，一起期待下！

> *来源：www.toutiao.com/i673724955269*

![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_013.png)

![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_014.png)

[高性能分布式对象存储 MinIO 部署实战](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534742&idx=1&sn=b6c7d7d255eb5ca4a747f10b1084e58c&chksm=e9182d8ade6fa49c1dab5cb340dac9cc34375fdf4885369cf35b6bfb75f60ddadb6efa141943&scene=21#wechat_redirect)

[2022 年最佳开源软件出炉](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534697&idx=1&sn=4b0b329f6c2ae5f1bdedd237e6926681&chksm=e9182d75de6fa463b207aec98d01f48a60b306ddcf316e527e8789112dea61d5fe34aaacb165&scene=21#wechat_redirect)

[我司使用7年多的Zabbix分布式监控平台建设方案](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534696&idx=1&sn=9697541d514fd5f2587262190389c841&chksm=e9182d74de6fa46219cf82aca0ee5551776e3b024271e160e90665f7bccc7938c6eec0ba5fe0&scene=21#wechat_redirect)

[网络不通？服务丢包？这样排查处理不背锅](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534695&idx=1&sn=765b436844713e748c2c61631b17ad8a&chksm=e9182d7bde6fa46dbc874deda3844e7ca62f118d579fbc5b68387bd8fc347f4f8aa7db065a2b&scene=21#wechat_redirect)

[突发！腾讯又一服务宣布关停](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534645&idx=1&sn=6d8cd13e6feef32cf97815da462ae472&chksm=e9182d29de6fa43fc49b0d199ad7ccea627f3bb622ae72631291240477031e5ada6c5e54a10f&scene=21#wechat_redirect)

[小米首款桌面电脑来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534644&idx=1&sn=29baeb87d3bb8898c8198f6f20ed5355&chksm=e9182d28de6fa43ee3578b3e9eb4452aefaf5462fd03298d17ee3c93918b09fb36ceb0bdc88a&scene=21#wechat_redirect)

[2022 年最受欢迎的 20 款黑客工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534617&idx=1&sn=a25cd45b0ee62ac3bed5612b9dcb6132&chksm=e9182d05de6fa413252844aefff05ff92abf4d4d8f2a9768101e87d1280c80a337b5682c818b&scene=21#wechat_redirect)

![](174-这款专业的 Redis 可视化管理工具，支持跨平台，UI美呆了！/img_015.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
