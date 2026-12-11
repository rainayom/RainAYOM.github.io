---
title: "终于卷到位了！构建企业级监控运维管理平台（2023 最新版）！"
author: "民工哥技术之路"
date: 2023-11-13
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546137&idx=2&sn=3e17c1501c35f5c7e947eec1115eb048&chksm=e9185005de6fd913bbc9ea8e76ad3ac59591ca52b9b4f8be733b91deeeff142da4c092a46f07#rd
tags: [wechat]
---
前面给大家介绍了：关系型数据库 [MySQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537464&idx=2&sn=e1c3aab270ee81d045584a10dcbe788b&chksm=e9183624de6fbf3255c6810f3c572ee4ea411d65bccf19c61e4ff98f32faf809e1f92a774618&scene=21#wechat_redirect) 、 NoSQL 数据库 [Redis](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539081&idx=2&sn=d7bf6e87400b2d4dce5190ec806be5fc&chksm=e9183c95de6fb583be78d4a3c2a0f5eb6b0d5afba4e1ac3d25ac51d1828e89504c9cb88f18cb&scene=21#wechat_redirect) 、 [MongoDB](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539639&idx=2&sn=e0a951c1736df69d96b8164c7f46b2a0&chksm=e9183eabde6fb7bd0b696114b51aa304a4f568a2ec022314fece4fe90d5705f3c4885b77ced5&token=1121588473&lang=zh_CN&scene=21#wechat_redirect) 、搜索引擎 [ElasticSearch](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247540366&idx=2&sn=ac6fabde6f37563aa7937014ad710823&chksm=e9183b92de6fb284cd2028d0089a2bd9684f78be79706a6b887eb307ab19e75715fe2858e36a&scene=21#wechat_redirect) 、[大数据 Hadoop](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541429&idx=2&sn=2f619e137836b2c15d251ad0b1314455&chksm=e91847a9de6fcebfe7bbad64740603d5782b68e4e16b7e2f1234ea9190dd34f8c5fd2cb040b2&scene=21#wechat_redirect) 框架、[PostgreSQL 数据库](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542039&idx=2&sn=8e1e47e525f888024d8a2b12f2b77f85&chksm=e918400bde6fc91d6507359b0175f54b3023f449fe339df4f0393736767bc47b00cf76ad67be&scene=21#wechat_redirect)、[消息中间件 Kafka](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542902&idx=2&sn=8788ed18bbb38c59367edd8f7e5e9085&chksm=e9184d6ade6fc47c4bf442133a6924d8619913568d45f9bc00bb85300858bb7704bef73dcabe&scene=21#wechat_redirect)**、**[分布式协调中间件 Zookeeper](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543638&idx=2&sn=e3a7cc360ce55d6203124f9578f61e64&chksm=e9184e4ade6fc75c57f4a2af6b9d5c85b8bfd8515445e9f609e043823d72299bcf262da9e34b&scene=21#wechat_redirect)、消息中间件 [RabbitMQ](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544472&idx=2&sn=5bb548e4ba63fcdad7cc319283922462&chksm=e9184b84de6fc292c66a825828488be111d8ec70cbe76eb5194e456e28ff2255c4ad71ca326d&scene=21#wechat_redirect)等知识体系学习的文章。

在当今这样的就业大背景下，**卷是肯定的，强大自己也是必须的**。所以，学习不能停，必须一直卷下去。截止今天，又一个知识体系的学习之旅：**构建企业级监控运维管理平台**卷完了**。**

![](assets/img_001.png)

**今天 ，终终终于卷完了！！！！**

**如有帮助，请点在看、转发支持一波！！！**

企业的IT架构逐步从传统的物理服务器，迁移到以虚拟机为主导的 IaaS 云，抑或当前流行的容器云PaaS 平台。无论基础架构如何调整，都离不开监控系统的支撑。![](assets/img_002.png)监控系统处理能提供实时监控和告警，还能辅助决策，所有决策都以数据为支撑，而非主观臆断。在大数据时代，数据变得越来越重要，监控数据不仅能提供实时状态展现，更能帮助故障回溯和预测风险等。当我们充分了解当前数据中心的真实资源使用情况时，才能绝对是否需要迁移服务、重新调度资源、清理垃圾数据及采购新的服务器。在故障发生后，通过分析历史监控数据，可以准确定位故障源，确定故障的发生时间及持续时间等，从而避免后续相关故障的发生。

- 从监控对象的角度来看，可以将监控分为网络监控、存储监控、服务器监控和应用监控等。
- 从程序设计的角度来看，可以将监控分为基础资源监控、中间件监控、应用程序监控和日志监控。

从监控对象的角度来看，可以将基础监控分为网络监控、存储监控和服务器监控。更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

[构建企业级监控平台系列（一）：监控系统概述及发展趋势](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544489&idx=2&sn=5e448be7e4a336a7da3aac8ce2ccbc1e&chksm=e9184bb5de6fc2a35e2db13823291d453432b736e9f93b43fede69c86f2ff5796031b58f7d17&scene=21#wechat_redirect)

[构建企业级监控平台系列（二）：如何做好企业监控系统运维管理？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544504&idx=2&sn=f3a9d7a961e57cb314670f862a1c3ee7&chksm=e9184ba4de6fc2b24d4631c9631516d5a34b4ef209116b8cbb698ad41e16211e2ff8bbb013f9&scene=21#wechat_redirect)

[构建企业级监控平台系列（三）：企业常用监控工具介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544621&idx=2&sn=b27d2a9beb77a635fc4031f22bdd3c57&chksm=e9184a31de6fc3275dbbaf39c3b0e9fdad7003a1947804db9f726fe7ddff638d0631f543af2e&scene=21#wechat_redirect)

[构建企业级监控平台系列（四）：企业数据库监控详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544645&idx=2&sn=6fb5c876a8abb1b42db2d09a6dd9692b&chksm=e9184a59de6fc34fedacc26ee15c1280d091c06264ebbc080ff83370d57abaef713f7ec3bea7&scene=21#wechat_redirect)

[构建企业级监控平台系列（五）：Zabbix、Prometheus 等开源监控系统对比分析](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544677&idx=2&sn=2d30d4d057626c6449b128c78fec9600&chksm=e9184a79de6fc36f1366b530f5c7ac8b72f45ede345d0ff132724b122b4964a94e206c18c6b3&scene=21#wechat_redirect)

[构建企业级监控平台系列（六）：Zabbix 简介与安装部署](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544752&idx=2&sn=b355f9fe712173eb451001a0e1a84a50&chksm=e9184aacde6fc3ba4d5644881a52f649dad7e75210c8260774b0cdee793a99e0bba387f40a26&scene=21#wechat_redirect)

[构建企业级监控平台系列（七）：Zabbix 基础配置介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544797&idx=2&sn=e23dc3abc2132d67bb5bcf4d7fac2e97&chksm=e9184ac1de6fc3d7961645e7b6178ba82af79c7d4164a81876728873249f2c2d5405707f238d&scene=21#wechat_redirect)

[构建企业级监控平台系列（八）：Zabbix API 使用介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544839&idx=2&sn=884f0a3c4d6d2455679a1c3192e5750c&chksm=e918551bde6fdc0d243c0abc7a7a59029d9fa36f00144a9a911d91d97987d2604018ecd26075&scene=21#wechat_redirect)

[构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544871&idx=2&sn=c13dc95bf11375fe8df8bbf06119c61a&chksm=e918553bde6fdc2d55161efa8e4b94fb3fe97a4acb73c5f095945495d68541ac113446d248f7&scene=21#wechat_redirect)

[构建企业级监控平台系列（十）：Zabbix Proxy 原理与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544908&idx=2&sn=763430501a041966e538e488aeb724af&chksm=e9185550de6fdc46f719feebd7750f683d8bb85a7c8e62116d92b5b2eb32d9847a96c1b19d01&scene=21#wechat_redirect)

[构建企业级监控平台系列（十一）：Zabbix 配置监控 Nginx、MySQL 等常见应用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544975&idx=2&sn=23979e0f212943dd0efe16374599649c&chksm=e9185593de6fdc85b56fe086f1f68351501662c97467a7096c9b775aab88b9e391433ec10b53&scene=21#wechat_redirect)

[构建企业级监控平台系列（十二）：Prometheus 入门与安装](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544996&idx=2&sn=a52e44579eec45073ce8d90c6d94d317&chksm=e91855b8de6fdcae55a2e5ceec21e583f3dd7a8e7c0b52a413d6e91c0ffc6fe0cad9f7d9ad03&scene=21#wechat_redirect)

[构建企业级监控平台系列（十三）：Prometheus Server 配置详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545010&idx=2&sn=ee11633ed0f6398b48dd2a38c820ec31&chksm=e91855aede6fdcb871ce5d4e019093c9b0bcf4955542b72b06691434bb529bad678ca3a0491c&scene=21#wechat_redirect)

[构建企业级监控平台系列（十四）：Prometheus Operator 原理与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545052&idx=2&sn=0142da2cbc54c95219b61e6d65705ac6&chksm=e91855c0de6fdcd6422282a645c488ae062b7621a6f30b9475831283e129835b178b27362f96&scene=21#wechat_redirect)

[构建企业级监控平台系列（十五）：Prometheus Exporter 原理与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545071&idx=2&sn=e88c8d3a2529fe2ae2dfe1116666d82e&chksm=e91855f3de6fdce5223f75dd9b9a0b495a0c0db46b8eb17e6ca68df0dd863b17859d533ebb84&scene=21#wechat_redirect)

[构建企业级监控平台系列（十六）：Prometheus Node Exporter 详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545098&idx=2&sn=88f663c68e0f9dcb1fd6c19c43297452&chksm=e9185416de6fdd00944eab3e498beb0be6677c30555337f6044fb79a8c95a8b5a40e73930255&scene=21#wechat_redirect)

[构建企业级监控平台系列（十七）：Prometheus Label 原理与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545121&idx=2&sn=a06a8f913d98f25dbbd18dd9f7e3453d&chksm=e918543dde6fdd2b0d740d84bb058e157a2e414bee154c93cdd3f70ab96fe0f673a8a2ca1e6a&scene=21#wechat_redirect)

[构建企业级监控平台系列（十八）：Prometheus 数据查询语言 PromQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545201&idx=2&sn=feee9255c23bb057819120da50926137&chksm=e918546dde6fdd7b839a6d968829f46c13835b6597c77a03e9353537a975e3275fbdafec0219&scene=21#wechat_redirect)

[构建企业级监控平台系列（十九）：Prometheus 报警模块 AlertManager](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545261&idx=2&sn=49980d164856a2a64450e42d70ff7430&chksm=e91854b1de6fdda78d786d26a8f39a8337fc6b2dec3ea5221817780192c1cf67b848cc5569f5&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十）：Prometheus Alertmanager 配置实现钉钉告警](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545284&idx=2&sn=3f7f31ece12ce0011d98f238a5e13417&chksm=e91854d8de6fddce1eb45ea750873db6bc0acb198b59c28ee609521354c3c61ea2625490202e&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十一）：Prometheus Pushgateway 详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545359&idx=2&sn=a73907277ac4a01158c5910bb18deb05&chksm=e9185713de6fde0502b57b44690e5094f32c51f489e6c5e86f6a00e242e09164b65d8c0b6b3b&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十二）：Prometheus 基于 K8S 服务发现详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545401&idx=2&sn=50f25523c000d3eab82e21eb880374a3&chksm=e9185725de6fde3310da7d7112f9ee695abb2b7bd5afb6100fd8f337a7377c22ee543065a158&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十三）：Prometheus 配置监控常用服务实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545439&idx=2&sn=cfea63b1100f911e2f0ad4c79d636c7c&chksm=e9185743de6fde55d3005532219f129a0c9076a77b8515db888162faae9926cc7c1d4fc466ce&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十四）：Prometheus 配置 Grafana 展示与报警](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545522&idx=2&sn=05305bd4da2b3dff5e30057bf3abfde5&chksm=e91857aede6fdeb840af3c3addc575fa7b0ca35f3e071b140eaf5f89071523fa106484a83c46&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十五）：Prometheus 高可用集群方案](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545577&idx=2&sn=2899c1665cc2f278c7354581f93ea503&chksm=e91857f5de6fdee317fcf7d1e261ae8a89fd0dc9707f7f43a1c2b056be46fa16d1a1862713f5&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十六）：Prometheus 高可用架构 Thanos 实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545609&idx=2&sn=89db29ec8eb8ad177f1856bac553af7d&chksm=e9185615de6fdf03821874ec0b7f94a66e571c202f7ba6fb7ed4dc92b83e5a06249fc6eb81bd&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十七）：Grafana 基础入门与部署](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545651&idx=2&sn=ac336d639e83dd06f1d7884ba37af011&chksm=e918562fde6fdf39739ae14efa126ab2e17dfcd2f020843aafa9f54f2944ecbb2fac38f82898&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十八）：Grafana 仪表盘 DashBoard](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545703&idx=2&sn=57550d6b1bffb229fed3509db9f689c1&chksm=e918567bde6fdf6d6c11c26514c2a7d7d270e0d351d1af9f7077e60355b30eae533bd33d3005&scene=21#wechat_redirect)

[构建企业级监控平台系列（二十九）：Grafana Dashboard 变量](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545723&idx=2&sn=becc00913212573e5ea92f3c7b827ab3&chksm=e9185667de6fdf715fad3c4b3ef8f0bb1b04b5a45b76eee20fe43371d6ff8314b59721d94f58&scene=21#wechat_redirect)

[构建企业级监控平台系列（三十）：Grafana Panel 面板和 Time series 时间序列](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545818&idx=2&sn=a16827c5a9d1d7391dc4b21bec7e117b&chksm=e91856c6de6fdfd0b0eb8b50575cf4617071f20cd1c464b1775908b816ec9b1615a72f5420b8&scene=21#wechat_redirect)

[构建企业级监控平台系列（三十一）：Grafana 添加动态参数详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545867&idx=2&sn=7c8f0af342fa4de104f4914ba5fa6e51&chksm=e9185117de6fd801f639632a1e98c1bd739acd171889f73159e3421a6753fd20437f2764af56&scene=21#wechat_redirect)

[构建企业级监控平台系列（三十二）：Grafana 可视化面板 Heatmap 与 Gauge](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545897&idx=2&sn=726da5e1e1f0c1b812c889427d82f7b0&chksm=e9185135de6fd8236c97355b4802fd9e5e163322821a3c1f152b8f8a82f9ce2a3aee4512415e&scene=21#wechat_redirect)

[构建企业级监控平台系列（三十四）：Grafana 数据可视化工具安装与应用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546125&idx=2&sn=7ac0e8b2c8dfa3b0e7f878221863e1f7&chksm=e9185011de6fd90722165eb6c15003493dcb90e4fbfb049e707385a5d29a3c3d5684caa7c51b&scene=21#wechat_redirect)

**今天 ，终终终于卷完了！！！！**
