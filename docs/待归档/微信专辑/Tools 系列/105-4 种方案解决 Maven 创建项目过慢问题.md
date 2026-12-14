---
title: "4 种方案解决 Maven 创建项目过慢问题"
author: "民工哥技术之路"
date: 2021-12-23
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247525850&idx=2&sn=20f9eb09104cc05fb74ec64a64d89f62&chksm=e91800c6de6f89d0267b449c98c07847604ea60d580e5271a7c45d115a571713614dc0f0d2fb#rd
tags: [wechat]
---
在实际开发中，我们通常会用到maven的archetype插件（原型框架）来生成项目框架。但是无奈，创建时，总会卡在

[INFO] Generating project in Batch mode

等很久才构建完，有时还会报错，导致构建失败！

不多废话了，直接上解决办法吧：

## 解决办法1

在创建Maven项目时加上archetypeCatalog=internal参数，点击“+”添加参数archetypeCatalog=internal。如下：

![](105-4 种方案解决 Maven 创建项目过慢问题/img_001.png)

![](105-4 种方案解决 Maven 创建项目过慢问题/img_002.png)

## 解决办法2

在Maven的VM Options加上`-DarchetypeCatalog=internal`或`-DarchetypeCatalog=loca`l参数， 如下：`Settings -> Build, Execution, Deployment -> Build Tools -> Maven -> Runner -> VM Options`

![](105-4 种方案解决 Maven 创建项目过慢问题/img_003.png)

## 解决办法3

（1）准备archetype-catalog.xml文件

- 方式1：通过浏览器查看http://repo1.maven.org/maven2/archetype-catalog.xml页源码，复制到本地，命名为archetype-catalog.xml。
- 方式2：通过命令行 curl http://repo1.maven.org/maven2/archetype-catalog.xml > archetype-catalog.xml

![](105-4 种方案解决 Maven 创建项目过慢问题/img_004.png)

（2）将上述文件archetype-catalog.xml放置到maven的默认路径下

注意，这不是指的安装路径，而是mvn运行时默认的存放repository的路径，一般在用户根目录下的一个隐藏目录，~/.m2。如果做过更改，可以在maven的设置文件中查看具体在哪个位置，设置文件在maven安装目录/config/settings.xml中。

![](105-4 种方案解决 Maven 创建项目过慢问题/img_005.png)

（3）在构建时，在archetype:generate后加上 -DarchetypeCatalog=local参数。IDE如eclipse和idea，都是可以在创建maven工程时设置构建参数的。

## 解决方法4

修改下载下来的maven目录下面conf/settings.xml文件,修改镜像源,使用国内阿里巴巴的镜像源;

```
<mirror>
        <id>alimaven</id>
        <name>aliyun maven</name>
        <url>http://maven.aliyun.com/nexus/content/groups/public/</url>
        <mirrorOf>central</mirrorOf>        
</mirror>
```

![](105-4 种方案解决 Maven 创建项目过慢问题/img_006.png)

## 测试一下：

![](105-4 种方案解决 Maven 创建项目过慢问题/img_007.png)

再测试一次：我的天啊，1.146 s完成。

![](105-4 种方案解决 Maven 创建项目过慢问题/img_008.png)

希望能给大家带来帮助吧！

> *来源：blog.csdn.net/qq_45459315/**article/details/112696376*
