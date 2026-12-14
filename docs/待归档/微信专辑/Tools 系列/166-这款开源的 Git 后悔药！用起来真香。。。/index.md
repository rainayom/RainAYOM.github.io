---
title: "这款开源的 Git 后悔药！用起来真香。。。"
author: "民工哥技术之路"
date: 2022-11-01
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533962&idx=1&sn=34e6530abab04a4d07d2b83234cc41d7&chksm=e9182096de6fa9804bc3e9c0c9d51e7fa36670e409de8a938e60bc4dd9c379f264c83b127aa7#rd
tags: [wechat]
---
对于我们程序员来说，代码版本管理工具是日常工作必不可少的工具之一！早期大家用的较多的是 SVN ，到后来，越来越多的人逐渐习惯使用 Git。

Git 是一种分布式版本控制系统，它可以不受网络连接的限制，加上其它众多优点，目前已经成为程序开发人员做项目版本管理时的首选，非开发人员也可以用 Git 来做自己的文档版本管理工具。

**Git 是分布式的，SVN 是集中式的，**这是 Git 和 SVN 最大的区别。

所以，Git 也为了团队开发的好帮手，但是，一旦涉及多人协作开发，就可能会出现提交代码到远端服务器时出错的情况，这个时候我们就需要快速进行取消动作，今天给就大家介绍一款开源工具，来帮助我们执行这个操作。

## ugit 简介

![](assets/img_002.png)

你的操作出现错误时，使用 ugit 来帮助撤销你的 git 命令操作。支持超过 20+ 个场景。

## 安装

###### 安装环境要求

- Bash >= 4.x.x
- Git >= 2.23.0
- fzf >= 0.21.0
- GNU utils like awk, grep, tput etc

关于 fzf 的安装请参考：https://github.com/junegunn/fzf#installation

###### Linux 系统

```
sh -c "$(curl -fsSL https://raw.githubusercontent.com/Bhupesh-V/ugit/master/install)"
```

###### MacOS

```
brew install ugit
```

###### Windows

要想在 Windows 环境使用 ugit ，安装步骤如下：

Git Bash

```
scoop install git
```

FZF

```
scoop install fzf
```

Install ugit

```
git clone https://github.com/Bhupesh-V/ugit.git
#或者用下面的命令安装都可以
sh -c "$(curl -fsSL https://raw.githubusercontent.com/Bhupesh-V/ugit/master/install)"
```

## 使用介绍

###### 使用

安装完成后，输入 ugit 回车即可使用![](assets/img_003.png)

###### 支持的操作

```
 Undo git commit
 Undo git add
 Undo git push
 Undo git branch -D (删除分支)
 Undo git pull
 Undo git reset
 Undo git tag -d (删除标签)
 Undo git stash apply
 Undo git stash pop/drop/clear
 Undo accidental file delete (提交后恢复已删除的文件)
 Undo (Restore) a file to a previous version
 Undo git merge
 Undo git cherry-pick
 Undo git tag
```

以下两个操作暂时不支持

```
Undo git rebase
Undo git worktree remove 
```

###### 应该举例

Undo git add

Undo git branch -D

Undo git merge

其实基本的操作使用还是非常简单的。

## 总结

ugit 总体来说还是一款非常简单、方便使用的工具，但是，工具都是有它的优缺点，可能还会有漏洞，或者有潜在的风险。所以，我们如果完全依赖工具，这种做法是不可取的。还是需要打好git的基础([Git 学习专栏](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790418411420778499#wechat_redirect))，好好练习，狠下功夫，尽量减少误操作。

![](assets/img_004.png)

![](assets/img_005.png)

[说实话，Jenkins 真得牛逼！只是你不会用而已~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533961&idx=1&sn=d85aaa4e8595188d5dfced7fbc83e939&chksm=e9182095de6fa9831a7349dc975651c1114eb02c12b23c4feb703175a6a60c368165d32dd4bc&scene=21#wechat_redirect)

[失业半年！面试通过，背调凉了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533948&idx=1&sn=b9b363ff4119fdef659293aaf743b685&chksm=e9182060de6fa97621f0c290d74af53ee9e0935ab7641eedc100d98ff6bd4591a9dd87d0d193&scene=21#wechat_redirect)

[腾讯员工痛诉从阿里来的同事秀内卷。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533947&idx=1&sn=99b65a26c730ee68e2ab6a6b4bd3e35e&chksm=e9182067de6fa9716fe9a1c60c39792b347510dc1cb9b21f080dd65b17f2a3de31daa097fe44&scene=21#wechat_redirect)

[突发！Marvell 中国大裁员！赔偿方案曝光](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533946&idx=1&sn=cf6aedae959a10bc97bca38c20c0ada4&chksm=e9182066de6fa970c928a8a00b14f1559d4aca117376c8a6750f8b9ce97ba429434753fab034&scene=21#wechat_redirect)

[各种监控原理说的头头是道，不懂选型都是纸老虎](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533915&idx=1&sn=9209fdc47fb2299331a53a4866a21e61&chksm=e9182047de6fa9518dff1315ec6c84336e0d420dc123bf90a4da2a61dc262d7cf2229ad82f8f&scene=21#wechat_redirect)

[图解 Redis ！傻瓜都看懂了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533863&idx=1&sn=6e002ccf7597acce9ab6f3a22a9e0025&chksm=e918203bde6fa92d3ecb22f963dc2b9cf28b42f25c5708b87a5052ac36c18e2198ced03cc654&scene=21#wechat_redirect)

[玩了一把！用 Python 破解 WiFi 密码，太刺激了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533840&idx=1&sn=b934ca54dbdb0af5cdd0e530a802faff&chksm=e918200cde6fa91ade724ce67842a70e1cd2f15d1415997e50b5ed991da2ec9e3ddc4ce13e04&scene=21#wechat_redirect)

[公司新来个同事，把 Vim 编辑器玩得炉火纯青！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533822&idx=1&sn=4272b72c394df8200cfd4dde9c4e1baa&chksm=e91821e2de6fa8f4070b74adcec1c718c8f450059e71b6ec634d61c5edf6a859ac1992e2b23e&scene=21#wechat_redirect)

![](assets/img_006.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
