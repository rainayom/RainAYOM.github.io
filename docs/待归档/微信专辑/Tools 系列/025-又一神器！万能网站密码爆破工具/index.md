---
title: "又一神器！万能网站密码爆破工具"
author: "民工哥技术之路"
date: 2020-07-31
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247496956&idx=1&sn=7cae30e8c443d9672915fa10af962eea&chksm=e91891e0de6f18f6d28cb5aea5387a7431e32208e519941054992eece31f6eb9b1cd5d7256c3#rd
tags: [wechat]
---
在Web渗透测试中有一个关键的测试项：密码爆破。

目前越来越多的网站系统在登录接口中加入各式各样的加密算法，依赖于BurpSuite中的那些编码方式、Hash算法已经远远不够，这里给大家介绍一款支持AES/RSA/DES(即将支持)加密算法，甚至可以直接将加密算法的js运行与BurpSuite中的插件：BurpCrypto。

## 安装

BurpCrypto可从其官方Github页面进行下载已编译好的版本，或下载源代码本地编译，然后在BurpSuite的扩展列表中添加插件即可。

## 使用方法

BurpCrypto安装完成后会在BurpSuite中添加一个名为BurpCrypto的选项卡，打开选项卡可进入不同加密方式的具体设置界面。

## AES加密

![](assets/img_002.jpeg)

常见的加密插件往往只提供一个Processor，此插件设计了多Processor功能，可以添加多个Processor，同时运行多个不同加密方式、不同密钥的测试器。

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

在测试器中选择刚刚创建的Processor

![](assets/img_005.jpeg)

下面直接点击Start Attack即可。

## 找的密文对应的明文

BurpSuite中有一个饱受诟病的问题，在测试器的测试结果中，无法显示原始Payload，也就是字典内容。

该插件具有内置数据库功能，只要是通过该插件生成的密文内容，都可以使用插件中提供的“Get PlainText”功能找回原始Payload。

![](assets/img_006.jpeg)

![](assets/img_007.jpeg)

## ExecJs功能

该插件对于不支持的加密算法也提供了一种变通方法，使用者可根据不同网站使用的加密方法提取其加密的核心函数，并将核心函数稍作加工即可加入本插件中使用。

此处演示使用的是某网站使用的特殊版本的MD5算法。

![](assets/img_008.jpeg)

![](assets/img_009.jpeg)

然后像AES模块一样添加Processor即可，使用方式也类似与AES模块。

![](assets/img_010.jpeg)

![](assets/img_011.jpeg)

> 该插件的的官方Github为：https://github.com/whwlsfb/BurpCrypto

牛不牛逼？？还不给我点个**在看**与**转发分享**支持一下！！！

> *本文作者：whw1sfb*

> *原文：**https://www.freebuf.com/sectool/238272.html*

> *免责声明：本文中提到工具与测试方法仅供研究学习使用，请遵守《网络安全法》等相关法律法规。*

end

最新整理的 **2TB** 干货资源，包括但不限于：**Linux****运维**、**架构师、大数据、Docker、数据库、redis、MongoDB、电子书、Java、机器学习、BAT面试精讲视频**等。在公众号对话框回复「**1024****」**即可免费获取！！
