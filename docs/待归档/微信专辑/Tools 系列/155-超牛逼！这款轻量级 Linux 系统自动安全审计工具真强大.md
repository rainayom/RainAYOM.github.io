---
title: "超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大"
author: "民工哥技术之路"
date: 2022-08-15
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532276&idx=1&sn=79f7de8707d519ed093bc7ef5d26e599&chksm=e9181be8de6f92fee7f1e30b3a749960dd71fbbcfbbab509071fb0ade302d723064f0ab8d564#rd
tags: [wechat]
---
Lynis 是Unix/Linux等操作系统的一款安全审计工具，它可以发现基于Linux系统中的恶意软件和安全漏洞。Lynis是免费开源的服务器审计工具，一旦审计完成，我们可以审查结果、警告和建议，然后我们可以根据它实现我们的安全策略。它将显示一个报告，该报告可以被分成几个部分。![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_002.png)通常我们在Linux服务器上运行很多东西，比如网络服务、数据库服务、电子邮件服务、FTP服务等等。通过**在所有Linux机器上进行自动的安全审计和渗透测试**，Lynis可以简化管理员的工作，很大程度上解放我们的双手。

## 环境

- Centos 8
- lynis-3.0.0

## 安装Lynix

Lynis是一款轻量级的软件，它不会破坏系统，也不会影响Linux系统上的任何应用程序或服务。首先，我们将为Lynis的安装创建一个目录，进入该目录，wget下载最新的Lynis源代码：

```
[root@localhost ~]# mkdir /usr/local/lynis
[root@localhost ~]# cd /usr/local/lynis/
[root@localhost lynis]# wget https://downloads.cisofy.com/lynis/lynis-3.0.0.tar.gz
```

![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_003.png)解压压缩包，进入解压出来的目录

```
[root@localhost lynis]# tar xvf lynis-3.0.0.tar.gz 
[root@localhost lynis]# cd lynis
```

运行lynis显示帮助信息。具有管理员权限的用户可以运行该脚本，所有日志和输出将保存在`/var/log/lynis.log`文件中：

```
[root@localhost lynis]# ./lynis
```

![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_004.png)

## 开始审计并查找漏洞

执行本地安全扫描，所以使用`audit system`参数来扫描整个系统。运行下面的命令来启动对整个系统的审计：

```
[root@localhost lynis]# ./lynis audit system
```

或者

```
[root@localhost lynis]# ./lynis audit system --wait 
```

`--wait`选项：等待用户按回车键显示下一节的报告。

有时我们不想扫描或审计整个系统的应用程序或服务，所以我们可以按类别审计自定义应用程序。我们可以先列出所有的组，然后选择需要审计或扫描的组。

```
[root@localhost lynis]# ./lynis show groups
```

![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_005.png)现在我们将对`"kernel"`和`"firewalls"`进行简单的审计，我们将使用下面的命令。

```
[root@localhost lynis]# ./lynis --tests-from-group "kernel firewalls"
```

![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_006.png)要查看更多的lynis命令选项，请参考它的手册页：

```
[root@localhost lynis]# ./lynis --man
```

## 总结

Lynis是Unix/Linux等操作系统的一款安全审计工具，它可以发现基于Linux系统中的恶意软件和安全漏洞。

> *来自：https://www.jianshu.com/p/60dc50f87535**作者：易霂*

![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_007.png)

![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_008.png)

[刚刚！美国宣布断供 EDA！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532275&idx=1&sn=fe07c63853718e40de91bee3c4fc7ece&chksm=e9181befde6f92f96a3825789e24ce64e57d9595a41ad0106178c66fe4730ae7f89ceb08acd8&scene=21#wechat_redirect)

[腾讯下架了一款 7 年的产品](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532264&idx=1&sn=cb3617feb9cb4f2ddf14629b3eb61f74&chksm=e9181bf4de6f92e21351e78779f010f78b904675db82f30171e7e10782f616d441b7dd099c13&scene=21#wechat_redirect)

[公司新来一个同事，把 DataGrip 玩得炉火纯青！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532181&idx=1&sn=13943c344b1a4d271a35a573fe4f4903&chksm=e9181b89de6f929f3b59dfeb5ad06c06532d658227c71501d09b212202ffc6271671a5463a22&scene=21#wechat_redirect)

[通过脚本实现监控 SSL 证书到期微信通知](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532178&idx=1&sn=7fd1c4ec53d91c41762a29fb6bfe48af&chksm=e9181b8ede6f9298b085458ba6c012547a1afacf75116d694d8b63e07284f402fd450433401d&scene=21#wechat_redirect)

[新一代开源免费的轻量级 SSH 终端，非常炫酷好用！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532173&idx=1&sn=b3fbdb7da9619a29eeb02f6cc4cc2958&chksm=e9181b91de6f9287f98c17d2c041726a95e56888d77f916718b9ebfe60eaf8a64478218cfe8f&scene=21#wechat_redirect)

[这款可视化工具神器，更直观易用！太爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532146&idx=1&sn=a8b73495e4ff66eb938d5732cfb255da&chksm=e9181b6ede6f92789ff019826adfcb0354c2c6219a4aed659a354440f3b6a09655017b88c62e&scene=21#wechat_redirect)

[别再乱打日志了，这份日志规范，应有尽有！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532145&idx=1&sn=f99e62870c59080b9bf675344506658f&chksm=e9181b6dde6f927bb07903ae656941ba6d2d2fa752d76980214d47cf493f17bfa96832c753b3&scene=21#wechat_redirect)

![](155-超牛逼！这款轻量级 Linux 系统自动安全审计工具真强大/img_009.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
