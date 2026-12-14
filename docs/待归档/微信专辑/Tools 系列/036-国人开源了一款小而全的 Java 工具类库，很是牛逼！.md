---
title: "国人开源了一款小而全的 Java 工具类库，很是牛逼！"
author: "民工哥技术之路"
date: 2020-12-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=4&sn=4011750ee360ab2115fdb9286e58f893&chksm=e918b330de6f3a26cf80eff924c5805d80c96e8083f0b4528c3dfc6d20eff7cf39e14f6a603f#rd
tags: [wechat]
---
点击▲ “Java编程鸭”关注并标星

最近看到了一款小而全的 Java 工具类库：Hutool，Github 已经接近 14K Star 了，想必一定很优秀，现在推荐给大家，很多轮子不要再造了！

## Hutool 是什么

Hutool 是一个 Java 工具包类库，它可以对文件、流、加密解密、转码、正则、线程、XML等JDK方法进行封装，组成各种 Utils 工具类。

Hutool 即是 Hu（谐音“糊涂”） + tool，前者致敬作者 “前任公司”，后者为工具之意，谐音“糊涂”，寓意追求“万事都作糊涂观，无所谓失，无所谓得”的境界。

## Hutool如何改变我们的coding方式

Hutool的目标是使用一个工具方法代替一段复杂代码，从而最大限度的避免“复制粘贴”代码的问题，彻底改变我们写代码的方式。

**以计算MD5为例：**

【以前】打开搜索引擎 -> 搜“Java MD5加密” -> 打开某篇博客-> 复制粘贴 -> 改改好用

【现在】引入Hutool -> SecureUtil.md5()
Hutool的存在就是为了减少代码搜索成本，避免网络上参差不齐的代码出现导致的bug。

是不是很香，再也不要到处找这些工具类代码了，关注公众号Java技术栈在后台回复工具可以获取我往期推荐的真香工具。

## 包含组件

一个Java基础工具类，对文件、流、加密解密、转码、正则、线程、XML等JDK方法进行封装，组成各种Util工具类，同时提供以下组件：

| 模块 | 介绍 |
| --- | --- |
| hutool-aop | JDK动态代理封装，提供非IOC下的切面支持 |
| hutool-bloomFilter | 布隆过滤，提供一些Hash算法的布隆过滤 |
| hutool-cache | 简单缓存实现 |
| hutool-core | 核心，包括Bean操作、日期、各种Util等 |
| hutool-cron | 定时任务模块，提供类Crontab表达式的定时任务 |
| hutool-crypto | 加密解密模块，提供对称、非对称和摘要算法封装 |
| hutool-db | JDBC封装后的数据操作，基于ActiveRecord思想 |
| hutool-dfa | 基于DFA模型的多关键字查找 |
| hutool-extra | 扩展模块，对第三方封装（模板引擎、邮件、Servlet、二维码、Emoji、FTP、分词等） |
| hutool-http | 基于HttpUrlConnection的Http客户端封装 |
| hutool-log | 自动识别日志实现的日志门面 |
| hutool-script | 脚本执行封装，例如Javascript |
| hutool-setting | 功能更强大的Setting配置文件和Properties封装 |
| hutool-system | 系统参数调用封装（JVM信息等） |
| hutool-json JSON | 实现 |
| hutool-captcha | 图片验证码实现 |
| hutool-poi | 针对POI中Excel和Word的封装 |
| hutool-socket | 基于Java的NIO和AIO的Socket封装 |

## 安装

Maven 在项目的 pom.xml 的 dependencies 中加入以下内容:

```
<dependency>
    <groupId>cn.hutool</groupId>
    <artifactId>hutool-all</artifactId>
    <version>5.3.10</version>
</dependency>
```

Gradle：

```
compile 'cn.hutool:hutool-all:5.3.10'
```

这个类库还是咱国人程序员们开源的：

![](036-国人开源了一款小而全的 Java 工具类库，很是牛逼！/img_003.png)

Hutool 也欢迎任何人为Hutool添砖加瓦，贡献代码，不过作者是一个强迫症患者，为了照顾病人，需要提交的pr（pull request）符合一些规范。

## Github和官方网址：

Github：

> https://github.com/looly/hutool

官方网址：

> https://hutool.cn

```
END
看完本文有收获？请转发分享给更多人关注「Java编程鸭」，提升Java技能关注Java编程鸭微信公众号，后台回复：码农大礼包 可以获取最新整理的技术资料一份。涵盖Java 框架学习、架构师学习等！文章有帮助的话，在看，转发吧。谢谢支持哟 (*^__^*）
