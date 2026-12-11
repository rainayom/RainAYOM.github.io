---
title: "SSH 远程执行任务详解！"
author: "民工哥技术之路"
date: 2024-06-16
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556519&idx=2&sn=0c0c59810ba55734eed05b95ec1b2ab2&chksm=e91878bbde6ff1adba5f06e3e15f1c438f4d3f210e4ce64418c5425df68905ff5f02f9b72244#rd
tags: [wechat]
---
**戳下方名片，关注并****星标****！**

**回复“****1024****”获取****2TB****学习资源！**

👉**体系化学习：**[**运维工程师打怪升级进阶之路 4.0**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247549854&idx=1&sn=3708d573b5ee2b2e775a29e452b3305f&chksm=e9186682de6fef9479e1fe1af0f4cb2ec1e7821dcbd9ff774fd5074f91713f0cd6500fff7e61&scene=21#wechat_redirect)

[MySQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2796093473857929216#wechat_redirect) / [PostgreSQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect) / [MongoDB](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2893529094972538880#wechat_redirect)

[ElasticSearch /](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2931171682919415809#wechat_redirect)[Hadoop /](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2957050176765198340#wechat_redirect)[Redis](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2859886684946333701#wechat_redirect)

[Kubernetes](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790241575034290179#wechat_redirect) / [Docker](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1479950328543444997#wechat_redirect) / [DevOps](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110611013500174336#wechat_redirect)

[Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect) / [RabbitMQ](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3091862520287756292#wechat_redirect) / [Zookeeper](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475#wechat_redirect)

[监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect) / [应用与服务](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3191844532553023488#wechat_redirect) / [集群管理](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3218136782744354820#wechat_redirect)

[Nginx](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1463291332122017795#wechat_redirect) / [Git](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790418411420778499#wechat_redirect) / [Tools](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790352360813232129#wechat_redirect)[/](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475#wechat_redirect)[OpenStack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)

大家好，我是民工哥！

![](assets/img_001.png)

SSH 是 Linux 下进行远程连接的基本工具，但是如果仅仅用它来登录那可是太浪费啦！SSH 命令可是完成远程操作的神器啊，借助它我们可以把很多的远程操作自动化掉！下面就对 SSH 的远程操作功能进行一个小小的总结。

## 远程执行命令

如果我们要查看一下某台主机的磁盘使用情况，是不是必须要登录到目标主机上才能执行 df 命令呢？当然不是的，我们可以使用 ssh 命令在远程的主机上执行 df 命令，然后直接把结果显示出来。整个过程就像是在本地执行了一条命令一样：

```
$ ssh nick@xxx.xxx.xxx.xxx "df -h "
```

那么如何一次执行多条命令呢？其实也很简单，使用分号把不同的命令隔起来就 OK 了：

```
$ ssh nick@xxx.xxx.xxx.xxx "pwd; cat hello.txt"
```

第一条命令返回的结果：`/home/nick`，这说明用这种方式执行命令时的当前目录就是登陆用户的家目录。

第二条命令返回 `hello.txt` 文件的内容。

注意，当命令多于一个时最好用引号括起来，否则在有的系统中除了第一个命令，其它都是在本地执行的。

![](assets/img_002.png)

## 执行需要交互的命令

有时候我们需要远程执行一些有交互操作的命令。

```
$ ssh nick@xxx.xxx.xxx.xxx "sudo ls /root"
$ ssh nick@xxx.xxx.xxx.xxx "top"
```

![](assets/img_003.png)

这两条命令虽然提示的失败原因不同，但它们有一个共同点：都需要与用户交互(需要 TTY)。所以它们失败的原因也是相同的：

- 默认情况下，当你执行不带命令的 ssh 连接时，会为你分配一个 TTY。因为此时你应该是想要运行一个 shell 会话。
- 但是当你通过 ssh 在远程主机上执行命令时，并不会为这个远程会话分配 TTY。此时 ssh 会立即退出远程主机，所以需要交互的命令也随之结束。
- 好在我们可以通过 `-t` 参数显式的告诉 ssh，我们需要一个 TTY 远程 shell 进行交互！
- 添加 `-t` 参数后，ssh 会保持登录状态，直到你退出需要交互的命令。

![](assets/img_004.png)

作为总结，我们看看 -t 参数的官方解释：

```
"Force pseudo-terminal allocation.  This can be used to execute arbitrary screen-based programs on a remote machine, which can be very useful, e.g. when implementing menu services.  Multiple -t options force tty allocation, even if ssh has no local tty."
```

好吧，更强悍的是我们居然可以指定多个 -t 参数！

## 执行多行的命令

有时候我们可能需要随手写几行简单的逻辑，这也没有问题，ssh 能轻松搞定！

![](assets/img_005.png)

你可以用单引号或双引号开头，然后写上几行命令，最后再用相同的引号来结束。

###### 那么如果需要在命令中使用引号该怎么办？

其实针对类似的情况有一条比较通用的规则，就是混合使用单双引号。这条规则在这里也是适用的：

![](assets/img_006.png)

###### 当我们在命令中引用了变量时会怎么样呢？

![](assets/img_007.png)

请注意上图中的最后一行，并没有输出我们期望的 nick。这里多少有些诡异，因为如果变量没有被解释的话，输出的应该是 $name 才对。但是这里却什么都没有输出。

对于引用变量的写法，可以通过下面的方式保证变量被正确解释：

![](assets/img_008.png)

注意，我们在上图的命令中为 bash 指定了 -c 参数。

## 远程执行脚本

对于要完成一些复杂功能的场景，如果是仅仅能执行几个命令的话，简直是弱爆了。我们可能需要写长篇累牍的 shell 脚本去完成某项使命！此时 SSH 依然是不辱使命的好帮手(哈哈，前面的内容仅仅是开胃菜啊！)。

#### 执行本地的脚本

我们在本地创建一个脚本文件 test.sh，内容为：

```
ls
pwd
```

然后运行下面的命令：

```
$ ssh nick@xxx.xxx.xxx.xxx < test.sh
```

![](assets/img_009.png)

通过重定向 stdin，本地的脚本 test.sh 在远程服务器上被执行。

接下来我们我期望能为脚本 test.sh 传递一个参数，为了验证传入的参数，在 test.sh 文件的末尾添加两行：

```
echo $0
echo $1
```

然后尝试执行下面的命令：

```
$ ssh nick@xxx.xxx.xxx.xxx < test.sh helloworld
$ ssh nick@xxx.xxx.xxx.xxx < "test.sh helloworld"
```

下图显示了执行的结果：

![](assets/img_010.png)

看来上面的方法都无法为脚本传递参数。

要想在这种情况下(远程执行本地的脚本)执行带有参数的脚本，需要为 bash 指定 -s 参数：

```
$ ssh nick@xxx.xxx.xxx.xxx 'bash -s ' < test.sh helloworld
```

![](assets/img_011.png)

在上图的最后两行，输出的是`"bash"`和`"helloworld"`分别对应`$0`和`$1`。

#### 执行远程服务器上的脚本

除了执行本地的脚本，还有一种情况是脚本文件存放在远程服务器上，而我们需要远程的执行它！

此时在远程服务器上用户 nick 的家目录中有一个脚本 test.sh。文件的内容如下：

```
ls
pwd
```

执行下面的命令：

```
$ ssh nick@xxx.xxx.xxx.xxx "/home/nick/test.sh"
```

![](assets/img_012.png)

注意，此时需要指定脚本的绝对路径！

下面我们也尝试为脚本传递参数。在远程主机上的 test.sh 文件的末尾添加两行：

```
echo $0
echo $1
```

然后尝试执行下面的命令：

```
$ ssh nick@xxx.xxx.xxx.xxx /home/nick/test.sh helloworld
```

![](assets/img_013.png)

真棒，最后两行`"/home/nick/test.sh"`和`"helloworld"`分别对应`$0`和`$1`。

## 总结

本文通过 demo 演示了 ssh 远程操作的基本方式。这些基本用法将为我们在更复杂的场景中完成各种艰巨的任务打下基础。

> *链接：https://cnblogs.com/sparkdev/p/6842805.html*

****👍 如果你喜欢这篇文章，请点赞并分享给你的朋友！****

**公众号读者专属技术群**

构建高质量的技术交流社群，欢迎从事后端开发、运维技术进群（**备注岗位，已在技术交流群的请勿重复添加微信好友**）。主要以技术交流、内推、行业探讨为主，请文明发言。广告人士勿入，切勿轻信私聊，防止被骗。

**扫码加我好友，拉你进群**

![](assets/img_014.jpeg)

**![](assets/img_015.gif)**

[小米汽车员工实发工资曝光！网友：太猛了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556422&idx=1&sn=aa79b70f33c9aef3fcd15b5411e9e9ec&chksm=e918785ade6ff14c7ab24926c434c4d0c711ad3ddfa1c7f0939b825b6a9e2a2065a4944e11d5&scene=21#wechat_redirect)

[太难了！2024  年大学生就业率崩盘了？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556342&idx=1&sn=d93026df9870291f17c998d43ab15c68&chksm=e91879eade6ff0fced8fe5ae3aa759d30638248d54cfb5dd3bcb992f2770dd3c4e3ab1aba8a8&scene=21#wechat_redirect)

[一款比 ping 更强大、更牛逼的命令行工具！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556212&idx=1&sn=aab95e6a72ff6575f9e13c4c8387d462&chksm=e9187968de6ff07efc881ebfa3c650dcc9f3d8bfcc8cd80362f20cb857aae1fb2deeb9ba6521&scene=21#wechat_redirect)

[微软上演“鸿门宴”！邀请员工参观总部，落地就裁掉](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247556121&idx=1&sn=b1f1e07f574026020f7a796ef12bdcc9&chksm=e9187905de6ff01316f451721f5f24d68548f277cab92a974fafbf2a319616601c06bb2f9cdc&scene=21#wechat_redirect)

[太突然！知名“独角兽”进入破产清算](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247555996&idx=1&sn=da505eada4b8859dccea2fb2ecf407cc&chksm=e9187e80de6ff796a39cd88bd2cd868ede86a12477c0203ad43bc51722f924308baf200a2028&scene=21#wechat_redirect)

[支付宝史诗级更新，但能用的人不多！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247555982&idx=1&sn=e4f78e0fd7d5cc8780a479dd06e72f96&chksm=e9187e92de6ff78411e9d2e9496f65dc03528240ec57aa2b76740c1f8304305a6cd4b3eb82f6&scene=21#wechat_redirect)

[字节跳动 4 人移送公安机关，开除 61 人！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247555860&idx=1&sn=7c82125679bc19d844482090bb48cd4c&chksm=e9187e08de6ff71e35b7527c904c8bb2782ee6e91fc93d5951f95d722b518c442503e76c9dd3&scene=21#wechat_redirect)

![](assets/img_016.png)

PS：因为公众号平台更改了推送规则，如果不想错过内容，记得读完点一下**“****在看****”**，加个**“****星标****”**，这样每次新文章推送才会第一时间出现在你的订阅列表里。点**“****在看****”**支持我们吧!
