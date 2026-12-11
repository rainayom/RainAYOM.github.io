---
title: "每天学一个 Linux 命令（102）：tac"
author: "民工哥技术之路"
date: 2021-04-07
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=3&sn=aed085c1bf6edd4f68ab7c3cf33bf9ec&chksm=e918c9ccde6f40dab747dd00998cd64b95820d505b3a6c23e2f4422d5aa4a0454656bbb023c3#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

tac 命令用于按相反顺序逐行连接和打印文件内容。

和 cat 命令一样，将每个文件连接到标准输出，但顺序相反，逐行打印，首先打印最后一行。这对于检查按时间顺序排列的日志文件很有用（例如），其中文件的最后一行包含最新的信息。

## 语法格式

```
tac [OPTION] ... [FILE] ... 
```

## 选项说明

```
-b          #在之前而不是之后连接分隔符
-r          #将分隔符作为基础正则表达式（BRE）处理
-s          #使用STRING作为分隔符代替默认的换行符
--help      #显示帮助信息并退出
--version   #显示版本信息并退出
```

## 应用举例

反向输出一个文件，从最后一行开始到第一行（与cat对比显示）

```
[root@centos7 ~]# tac test.txt 
This is also also a test line
This is also a test line
This is also a test line
This is a test line
This is a test line
This is a test line
[root@centos7 ~]# cat test.txt 
This is a test line
This is a test line
This is a test line
This is also a test line
This is also a test line
This is also also a test line
```

[每天学一个 Linux 命令（98）：crontab](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=2&sn=a1011bb3c9b37c2785de7d09e181d103&chksm=e918c9bade6f40ac2394e0f462155e09c1e1579c63cd45803282105de2a6814737e006908892&scene=21#wechat_redirect)

[每天学一个 Linux 命令（99）：nohup](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=3&sn=07e44cd596c8354808f45db9911fd331&chksm=e918c9bade6f40ac42f47a04a30c656801a6eddffff168e1ee54830ef90fa6a5b933efe1d4ca&scene=21#wechat_redirect)

[每天学一个 Linux 命令（100）：iotop](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=3&sn=24939d9a3f73b48f49f3af1353b3f0b7&chksm=e918c9acde6f40badfeb2654c42cfc5d6af59f5e20a14d78984b4209b783b28b5fdb076aed81&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

# [实用！这 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)

[武汉最最最牛逼的 IT 公司全在这了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=1&sn=8d90fa979f92f2f4f641863d4779f170&chksm=e918c9bade6f40acddff99aad278f1e54ba544276cb6355c43dd757f728e79fb771a0ce382a8&scene=21#wechat_redirect)

[牛逼！一款可实现安全、自动化跨网络访问的神器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=1&sn=69bce32b01208be7edd49ec6926d7660&chksm=e918ce9dde6f478b7532a49d110eab526746198c78ddbae9527a06c35fa727af536688cfec5f&scene=21#wechat_redirect)

[全网最新、最详细的无坑部署最小化 K8S 集群教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[技术公司与非技术公司的区别，太真实了…](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511070&idx=1&sn=44f42ef70fa3cc3535c5173f4423588d&chksm=e918c902de6f401467329a87d6ac615cdbe8167b236d78ef5f4e5d4d7516c3b5c67d2e2e6bf8&scene=21#wechat_redirect)

[重磅！华为突发巨变](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=1&sn=837ac4d6d94de567e674e9e2f6524272&chksm=e918c942de6f40541e6d59797530f1ea8f33723e256cbc26887b70c23c25f138dcd91d25f245&scene=21#wechat_redirect)

[CTO说了，再发现谁用kill -9关闭程序就开除](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=1&sn=363e5f956b959f4899f4ea358e8f424f&chksm=e918ce5ede6f4748d2d8159205a5261b995871c121aeb8220553c50364fcc49dc19745bb480e&scene=21#wechat_redirect)

[精心整理！面试必问的 kafka 知识点](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511053&idx=2&sn=94e494c5bedf0da4ba422420cacb3ed7&chksm=e918c911de6f400737153e871fef36244dea9c2d7ee423ba89e27b659750b158a7b99aee7213&scene=21#wechat_redirect)

[MySQL 与 PostgreSQL 比较，哪个更好、用哪个？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=2&sn=9f3a189bb1e9b9215bafbee6b2490079&chksm=e918c9acde6f40ba730d3d7db0870cba987ab92e9ba2947f4974e21001ff0aaa6cfb582da4cf&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
