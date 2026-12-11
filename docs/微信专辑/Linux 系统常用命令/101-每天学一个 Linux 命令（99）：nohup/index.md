---
title: "每天学一个 Linux 命令（99）：nohup"
author: "民工哥技术之路"
date: 2021-04-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=3&sn=07e44cd596c8354808f45db9911fd331&chksm=e918c9bade6f40ac42f47a04a30c656801a6eddffff168e1ee54830ef90fa6a5b933efe1d4ca#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

nohup 命令用于将进程放后台运行（不挂断）。

## 命令语法

```
nohup Command [ Arg … ] [ & ]
```

## 选项说明

```
--help    #打印帮助信息并退出
--version  #打印版本信息并退出
```

## 应用举例

后台运行

```
[root@centos7 ~]# nohup java -server -Xms128M -Xmx512M -XX:MetaspaceSize=128M -jar test.jar $1 $2 $3 &
```

执行test.sh 脚本，并重定向输入到 test.log 文件

```
[root@centos7 ~]# nohup /scripts/test.sh > test.log 2>&1 &

2>&1 解释
#将标准错误 2 重定向到标准输出 &1 ，标准输出 &1 再被重定向输入到 test.log 文件中。
0 – stdin (standard input，标准输入)
1 – stdout (standard output，标准输出)
2 – stderr (standard error，标准错误输出)
```

[每天学一个 Linux 命令（96）：ntpdate](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=2&sn=58489095bb20a8fcab577664fc011db6&chksm=e918c942de6f40548e7d9c1d643848a1cb4765f365e8d67914edee88070850696301eeefd3e2&scene=21#wechat_redirect)

[每天学一个 Linux 命令（97）：jobs](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=3&sn=d91c1da76d5b113837989b25ebd7d973&chksm=e918c942de6f4054c73af7c3026fac84ff71e94749f821b00519ad5106b3d8e4dda5aa9de437&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[重磅！华为突发巨变](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=1&sn=837ac4d6d94de567e674e9e2f6524272&chksm=e918c942de6f40541e6d59797530f1ea8f33723e256cbc26887b70c23c25f138dcd91d25f245&scene=21#wechat_redirect)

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
