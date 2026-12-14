---
title: "卷到位了！PostgreSQL 打怪升级进阶成神之路（2023最新版）"
author: "民工哥技术之路"
date: 2023-07-25
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542039&idx=2&sn=8e1e47e525f888024d8a2b12f2b77f85&chksm=e918400bde6fc91d6507359b0175f54b3023f449fe339df4f0393736767bc47b00cf76ad67be#rd
tags: [wechat]
---
在当今这样的就业大背景下，**卷是肯定的，强大自己也是必须的**。所以，学习不能停，必须一直卷下去。截止今天，又一个知识体系的学习之旅：PostgreSQL卷完了**。**希望大家能够从中收获多多！如有帮助，请点**在看**、**转发支持**一波！！！

过去几年，MySQL 一直霸占着数据库流行榜的榜首。但是，随着时间的推移，PostgreSQL 以 46.5% 的使用率第一次超过 MySQL 位居第一，而 MySQL 以 45.7% 的使用率降至第二名。同为泛用性最好的开源关系型数据库，排名第一第二的 PGSQL 与 MySQL ，与其他的数据库远远拉开了距离。![](027-卷到位了！PostgreSQL 打怪升级进阶成神之路（2023最新版）/img_001.png)所以，从今天开始，我们进入下一个知识体系的学习：**PostgreSQL 数据库**。

## PostgreSQL 简介

PostgreSQL 是一个功能强大的开源数据库系统。经过长达15年以上的积极开发和不断改进，PostgreSQL已在可靠性、稳定性、数据一致性等获得了业内极高的声誉。目前PostgreSQL可以运行在所有主流操作系统上，包括Linux、Unix和Windows。

![](027-卷到位了！PostgreSQL 打怪升级进阶成神之路（2023最新版）/img_002.jpeg)

PostgreSQL 是完全的事务安全性数据库，支持丰富的数据类型（如JSON和JSONB类型、数组类型）和自定义类型。PostgreSQL数据库提供了丰富的接口，可以很方便地扩展它的功能，如可以在GiST框架下实现自己的索引类型，支持使用C语言写自定义函数、触发器，也支持使用流行的编程语言写自定义函数。PL/Perl提供了使用Perl语言写自定义函数的功能，当然还有PL/Python、PL/Java、PL/Tcl等。

作为一种企业级数据库，PostgreSQL以它所具有的各种高级功能而自豪，像多版本并发控制( MVCC )、按时间点恢复(PITR)、表空间、异步复制、嵌套事务、在线热备、复杂查询的规划和优化以及为容错而进行的预写日志等。它支持国际字符集、多字节编码并支持使用当地语言进行排序、大小写处理和格式化等操作。它也在所能管理的大数据量和所允许的大用户量并发访问时间具有完全的高伸缩性。

更多关于 PostgreSQL 系列的学习文章，请参阅：[PostgreSQL 数据库](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect)，本系列持续更新中。

#### 官网

- 官网地址: https://www.postgresql.org
- 下载地址： https://www.postgresql.org/download/
- 安装工具: https://www.pgadmin.org/download/

**今天 ，终终终于卷完了！！！！**

**希望大家能够从中收获多多！如有帮助，请点在看、转发支持一波！！！**

