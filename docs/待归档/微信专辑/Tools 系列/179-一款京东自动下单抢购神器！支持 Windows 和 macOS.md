---
title: "一款京东自动下单抢购神器！支持 Windows 和 macOS"
author: "民工哥技术之路"
date: 2023-01-06
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534995&idx=1&sn=dbaff58ee0c923dbc66a636651b73f79&chksm=e9182c8fde6fa599ad9f17b7608ae619e1c3b5e0337c394c1c4152987cf90c4a784c3bcfcd77#rd
tags: [wechat]
---
今天给大家推荐一个京东抢购自动下单的工具，支持 Windows 和 macOS。![](179-一款京东自动下单抢购神器！支持 Windows 和 macOS/img_002.png)

## 关于项目

欢迎使用京东小猪手，当您在京东上想要购买的商品无货时，小助手可以帮助您全天候监听商品库存，并在有货时第一时间自动尝试下单，且下单成功后支持微信通知触达。![](179-一款京东自动下单抢购神器！支持 Windows 和 macOS/img_003.png)📢注意：由于货源有限，监听到货源后并不能保证一定下单成功，只能保证让你和全国黄牛站在同一起跑线上，剩下的交给奇迹。

###### ChangeList

- 2022-10-29
- 新增预售商品定金下单模式
- 切换库存查询方式（注意控制速度）

## 食用教程

目前该项目支持两种 `Shell 脚本` 和 `GUI 图形界面` 两种运行模式，目前 Shell 模式支持日志和微信通知，但还需一些额外配置，可根据自身条件选择启动方式。

###### Shell 脚本

安装运行环境

```
Python
```

安装第三方库

```
pip install -r requirements.txt
# or 
pip3 install -r requirements.txt
```

###### 修改配置

进入项目目录，找到 config.ini 文件，按照其中说明修改对于配置。

##### 运行脚本

修改项目主文件 JdBuyer.py 最后部分中 skuId 和 areaId。其余参数字请按注释自行选择修改

然后运行程序：

```
python JdBuyer.py
# or
python JdBuyer.py
```

###### GUI 图形界面

目前可支持 windows 和 macos，请到 release 下载对于文件：

windwos 下载 JdBuyerApp.zip，解压后双击运行其中可执行文件即可；macos 下载 JdBuyerApp.app，下载后直接双击运行即可。

###### 如何配置

运行程序后，可以看到一共有一下五个配置：![](179-一款京东自动下单抢购神器！支持 Windows 和 macOS/img_004.png)

注：所有配置均只会保存本地。

## 如何运行

当完成以上配置后，点击【开始】按钮即可，如果当前是未登陆状态，会自动弹出登陆二维码等待你打开京东APP扫码登录，登陆成功后会自动开始执行任务。

注：如长时间未登录提示二维码过期，点击【结束】按钮，重新【开始】即可。

项目地址：https://github.com/zas023/JdBuyer

![](179-一款京东自动下单抢购神器！支持 Windows 和 macOS/img_005.png)

![](179-一款京东自动下单抢购神器！支持 Windows 和 macOS/img_006.png)

[换掉 Notepad++！国产开源编辑器，横空出世！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534973&idx=1&sn=9ed84dc003a168e4ed14c6b2137fc922&chksm=e9182c61de6fa577f0c500a42bcbad8413b95d462cbbc76a9653765094603e310e7fda94d180&scene=21#wechat_redirect)

[网站总被攻击？写个自动封禁 IP 的脚本给你](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534948&idx=1&sn=d8a8a912ceb19e10586c146f602468d0&chksm=e9182c78de6fa56e41588fb92d3f73199c4cde73acd82a227c0667377117f1ca9c28b90f6441&scene=21#wechat_redirect)

[Docker Hub 成了危险的陷阱。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534917&idx=1&sn=18e3a39da7966efa09706f8eea27a358&chksm=e9182c59de6fa54f08ae3c4cfa2de7b9279beb712715af6693af09f0703ad4336c6fb330e8a5&scene=21#wechat_redirect)

[换掉 VMware？轻量级虚拟机，横空出世！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534902&idx=1&sn=5babd25d46b4a09e9baf8630b226d036&chksm=e9182c2ade6fa53cd5b2a5ccf2bb1f897a5f415ca9bd9964b8ac5f4f6595d74dfe12f34b91b9&scene=21#wechat_redirect)

[说实话，ES 真得牛逼！只是你不会用而已~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534900&idx=1&sn=ce26b84681adaa4334a2b8f41178f47a&chksm=e9182c28de6fa53e3a677b363f95401f9c1e64b91ee2b9716e5fe80bc1a68e887f3ecaddd2a6&scene=21#wechat_redirect)

[免费的 XShell 替代品，我推荐这 5 款，一个比一个香！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534899&idx=1&sn=c0e7cab9a394a5bf6143cc3d00279501&chksm=e9182c2fde6fa5395e7ab4676f9b9f4a8921b2e48ac27b01a40131a74efb14caf3c01effe168&scene=21#wechat_redirect)

![](179-一款京东自动下单抢购神器！支持 Windows 和 macOS/img_007.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
