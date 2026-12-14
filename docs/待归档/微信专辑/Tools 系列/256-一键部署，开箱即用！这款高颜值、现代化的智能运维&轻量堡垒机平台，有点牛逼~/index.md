---
title: "一键部署，开箱即用！这款高颜值、现代化的智能运维&轻量堡垒机平台，有点牛逼~"
author: "民工哥技术之路"
date: 2024-09-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247563301&idx=1&sn=9c818180138b593f1c97501e9146e310&chksm=e9199d39de6e142f28e9860d7af9db6c73727c02c06a6502d70218525adcc165f9cbffea07de#rd
tags: [wechat]
---
今天，民工哥给大家介绍一款高颜值、现代化的智能运维与轻量级堡垒机平台。

## Orion-Visor介绍

Orion-Visor是一款高颜值、现代化的智能运维与轻量级堡垒机平台，它以简洁直观的界面和丰富实用的功能集，重新定义了服务器运维的标准。

![](assets/img_002.png)

#### 产品特点

1.**一站式服务器运维解决方案**

- 提供资产管理、在线终端、文件管理和批量操作等一系列核心运维工具。
- 支持对资产进行分组，实现对主机、密钥和身份的统一管理和授权。

2.**强大的资产管理功能**

- 设备、密钥和身份认证管理一目了然，提高管理效率。

3.**高效在线终端**

- 集成SSH服务，支持快捷命令、自定义快捷键和主题风格，提升操作效率。

4.**文件管理**

- 支持远程主机SFTP大文件的批量上传、下载和在线编辑等操作，满足多样化文件处理需求。

5.**批量操作**

- 支持批量执行主机命令、多主机文件分发等功能，减少重复操作，提高工作效率。

6.**计划任务**

- 支持配置cron表达式，定时执行主机命令，实现自动化运维。

7.**安全可靠**

- 动态配置权限，记录用户操作日志，提供简单的审计功能，增强系统安全性。

## 技术架构

Orion-Visor 构建于成熟的技术栈之上，包括：

- **后端**：采用SpringBoot 2.7.17框架，确保系统的稳定性和扩展性。
- **数据库**：搭配MySQL 8.0+数据库，保障数据可靠性和高性能。
- **缓存**：使用Redis 6.0+作为缓存，增强系统性能。
- **前端**：采用Vue3 3.2.+结合Arco Design 2.55.0，带来美观且响应迅速的UI体验。

## 应用场景

1.**企业IT部门**：通过Orion-Visor，可以轻松管理大规模分布式服务器集群，实现资产的集中监控与快速响应。

2.**云服务提供商**：提供客户便捷的运维入口，简化远程访问控制，增强安全性。

3.**开发者与系统管理员**：日常运维工作如批量脚本执行、文件传输等变得简单快捷，极大提高工作效率。

## 安装与部署

Orion-Visor支持通过Docker进行快速部署

```
#拉取代码
git clone --depth=1 https://github.com/dromara/orion-visor
# 进入仓库目录
cd orion-visor
# 拉取远程镜像
docker compose pull
```

修改配置

```
# 创建名为 .env 的 .env.example 副本, 将其中的值删除以保持默认或将其修改为合适的的值
cp .env.example .env

# SERVICE_PORT            你希望服务监听的端口
# VOLUME_BASE             你希望数据持久化保存的目录, 如果不提前创建将以 docker 进程宿主身份创建 (通常是 root)

# MYSQL_HOST              mysql 服务所在的主机, 如果你没有现有的 MySQL 请保持值为 mysql, 如果你有自部署的请在 docker-compose.yml 中移除 services.mysql 以节约性能
# MYSQL_PORT              mysql 监听的端口
# MYSQL_DATABASE          mysql 数据库
# MYSQL_USER              mysql 用户名
# MYSQL_PASSWORD          mysql 用户密码
# MYSQL_ROOT_PASSWORD     mysql root 密码

# REDIS_HOST              redis 服务所在的主机, 如果你没有现有的 Redis 请保持值为 redis, 如果你有自部署的请在 docker-compose.yml 中移除 services.redis 以节约性能
# REDIS_PASSWORD          redis 密码

# SECRET_KEY              加密密钥
# DEMO_MODE               演示模式
```

启动服务

```
docker compose up -d
```

安装完成后，通过访问指定的IP地址和端口号（如http://localhost:1081/），即可开始使用Orion-Visor。

![](assets/img_003.png)

- 账号: admin
- 密码: admin

## 操作界面

登录后的界面如下：

![](assets/img_004.png)

![](assets/img_005.png)![](assets/img_006.png)![](assets/img_007.png)![](assets/img_008.png)![](assets/img_009.png)

## 总结

Orion-Visor 作为一款高颜值、现代化的智能运维与轻量级堡垒机平台，以其简洁直观的界面和丰富实用的功能集，受到了广大企业和开发者的青睐。它不仅能够提高运维效率，还能够增强系统安全性，是企业实现数字化转型的重要工具之一。

开源地址：https://github.com/dromara/orion-visor