[进阶数据库系列（一）：PostgreSQL 基础入门与安装](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541430&idx=2&sn=c21eb45f00e6ad012cc39c35bb29b0a2&chksm=e91847aade6fcebc55fe12c7784a1484a8bad1077abe46433e6ee291dc082eb41f9dd6f2f076&scene=21#wechat_redirect)

[进阶数据库系列（二）：PostgreSQL 目录结构与配置文件 postgresql.conf 详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541440&idx=2&sn=3a677522547ded1680f2875e7a1e5b1e&chksm=e91847dcde6fceca0d1470d66c299391226f2eef9361ddea99d02f711a3b5fdf7a12067a13d6&scene=21#wechat_redirect)

[进阶数据库系列（三）：PostgreSQL 常用管理命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541471&idx=2&sn=7d70083c7cc026a818bca7f7facde80a&chksm=e91847c3de6fced54ffcc4879db5ba3d6169bb7d2330a88fa6fe9c3060f101f12baf3d154d46&scene=21#wechat_redirect)

[进阶数据库系列（四）：PostgreSQL 访问控制与认证管理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541481&idx=2&sn=22c9a57c649f7bf4984f3da854cca903&chksm=e91847f5de6fcee363d099c37dcd24c73f71b30ae80be09625292416f4482a7420d59791ac1c&scene=21#wechat_redirect)

[进阶数据库系列（五）：PostgreSQL 语法详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541530&idx=2&sn=f8454cc7875e3290fa8beecc7ee29f40&chksm=e9184606de6fcf10fc039f9f81a8607a706053a62d0378afd8993c9656e3a5ac3641bf971994&scene=21#wechat_redirect)

[进阶数据库系列（六）：PostgreSQL 数据类型与运算符](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541562&idx=2&sn=7920f63b12c85dd5ef5ee71248b4b65c&chksm=e9184626de6fcf30d2f3e8f5bdee10653480654dc1988ff92fb84eca1c397570b3513a863c74&scene=21#wechat_redirect)

[进阶数据库系列（七）：PostgreSQL 常用函数介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541586&idx=2&sn=ce3a03ee4977763f23395e5c71e26d1b&chksm=e918464ede6fcf583e1a6c6f750649402f44a61c01f2cae34591a0fbcdd0a1e6a295587678d7&scene=21#wechat_redirect)

[进阶数据库系列（八）：PostgreSQL 锁机制](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541626&idx=2&sn=b5c7856b77b39035af2f7b7c845576f3&chksm=e9184666de6fcf706dea5e72cfabb9af06a38e7337d5a4c88ffed3ffea58b61fd8faf9bcc132&scene=21#wechat_redirect)

[进阶数据库系列（九）：PostgreSQL 执行计划](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541650&idx=2&sn=d900c3fb554e1457cb1b77e517c0f3bd&chksm=e918468ede6fcf98154b90478449ba53a5358ee3588ea5ce19fa530e875ba3e12869901f8c17&scene=21#wechat_redirect)

[进阶数据库系列（十）：PostgreSQL 视图与触发器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541667&idx=2&sn=87d7ba41a52107c0e2fa63ad011b837f&chksm=e91846bfde6fcfa96d7e541258bb8cee1b166947cc50ede17c1d8d3694a45060ae1051a725d6&scene=21#wechat_redirect)

[进阶数据库系列（十一）：PostgreSQL 存储过程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541707&idx=2&sn=28d5be92b26caba859885a30e38b0d8d&chksm=e91846d7de6fcfc16d834cf56900b2857754ea8a1752092570c8d29bb4d1f1140d6bf6c513f8&scene=21#wechat_redirect)

[进阶数据库系列（十二）：PostgreSQL 索引技术详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541728&idx=2&sn=9675087c9f7c52f2538d365727e6638f&chksm=e91846fcde6fcfeae944f996d636ac396d8a8608990e0a3c286dc224113ea45874c91368570e&scene=21#wechat_redirect)

[进阶数据库系列（十三）：PostgreSQL 分区分表](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541738&idx=2&sn=7e1ae5f771bb973752ba29906e4c1b30&chksm=e91846f6de6fcfe0fbb43f6a46f5a645d765621ed4348505fccd1c999ff0b5a58e5b7606a8f1&scene=21#wechat_redirect)

[进阶数据库系列（十四）：PostgreSQL 事务与并发控制](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541747&idx=2&sn=c3653e8fe2a0987e9973128bd73c62fb&chksm=e91846efde6fcff9998bbb64d898929e69a5320d5f2e02646866ef983c80baa7c6146a263a4d&scene=21#wechat_redirect)

[进阶数据库系列（十五）：PostgreSQL 主从同步原理与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541758&idx=2&sn=5e9f8f6bd1057a87ed111cea25202450&chksm=e91846e2de6fcff42fbf47f18a094a1014884bc2a354212d1f916409e827ef86452bb01a3da4&scene=21#wechat_redirect)

[进阶数据库系列（十六）：PostgreSQL 数据库高可用方案](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541768&idx=2&sn=1870d0b8a3fe6c24e0a52d890afb285f&chksm=e9184114de6fc802904ff5ee23d4b17b1f4d25651694a4389cc96cb5040b074b8b9c863ba845&scene=21#wechat_redirect)

[进阶数据库系列（十七）：PostgreSQL 基于 Patroni 高可用架构部署及故障切换](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541794&idx=2&sn=8c6d3d7e8fe3a5fdb3e5c6eae4106131&chksm=e918413ede6fc82815feee73d440439cad17fcce613a94d39c552ceae64afcafda280d25e386&scene=21#wechat_redirect)

[进阶数据库系列（十八）：PostgreSQL 基于 repmgr 高可用架构实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541820&idx=2&sn=3d902a163cbad3c7d4300c0ea2ab6198&chksm=e9184120de6fc8360ad6afb23235ca3311d8a5c0f5c630dd4f8cc09b4123e3d68cee75117f43&scene=21#wechat_redirect)

[进阶数据库系列（十九）：PostgreSQL 基于 Pgpool 实现读写分离](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541845&idx=2&sn=ee9ef65d7ade1dc6523524556609d906&chksm=e9184149de6fc85fa360e34010eaf64e0bff8946218d0677a6b51a402641e3796abde5e2b74b&scene=21#wechat_redirect)

[进阶数据库系列（二十）：PostgreSQL 数据库备份与恢复](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541856&idx=2&sn=c471fd1128c539848a50d9d4d774d960&chksm=e918417cde6fc86a5269d15c16769f9bb131e09ebc654c318ca50a7bcf01380dcc501b882a4e&scene=21#wechat_redirect)

[进阶数据库系列（二十一）：PostgreSQL 数据目录同步工具 pg_rewind](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541950&idx=2&sn=a4b485dada591e9cb5d0ce3732ccbd07&chksm=e91841a2de6fc8b4518ace0dd2328a92c7dbc0bf3855c6c4bf32bd64614d50804e416f2f0684&scene=21#wechat_redirect)

[进阶数据库系列（二十二）：PostgreSQL 数据库作业调度工具 pgAgent](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541986&idx=2&sn=02e4a7de714f6d4519f2aab7a051bc43&chksm=e91841fede6fc8e861c71b974b0e19e5e73d8ad2d92bc043bfff9f8600b6b4762f917b92a88e&scene=21#wechat_redirect)

[进阶数据库系列（二十三）：PostgreSQL 性能优化](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541992&idx=2&sn=d7af91c18c9e162fe358f169882ad79b&chksm=e91841f4de6fc8e29c1d7991642e96a1c8fa647eafd0ad70077d9c9f51b0182fc835064bdbb5&scene=21#wechat_redirect)

[进阶数据库系列（二十四）：PostgreSQL 数据库日志与日常巡检](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542008&idx=2&sn=7a3c47d76b48f64319db8ea0bc02b7ee&chksm=e91841e4de6fc8f25ddbd7abdccfbecaa6e7540c878407ee1fa42622089fe1aabfcc22e66821&scene=21#wechat_redirect)

[进阶数据库系列（二十五）：PostgreSQL 数据库日常运维管理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542030&idx=2&sn=56453517358477c8650f7cb41de527fb&chksm=e9184012de6fc904b69e6083292e9f244922bf8762d11421a9d2a38b9bc356aabef75c19bddd&scene=21#wechat_redirect)

[进阶数据库系列（二十六）：PostgreSQL 数据库监控管理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542031&idx=2&sn=a307604c5dcd91bd8020286b2cc39af5&chksm=e9184013de6fc905a0e526cf104336ca5bdbacf4a42158f633b258136ffbe07d4d899010b299&scene=21#wechat_redirect)

**终终终于卷完了！！！！**
