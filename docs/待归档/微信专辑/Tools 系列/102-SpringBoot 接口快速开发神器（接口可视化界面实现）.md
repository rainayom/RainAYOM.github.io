---
title: "SpringBoot 接口快速开发神器（接口可视化界面实现）"
author: "民工哥技术之路"
date: 2021-12-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247525479&idx=2&sn=9a364e2584583ab8b886107576f7414a&chksm=e918017bde6f886d728cf9d02e973e3a8c690734bb741a27bbd06fd859d1f180cea0b7bfea88#rd
tags: [wechat]
---
## 简介

magic-api 是一个基于Java的接口快速开发框架，编写接口将通过magic-api提供的UI界面完成，自动映射为HTTP接口，无需定义Controller、Service、Dao、Mapper、XML、VO等Java对象即可完成常见的HTTP API接口开发

## 特性

- 支持MySQL、MariaDB、Oracle、DB2、PostgreSQL、SQLServer 等支持jdbc规范的数据库
- 支持非关系型数据库Redis、Mongodb
- 支持集群部署、接口自动同步。
- 支持分页查询以及自定义分页查询
- 支持多数据源配置，支持在线配置数据源
- 支持SQL缓存，以及自定义SQL缓存
- 支持自定义JSON结果、自定义分页结果
- 支持对接口权限配置、拦截器等功能
- 支持运行时动态修改数据源
- 支持Swagger接口文档生成
- 基于magic-script脚本引擎，动态编译，无需重启，实时发布
- 支持Linq式查询，关联、转换更简单
- 支持数据库事务、SQL支持拼接，占位符，判断等语法
- 支持文件上传、下载、输出图片
- 支持脚本历史版本对比与恢复
- 支持脚本代码自动提示、参数提示、悬浮提示、错误提示
- 支持导入Spring中的Bean、Java中的类
- 支持在线调试
- 支持自定义工具类、自定义模块包、自定义类型扩展、自定义方言、自定义列名转换等自定义操作

## 快速开始

###### maven引入

```
<!-- 以spring-boot-starter的方式引用 -->
<dependency>
 <groupId>org.ssssssss</groupId>
    <artifactId>magic-api-spring-boot-starter</artifactId>
    <version>1.7.1</version>
</dependency>
```

###### 修改application.properties

```
server.port=9999
#配置web页面入口
magic-api.web=/magic/web
#配置文件存储位置。当以classpath开头时，为只读模式
magic-api.resource.location=/data/magic-api
```

###### 在线编辑

访问http://localhost:9999/magic/web进行操作

###### 文档/演示

- 文档地址：https://ssssssss.org
- 在线演示：https://magic-api.ssssssss.org
- 示例项目

###### 项目截图

| ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_001.png) | ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_002.gif) |
| --- | --- |
| ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_003.gif) | ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_004.gif) |
| ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_005.png) | ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_006.png) |
| ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_007.png) | ![](102-SpringBoot 接口快速开发神器（接口可视化界面实现）/img_008.png) |
