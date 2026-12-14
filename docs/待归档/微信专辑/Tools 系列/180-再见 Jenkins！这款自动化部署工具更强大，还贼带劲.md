---
title: "再见 Jenkins！这款自动化部署工具更强大，还贼带劲"
author: "民工哥技术之路"
date: 2023-01-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534996&idx=1&sn=4a593c36c0993c8fdd9a224595111aee&chksm=e9182c88de6fa59e8b0ad9f067a589aacd48c15efe046900fa1d120acde0694565a4641be5ee#rd
tags: [wechat]
---
今天给大家推荐一款好用的CI/CD工具`建木`

## 什么是建木

“建木”是上古先民崇拜的一种圣树，传说建木是沟通天地人神的桥梁。伏羲、黄帝等众帝都是通过这一神圣的梯子上下往来于人间天庭。《淮南子·墬形训》亦曰：“建木在都广，众帝所自上下。日中无景，呼而无响，盖天地之中也。”

为此项目命名为“建木”，希望项目也可以成为不同业务场景下系统间相互沟通的桥梁。

建木是一个面向DevOps领域的`极易扩展的开源无代码(图形化)/低代码(GitOps)工具`。可以帮助用户轻松编排各种DevOps流程并分发到不同平台执行。

## 在线体验

地址：https://www.gitlink.org.cn/jianmu/demo/devops

- 账号：jianmu
- 密码：jianmu.dev

点击登录，输入账号密码即可在线体验

![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_002.png)

###### 体验说明

建木作为第三方工具与代码库GitLink集成，为GitLink提供DevOps引擎。我们提前为大家准备了GitLink体验账号和一些流程示例，无须将建木安装部署在本地，登录账号即可快速体验流程编排。

## 如何部署

目前支持两种方式安装部署建木，大家根据需要任选其一即可

###### 资源和系统要求

- 操作系统

Ubuntu 21.04 (推荐) 或 macOS Monterey

- 建议配置

CPU：2C
内存：8GB
磁盘：100GB

###### 部署方式一：docker-compose部署

软件版本要求

- 推荐使用Ubuntu 21.04系统安装
- Docker 19.30以上
- Docker-Compose 1.29.2以上

###### 部署方式

下载docker-compose.yml

```
wget https://gitee.com/jianmu-dev/jianmu-deploy/raw/master/docker-compose.yml
```

启动

```
docker-compose up -d
```

访问http://localhost，默认用户名密码为`admin/123456`。

###### 部署方式二：k8s部署

软件版本要求:Kubernetes 1.18以上

###### 部署方式

下载kubernetes.yaml

```
wget https://gitee.com/jianmu-dev/jianmu-deploy/raw/master/kubernetes.yaml
```

启动

```
kubectl apply -f kubernetes.yaml
```

访问node节点ip:30180，默认用户名密码为admin/123456，使用详见hello项目使用。

## 第一个项目

###### 前提条件说明

- 有企业微信账号
- 新建一个测试群

测试群添加一个机器人，并获取机器人的webhook，形如：https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=06de918a-fd35-45b7-b2e6-cff28371fd5d

添加流程可参考：https://gitee.com/help/articles/4296#article-header0

###### 设置企业微信空间

创建企业微信用户空间，点击密钥管理![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_003.png)

点击新增命名空间![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_004.png)

填写命名空间名称![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_005.png)

进入命名空间，创建密钥，填写名称和值，参考如下![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_006.png)

###### 创建并执行第一个项目

创建第一个hello项目

点击导入项目，URL输入https://gitee.com/jianmu-dev/jianmu-docs.git![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_007.png)

填写分支为master

关闭下方的认证开关，点击下一步

选择hello-world.yml，点击保存

## 实现效果

您可以点击项目立即触发执行，届时可以看到测试企业群的Bot就会给你第一个问候。

系统将会根据导入的yaml文件生成名为hello_world的流程并在每小时的0/30分时触发执行。

来源：https://docs.jianmu.dev/

![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_008.png)

![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_009.png)

[推荐一款京东自动下单抢购神器！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534995&idx=1&sn=dbaff58ee0c923dbc66a636651b73f79&chksm=e9182c8fde6fa599ad9f17b7608ae619e1c3b5e0337c394c1c4152987cf90c4a784c3bcfcd77&scene=21#wechat_redirect)

[换掉 Notepad++！国产开源编辑器，横空出世！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534973&idx=1&sn=9ed84dc003a168e4ed14c6b2137fc922&chksm=e9182c61de6fa577f0c500a42bcbad8413b95d462cbbc76a9653765094603e310e7fda94d180&scene=21#wechat_redirect)

[网站总被攻击？写个自动封禁 IP 的脚本给你](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534948&idx=1&sn=d8a8a912ceb19e10586c146f602468d0&chksm=e9182c78de6fa56e41588fb92d3f73199c4cde73acd82a227c0667377117f1ca9c28b90f6441&scene=21#wechat_redirect)

[Docker Hub 成了危险的陷阱。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534917&idx=1&sn=18e3a39da7966efa09706f8eea27a358&chksm=e9182c59de6fa54f08ae3c4cfa2de7b9279beb712715af6693af09f0703ad4336c6fb330e8a5&scene=21#wechat_redirect)

[换掉 VMware？轻量级虚拟机，横空出世！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534902&idx=1&sn=5babd25d46b4a09e9baf8630b226d036&chksm=e9182c2ade6fa53cd5b2a5ccf2bb1f897a5f415ca9bd9964b8ac5f4f6595d74dfe12f34b91b9&scene=21#wechat_redirect)

[说实话，ES 真得牛逼！只是你不会用而已~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534900&idx=1&sn=ce26b84681adaa4334a2b8f41178f47a&chksm=e9182c28de6fa53e3a677b363f95401f9c1e64b91ee2b9716e5fe80bc1a68e887f3ecaddd2a6&scene=21#wechat_redirect)

[免费的 XShell 替代品，我推荐这 5 款](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534899&idx=1&sn=c0e7cab9a394a5bf6143cc3d00279501&chksm=e9182c2fde6fa5395e7ab4676f9b9f4a8921b2e48ac27b01a40131a74efb14caf3c01effe168&scene=21#wechat_redirect)

![](180-再见 Jenkins！这款自动化部署工具更强大，还贼带劲/img_010.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
