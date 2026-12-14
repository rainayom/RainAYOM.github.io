---
title: "干掉 Swagger-ui ！试试这个新工具"
author: "民工哥技术之路"
date: 2021-07-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247519137&idx=1&sn=b1b72d49ebfd6aa056acbec2a773242d&chksm=e918eebdde6f67ab5c69ab59f940dee1a153b4da4ea3860cf1d661b5693cbc568f05b414e159#rd
tags: [wechat]
---
## 介绍

knife4j是为Java MVC框架集成Swagger生成Api文档的增强解决方案（在非Java项目中也提供了前端UI的增强解决方案），前身是swagger-bootstrap-ui,取名knife4j是希望她能像一把匕首一样小巧,轻量,并且功能强悍!

![](076-干掉 Swagger-ui ！试试这个新工具/img_001.png)

## 开源仓库

- Github

https://github.com/xiaoymin/swagger-bootstrap-ui

- 码云

https://gitee.com/xiaoym/knife4j

## 功能特性

- 简洁
- 个性化配置
- 增强

## 功能预览

###### 在线预览

http://knife4j.xiaominfo.com/doc.html

- 选择不同接口

![](076-干掉 Swagger-ui ！试试这个新工具/img_002.png)

- Authorize

![](076-干掉 Swagger-ui ！试试这个新工具/img_003.png)

- swagger实体

包含了swagger实体的相关信息

![](076-干掉 Swagger-ui ！试试这个新工具/img_004.png)

- swagger全局设置

全局参数设置

![](076-干掉 Swagger-ui ！试试这个新工具/img_005.png)

![](076-干掉 Swagger-ui ！试试这个新工具/img_006.png)

- 离线文档导出

Knife4j提供导出4种格式的离线文档(Html\Markdown\Word\Pdf)

![](076-干掉 Swagger-ui ！试试这个新工具/img_007.png)

- 个性化设置

![](076-干掉 Swagger-ui ！试试这个新工具/img_008.png)

- api文档

![](076-干掉 Swagger-ui ！试试这个新工具/img_009.png)

- 搜索功能

![](076-干掉 Swagger-ui ！试试这个新工具/img_010.png)

## 使用简介

###### 项目结构

![](076-干掉 Swagger-ui ！试试这个新工具/img_011.png)

###### 目前主要的模块

目前主要的模块包括：

```
knife4j  #为Java MVC框架集成Swagger的增强解决方案
knife4j-admin  #云端Swagger接口文档注册管理中心,集成gateway网关对任意微服务文档进行组合集成
knife4j-extension  #chrome浏览器的增强swagger接口文档ui,快速渲染swagger资源
knife4j-service  #为swagger服务的一系列接口服务程序
knife4j-front #knife4j-spring-ui的纯前端静态版本,用于集成非Java语言使用
swagger-bootstrap-ui  #knife4j的前身,最后发布版本是1.9.6
```

###### 单纯皮肤增强

不使用增强功能,纯粹换一个swagger的前端皮肤，这种情况是最简单的,你项目结构下无需变更

可以直接引用swagger-bootstrap-ui的最后一个版本1.9.6或者使用knife4j-spring-ui

###### 老版本引用

```
<dependency>    
  <groupId>com.github.xiaoymin</groupId>    
  <artifactId>swagger-bootstrap-ui</artifactId>    
  <version>1.9.6</version>
</dependency>
```

###### 新版本引用

```
<dependency>    
  <groupId>com.github.xiaoymin</groupId>    
  <artifactId>knife4j-spring-ui</artifactId>    
  <version>${lastVersion}</version>
</dependency>
```

Spring Boot项目单体架构使用增强功能

在Spring Boot单体架构下,knife4j提供了starter供开发者快速使用

```
<dependency>    
  <groupId>com.github.xiaoymin</groupId>    
  <artifactId>knife4j-spring-boot-starter</artifactId>    
  <version>${knife4j.version}</version>
</dependency>
```

该包会引用所有的knife4j提供的资源，包括前端Ui的jar包

###### Spring Cloud微服务架构

在Spring Cloud的微服务架构下,每个微服务其实并不需要引入前端的Ui资源,因此在每个微服务的Spring Boot项目下,引入knife4j提供的微服务starter

```
<dependency>    
  <groupId>com.github.xiaoymin</groupId>    
  <artifactId>knife4j-micro-spring-boot-starter</artifactId>    
  <version>${knife4j.version}</version>
</dependency>
```

在网关聚合文档服务下,可以再把前端的ui资源引入

```
<dependency>    
   <groupId>com.github.xiaoymin</groupId>    
   <artifactId>knife4j-spring-boot-starter</artifactId>    
   <version>${knife4j.version}</version>
</dependency>
```

## 总结

针对knife4j的总结，无非就是牛逼来形容，切实的解决了swagger ui不够友好的问题，而且还可以集成到其他语言的api项目中，真真切切的需要感谢开发作者提供了这么好的工具供我们使用，小伙伴是不是心动了，赶紧去试试吧！enjoy it！

> 内容来源：https://gitee.com/xiaoym/knife4j

我的新书：[《 Linux系统运维指南 》已出版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247492869&idx=1&sn=d67ca32ea64135145d748217730924ac&chksm=e9188019de6f090fab0a479e67dcf03fa82b7069e71e2ca5600b5b99d805356dcea52ff2ee50&scene=21#wechat_redirect)
