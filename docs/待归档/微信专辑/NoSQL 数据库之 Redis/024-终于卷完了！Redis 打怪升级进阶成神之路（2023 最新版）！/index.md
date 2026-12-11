---
title: "终于卷完了！Redis 打怪升级进阶成神之路（2023 最新版）！"
author: "民工哥技术之路"
date: 2023-04-29
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539081&idx=2&sn=d7bf6e87400b2d4dce5190ec806be5fc&chksm=e9183c95de6fb583be78d4a3c2a0f5eb6b0d5afba4e1ac3d25ac51d1828e89504c9cb88f18cb#rd
tags: [wechat]
---
前面我们学习：[MySQL 打怪升级进阶成神之路（2023 最新版）！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537464&idx=2&sn=e1c3aab270ee81d045584a10dcbe788b&chksm=e9183624de6fbf3255c6810f3c572ee4ea411d65bccf19c61e4ff98f32faf809e1f92a774618&scene=21#wechat_redirect)，然后我们就开始了 NoSQL 卷王之路。从第一篇文章开始，我们逐步详细介绍了 Redis 基础理论与安装配置、9 种数据类型和应用场景、常用管理命令、发布与订阅、事件、事务机制、持久化、主从复制与数据恢复实践、哨兵模式原理与数据恢复、Redis Cluster 集群分片技术、交叉复制与故障切换、自动化部署集群实战、集群的扩容与收缩、与 Java\Php\Springboot 等应用的连接与使用、常用运维脚本、Redis 缓存问题（一致性、击穿、穿透、雪崩、污染）、内存消耗及回收、Key 过期时间相关的命令、注意事项、回收策略、 性能优化与问题排查、性能测试及相关工具使用、运维监控（指标、体系建设、工具使用）、开发规范等知识。

**今天 ，终终终于卷完了！！！！**

**希望大家能够从中收获多多！如有帮助，请点在看、转发支持一波！！！**

## Nosql 数据库介绍

是一种非关系型数据库服务，它能解决常规数据库的并发能力，比如传统的数据库的IO与性能的瓶颈，同样它是关系型数据库的一个补充，有着比较好的高效率与高性能。专注于key-value查询的redis、memcached、ttserver。![](assets/img_002.png)解决以下问题：

- 对数据库的高并发读写需求
- 大数据的高效存储和访问需求
- 高可扩展性和高可用性的需求

更多关于 Redis 学习的文章，请参阅：[NoSQL 数据库系列之 Redis](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2859886684946333701#wechat_redirect) ，本系列持续更新中。

## Redis 数据库

Redis 是一款内存高速缓存数据库。Redis全称为：Remote Dictionary Server（远程数据服务），使用C语言编写，Redis是一个key-value存储系统（键值存储系统），支持丰富的数据类型，如：String、list、set、zset、hash。![](assets/img_003.png)[Redis](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533863&idx=1&sn=6e002ccf7597acce9ab6f3a22a9e0025&chksm=e918203bde6fa92d3ecb22f963dc2b9cf28b42f25c5708b87a5052ac36c18e2198ced03cc654&token=1500971190&lang=zh_CN&scene=21#wechat_redirect)是一种支持key-value等多种数据结构的存储系统。可用于缓存，事件发布或订阅，高速队列等场景。支持网络，提供字符串，哈希，列表，队列，集合结构直接存取，基于内存，可持久化。

#### 官方资料

- Redis官网:http://redis.io/
- Redis官方文档:http://redis.io/documentation
- Redis教程:http://www.w3cschool.cn/redis/redis-intro.html
- Redis下载:http://redis.io/download

## 为什么要使用 Redis

一个产品的使用场景肯定是需要根据产品的特性，先列举一下Redis的特点：

- 读写性能优异
- 数据类型丰富
- 原子性
- 丰富的特性
- 持久化
- 发布订阅
- 分布式

所以，无论是运维还是开发、测试，对于 NoSQL 数据库之一的 Redis 也是必学知识体系之一。

**再卷也得学起来，搞起来！！！**
