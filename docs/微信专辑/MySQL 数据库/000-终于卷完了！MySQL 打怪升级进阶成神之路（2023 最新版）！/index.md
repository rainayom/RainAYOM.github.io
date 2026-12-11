---
title: "终于卷完了！MySQL 打怪升级进阶成神之路（2023 最新版）！"
author: "民工哥技术之路"
date: 2023-03-29
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537464&idx=2&sn=e1c3aab270ee81d045584a10dcbe788b&chksm=e9183624de6fbf3255c6810f3c572ee4ea411d65bccf19c61e4ff98f32faf809e1f92a774618#rd
tags: [wechat]
---
从第一篇文章开始，我们逐步详细介绍了 MySQL 数据库的[基础](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535644&idx=2&sn=33ed4714033cf038a24044b088531b85&chksm=e9182900de6fa01647cfb231b5b966686294b4abc99d165bb2802695b485d6a9d71b37d4b3ad&scene=21#wechat_redirect)知识，如：[数据类型](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535696&idx=2&sn=2d647eac6153abdf1d37cb61da94ecab&chksm=e918294cde6fa05ab94cddccf46389d85877b4369c86b91df88b9a7e355bcf9c7c100a8d8058&scene=21#wechat_redirect)、[存储引擎](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535696&idx=2&sn=2d647eac6153abdf1d37cb61da94ecab&chksm=e918294cde6fa05ab94cddccf46389d85877b4369c86b91df88b9a7e355bcf9c7c100a8d8058&scene=21#wechat_redirect)、性能[优化](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535746&idx=2&sn=b625dbb627e51d8ffbf7acc61fb3956f&chksm=e918299ede6fa088f10ccfca4f73c41a579a20d1a0b627750f306fd6cf3a4bea056d766ee992&scene=21#wechat_redirect)（软、硬及sql语句），MySQL 数据库的[高可用架构](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536738&idx=2&sn=23372470203d62e3b1cf9ebb915b3495&chksm=e918357ede6fbc6874323d3a7e15bc8eab938cbc7dfd258e61730e95a4b5f222205ce0dd8a68&scene=21#wechat_redirect)的部分，如：[主从同步](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535792&idx=2&sn=4775463b0e647e30b95affe7bc6e9ab0&chksm=e91829acde6fa0ba5136ba37e7b815397f1d2b629bec509ad22f4966900680049cc14ce09fef&scene=21#wechat_redirect)、[读写分离](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535829&idx=2&sn=e090a46138897d9de8e1c427cab154ff&chksm=e91829c9de6fa0df3bbf229b54a665e619108cc08b8010fa9fdac9138459ad3c4476c8f23859&scene=21#wechat_redirect)的原理与[实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536979&idx=2&sn=5f9c3bc33b16527f6f26d1af42308ea5&chksm=e918344fde6fbd59371e8a3068e9e232da2f66b3d673a7b731c44580970f6372a4062685242a&scene=21#wechat_redirect)、[跨城容灾](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536727&idx=2&sn=65bdbbfc03ef92d9236ffb04573a217c&chksm=e918354bde6fbc5d54ed41a35196ddd6b02a2744396bf9585892dcaeefd1a7c3a025e35785c8&scene=21#wechat_redirect)、数据的[备份与恢复](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535878&idx=2&sn=52ccacabf4ac56ebde4d92b5420df12f&chksm=e918281ade6fa10ca0e69e3d613558fabe1f6b175447aa9ec8b9b3ce93b17b7147f32b6c25c5&scene=21#wechat_redirect)等，然后介绍了 MySQL 的[管理命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536867&idx=2&sn=f6f097eaa02a9684e73c0794504d34a1&chksm=e91835ffde6fbce9bf29075e94f74808860a13def730a5829306c44cc57f7143b90492dc4119&scene=21#wechat_redirect)、数据库[语言的命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536596&idx=2&sn=6389cf274ad0e5f876c65dfbfd83bd65&chksm=e9182ac8de6fa3deb22abaf9916e829be0d7402967d19fdb0fb27fbdf56aedb0fc570253e7ed&scene=21#wechat_redirect)、[库与表](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537115&idx=2&sn=ddafba4a350755f5aaa5d836846c9a46&chksm=e91834c7de6fbdd1e1c83ed19699f838c8ae450306423ef348e080042f86dab2cf933da70279&scene=21#wechat_redirect)的管理工具、[性能分析](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537322&idx=2&sn=39589185f217b48a9440ea3aeca81a4c&chksm=e91837b6de6fbea0e4723c05ab7f706244f4d7755270ce37b561ba03ddbd3b43efce8d6dd5f8&scene=21#wechat_redirect)与工具的使用、MySQL 数据库服务器的[硬件选](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537082&idx=2&sn=ef6749f1274449d60ba17597bb0cfb43&chksm=e91834a6de6fbdb0b768c27699556befac88444650f7a41caaaebabe04c64c0aeaaa79a9d563&scene=21#wechat_redirect)型、[性能监控](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537425&idx=2&sn=8da1e45b48798c43f6b68474556ebba3&chksm=e918360dde6fbf1b678d844ccab1e85471901b7ec628f6ac9a2330f91c3d871149cbb7654acf&scene=21#wechat_redirect)、开发设计规范等知识。

## MySQL 数据库简介

MySQL 是最流行的关系型数据库管理系统，在 WEB 应用方面 MySQL 是最好的 RDBMS(Relational Database Management System：关系数据库管理系统)应用软件之一。

![](assets/img_002.png)

MySQL 是一个关系型数据库管理系统，由瑞典 MySQL AB 公司开发，目前属于 Oracle 公司。MySQL 是一种关联数据库管理系统，关联数据库将数据保存在不同的表中，而不是将所有数据放在一个大仓库内，这样就增加了速度并提高了灵活性。

- MySQL 是开源的，目前隶属于 Oracle 旗下产品。
- MySQL 支持大型的数据库。可以处理拥有上千万条记录的大型数据库。
- MySQL 使用标准的 SQL 数据语言形式。
- MySQL 可以运行于多个系统上，并且支持多种语言。这些编程语言包括 C、C++、Python、Java、Perl、PHP、Eiffel、Ruby 和 Tcl 等。
- MySQL 对PHP有很好的支持，PHP 是目前最流行的 Web 开发语言。
- MySQL 支持大型数据库，支持 5000 万条记录的数据仓库，32 位系统表文件最大可支持 4GB，64 位系统支持最大的表文件为8TB。
- MySQL 是可以定制的，采用了 GPL 协议，你可以修改源码来开发自己的 MySQL 系统。

![](assets/img_003.png)

无论你是开发、运维，还是测试，数据库是必备的技能之一。而 MySQL 数据库更是重中之重，互联网企业的首选关系型数据库。

那么，下面我们就开始今天的学习之路（如需要学习数据库基础知识的可以查看：[**数据库基础知识专栏**](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2786184098871705603#wechat_redirect)）。
