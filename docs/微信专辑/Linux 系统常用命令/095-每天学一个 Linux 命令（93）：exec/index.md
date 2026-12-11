---
title: "每天学一个 Linux 命令（93）：exec"
author: "民工哥技术之路"
date: 2021-04-01
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=3&sn=2ef3f6baa35a709933053b15e03b51ef&chksm=e918ce9dde6f478be7219941b366b31335271102f3d9d007f172cc46e9d0d66ee4091e17722e#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

exec 命令用于调用并执行指定的命令。

exec 命令通常用在 Shell 脚本程序中，可以调用其他的命令。如果在当前终端中使用命令，则当指定的命令执行完毕后会立即退出终端。

## 语法格式

```
exec [-cl] [-a name] [command [arguments]]
```

## 选项说明

```
-c  #在空环境中执行指定的命令
-l  #在传递给command的第零个arg的开头放置一个破折号
-a  #Shell将name作为第零个参数传递给command
```

## 应用举例

输出指定信息

```
[root@centos7 ~]# echo "mingongge"
mingongge
[root@centos7 ~]# exec -c echo mingongge
mingongge
```

其它总结

```
exec ls      #在 shell 中执行 ls，ls 结束后不返回原来的 shell 中了
exec        #file 中的内容作为标准输入（替代 STDIN）
exec >file  #将标准输出写入file（替代STDOUT）
exec 3      #将 file 读入到文件描述符 3 中（此时，创建了文件描述符 3）
sort <&3    #将文件描述符3作为临时输入，用于 sort 排序
exec 4>file  #将写入文件描述符 4 中的内容写入 file 中（此时，创建了文件描述符 4）
ls >&4    #ls将不会有显示，直接写入文件描述符 4 中了，即上面的 file 中
exec 5<&4  #创建文件描述符 4 的拷贝文件描述符 5
exec 3<&-  #关闭文件描述符 3
```

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[超详细！无坑部署最小化 K8S 集群，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[CTO说了，再发现谁用kill -9关闭程序就开除](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=1&sn=363e5f956b959f4899f4ea358e8f424f&chksm=e918ce5ede6f4748d2d8159205a5261b995871c121aeb8220553c50364fcc49dc19745bb480e&scene=21#wechat_redirect)

[再见 RPM/DEB/TAR！下一代全平台安装程序来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=1&sn=6fb606c8eeeb1ef96f74f9a10e05709e&chksm=e918cfbcde6f46aadc21ce1cd6a2033cda3e39106ce842a1e7145e8e4695a701ad7f9c918e5b&scene=21#wechat_redirect)

[从零开始掌握 HAProxy，也不难嘛！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=1&sn=6f304c49aaee84e414736550e0f905a5&chksm=e918cf10de6f4606e9536eac44c255ed08ed29dde5cfab1a73c15f3a4526d96bb279b0145a6c&scene=21#wechat_redirect)

[进程、线程、进程池、进程三态、同步、异步、并发、并行、串行](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=2&sn=f4754da52826380256c45dd85c6b6461&chksm=e918ce6fde6f477943a0d26d5ea699ee6cedecccd46a18d295894f077d6a7a0edb6e0492d715&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[带你尝鲜！史上最轻量 Kubernetes 发行版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=2&sn=da57a46e7c0c472c71bce4823413659b&chksm=e918ce5ede6f474870b7e7d00f7c6152b760944100db7666a2fae673308184349723e1a411cb&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
