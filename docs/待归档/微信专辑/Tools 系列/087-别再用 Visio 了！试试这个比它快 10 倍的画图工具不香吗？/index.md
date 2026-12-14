---
title: "别再用 Visio 了！试试这个比它快 10 倍的画图工具不香吗？"
author: "民工哥技术之路"
date: 2021-09-15
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247521873&idx=1&sn=8970198e94349224fdd2018e2b61c76d&chksm=e918f34dde6f7a5b9c53ee4549fdd31f51fd5061f88a4ff5db1e6d8e765341744e46fcf79195#rd
tags: [wechat]
---
总有童鞋问，这个流程图图怎么绘制的，这个UML类图用什么工具做的等等，今天给大家推荐一款idea插件PlantUml，来帮助大家快速快速完成绘制。掌握之后，效率是 visio 等其他工具的 10 倍，甩的他们尾灯都看不见。

## PlantUml是什么？

PlantUml是一个支持快速绘制的开源项目。其定义了一套完整的语言用于实现UML关系图的描述，并基于强大的Graphviz图形渲染库进行UML图的生成。绘制的UML图还可以导出为图片,以及通用的矢量SVG格式文件。

![](assets/img_001.png)

官方网站：https://plantuml.com/zh/

## 为何这个工具这么牛逼？

因为这个工具的原理和 visio 不一样，visio 是在界面上通过拖拽的方式画图，而 PlantUML 是通过写代码的方式画图。

对，你没有听错，你只需按照他规定的语法，写一段代码，PlantUML 立即帮你生成各种 UML 图。

比如下面这段简单的代码，画的是一个流程图。

```
@startuml
用户 -> 认证中心: 登录操作
认证中心 -> 缓存: 存放(key=token+ip,value=token)token

用户 <- 认证中心 : 认证成功返回token
用户 -> 认证中心: 下次访问头部携带token认证
认证中心 <- 缓存: key=token+ip获取token
其他服务 <- 认证中心: 存在且校验成功则跳转到用户请求的其他服务
其他服务 -> 用户: 信息
@enduml
```

对应的效果

![](assets/img_002.png)

## PlantUML的优点

- 完全文本方式编辑，无需控件拖拽，自动调节图元距离，简单美观
- 与开发平台完全无关，不受平台限制，只要有PlantUML jar包就能生成UML图
- 支持多种文本编辑器、ide的集成，例如idea、eclipse、notepad++等

作为一个Java coder，通常使用idea作为首选开发工具，我们以idea中的使用为主作介绍。

## idea安装 PlantUML插件

File -> Settings -> Plugins 搜索 PlantUML ，找到 PlantUML integration 并安装

![](assets/img_003.png)

###### 电脑安装graphviz

下载地址

```
https://graphviz.gitlab.io/_pages/Download/windows/graphviz-2.38.msi
```

###### 配置环境变量

首先添加一个变量名GRAPHVIZ_HOME, 变量值为安装路径 D:\WorkWare\Graphviz2.38 在Path目录下添加 %GRAPHVIZ_HOME%\bin , 多个配置之间要用 “;” 隔开 配置GRAPHVIZ_DOT, 变量值为 %GRAPHVIZ_HOME%\bin\dot.exe。

![](assets/img_004.png)

![](assets/img_005.png)

###### 环境变量检测

打开windows命令行, 使用dot -version出现以下页面就代表配置正常

![](assets/img_006.png)

###### idea 配置graphviz

File -> Settings -> Other Settings -> PlantUML

![](assets/img_007.png)

###### 使用plantUML画流程图

新建uml 文件

![](assets/img_008.png)

输入上面给出的测试文字，右边会实时现实流程图。

![](assets/img_009.png)

也可以根据所写的类，创建一个UML类图。也可以参考我们前天推荐的方式：IDEA中一个被低估的功能，一键把项目代码绘制成UML类图。

![](assets/img_010.png)

###### 导出图片/svg 文件/分享连接

在右边图的区域点击右键，将显示一系列菜单，其中包含了很多好用的工具，大家去体验下。

![](assets/img_011.png)

## 其他

如果不想装graphviz，想直接用，可以下载chrome插件PlantUML Viewer，安装之后直接编辑文本，可以在浏览器直接显示。
