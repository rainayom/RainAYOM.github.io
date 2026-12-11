---
title: "每天学一个 Linux 命令（94）：hostname"
author: "民工哥技术之路"
date: 2021-04-02
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511053&idx=3&sn=2bd692f4697cb4eab0ad358d387e5680&chksm=e918c911de6f40077c35d22d083a0ece685c64a7e792336ed36819a808866048fc15ede47f13#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

**推荐阅读：**[每天学一个 Linux 命令（93）：exec](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=3&sn=2ef3f6baa35a709933053b15e03b51ef&chksm=e918ce9dde6f478be7219941b366b31335271102f3d9d007f172cc46e9d0d66ee4091e17722e&scene=21#wechat_redirect)

## 命令简介

hostname 命令用于显示或设置系统主机名。

在使用 hostname 命令设置主机名后，系统并不会永久保存新的主机名，重新启动机器之后还是原来的主机名。如果需要永久修改主机名，需要同时修改 /etc/hosts 和 /etc/sysconfig/network 的相关内容。

## 语法格式

```
hostname [-v] [-b|--boot] [-F|--file file name] [hostname]
```

## 选项说明

```
-v  #详细信息模式
-a  #显示主机别名
-d  #显示DNS域名
-f  #显示FQDN名称
-i  #显示主机的ip地址
-s  #显示短主机名称，在第一个点处截断
-y  #显示NIS域名
```

## 应用举例

```
[root@centos7 ~]# hostname
centos7
[root@centos7 ~]# hostname CentOS7
[root@centos7 ~]# hostname
CentOS7
```

临时生效，重启后失效。

[每天学一个 Linux 命令（90）：kill/killall](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510814&idx=2&sn=b0aebfe296b400ab5bf6615c99f0c36c&chksm=e918ce02de6f4714c068f10eca942958277e6458d2ee4e2e647bcc0a0f1061b4dee6f9b968b2&scene=21#wechat_redirect)

[每天学一个 Linux 命令（91）：nc](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=3&sn=3fafcfa47ed69fba7579da3441a1a9f8&chksm=e918ce5ede6f474866d6ff6a24f36b68d8406cf466c3be0d93e108ec3cf142b4755b1cd04b2b&scene=21#wechat_redirect)

[每天学一个 Linux 命令（92）：chkconfig](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=3&sn=55d3729c07e9b0a838d3261c3b1ddc26&chksm=e918ce6fde6f4779d09aa82ecc62eb84176e5a3764d325a4c283d1f6bff5415ae1c8bf7aa70d&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[牛逼！一款可实现安全、自动化跨网络访问的神器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=1&sn=69bce32b01208be7edd49ec6926d7660&chksm=e918ce9dde6f478b7532a49d110eab526746198c78ddbae9527a06c35fa727af536688cfec5f&scene=21#wechat_redirect)

[全网最新、最全，无坑部署最小化 K8S 集群](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[CTO说了，再发现谁用kill -9关闭程序就开除](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=1&sn=363e5f956b959f4899f4ea358e8f424f&chksm=e918ce5ede6f4748d2d8159205a5261b995871c121aeb8220553c50364fcc49dc19745bb480e&scene=21#wechat_redirect)

[再见 RPM/DEB/TAR！下一代全平台安装程序来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=1&sn=6fb606c8eeeb1ef96f74f9a10e05709e&chksm=e918cfbcde6f46aadc21ce1cd6a2033cda3e39106ce842a1e7145e8e4695a701ad7f9c918e5b&scene=21#wechat_redirect)

[从零开始掌握 HAProxy，也不难嘛！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=1&sn=6f304c49aaee84e414736550e0f905a5&chksm=e918cf10de6f4606e9536eac44c255ed08ed29dde5cfab1a73c15f3a4526d96bb279b0145a6c&scene=21#wechat_redirect)

[Kubernetes 集群管理工具 K9S](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=2&sn=202da04302a9c2d1e14d709f3a833b06&chksm=e918ce9dde6f478b9b83c31898277473b747c6719bbbf81ad95350695201e619e4eb4379ead7&scene=21#wechat_redirect)

[进程、线程、进程池、进程三态、同步、异步、并发、并行、串行](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=2&sn=f4754da52826380256c45dd85c6b6461&chksm=e918ce6fde6f477943a0d26d5ea699ee6cedecccd46a18d295894f077d6a7a0edb6e0492d715&scene=21#wechat_redirect)

[带你尝鲜！史上最轻量 Kubernetes 发行版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=2&sn=da57a46e7c0c472c71bce4823413659b&chksm=e918ce5ede6f474870b7e7d00f7c6152b760944100db7666a2fae673308184349723e1a411cb&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
