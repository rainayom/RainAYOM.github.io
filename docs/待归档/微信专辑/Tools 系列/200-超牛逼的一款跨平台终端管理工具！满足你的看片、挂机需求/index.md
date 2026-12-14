---
title: "超牛逼的一款跨平台终端管理工具！满足你的看片、挂机需求"
author: "民工哥技术之路"
date: 2023-04-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247538816&idx=1&sn=85a3a9eb1ba9063796109a3b1f012d5f&chksm=e9183d9cde6fb48ac7a1f43666240d5c57062d3f5290424e3423ea5d977adc40ddf25305ea45#rd
tags: [wechat]
---
## 简介

WoTerm 是一个强大牛B的开源终端。![](assets/img_002.png)跨平台远程管理工具，开箱即用，无需配置，安全稳定。

客户端代码已经全部开源，其所依赖的第三方代码均来自GitHub或CodeProject或其它开放社区，部份模块来自WoVNC。

Github地址：https://github.com/aoyiduo/woterm

#### 支持多系统平台

![](assets/img_003.png)

- Window7 / window8 / window10+
- CentOS / Ubuntu
- MacOS
- Android

历史版本下载：http://down.woterm.com

## 安装

#### Linux系统

下载相应的安装包或绿色包，绿色包直接解压，然后在终端上执行runapp.sh脚本即可。

以`woterm-linux-x86_64-v9.23.1-202210291823.run`安装包为例。直接执行`bash woterm-linux-x86_64-v9.23.1-202210291823.run`文件，然后一路默认安装即可，然后在安装目录下执行`runapp.sh`脚本即可。

Ubuntu系统，正常情况下，在Lancher面板，能看到相应的快捷启动方式，如下图：![](assets/img_004.png)如果找不到该启动方式，可按下以方式解决：

- 1.如果是普通用户则打开~/.local/share/applications目录，找到WoTerm启动项，双击启动它。
- 2.如果是root用户，则打开/usr/share/applications目录，找到WoTerm启动项，双击启动它。

Centos7以上系统，正常情况下在【Applications】->【Internet】目录下，能看到快捷方式。![](assets/img_005.png)

#### 苹果系统

直接从官网上下载，双击目标文件进行安装。

因为woterm是没有进行应用签名，故从互联网下载此应用时，会被系统标记为非信任应用的属性，此时需要手动执行以解除此属性。解除此属性后，即可正常安装使用，没有解决此属性的，一般会报以下两种错误，如下图所示：![](assets/img_006.png)![](assets/img_007.png)

###### 解决办法如下

打开终端，进入系统的下载目录，如Download下，找到woterm的安装文件如`woterm-macosx-xxxx.dmg`。

执行如下指令：

```
xattr -d  com.apple.quarantine woterm-macosx-xxxx.dmg
```

如下图所示：![](assets/img_008.png)多次执行该命令后，会提示如下，则代表解除成功。

```
xattr: woterm-macosx-x86_64-xxx.dmg: No such xattr: com.apple.quarantine
```

## 功能描述

![](assets/img_009.png)

- 支持Windows / Linux / MacOSX。
- 支持主流的通迅协议，包括SSH1/SSH2/SFTP/RLOGIN/TELNET/SERIALlPORT/VNC/RDP等。
- 采用SQLite保存服务器相关数据，避免多进程下服务器内容变更而相互覆盖。
- 支持数据库备份和恢复以及多端数据同步，防止意外丢失。
- 支持选项卡浮动功能，方便多个窗口协作使用。
- 支持关键字搜索过滤，极速定位目标项。
- 支持中英文语言选择。
- 支持标准的VNC客户端，兼容各种通用的VNC服务端，与WoVNCServer搭配使用，可开启丰富的扩展功能，满足远程办公、看片、挂机、玩游戏等需求。
- 支持远程终端访问功能。

## 界面操作

#### 终端连接

支持7种不同类型的连接方式，而连接信息分为基本信息和更多信息。

基本信息，可根据类型选择相应变化，一般包括连接名称、主机地址、登录帐号和登录密码等常用信息。

###### SSH的连接信息

![](assets/img_010.png)

###### VNC的连接信息

![](assets/img_011.png)

#### 会话属性设置

![](assets/img_012.png)![](assets/img_013.png)

#### 上传下载

在终端方面，一共支持两种方式，分别是SFTP和ZModem，其中SFTP的传输效率最高，而ZModem能轻松突破多层跳板机及保垒机的限制。

###### SSH内嵌SFTP方式

![](assets/img_014.png)

###### 纯SFTP方式

![](assets/img_015.png)

###### ZModem方式

![](assets/img_016.png)

#### 窗口分割

终端相关的窗口均支持窗口分割，支持任意多个水平或垂值方向的窗口分割。SSH类型的窗口分割，为连接复用模式，减少登录次数。

![](assets/img_017.gif)

![](assets/img_018.png)

#### 跳板机配置

跳板机（ProxyJumper）：因为网络规划因素，普通主机不能直接访问服务器，需要通过一台前置服务器转发模式去访问。![](assets/img_019.png)

###### 假设如下

- 跳板机公网IP：212.10.33.23，内网IP为192.168.10.8
- 普通PC机为10.2.33.211
- 目标服务器IP：192.168.10.32
- 访问跳板机的帐号为test。
- 从跳板机访问目标服务器的帐号为abc。

第一步：创建与跳板机的连接信息，此创建与普通服务器创建无差异。![](assets/img_020.png)第二步：创建跳板机与服务器的连接信息，并在相应跳板机选项上选择所创建的跳板机。![](assets/img_021.png)

#### 浮动选项卡

浮动选项卡，即是把当前选项卡内容在独立的弹出窗口中显示，使其具备与系统其它窗口一样的属性如最大化、最小化、关闭等。

![](assets/img_022.gif)

此项功能是非常实用，它方便你参考或对比等的多窗口协同工作。

取消浮动功能，让你轻松将多个窗口收纳在一个主窗口内，减少系统任务栏的占用。

工具栏自动隐藏：进入浮动模式后，工具栏会滑动隐藏，鼠标移动到边缘时，会滑出工具栏，不打扰用户的正常使用。

在选项卡右键菜单功能中或终端右键功能菜单中找到【浮动此选项卡】![](assets/img_023.png)浮动后的将会显示浮动工具栏，工具栏上的功能按钮项数量是根据选项卡的类型变化而变化，但至少也包括五项：取消浮动选项卡、最大化、最小化、关闭选项卡

#### 搜索过滤

关健字搜索过滤，再多的记录，也能极速定位。
