---
title: "这款 Web SSH 客户端工具超牛逼！爱了"
author: "民工哥技术之路"
date: 2021-04-08
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e#rd
tags: [wechat]
---
## webssh简介

这个工具是使用Python开发，可以从下面地址了解详情。

官网：https://pypi.org/project/webssh/

webssh这个工具可以干啥？？

在linux机器上安装python环境，并且使用命令pip3 install webssh,装上这个模块

我们就可以在浏览器web页面登录我们的linux机器，是不是很强大！

## 功能

- 支持SSH密码验证，包括空密码。
- 支持SSH公钥认证，包括DSA RSA ECDSA Ed25519密钥。
- 支持加密密钥。
- 支持两要素身份验证（基于时间的一次性密码）
- 支持全屏终端。
- 终端窗口可调整大小。
- 自动检测ssh服务器的默认编码。
- 现代浏览器支持Chrome，Firefox，Safari，Edge，Opera。

![](057-这款 Web SSH 客户端工具超牛逼！爱了/img_002.png)

## 安装

```
pip3 install webssh
```

## 运行服务

```
# 直接运行wssh，使用默认8888端口
wssh

# 通过绑定IP地址和端口启动
wssh --address='192.168.83.129' --port=8888
wssh --address='0.0.0.0' --port=8888

# 通过绑定IP地址和端口启动，只允许本地地址访问
wssh --address='127.0.0.1' --port=8888
```

## 启动服务效果

![](057-这款 Web SSH 客户端工具超牛逼！爱了/img_003.png)

## 使用

打开浏览器，输入 http://192.168.83.129:8888

![](057-这款 Web SSH 客户端工具超牛逼！爱了/img_004.png)

点击Connect

![](057-这款 Web SSH 客户端工具超牛逼！爱了/img_005.png)

注意

服务启动后，可以通过 http://192.168.83.129:8888/ 或 http://localhost:8888 来访问。

页面会要求输入要登录的机器名，端口，用户和密码，然后就可以SSH到指定机器了。

若要使用root用户登录Webssh,必须修改配置文件 vim /etc/ssh/sshd_config

注释掉 #PermitRootLogin without-password 添加PermitRootLogin yes

```
# Authentication:
LoginGraceTime 120

#PermitRootLogin prohibit-password
PermitRootLogin yes
StrictModes yes
```

然后重启服务即可。

之前也推荐过一款国人用JAVA开发的SSH工具：[这款国产SSH客户端很牛逼！网友直呼：666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=2&sn=d402aa5009f17a34196322e76fe007f4&chksm=e918bfcbde6f36dd2d88c9a049f063472fa8a4bb4c41968f72a96603c82f6de6355f979cd157&scene=21#wechat_redirect)

> *链接：https://www.cnblogs.com/yunwangjun-python-520/p/10386660.html**作者：Mr_Yun*

![](057-这款 Web SSH 客户端工具超牛逼！爱了/img_006.jpeg)

![](057-这款 Web SSH 客户端工具超牛逼！爱了/img_007.jpeg)

![](057-这款 Web SSH 客户端工具超牛逼！爱了/img_008.jpeg)

# [超实用！送你 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)
