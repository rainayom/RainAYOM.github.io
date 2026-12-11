---
title: "分布式协调中间件 Zookeeper"
tags: [wechat-album]
---

# 分布式协调中间件 Zookeeper

| 公众号 | 篇数 | 总字数 | 图片 | 最近更新 |
| --- | --- | --- | --- | --- |
| 民工哥技术之路 | 18 | 235,085 | 201 | 2023-09-07 |

共 18 篇，已收录 18 篇。点标题进入单篇文档；专辑原文地址： [打开微信专辑](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475&scene=21#wechat_redirect)。

| # | 文章 | 字数 | 图片 | 日期 |
| --- | --- | ---: | ---: | --- |
| 001 | [进阶分布式系统架构系列（一）：Zookeeper 基础概念、功能与应用场景](001-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E4%B8%80%EF%BC%89%EF%BC%9AZookeeper%20%E5%9F%BA%E7%A1%80%E6%A6%82%E5%BF%B5%E3%80%81%E5%8A%9F%E8%83%BD%E4%B8%8E%E5%BA%94%E7%94%A8%E5%9C%BA%E6%99%AF/index.md) | 8,540 | 12 | 2023-08-19 |
| 002 | [进阶分布式系统架构系列（二）：Zookeeper 典型应用场景详解](002-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E4%BA%8C%EF%BC%89%EF%BC%9AZookeeper%20%E5%85%B8%E5%9E%8B%E5%BA%94%E7%94%A8%E5%9C%BA%E6%99%AF%E8%AF%A6%E8%A7%A3/index.md) | 15,598 | 16 | 2023-08-20 |
| 003 | [进阶分布式系统架构系列（三）：Zookeeper 部署（单机与集群）实践](003-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E4%B8%89%EF%BC%89%EF%BC%9AZookeeper%20%E9%83%A8%E7%BD%B2%EF%BC%88%E5%8D%95%E6%9C%BA%E4%B8%8E%E9%9B%86%E7%BE%A4%EF%BC%89%E5%AE%9E%E8%B7%B5/index.md) | 8,069 | 16 | 2023-08-21 |
| 004 | [进阶分布式系统架构系列（四）：Zookeeper 常用管理命令](004-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%9B%9B%EF%BC%89%EF%BC%9AZookeeper%20%E5%B8%B8%E7%94%A8%E7%AE%A1%E7%90%86%E5%91%BD%E4%BB%A4/index.md) | 7,533 | 18 | 2023-08-22 |
| 005 | [进阶分布式系统架构系列（五）：Zookeeper 节点（znode）详解](005-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E4%BA%94%EF%BC%89%EF%BC%9AZookeeper%20%E8%8A%82%E7%82%B9%EF%BC%88znode%EF%BC%89%E8%AF%A6%E8%A7%A3/index.md) | 7,916 | 7 | 2023-08-23 |
| 006 | [进阶分布式系统架构系列（六）：Zookeeper 选举机制](006-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%85%AD%EF%BC%89%EF%BC%9AZookeeper%20%E9%80%89%E4%B8%BE%E6%9C%BA%E5%88%B6/index.md) | 6,727 | 5 | 2023-08-24 |
| 007 | [进阶分布式系统架构系列（七）：Zookeeper 监听机制](007-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E4%B8%83%EF%BC%89%EF%BC%9AZookeeper%20%E7%9B%91%E5%90%AC%E6%9C%BA%E5%88%B6/index.md) | 18,332 | 6 | 2023-08-25 |
| 008 | [进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议](008-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%85%AB%EF%BC%89%EF%BC%9AZookeeper%20%E9%9B%86%E7%BE%A4%20ZAB%20%E5%8D%8F%E8%AE%AE/index.md) | 9,765 | 8 | 2023-08-28 |
| 009 | [进阶分布式系统架构系列（九）：Zookeeper 配置中心](009-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E4%B9%9D%EF%BC%89%EF%BC%9AZookeeper%20%E9%85%8D%E7%BD%AE%E4%B8%AD%E5%BF%83/index.md) | 23,871 | 18 | 2023-08-29 |
| 010 | [进阶分布式系统架构系列（十）：Zookeeper 注册中心](010-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%EF%BC%89%EF%BC%9AZookeeper%20%E6%B3%A8%E5%86%8C%E4%B8%AD%E5%BF%83/index.md) | 28,589 | 14 | 2023-08-30 |
| 011 | [进阶分布式系统架构系列（十一）：Zookeeper 数据与存储管理](011-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%E4%B8%80%EF%BC%89%EF%BC%9AZookeeper%20%E6%95%B0%E6%8D%AE%E4%B8%8E%E5%AD%98%E5%82%A8%E7%AE%A1%E7%90%86/index.md) | 9,375 | 5 | 2023-08-31 |
| 012 | [进阶分布式系统架构系列（十二）：Zookeeper 会话与事务管理](012-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%E4%BA%8C%EF%BC%89%EF%BC%9AZookeeper%20%E4%BC%9A%E8%AF%9D%E4%B8%8E%E4%BA%8B%E5%8A%A1%E7%AE%A1%E7%90%86/index.md) | 13,158 | 9 | 2023-09-01 |
| 013 | [进阶分布式系统架构系列（十三）：Zookeeper 分布式锁原理与实现](013-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%E4%B8%89%EF%BC%89%EF%BC%9AZookeeper%20%E5%88%86%E5%B8%83%E5%BC%8F%E9%94%81%E5%8E%9F%E7%90%86%E4%B8%8E%E5%AE%9E%E7%8E%B0/index.md) | 13,746 | 12 | 2023-09-02 |
| 014 | [进阶分布式系统架构系列（十四）：Zookeeper 开源客户端工具](014-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%E5%9B%9B%EF%BC%89%EF%BC%9AZookeeper%20%E5%BC%80%E6%BA%90%E5%AE%A2%E6%88%B7%E7%AB%AF%E5%B7%A5%E5%85%B7/index.md) | 16,690 | 2 | 2023-09-03 |
| 015 | [进阶分布式系统架构系列（十五）：Zookeeper 可视化工具](015-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%E4%BA%94%EF%BC%89%EF%BC%9AZookeeper%20%E5%8F%AF%E8%A7%86%E5%8C%96%E5%B7%A5%E5%85%B7/index.md) | 7,704 | 25 | 2023-09-04 |
| 016 | [进阶分布式系统架构系列（十六）：Zookeeper 实战（基于 kafka 实现的日志收集平台）](016-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%E5%85%AD%EF%BC%89%EF%BC%9AZookeeper%20%E5%AE%9E%E6%88%98%EF%BC%88%E5%9F%BA%E4%BA%8E%20kafka%20%E5%AE%9E%E7%8E%B0%E7%9A%84%E6%97%A5%E5%BF%97%E6%94%B6%E9%9B%86%E5%B9%B3%E5%8F%B0%EF%BC%89/index.md) | 14,755 | 16 | 2023-09-05 |
| 017 | [进阶分布式系统架构系列（十七）：Zookeeper 运维实践经验总结](017-%E8%BF%9B%E9%98%B6%E5%88%86%E5%B8%83%E5%BC%8F%E7%B3%BB%E7%BB%9F%E6%9E%B6%E6%9E%84%E7%B3%BB%E5%88%97%EF%BC%88%E5%8D%81%E4%B8%83%EF%BC%89%EF%BC%9AZookeeper%20%E8%BF%90%E7%BB%B4%E5%AE%9E%E8%B7%B5%E7%BB%8F%E9%AA%8C%E6%80%BB%E7%BB%93/index.md) | 17,645 | 8 | 2023-09-06 |
| 018 | [终于产完了！Zookeeper 打怪升级进阶成神之路（2023最新版）](018-%E7%BB%88%E4%BA%8E%E4%BA%A7%E5%AE%8C%E4%BA%86%EF%BC%81Zookeeper%20%E6%89%93%E6%80%AA%E5%8D%87%E7%BA%A7%E8%BF%9B%E9%98%B6%E6%88%90%E7%A5%9E%E4%B9%8B%E8%B7%AF%EF%BC%882023%E6%9C%80%E6%96%B0%E7%89%88%EF%BC%89/index.md) | 7,072 | 4 | 2023-09-07 |
