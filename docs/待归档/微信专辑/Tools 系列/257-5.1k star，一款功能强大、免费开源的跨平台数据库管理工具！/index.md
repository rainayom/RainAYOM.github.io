---
title: "5.1k star，一款功能强大、免费开源的跨平台数据库管理工具！"
author: "民工哥技术之路"
date: 2024-09-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247563524&idx=1&sn=7f2c135f42b5099219af6059c7e99814&chksm=e9199c18de6e150e5f51f9cde37090cf260e947eee197b7c84878b1a636be28354fa762cf9a3#rd
tags: [wechat]
---
我们做 IT 行业的，工作始终绕不开数据库，所以，一款得心应手的、好用实用的数据库管理软件也是至关重要的。前面也推荐了不少有收费、开源的软件，大家可以点击文末 Tools 专栏查看，好不好用，只能看使用者的使用习惯与适合不适合。

今天，民工哥给大家推荐一款牛 X 的数据库管理工具：DbGate！

## DbGate 简介

DbGate 是一款功能强大且免费开源的跨平台数据库管理工具，它支持多种数据库类型，包括 MySQL、PostgreSQL、SQL Server、MongoDB、SQLite 等，同时也支持 Oracle、Amazon Redshift、CockroachDB、MariaDB 等数据库。

![](assets/img_002.png)

DbGate 可以在 Windows、Linux、Mac 等多种操作系统上运行，且提供了诸如数据编辑、SQL脚本预览、表结构对比和同步、ER图、以及JSON查看等功能。还可以作为 Web 应用程序使用，为用户提供了极大的灵活性和便利性。

## DbGate 功能特点

#### ![](assets/img_003.png) 跨平台兼容性

DbGate 支持多种操作系统，用户无需为不同的平台更换不同的数据库管理工具。

###### 支持平台

- Windows
- Windows Portable
- Linux: AppImage, Debian, Snap package,
- Linux ARM
- macOS Intel
- macOS Apple Silicon
- Docker
- NPM package

#### 多数据库支持

DbGate 支持多种数据库类型和连接方式，包括直接连接、通过SSH隧道连接以及SSL方式连接，同时支持同时处理多个数据库连接。

#### 丰富的管理功能

DbGate 提供了数据导入/导出、表结构管理、SQL查询执行等丰富的数据库管理功能，并支持数据同步功能，可以轻松实现不同数据库或表之间的数据同步。

#### 高级功能

DbGate 还提供了一系列高级功能，如模式比较、可视化查询设计器、图表可视化、批量导出和导入功能等，以及ER图设计功能，可以帮助用户更好地理解和修改复杂的数据库结构。

#### 安全性

DbGate在数据传输和存储方面采取了多种安全措施，确保用户数据的安全性。

#### 可扩展性

DbGate 使用可扩展的插件架构，用户可以通过创建插件来扩展其功能，如导入/导出格式支持、数据库连接驱动支持等。

## 安装使用

#### 安装

访问 DbGate 官方网站（https://dbgate.org/download/），选择需要安装服务器对应的操作系统进行下载。

![](assets/img_004.png)

###### Windows 和 MacOS

Windows 和 MacOS 系统可直接下载相关的安装，按照操作提示进行安装，完成后，可直接双击桌面快捷方式启动 DbGate。

###### Linux

访问官方下载并解压 AppImage 文件。然后给 AppImage 文件添加执行权限：

```
chmod +x ./dbgate-x.x.x.AppImage
```

执行：

```
./dbgate-x.x.x.AppImage
```

###### Docker

拉取最新 Docker 镜像

```
docker pull dbgate/dbgate
```

启动容器：

```
docker run -p 8080:8080 dbgate/dbgate
```

访问 http://localhost:8080 来登录 Web 版 DbGate。

#### 使用

###### 数据库连接

支持通过 SSH 隧道进行连接，支持 SSL，允许同时使用多个数据库连接。

![](assets/img_005.png)

数据编辑器

![](assets/img_006.png)![](assets/img_007.png)

SQL 编辑器与生成器

![](assets/img_008.png)![](assets/img_009.png)![](assets/img_010.png)

数据导入与导出

![](assets/img_011.png)![](assets/img_012.png)![](assets/img_013.png)

NoSQL 数据库支持

![](assets/img_014.png)

SQL/MongoDB 查询生成器

![](assets/img_015.png)![](assets/img_016.png)

扩展插件

![](assets/img_017.png)

其他高级功能

![](assets/img_018.png)

![](assets/img_019.png)![](assets/img_020.png)

Web 应用程序配置、授权

![](assets/img_021.png)![](assets/img_022.png)

用户与连接管理

![](assets/img_023.png)![](assets/img_024.png)

## 总结

DbGate 是一款功能强大、免费开源且易于使用的跨平台数据库管理工具，它支持多种数据库类型和丰富的管理功能，为用户提供了极大的便利性和灵活性。

无论是数据库管理员还是开发人员，都可以通过 DbGate 来高效地管理和操作数据库。

地址：https://github.com/dbgate/dbgate
