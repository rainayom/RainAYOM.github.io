---
title: "这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！"
author: "民工哥技术之路"
date: 2022-08-31
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532581&idx=1&sn=bc1d94f09eabbd2b18054233ff3f1983&chksm=e9182539de6fac2f162695ae8be551a1e4c7e90c7cd30c907684b8ea6b76dd74ce1a27edb533#rd
tags: [wechat]
---
## 开源项目简介

基于DDD分层实现的web版 linux(终端 文件 脚本 进程)、数据库（mysql postgres）、redis(单机 集群)、mongo统一管理操作平台

###### 开源协议

使用Apache-2.0开源协议

## 下载安装

###### 发行版下载

https://gitee.com/objs/mayfly-go/releases 前往该地址下载对应版本安装包。

###### 部署

将对应的安装包上传至指定平台解压即可（解压后内容如下图所示），将mayfly-go.sql导入对应数据库，随后根据readme内容操作执行startup.sh脚本即可。![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_002.png)

注：默认密码为admin123.

## 界面展示

###### 系统核心功能截图

记录操作记录![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_003.png)状态查看![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_004.png)ssh终端![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_005.png)文件操作![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_006.png)![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_007.png)进程操作![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_008.png)

###### 数据库操作

sql编辑器![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_009.png)

- 可提示表字段备注，方便选择。
- 选中sql右击可执行或格式化sql。
- 单表查询可双击单元格对字段值进行修改

在线增删改查数据![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_010.png)SQL执行记录&操作回滚SQL![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_011.png)![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_012.png)数据库导出![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_013.png)

Redis操作![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_014.png)![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_014.png)

Mongo操作![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_015.png)![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_016.png)

###### 系统管理

账号管理![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_017.png)

角色管理![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_018.png)

资源管理![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_019.png)

## 功能概述

###### 功能介绍

linux：ssh终端，文件查看（可根据常见后缀名高亮显示关键词等）、修改、上传、下载、删除等，脚本管理执行，进程操作，运行状态查看等（可当做堡垒机使用）。

**dbms(目前支持mysql、postgres)**：可视化数据增删改查，sql语句提示，表信息、索引信息、建表语句查看，建表等（类似mini版navicat）。

**redis(单机、集群)**：增删改查redis数据，redis基本信息查看，如版本，内存，cpu等使用情况、集群信息节点查看。

mongo：增删改查mongo文档数据，数据库、集合状态查看，新建删除集合等。

支持ssh tunnel访问：linux机器、数据库、redis、mongo都支持ssh隧道访问操作。

系统管理：同时拥有完善的账号、角色、资源权限控制等，也可基于该项目进行二次开发作为系统后台系统。

## 为什么开发这个系统 ?

方便公司统一管理且更加安全高效地维护管理以及操作相关资源信息，开发测试人员可无需查阅文档或咨询前辈索要ip账号密码等资源信息。

解决日常开发人员需要安装各种相应客户端的烦恼（可满足前端，测试等人员100%不安装各类客户端如: xshell，navicat，redis desktop等即可完成对应的资源数据操作。后端开发人员80%的操作也可以不依赖以上各类客户端）。

## 特点

简单地基于DDD(领域驱动设计)分层架构实现。

对前后端进行了大部分通用功能的封装，使用起来更加简洁，功能逻辑清晰，能快速上手学习开发。

项目使用的Go语言开发，使用更小的内存及资源运行更高效的应用，二进制文件部署，方便快捷。

日志记录一些重要操作步骤的出入参及操作人信息等。

## 技术选型

开发语言与主要框架

前端：typescript、vue3、element-plus

后端：golang、gin、gorm

## 源码地址

https://github.com/may-fly/mayfly-go/archive/refs/heads/master.zip

![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_020.png)

![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_021.png)

[使用 Docker 搭建本地开发环境！真心强啊](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532558&idx=1&sn=c7b6e1ab6ceaabfeaad1200e10862a21&chksm=e9182512de6fac045511399c3751d479dc7b46f4e2c9bcb933a2e60071de4dca57a56053b2b7&scene=21#wechat_redirect)

[微软出手了！拯救“四分五裂”的 Markdown](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532540&idx=1&sn=d04483adb4dcad136218d83f5248586b&chksm=e9181ae0de6f93f6ec4c2dd6f011535f141e97daedc4f4f415c0a18caa039934474e08d3fe4e&scene=21#wechat_redirect)

[卧槽！外包员工上班戴耳机被开除。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532539&idx=1&sn=ade3521c34ab946582f1e277da08eb5d&chksm=e9181ae7de6f93f1230962d3bfc981ea855971a7d9eab490120b86e4df4f2e53be2c15bc4f16&scene=21#wechat_redirect)

[构建你的第一个仪表盘！Grafana 中文入门教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532474&idx=1&sn=47510a76061112e6141c56a4cab59b75&chksm=e9181aa6de6f93b06febebee96c0b31147c3b998cb002d67bf376fa6de6796792427cf71e6b0&scene=21#wechat_redirect)

[认罪了！承认跳槽前窃密，或面临 10 年监禁](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532459&idx=1&sn=9e6077d24e3219bfa811e76d9127389f&chksm=e9181ab7de6f93a1612759e2d0acb3f1f7c7a3d75d3923a95a3a27a80b2bc72712f380590d23&scene=21#wechat_redirect)

[最简明的 Systemd 入门指南，重点都划好了~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532426&idx=1&sn=d1337d0bfd38b161e3b49d471e604102&chksm=e9181a96de6f9380ae664e5ea6cbae816eee2dd1e30c42bc0e1de1af38c2366fa1cfbd368f64&scene=21#wechat_redirect)

[一大波你可能不知道的 Linux 网络工具 !](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532425&idx=1&sn=0c60bbe5653bdaf04f2cafb7251cebb5&chksm=e9181a95de6f9383af5fec3d0b8976cb4fd235baac3ea12f56fac0f69351b385a93694e4f313&scene=21#wechat_redirect)

![](157-这款 Linux、数据库、Redis、MongoDB 统一管理平台，有点牛逼！/img_022.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
