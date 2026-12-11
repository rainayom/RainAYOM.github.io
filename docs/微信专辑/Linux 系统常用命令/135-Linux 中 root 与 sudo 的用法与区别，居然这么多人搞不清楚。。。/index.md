---
title: "Linux 中 root 与 sudo 的用法与区别，居然这么多人搞不清楚。。。"
author: "民工哥技术之路"
date: 2023-03-20
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537082&idx=1&sn=9b8b6659547b31a9c97c1c7f5e16d570&chksm=e91834a6de6fbdb04eb2e1d73537b6ea3e3db8619525df5e716d653a46e9f25f5a7f5df0bdf5#rd
tags: [wechat]
---
**点****![](assets/img_001.gif)******关注**公众号，回复“****1024****”获取****2TB****学习资源！**

Linux 下面有两个概念可能大家接触的比较多，一个是 sudo 命令，还有一个是 root 账户。[Sudo](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523399&idx=2&sn=0a9312db7cfebf131a8824155bd1b5f5&chksm=e918f95bde6f704dea721e505a78342db7b8ec9af2ea3c58ffd39ac35d4cb9da0b15dda453fa&scene=21#wechat_redirect)命令可以以最高权限执行命令，而 root 账户下所有命令都有最高权限，也就是相当于所有命令都默认加了 sudo。

那么 sudo 和 root 的区别到底是什么呢，为什么我们建议使用 sudo 而不是直接使用 root 账户？在本教程中，您将了解 root 访问、[sudo](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509442&idx=3&sn=b356c2a3d76c7eba7f1211d43ad8faa6&chksm=e918c0dede6f49c869b7cac255007c236c5aeaab37eb440b4306cb0f82aca313d5159b9b10d8&scene=21#wechat_redirect) 命令、如何使用 sudo 运行命令以及 sudo 访问和 root 之间的区别。

## 什么是 root？

root 是指 Linux 等类 Unix 系统中的超级用户帐户。它是用于系统管理的系统上具有最高访问权限的特权帐户。此根/超级用户帐户的用户标识符 (UID) 为零，无论帐户名称如何。

root 用户拥有整个系统的完全权限（root 特权）。它可以做诸如修改系统的核心部分、升级系统、更改系统配置以及启动、停止和重新启动所有正在运行的系统服务之类的事情。

以 root 身份登录（使用 su -）时，终端命令提示符符号从

```
$ echo 'You are in a normal shell'
```

变成

```
# echo 'This is a root shell'
```

在某些系统（如 Ubuntu）上，root 用户默认被锁定。（备注：搬瓦工并不会锁定，但是腾讯云默认会锁定）。推荐：[120 个《 必知必会的 Linux 系统常用命令 》.PDF](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512706&idx=1&sn=1b08f117cf789992979dc63ca7e8a832&chksm=e918d79ede6f5e88544cc5b892c434b49c06d9a8181add6c62fa531dab01adf8091e1790ab34&scene=21#wechat_redirect)

## 什么是 Sudo？

`sudo` (superuser do) 命令是一个`命令行实用程序`，它允许用户以 root 或其他用户身份执行命令。它提供了一种有效的方式来授予某些用户适当的权限以使用特定的系统命令或以 root 用户身份运行脚本。

虽然有点类似于 su 命令，但 [sudo](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512892&idx=2&sn=9c86c0c7b3def46250ce2805cfc359b6&chksm=e918d620de6f5f360912b33c1384e4c516060308d31c61cae98d775d181c4432ab7fe499b57e&scene=21#wechat_redirect) 的不同之处在于它默认需要用户的密码进行身份验证，而不是 su 需要的目标用户的密码。Sudo 也不会产生 root shell；相反，它以提升的权限运行程序或命令，不像 su，它产生一个 root shell。

使用 sudo，系统管理员可以执行以下操作：

- 授予用户或用户组以提升或 root 权限运行某些命令的能力。
- 查看每个使用 sudo 的用户的用户 ID 的日志。
- 控制用户可以在主机系统上使用什么命令。

Sudo 会记录在 /var/log/auth.log 文件中执行的所有命令和参数的日志，可以在出现故障时进行分析。推荐：[120 个《 必知必会的 Linux 系统常用命令 》.PDF](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512706&idx=1&sn=1b08f117cf789992979dc63ca7e8a832&chksm=e918d79ede6f5e88544cc5b892c434b49c06d9a8181add6c62fa531dab01adf8091e1790ab34&scene=21#wechat_redirect)

## sudoers 文件

[sudo](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484298&idx=1&sn=f3cf87c32ff14b33eb03b9f50f4ff770&chksm=e91b6696de6cef8004a03aff5ac609d8a8f125a5071cd6aa059ab56b46009bd671c2bdafd93b&scene=21#wechat_redirect) 使用默认的 sudoers 安全策略，并保留一个特殊的配置文件 /etc/sudoers。该文件可用于控制访问权限和密码提示超时。

注意：您必须具有提升的权限才能查看 sudoers 文件

打开 /etc/sudoers 文件；它应该是这样的：

```
# This file MUST be edited with the 'visudo' command as root.
#
# Please consider adding local content in /etc/sudoers.d/ instead of
# directly modifying this file.
#
# See the man page for details on how to write a sudoers file.
#
Defaults        env_reset
Defaults        mail_badpass
Defaults        secure_path="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/
sbin:/bin"
# Host alias specification
# User alias specification
# Cmnd alias specification
# User privilege specification
root    ALL=(ALL:ALL) ALL
# Allow members of group sudo to execute any command
%sudo   ALL=(ALL:ALL) ALL
# See sudoers(5) for more information on "@include" directives:
@includedir /etc/sudoers.d
```

其中这行：

```
root         ALL=(ALL:ALL)ALL
```

意味着 root 用户拥有无限的权限并且能够在系统上运行任何命令。

```
%sudo ALL=(ALL:ALL)ALL
```

允许组 sudo 的所有成员执行任何命令。

`注意`：sudoers 文件中的 ‘%’ 代表一个组，而不是注释。

从 /etc/sudoers 文件的第一行可以看出：

```
# This file MUST be edited with the 'visudo' command as root
```

不要尝试直接编辑 sudoers 文件。使用具有 root 权限的 visudo 命令。

使用 sudo 运行命令很简单，只需要在命令前面加上 sudo 即可：

```
$ sudo command
```

一般来说会提示输入密码，输入密码后回车即可。

```
$ sudo command
[sudo]  password for user:
```

## Sudo 对比 Root

最小权限原则是一种信息和计算机安全概念，它认为授予程序和用户执行任务所需的最少或最低限度的权限。

以 root 用户登录后，输入到终端的每一条命令都以系统最高权限运行，违反了最小权限原则。像 rm 这样的简单命令可用于删除核心根目录或文件，而不会在意外时提示用户。例如，如果您尝试使用以下命令删除 /etc 之类的根目录：

```
$ rm -rf /etc
```

当您以普通用户身份登录时，您将被拒绝许可。当以 root 身份登录时，不会显示任何提示，并且整个文件夹将被删除 – 这很可能会破坏您的系统，因为运行系统所需的特殊配置文件存储在 /etc 目录中。您也可能最终错误地格式化磁盘，并且系统不会提示您。推荐：[120 个《 必知必会的 Linux 系统常用命令 》.PDF](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512706&idx=1&sn=1b08f117cf789992979dc63ca7e8a832&chksm=e918d79ede6f5e88544cc5b892c434b49c06d9a8181add6c62fa531dab01adf8091e1790ab34&scene=21#wechat_redirect)

此缺陷还扩展到以 root 身份运行代码或应用程序；应用程序中的一个小错误可能会删除一些系统文件，因为该应用程序是在最高权限下运行的。

Sudo 提供细粒度的访问控制。它仅向需要它的特定程序授予提升的权限。您知道哪个程序以提升的权限运行，而不是使用 root shell（以 root 权限运行每个命令）。

Sudo 也可以配置为以另一个用户身份运行命令，指定允许哪些用户和组使用 sudo 运行命令，或者通过编辑 sudoers 文件设置以 root 权限运行程序的超时。

因此，**不建议使用 root shell 运行命令（[sudo 授权需谨慎，否则亲人两行泪！6 个超实用使用技巧](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512892&idx=2&sn=9c86c0c7b3def46250ce2805cfc359b6&chksm=e918d620de6f5f360912b33c1384e4c516060308d31c61cae98d775d181c4432ab7fe499b57e&scene=21#wechat_redirect)）**，因为您破坏系统的机会要高得多。如果您需要更高权限或 root 权限来运行命令，请**使用 sudo 确保只有该命令以 root 权限运行。**

> *来源：https://vps.yangmao.info/233140.html*

![](assets/img_002.png)

![](assets/img_003.png)

[ChatGPT 团队阵容揭秘！太强了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537050&idx=1&sn=551625b8751b09f6a37bb6a0cf6813f6&chksm=e9183486de6fbd90b54da18d4603236ac8ad946d99fbb8d3ce18e9186d0d6f4a5106abbdc8ab&scene=21#wechat_redirect)

[Docker 翻脸，不再开源！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537032&idx=1&sn=848247c22b29d083d02ff7b52ff81e82&chksm=e9183494de6fbd82d1a542ef2d51af9a2b875641b92f3760136999cab437d017e2122fca8c2f&scene=21#wechat_redirect)

[戴尔 PC 将完全退出中国！完整时间表曝光](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537018&idx=1&sn=2856adc59743506644f1279ac8f1afd3&chksm=e9183466de6fbd7034542091d8bef47f04545c7ab43103ba438f5c474967a2ea37856d465741&scene=21#wechat_redirect)

[看了这篇文章！我才知道 mv 命令的真正使用方法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536979&idx=1&sn=e15a6dfbb315ddac1392fdf623330d2a&chksm=e918344fde6fbd59e4ee757e809680e2767d6719c2716f5a19ba69f5b53385da8fb47589c550&scene=21#wechat_redirect)

[GPT-4 震撼发布！史上最强模型，强大到感觉自己快失业了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536939&idx=1&sn=b5911f077d6b5309bab038b5b1c715c9&chksm=e9183437de6fbd21ce0c510fb8a60d9d4cf7ade0d99be8590c9db942ef0d38b7f1d6bc7fe270&scene=21#wechat_redirect)

[偷偷爆料下 955 不加班公司名单（2023 年最新版！）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536867&idx=1&sn=446fbaa17fe4e6a72b335a6f8db2e5df&chksm=e91835ffde6fbce900c325e4a47a8d5da54539f2ea6fd24a0d92ba9409c8ffaae3b415167995&scene=21#wechat_redirect)

[这才是横跨三大操作系统的终极神器！太太太好用了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536857&idx=1&sn=4833cb5b7b69e3e5fb2d6de68ffd96ce&chksm=e91835c5de6fbcd3ff3759adc5e7357ceb7a403801b41f022ab4aef43bf01d3e9b2f66dde521&scene=21#wechat_redirect)

![](assets/img_004.png)

PS：因为公众号平台更改了推送规则，如果不想错过内容，记得读完点一下**“****在看****”**，加个**“****星标****”**，这样每次新文章推送才会第一时间出现在你的订阅列表里。点**“****在看****”**支持我们吧!
