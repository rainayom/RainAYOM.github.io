---
title: "发现一款吊炸天的开源抓包工具，支持 Linux、Windows、Mac、Android 和 IOS，有点牛逼！"
author: "民工哥技术之路"
date: 2023-09-18
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544065&idx=1&sn=0ef09e49542b048098ad9fabfc719cad&chksm=e918481dde6fc10b7bd868889eca33ff811517d2832abeb4275dd681b7b1de1a7ea862b1bfb5#rd
tags: [wechat]
---
在日常的工作中，抓包分析也是一项必备技能，好用的工具更是能大大提高效率，简化一些繁琐的分析过程，所以，今天我给大家推荐一下我最近发现的一款非常牛逼的开源抓包工具：network_proxy_flutter。![](220-发现一款吊炸天的开源抓包工具，支持 Linux、Windows、Mac、Android 和 IOS，有点牛逼！/img_001.png)免费开源的 Http、Https 抓包工具，支持 Windows、Mac、Android、IOS, 全平台系统，使用 Flutter 框架开发。

支持手机扫码连接，不用手动配置 Wifi 代理，包括配置同步。所有终端都可以互相扫码连接转发流量。

默认 Https 不是开启的，需要点击加锁图标安装根证书后开启，因为不安转证书，https 会访问失败。

- Github 地址：https://github.com/wanghongenpin/network_proxy_flutter
- 国内下载地址：https://gitee.com/wanghongenpin/network-proxy-flutter/releases

备注：Mac 首次打开会提示已损坏，需要到系统偏好设置 - 安全性与隐私 - 允许任何来源。

- iOS美版香港AppStore下载地址或直接搜ProxyPin：https://apps.apple.com/app/proxypin/id6450932949
- iOS国内TF下载地址(有1万名额限制，满了会清理不使用的用户)：https://testflight.apple.com/join/gURGH6B4
- TG: https://t.me/proxypin_tg

注：由于是 ios 个人开发者账号  没法上架 AppStore, 后面可能会上架美版 AppStore。

- 接下来会持续完善功能和体验，模拟慢请求，UI 优化。
- 支持安卓微信小程序抓包，安卓分为系统证书和用户证书，下载的自签名根证书安装都是用户证书，微信不信任用户证书，不 Root 导致 Https 抓不了了，目前市场上所有抓包软件抓不了微信的包，后面单独做个运行空间插件，动态反编译修改配置，信任用户证书来解决。
- WebSocket 协议支持。

![](220-发现一款吊炸天的开源抓包工具，支持 Linux、Windows、Mac、Android 和 IOS，有点牛逼！/img_002.png)![](220-发现一款吊炸天的开源抓包工具，支持 Linux、Windows、Mac、Android 和 IOS，有点牛逼！/img_003.png)
