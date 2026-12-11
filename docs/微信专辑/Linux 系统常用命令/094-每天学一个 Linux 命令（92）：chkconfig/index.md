---
title: "每天学一个 Linux 命令（92）：chkconfig"
author: "民工哥技术之路"
date: 2021-03-31
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=3&sn=55d3729c07e9b0a838d3261c3b1ddc26&chksm=e918ce6fde6f4779d09aa82ecc62eb84176e5a3764d325a4c283d1f6bff5415ae1c8bf7aa70d#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

**推荐阅读：**[每天学一个 Linux 命令（91）：nc](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=3&sn=3fafcfa47ed69fba7579da3441a1a9f8&chksm=e918ce5ede6f474866d6ff6a24f36b68d8406cf466c3be0d93e108ec3cf142b4755b1cd04b2b&scene=21#wechat_redirect)

## 命令简介

chkconfig 命令用于管理Linux系统开机启动项

## 语法格式

```
chkconfig [options] 
```

## 选项说明

```
--add   #增加所指定的系统服务
--del  #删除所指定的系统服务
--level<等级代号>  #指定读系统服务要在哪一个执行等级中开启或关毕
```

缺省的运行级，RHS用到的级别如下：

- 0：关机
- 1：单用户模式
- 2：无网络支持的多用户模式
- 3：有网络支持的多用户模式
- 4：保留，未使用
- 5：有网络支持有X-Window支持的多用户模式
- 6：重新引导系统，即重启

运行级文件

每个被chkconfig管理的服务需要在对应的init.d下的脚本加上两行或者更多行的注释。第一行告诉chkconfig缺省启动的运行级以及启动和停止的优先级。如果某服务缺省不在任何运行级启动，那么使用-代替运行级。第二行对服务进行描述，可以用\跨行注释。

```
# chkconfig: 2345 10 90
# description: Activates/Deactivates all network interfaces configured to \
#       start at boot time.
```

## 应用举例

列出所有系统的服务

```
[root@centos7 ~]# chkconfig --list

Note: This output shows SysV services only and does not include native
      systemd services. SysV configuration data might be overridden by native
      systemd configuration.

      If you want to list systemd services use 'systemctl list-unit-files'.
      To see services enabled on particular target use
      'systemctl list-dependencies [target]'.

netconsole      0:off 1:off 2:off 3:off 4:off 5:off 6:off
network         0:off 1:off 2:on 3:on 4:on 5:on 6:off
```

其它实例

```
[root@centos7 ~]# chkconfig --add httpd        #增加httpd服务
[root@centos7 ~]# chkconfig --del httpd        #删除httpd服务
[root@centos7 ~]# chkconfig --level httpd 2345 on    #设置httpd在运行级别为2、3、4、5的情况下都是on（开启）的状态
[root@centos7 ~]# chkconfig --list httpd       #列出httpd服务设置情况
[root@centos7 ~]# chkconfig --level 35 httpd on #设定httpd在等级3和5为开机运行服务
[root@centos7 ~]# chkconfig httpd on    #设定httpd在各等级为on
 
[root@centos7 ~]# chkconfig –level redis 2345 on #把redis在运行级别为2、3、4、5的情况下都是on（开启）的状态
```

注意：增加一个服务时，这个服务启动脚本必须存放在 /etc/init.d/目录下。

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[CTO说了，再发现谁用kill -9关闭程序就开除](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=1&sn=363e5f956b959f4899f4ea358e8f424f&chksm=e918ce5ede6f4748d2d8159205a5261b995871c121aeb8220553c50364fcc49dc19745bb480e&scene=21#wechat_redirect)

[再见 RPM/DEB/TAR！下一代全平台安装程序来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=1&sn=6fb606c8eeeb1ef96f74f9a10e05709e&chksm=e918cfbcde6f46aadc21ce1cd6a2033cda3e39106ce842a1e7145e8e4695a701ad7f9c918e5b&scene=21#wechat_redirect)

[从零开始掌握 HAProxy，也不难嘛！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=1&sn=6f304c49aaee84e414736550e0f905a5&chksm=e918cf10de6f4606e9536eac44c255ed08ed29dde5cfab1a73c15f3a4526d96bb279b0145a6c&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[带你尝鲜！史上最轻量 Kubernetes 发行版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=2&sn=da57a46e7c0c472c71bce4823413659b&chksm=e918ce5ede6f474870b7e7d00f7c6152b760944100db7666a2fae673308184349723e1a411cb&scene=21#wechat_redirect)

[每天学一个 Linux 命令（91）：nc](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510850&idx=3&sn=3fafcfa47ed69fba7579da3441a1a9f8&chksm=e918ce5ede6f474866d6ff6a24f36b68d8406cf466c3be0d93e108ec3cf142b4755b1cd04b2b&scene=21#wechat_redirect)

[每天学一个 Linux 命令（72）：tcpdump](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510418&idx=2&sn=fea17a63f12102aa0b685f03fcc232b9&chksm=e918cc8ede6f459863bd6c826ea0ecddb89a83a8e9f5d6f67d597b4c00a9c14abb257b312825&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
