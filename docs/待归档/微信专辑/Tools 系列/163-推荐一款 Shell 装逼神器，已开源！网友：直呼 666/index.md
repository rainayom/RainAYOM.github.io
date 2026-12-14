---
title: "推荐一款 Shell 装逼神器，已开源！网友：直呼 666"
author: "民工哥技术之路"
date: 2022-10-11
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533618&idx=1&sn=c0e5c71bc36a75cc898428b17b6476ed&chksm=e918212ede6fa838b8d7b5394ed22b3e4f8af8619f4da2138090b84242f582c77142805b2a58#rd
tags: [wechat]
---
我要给大家介绍一个生产力工具(装逼神器)Shell，它叫Nushell，它是用Rust写的，安全性提高的同时，Bug率也降低了，NuShell 专注于实现以下目标：

- 1、创建具有现代感的灵活的跨平台Shell
- 2、允许你将命令行应用程序与可理解数据结构的Shell进行混合和匹配
- 3、具有现代命令行应用程序提供的用户体验优化

目前，NuShell 已经在Github上标星20.5K+，（详情：github.com/nushell/nushell）

在 Linux / macOS 系统上运行 NuShell 的最简单快捷的方法是从crates.io安装 ，或从我们的Github 发布页面下载预构建的二进制文件。

对于任何 Linux 发行版来说，最理想的安装方法是二进制方法。我们将使用 curl 工具获取最新版本，下载然后解压缩文件以获得 Nushell 二进制文件。

## 安装开发人员工具

Ubuntu / Debian：

```
sudo apt updatesudo apt install pkg-config libssl-dev -ysudo apt install libxcb-composite0-dev libx11-dev -y
```

基于 RHEL 的系统：

```
sudo yum install libxcb openssl-devel libX11-devel -y
```

苹果系统：

```
brew install openssl cmake
```

###### 在 Linux 上安装 Nushell

下载最新的二进制归档文件：

```
cd /tmpcurl -s  https://api.github.com/repos/nushell/nushell/releases/latest | grep browser_download_url |  cut -d '"' -f 4 | grep '\linux.tar.gz' | wget -i -
```

解压下载的文件：

```
tar -xvf nu_*_linux.tar.gz
```

将二进制文件复制到您的 PATH：

```
sudo mv nu_*_linux/nushell-*/nu /usr/local/bin
```

Nushell将在启动时在您的 PATH中查找插件。虽然Nushell在没有它们的情况下会有一些功能，但要获得完整的功能，你需要将它们复制到您的路径中，以便加载它们。

```
sudo mv nu_*_linux/nushell-*/nu_plugin* /usr/local/bin
```

Fedora 用户可以使用COPR repo安装Nushell：

```
sudo dnf copr enable atim/nushell -y && sudo dnf install nushell -y
```

###### 在 macOS 上安装 Nushell

对于二进制安装方法，请使用 brew：

```
$ brew install nushell
```

从二进制文件手动安装

在 macOS 系统上运行以下命令来下载 Nushell 的最新版本：

```
cd /tmpcurl -s  https://api.github.com/repos/nushell/nushell/releases/latest | grep browser_download_url |  cut -d '"' -f 4 | grep '\macOS.zip' | wget -i -
```

解压下载的文件：

```
unzip nu_*_macOS.zip
```

将nu二进制文件复制到你的PATH：

```
sudo mv nu_*_macOS/nushell-*/nu /usr/local/bin
```

复制Nu插件：

```
sudo mv nu_*_macOS/nushell-*/nu_plugin* /usr/local/bin
```

###### 在Docker运行Nushell

如果你是windows用户，那么，建议你直接在Docker运行体验就好了，几句命令就搞定了，命令如下：

```
docker run -it quay.io/nushell/nu:latest
```

![](assets/img_003.png)

## 将用户 Shell 设置为 Nushell

创建一个名为techviewleo的新用户：

```
$ sudo adduser techviewleoAdding user `techviewleo' ...
Adding new group `techviewleo' (1000) ...
Adding new user `techviewleo' (1000) with group `techviewleo' ...
Creating home directory `/home/techviewleo' ...
Copying files from `/etc/skel' ...
New password:
Retype new password:
passwd: password updated successfully
Changing the user information for techviewleoEnter the new value, or press ENTER for the default
      Full Name []:    
      Room Number []:
      Work Phone []:    
      Home Phone []:    
      Other []:
Is the information correct? [Y/n] y
```

将用户默认 shell 设置为 Nu：

```
sudo chsh -s /usr/local/bin/nu techviewleo
```

切换到创建的用户帐户：

```
$ su - techviewleo
Password:
Welcome to Nushell 0.28.0 (type 'help' for more info)
/home/techviewleo>
```

测试 ls 命令在 Nushell 中的工作方式：

```
$ su - techviewleo
Password:
Welcome to Nushell 0.28.0 (type 'help' for more info)
/home/techviewleo>
```

运行效果展示：

![](assets/img_004.gif)

收集整理于 https://github.com/nushell/nushell，转载请注明出处。

![](assets/img_005.png)

![](assets/img_006.png)

[别再用 XShell 了！这款 SSH 工具绝对惊艳，还支持网页版](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533605&idx=1&sn=86b157b5becb7896b9a102cf8a4fae26&chksm=e9182139de6fa82fd84bfdfe0140200902bde21104784af28e17719327244fdc3c9d1d97c3f0&scene=21#wechat_redirect)

[不会这 9 种常用的软件工具！你敢说你会网络安全？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533576&idx=1&sn=9172b806e84188b39f053760d1e3dd93&chksm=e9182114de6fa80278542671fdd245e57abfe4cf3ed10d7ca9dea70ac9075b25a17886b29db3&scene=21#wechat_redirect)

[5年工作经验，Docker几种网络模式都说不清，你敢信？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533557&idx=1&sn=d17a4c8e65d5ac2fe3b8d9c6c2fd149c&chksm=e91826e9de6fafffafa5f03fcb58806f654dd4c3a3f30b5ff115ea091063931a9d2bd0e05b1f&scene=21#wechat_redirect)

[这是要起飞？打破网盘下载限制！110Mb/s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533541&idx=1&sn=9c3da109596e1ca796d269477f0f3c9d&chksm=e91826f9de6fafef3ad45555fb1bfcf570cef44b09b578be310d9aa9b3f18af0fbaa64bcc5f2&scene=21#wechat_redirect)

[2022 年最佳 15 款监控工具！你不可错过](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533521&idx=1&sn=a445d07935703a2584d8ee6d661ab2c6&chksm=e91826cdde6fafdbaea1124ac27985c3d0d35e974064dcd7b9e55feacacaa1802561f007957e&scene=21#wechat_redirect)

[面试被问了几百遍的QPS、TPS、RT ！你还不清楚？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533474&idx=1&sn=5d714dcfab64f941343898adb311eb54&chksm=e91826bede6fafa81b75aaa9642b132f5be30f67a118ff773f97fd9849ccb83bceb1ff268b43&scene=21#wechat_redirect)

[不会 find 命令这 7 种用法！你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533470&idx=1&sn=50ed612bfbed6d88812526539a38a1d9&chksm=e9182682de6faf94fdfde05ee56a401301bf05fc23d116bbc638d97c17ba7ca73330121f4f47&scene=21#wechat_redirect)

![](assets/img_007.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
