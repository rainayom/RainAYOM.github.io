---
title: "每天学一个 Linux 命令（96）：ntpdate"
author: "民工哥技术之路"
date: 2021-04-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=2&sn=58489095bb20a8fcab577664fc011db6&chksm=e918c942de6f40548e7d9c1d643848a1cb4765f365e8d67914edee88070850696301eeefd3e2#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

ntpddate 命令用于使用网络计时协议（NTP）设置日期和时间。还可以用于同步时间，此命令需要具备root管理员权限才可执行。

```
[root@centos7 ~]# ntpdate
-bash: ntpdate: command not found
[root@centos7 ~]# yum install ntpdate -y
```

## 语法格式

```
ntpdate [ -b] [ -d] [ -s] [ -u] [ -aKeyid] [ -eAuthenticationDelay] [ -kKeyFile] [ -oVersion] [ -pSamples] [ -tTimeOut] Server...
```

## 选项说明

```
-aKeyid  #使用 Keyid 来认证全部数据包
-b       #通过调用 settimeofday 子例程来增加时钟的时间
-d       #指定调试方式
-eAuthenticationDelay   #指定延迟认证处理的时间秒数。
-oVersion      #指定使用的 NTP 版本实现
-pSamples      #指定从每个服务器获取的样本的数目
-s          #指定日志操作
-tTimeOut   #指定等待响应的时间
-u          #指定使用无特权的端口发送数据包
```

## 应用举例

同步时间

```
[root@centos7 ~]# date
Sun Mar 28 13:09:22 EDT 2021
[root@centos7 ~]# ntpdate 0.centos.pool.ntp.org
28 Mar 23:11:13 ntpdate[5516]: step time server 182.92.12.11 offset 36090.505486 sec
[root@centos7 ~]# date
Sun Mar 28 23:11:21 EDT 2021

[root@centos7 ~]# ntpdate 0.centos.pool.ntp.org
28 Mar 23:11:55 ntpdate[5519]: step time server 182.92.12.11 offset -0.722305 sec
[root@centos7 ~]# ntpdate asia.pool.ntp.org;hwclock -w
28 Mar 23:12:28 ntpdate[5520]: adjust time server 133.243.238.163 offset -0.013789 sec
```

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[技术公司与非技术公司的区别，太真实了…](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511070&idx=1&sn=44f42ef70fa3cc3535c5173f4423588d&chksm=e918c902de6f401467329a87d6ac615cdbe8167b236d78ef5f4e5d4d7516c3b5c67d2e2e6bf8&scene=21#wechat_redirect)

[牛逼！一款可实现安全、自动化跨网络访问的神器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=1&sn=69bce32b01208be7edd49ec6926d7660&chksm=e918ce9dde6f478b7532a49d110eab526746198c78ddbae9527a06c35fa727af536688cfec5f&scene=21#wechat_redirect)

[全网最新、最详细的无坑部署最小化 K8S 集群教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[CTO说了，再发现谁用kill -9关闭程序就开除](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=1&sn=363e5f956b959f4899f4ea358e8f424f&chksm=e918ce5ede6f4748d2d8159205a5261b995871c121aeb8220553c50364fcc49dc19745bb480e&scene=21#wechat_redirect)

[再见 RPM/DEB/TAR！下一代全平台安装程序来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=1&sn=6fb606c8eeeb1ef96f74f9a10e05709e&chksm=e918cfbcde6f46aadc21ce1cd6a2033cda3e39106ce842a1e7145e8e4695a701ad7f9c918e5b&scene=21#wechat_redirect)

[从零开始掌握 HAProxy，也不难嘛！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=1&sn=6f304c49aaee84e414736550e0f905a5&chksm=e918cf10de6f4606e9536eac44c255ed08ed29dde5cfab1a73c15f3a4526d96bb279b0145a6c&scene=21#wechat_redirect)

[精心整理！面试必问的 kafka 知识点](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511053&idx=2&sn=94e494c5bedf0da4ba422420cacb3ed7&chksm=e918c911de6f400737153e871fef36244dea9c2d7ee423ba89e27b659750b158a7b99aee7213&scene=21#wechat_redirect)

[带你尝鲜！史上最轻量 Kubernetes 发行版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=2&sn=da57a46e7c0c472c71bce4823413659b&chksm=e918ce5ede6f474870b7e7d00f7c6152b760944100db7666a2fae673308184349723e1a411cb&scene=21#wechat_redirect)

[Kubernetes 集群管理工具 K9S](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=2&sn=202da04302a9c2d1e14d709f3a833b06&chksm=e918ce9dde6f478b9b83c31898277473b747c6719bbbf81ad95350695201e619e4eb4379ead7&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
