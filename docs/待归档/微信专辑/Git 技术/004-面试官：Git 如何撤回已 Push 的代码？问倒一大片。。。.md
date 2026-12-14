---
title: "面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。"
author: "民工哥技术之路"
date: 2024-01-18
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247549435&idx=1&sn=b636ab2dc9f2d868e7cf22eae7f88f2b&chksm=e91864e7de6fedf126d967783baad10268fb1700d0de421ba1bb61e32a549db571fa3b36ebcf#rd
tags: [wechat]
---
年底了，**最近不少读者都在寻找明年的新机会****，**为什么呢？因为啊，有不少是公司业务 2023 年停滞不前或者项目盈利乏力，降薪了、裁员了、相关的待遇也减少了不少，而且工作量增加了很多，导致余下的一部分人也人人自危，生怕哪天被裁员了。

所以，时至年底，有不人都在观望新的机会，虽说今年工作机会不多，面试也相当激烈，**不过机会总是给有准备的人的，也有不少人现在都拿到了明年的开春offer了。**

这不，前两天，一读者带回来的一个经典的面试题，今天，给大家分享一下，如果有跳槽找工作意向的朋友可以积累一下。

面试官问：Git 如何撤回已 Push 的代码？如果问你，你会吗？

**有两种解决方法，如下：**

- 最简单粗暴的方法
- IDEA 中 Git 较为优雅的方法

在日常的开发中，我们经常使用Git来进行版本控制。有时候，我们可能会不小心将错误的代码 Push 到远程仓库，或者想要在本地回退到之前的某个版本重新开发。

或者像我一样，写了一些感觉以后很有用的优化方案push到线上，又接到了一个新的需求。但是呢，项目比较重要，没有经过测试的方案不能轻易上线，为了承接需求只能先把push上去的优化方案先下掉。

现在我的分支是这样的，我想要在本地和远程仓库中都恢复到help文档提交 的部分。![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_001.png)

## 最简单粗暴的方法

如果你的错误代码不是很多，那么你其实可以通过与你想要恢复到的commit进行对比，然后手动删除错误代码，然后删除不同的代码。![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_002.png)按住 ctrl 选择想要对比的两个commit，然后选择`Compare Versions`就能通过对比删除掉你想要删除的代码。

这个方案在代码很简单时时非常有效的，甚至还能通过删除后最新commit和想要退回的commit在Compare 一下保障代码一致。

但是这个方法对于代码比较复杂的情况来说就不太好处理了，如果涉及到繁杂的配置文件，那更是让人头疼。

而且，这样还会保留错误提交的记录，对于有强迫症的我来说，有点接受不能。对此，git也有一套较为优雅的操作流程，同样能解决这个问题。

## IDEA 中 Git 较为优雅的方法

###### 1.Reset Current Branch 到你想要恢复的commit记录

![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_003.png)这个时候会跳出四个选项供你选择，我这里是选择`hard`。

其他选项的含义仅供参考 ，因为我也没有一一尝试过。

```
Soft ：#你之前写的不会改变，你之前暂存过的文件还在暂存。
Mixed ：#你之前写的不会改变，你之前暂存过的文件不会暂存。
Hard ：#文件恢复到所选提交状态，任何更改都会丢失。你已经提交了，然后你又在本地更改了，如果你选hard，那么提交的内容和你提交后又本地修改未提交的内容都会丢失。
keep ：#任何本地更改都将丢失，文件将恢复到所选提交的状态，但本地更改将保持不变。你已经提交了，然后你又在本地更改了，如果你选keep，那么提交的内容会丢失，你提交后又本地修改未提交的内容不会丢失。
```

![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_004.png)![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_005.png)![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_006.png)然后，之前错误提交的commit就在本地给干掉了。但是远程仓库中的提交还是原来的样子，你要把目前状态同步到远程仓库。也就是需要把那几个commit删除的操作push过去。

打开push界面，虽然没有commit需要提交，需要点击`Force Push`，强推过去。![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_005.png)需要注意的是对于一些被保护的分支，这个操作是不能进行的。需要自行查看配置，我这里因为不是master分支，所以没有保护。![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_007.png)可以看到，远程仓库中最新的commit只有我们的help文档 。在其上的三个提交都没了。![](004-面试官：Git 如何撤回已 Push 的代码？问倒一大片。。。/img_008.png)注意: 以上使用的是2023版IDEA,如果有出入的话可以考虑搜索使用git命令。

[MySQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2796093473857929216#wechat_redirect)|[PostgreSQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect)|[Redis](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2859886684946333701#wechat_redirect)|[MongoDB|](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2893529094972538880#wechat_redirect)[Tools](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790352360813232129#wechat_redirect)

[ElasticSearch|](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2931171682919415809#wechat_redirect)[Kubernetes](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790241575034290179#wechat_redirect)|[Docker](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1479950328543444997#wechat_redirect)|[Hadoop](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2957050176765198340#wechat_redirect)

[Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect)|[RabbitMQ](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3091862520287756292#wechat_redirect)|[Zookeeper|](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475#wechat_redirect)[OpenStack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)

[企业监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)|[应用与服务](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3191844532553023488#wechat_redirect)|[DevOps](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110611013500174336#wechat_redirect)|[集群管理](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3218136782744354820#wechat_redirect)
