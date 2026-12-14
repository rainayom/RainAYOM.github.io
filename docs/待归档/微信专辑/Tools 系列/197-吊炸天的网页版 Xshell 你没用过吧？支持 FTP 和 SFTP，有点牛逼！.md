---
title: "吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！"
author: "民工哥技术之路"
date: 2023-04-12
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247538179&idx=1&sn=4c9dcf3645d57d3edc50cff2409753f0&chksm=e918331fde6fba099811435c0800ee6c66fbe57d379e45acfef3eabaff528c9552270b1f66ac#rd
tags: [wechat]
---
## 项目介绍

该平台类似于网页版的 Xshell，基于 cookie 和 json 的方式存储登录信息无数据库更方便兼容每个用户的使用，支持 SFTP 和 FTP 两种登录方式，打破原有黑端显示命令行和文件名的方式，以 div 的方式展示文件图，支持命令输入，报错输出，目前代码已开源,，代码规范支持开闭原则，你可以添加新的连接方式如 SSH LOCAL 等目前代码中有ssh代码连接示例，你可以在它原有的基础上做改善。

地址：https://gitee.com/susantyp/remoteConnection

## 软件架构

SpringBoot jcraft Layui Cookie WebSocket 等等

## 安装教程

拉取代码后，直接点击`LongDistanceApplication main`方法运行即可

#### 使用说明

- 拉取代码加载当前依赖包
- 运行主函数main方法即可

或者打包jar包，在Windows命令窗口下 `java -jar jar`包路径`/remote-connection.jar`

## 操作界面介绍

首先我们可以看到首页![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_002.png)点击配置列表，配置登录信息![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_003.png)点击添加![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_004.png)填写登录信息![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_005.png)列表中我们可以点击登录![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_006.png)登录后![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_007.png)双击进入可进入文件夹，单击可预览文件![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_008.png)![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_009.png)当我们右击文件可显示菜单项，文件夹不支持右击，只支持文件右击，菜单操作见名之意![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_010.png)我们可以点击查看命令![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_011.png)![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_012.png)

## 创建一个文件夹玩一下

![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_013.png)回车![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_014.png)删除（）![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_015.png)![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_016.png)注意：rmrf命令是安全命令，他不会像是rm -rf，如果当前文件下面有文件，则会删除失败，如图下，报异常后，会提示异常![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_017.png)清除![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_018.png)![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_019.png)cd 命令![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_020.png)也可以这样![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_021.png)但是cd 命令不支持 …/ 返回上一层，所以为了弥补这缺陷，增加一个按钮添加命令，把当前路径添加为可点击的按钮![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_022.png)回车后，下次我们可以直接点击这个按钮直接跳入到当前路径，默认显示在首页的导航栏，我们可以 add btnPath -b 这样就显示在按钮层了![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_023.png)显示按钮层![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_024.png)没有变化？![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_025.png)不！我们可以点击按钮管理，它将会显示在这![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_026.png)如图，你可以删除，或者直接进入![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_027.png)点击路径标签可以输入，该功能类似于cd 但是它需要你输入全路径名称![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_028.png)点击后，我们可以输入路径，按下回车即可![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_029.png)回到首页，我们可以看见我们有两个按钮，导出json,和导入json,它可以把当前的数据进行导出或者导入![](197-吊炸天的网页版 Xshell 你没用过吧？支持 FTP 和 SFTP，有点牛逼！/img_030.png)我们可以看见在头部有一个滑块按钮，这个其实就是存储方式，默认当前的登录数据和你保存按钮的数据会保存在你的cookie中，点击切换后，会读取你桌面的路径创建一个文件夹，把登录数据和按钮数据保存在这个文件夹中，下次直接来读取就好了，当然这带一点入侵性，但是为了保证减少cookie的压力而设计，此系统刚刚开始设计的时候并没有考虑使用数据库去保存用户的数据，为了是隐私性安全性和便捷性，当然项目部分功能还没有演示到，你可以慢慢探索研究。

> *作者：来自上海的这位朋友
链接：blog.csdn.net/Susan003/article/details/122754995*
