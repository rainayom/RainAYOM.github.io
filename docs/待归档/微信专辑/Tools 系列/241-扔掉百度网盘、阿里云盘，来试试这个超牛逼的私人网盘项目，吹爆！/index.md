---
title: "扔掉百度网盘、阿里云盘，来试试这个超牛逼的私人网盘项目，吹爆！"
author: "民工哥技术之路"
date: 2024-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247552185&idx=1&sn=ef45ccedf548aa5cc159f9b65bab0da9&chksm=e91869a5de6fe0b33d15f503c93c9fd722c78ba79875e2d5f106ee0560a0707f468185c623e9#rd
tags: [wechat]
---
网盘系统已成为我们日常生活和工作中不可或缺的一部分。喜欢收藏小电影的老司机都知道，常用的百度网盘，动不动要开会员（还不停的涨价），要么就限速，属实烦人。

今天，**民工哥给大家分享一款开源免费的网盘项目：Cloudreve！我们自己干一个网盘出来自己用，不香吗？**

**项目地址我放在文末了**，需要的自取哈！

## Cloudreve 简介

Cloudreve 是一个开源的云盘系统（基于 Go 语言开发），可以帮助用户快速搭建起兼备自用或公用的网盘服务。它具有多种存储策略的支持、虚拟文件系统等特性，提供了灵活的文件管理体验。

![](assets/img_001.png)

用户可以将多个Cloudreve实例组成主从集群，将文件、离线下载任务分配到不同的服务器处理。同时，Cloudreve还支持对接多种外部存储提供商，上传/下载均支持客户端直传，无需服务器中转。

![](assets/img_002.png)

## Cloudreve 特色及优势

- 多种存储策略支持：Cloudreve支持多种存储策略，包括本机、从机、七牛、阿里云OSS、腾讯云 COS、又拍云、OneDrive (包括世纪互联版)等，方便用户进行灵活的文件管理。
- 虚拟文件系统：Cloudreve采用了虚拟文件系统，可以方便地对文件进行分类、整理和组织，同时还支持在线预览功能。
- 灵活的文件管理体验：Cloudreve提供了强大的文件管理功能，包括拖拽上传、下载限速、多文件打包下载等，使用户可以更加方便地管理自己的文件。
- 多用户、多权限设置：Cloudreve支持多用户、多权限设置，可以方便地管理不同用户组和用户的权限，保证数据的安全性。
- 自定义配色、黑暗模式：Cloudreve提供了自定义配色的功能，支持黑暗模式，可以根据用户的喜好进行个性化设置。
- 免费开源：Cloudreve是开源的软件，用户可以免费使用并根据自己的需求进行定制开发。
- 跨平台：Cloudreve可以在多个操作系统上运行，包括Linux、Windows和MacOS等。
- 强大的社区支持：Cloudreve有一个活跃的开源社区，用户可以在社区中寻求帮助、交流经验，也可以为社区贡献自己的力量。

## Cloudreve 部署

选择自己的操作系统对应的版本下载安装包进行安装。环境要求 Go >= 1.18, node.js, yarn，用户需自行提前安装所需环境。

![](assets/img_003.png)

###### Linux 系统安装

```
#下载
wget https://github.com/cloudreve/Cloudreve/releases/download/3.8.3/cloudreve_3.8.3_linux_amd64.tar.gz
#解压
tar -zxvf cloudreve_3.8.3_linux_amd64.tar.gz
#配置权限
chmod +x ./cloudreve
#启动
./cloudreve
```

###### Windows 系统

直接下载安装，解压之后，双击.exe文件运行安装即可。

## Cloudreve 使用

Cloudreve 默认会监听5212端口。你可以在浏览器中访问http://服务器IP:5212进入 Cloudreve。

![](assets/img_004.png)

**注**：Cloudreve 在首次启动时，会创建初始管理员账号，请注意保管管理员密码，此密码只会在首次启动时出现。如果您忘记初始管理员密码，需要删除同级目录下的cloudreve.db，重新启动主程序以初始化新的管理员账户。

###### 登录后的界面

![](assets/img_005.png)

###### 文件上传

![](assets/img_006.png)拖拽上传，点+号上传都可以。

###### 挂载

![](assets/img_007.png)

###### 打包下载

![](assets/img_008.png)

## 总结

Cloudreve是一个功能强大的开源云盘系统，具备多种存储策略支持、虚拟文件系统、灵活的文件管理体验、多用户多权限设置、自定义配色和黑暗模式等特点。它可以方便地管理文件、设置权限，还支持跨平台运行和社区贡献。

Cloudreve是免费开源的，为用户提供了灵活、高效、安全的云存储解决方案。

项目地址：https://github.com/cloudreve/Cloudreve
