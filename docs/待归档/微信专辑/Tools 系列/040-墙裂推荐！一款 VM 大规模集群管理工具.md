---
title: "墙裂推荐！一款 VM 大规模集群管理工具"
author: "民工哥技术之路"
date: 2021-02-08
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507820&idx=1&sn=a55c236395733255f663fe636d35fde4&chksm=e918ba70de6f33664d92bffb6e64befaf3f5c5ab1f5f4558e3af270f0cdf500e89776976f239#rd
tags: [wechat]
---
Google 发布了基础设施管理工具 VM Manager，可自动维护大型Compute Engine虚拟机集群，VM Manager设计考虑到超大规模基础设施，提供自动化部署工具集。

Google 提到，企业将越来越多的工作负载转移到云上，但管理和运行大规模虚拟机集群会非常复杂，特别是对基础设施和运营管理者来说，在云上大规模管理基础设施，其安全性是一大挑战。因此Google开发了VM Manager云原生工具，提供类似本地端基础设施管理的工具，以简化用户操作和资源管理工作。

## 自动化功能

VM Manager自动化功能能够简化和降低大型机器集群在可观察性和安全维护性上的麻烦，用户可从单一仪表板，即时追踪排查（Inventory）数据，并能够进一步分析并维持基础设施最佳效能。VM Manager支持Windows和Linux环境，提供包括修补程序管理、配置管理以及排查管理功能。

## 修补程序管理

修补程序管理让用户可以对一组虚拟机器应用修补程序来更新操作系统，除了能够接收跨操作系统环境的修补程序数据外，还可以跨虚拟机器自动安装操作系统修补程序。修补程序管理服务包含两个主要组件，可以自动执行操作系统和软件修补程序更新程序。

## 配置管理

VM Manager还提供配置管理，让用户可以对虚拟机器进行一致性地部署、查询和维护，具备自动修复功能，不只能减少手动工作，也可以维持机器集群的状态。

## 清查管理

另外，清查管理（Inventory Management）可以让用户收集操作系统和组件信息，除了可用来辨识虚拟机器执行的操作系统版本、检视虚拟机器安装的组件，还能产生每个虚拟机器组件更新清单，找出缺少的组件进行更新。官方提到，清查管理与Google Asset Inventory整合，可以简化用户浏览、监控和分析Google机器集群数据的工作。

> 参考： https://cloud.google.com/blog/products/compute/introducing-vm-manager
https://www.ithome.com.tw/news/142519
