---
title: "深入理解 time 命令，Linux 性能调优必备！"
author: "民工哥技术之路"
date: 2024-09-03
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247562053&idx=2&sn=4e4043a6d8e6af0b9138dbff33132a57&chksm=e9199659de6e1f4ffdc75a20869cf833e9b08c3d5fd636cf48cef5c6173f2db44a864254e2eb#rd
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

有时您可能希望根据以下参数分析您的程序：

- • 程序在用户模式下花费的时间
- • 内核模式下程序花费的时间
- • 程序的平均内存使用量
- • ETC

在 Linux 上，我们有一个专门为此目的设计的实用程序“time”。实用程序“time”将程序名称作为输入并显示有关程序使用的资源的信息。此外，如果命令以非零状态存在，则此实用程序会显示警告消息和退出状态。

“time”的语法是：

```
/usr/bin/time [options] program [arguments]
```

在上述语法中，“选项”是指一组可选标志/值，可以传递给“时间”实用程序以设置或取消设置特定功能。以下是可用的时间命令选项：

- • -v, –verbose ：当需要输出的详细描述时传递此选项。
- • –quite ：此选项可防止“时间”实用程序报告程序的状态。
- • -f, –format ：此选项允许用户控制“时间”实用程序的输出格式。
- • -p, –portability ：此选项设置以下输出格式以使输出符合 POSIX

```
real %e
user %U
sys %S
```

```
-o FILE, –output=FILE   #此选项允许用户将“时间”实用程序的输出重定向到文件。此选项允许“时间”实用程序覆盖文件 FILE。
-a, –append  #此选项允许“时间”实用程序将信息附加到文件 FILE 而不是覆盖它。
```

运行“time”命令时，它给出的输出类型如下：

```
# /usr/bin/time ls
anaconda-ks.cfg  bin  install.log  install.log.syslog  mbox
0.00user 0.00system 0:00.00elapsed 0%CPU (0avgtext+0avgdata 3888maxresident)k
0inputs+0outputs (0major+304minor)pagefaults 0swaps
```

正如我们在上面看到的，除了执行命令之外，输出的最后两行是'time'命令输出的资源信息。

注意：在上面的示例中，“时间”命令在没有任何选项的情况下运行。所以这是“time”命令生成的默认输出，格式不正确。

从输出中我们可以看到，生成的输出的默认格式是：

```
%Uuser %Ssystem %Eelapsed %PCPU (%Xtext+%Ddata %Mmax)k
%Iinputs+%Ooutputs (%Fmajor+%Rminor)pagefaults %Wswaps
```

### 格式选项

此选项允许用户决定由“time”命令生成的输出。在上一节中，我们讨论了输出中使用的默认格式。在本节中，我们将学习如何指定自定义格式。

格式字符串通常由散布在纯文本中的“资源说明符”组成。格式字符串中的百分号 (`%') 导致后面的字符被解释为资源说明符。

反斜杠 (`\') 引入了“反斜杠转义”，在输出时将其转换为单个打印字符。`\t' 输出制表符，`\n' 输出换行符，`\' 输出反斜杠。后跟任何其他字符的反斜杠会输出一个问号 (`?')，后跟一个反斜杠，表示给出了无效的反斜杠转义。

格式字符串中的其他文本被逐字复制到输出中。time 在打印资源使用信息后总是打印换行符，因此通常格式字符串不以换行符（或 `0）结尾。

例如：

```
$ /usr/bin/time -f "\t%U user,\t%S system,\t%x status" date
Sun Jan 22 17:46:58 IST 2012
    0.00 user, 0.00 system, 0 status
```

所以我们看到在上面的例子中，我们试图通过使用不同的输出格式来改变输出格式。

### 资源

由于我们在上面讨论了“time”实用程序显示有关程序资源使用情况的信息，因此在本节中，我们列出该实用程序可以跟踪的资源和相应的说明符。

从手册页：

- • C – 正在计时的命令的名称和命令行参数。
- • D – 进程的非共享数据区域的平均大小，以千字节为单位。
- • E – 进程使用的实际（挂钟）时间，以 [小时：] 分钟：秒为单位。
- • F – 进程运行时发生的主要或需要 I/O 的页面错误数。这些是页面实际迁移出主内存的错误。
- • I – 进程的文件系统输入数。
- • K – 进程的平均总（数据+堆栈+文本）内存使用量，以千字节为单位。
- • M – 进程在其生命周期内的最大驻留集大小，以千字节为单位。
- • O – 进程的文件系统输出数。
- • P – 该作业获得的 CPU 百分比。这只是用户 + 系统时间除以总运行时间。它还打印一个百分号。
- • R – 次要或可恢复的页面错误数。这些页面无效（因此它们出错）但尚未被其他虚拟页面声明。因此页面中的数据仍然有效，但必须更新系统表。
- • S – 系统代表进程（在内核模式下）使用的 CPU 秒总数，以秒为单位。
- • U - 进程直接使用的 CPU 秒数（在用户模式下），以秒为单位。
- • W – 进程从主内存中换出的次数。
- • X – 进程中共享文本的平均数量，以千字节为单位。
- • Z – 系统的页面大小，以字节为单位。这是每个系统的常数，但因系统而异。
- • c – 进程非自愿上下文切换的次数（因为时间片已过期）。
- • e – 进程使用的实际（挂钟）时间，以秒为单位。
- • k –传递给进程的信号数。
- • p – 进程的平均非共享堆栈大小，以千字节为单位。
- • r – 进程收到的套接字消息数。
- • s - 进程发送的套接字消息数。
- • t – 进程的平均驻留集大小，以千字节为单位。
- • w – 程序自愿进行上下文切换的次数，例如在等待 I/O 操作完成时。
- • x - 命令的退出状态。

所以我们可以看到有一长串资源可以通过“时间”实用程序跟踪其使用情况。

### 为什么是 /usr/bin/time？（而不仅仅是时间）

让我们不要使用 /usr/bin/time 而是使用“time”。

```
$ time -f "\t%U user,\t%S system,\t%x status" date
-f: command not found 

real 0m0.255s
user 0m0.230s
sys 0m0.030s
```

从上面的输出中可以看出，在没有完整路径 (/usr/bin/time) 的情况下使用“时间”命令时会吐出关于“-f”标志的错误。此外，输出的格式既不是我们在命令中指定的格式，也不是我们之前讨论的默认格式。这导致对如何生成此输出的混淆。

如果在没有完整路径 (/usr/bin/time) 的情况下执行“时间”命令，则执行 bash shell 的内置“时间”命令。

- • 使用 'man time' 查看 /usr/bin/time 的手册页
- • 使用“帮助时间”查看内置的 bash 时间信息。

> *作者：Tiamo_T 链接：**https://bbs.huaweicloud.com/blogs/355148*

****👍 如果你喜欢这篇文章，请点赞并分享给你的朋友！****

**公众号读者专属技术群**

构建高质量的技术交流社群，欢迎从事后端开发、运维技术进群（**备注岗位，已在技术交流群的请勿重复添加微信好友**）。主要以技术交流、内推、行业探讨为主，请文明发言。广告人士勿入，切勿轻信私聊，防止被骗。

**扫码加我好友，拉你进群**

![](assets/img_001.jpeg)

**![](assets/img_002.gif)**

[突发！中国电信又又又崩了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561805&idx=1&sn=23af67a4b5f93b4575198d065da45927&chksm=e9199751de6e1e47d41efd1630d4678b8f8ed02878389f58478bdc6be6947101cfcc74ce6f6b&scene=21#wechat_redirect)

[一款美观、优雅、轻量级的开源监控系统！用上它，逼格瞬间拉满](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561544&idx=1&sn=ca788f4397f8d688fb318523d4539713&chksm=e9199454de6e1d420219c1bd26ec9e6df06de28ecd8e287b2a6b94e2b18cf3b41fb097fd62f8&scene=21#wechat_redirect)

[《黑神话 . 悟空》研发公司的薪资水平曝光！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561460&idx=1&sn=8a99b49470f6dccf86ac3ae9fcb21b77&chksm=e91995e8de6e1cfee6b2197f326e4d3f1f86d47ffdd88a91749b3f77b9caf40b4a5a0b2ef0ec&scene=21#wechat_redirect)

[又一开源工具被诈骗份子非法使用，作者无奈之下清空代码仓库](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561400&idx=1&sn=98469ab03d469340217594fe0c389641&chksm=e91995a4de6e1cb2f055ffc075c8b30a4d2d640ed594f861d03fd3670e58bcf33227bbdacead&scene=21#wechat_redirect)

[最强虚拟机 VirtualBox 7.1 来了，革新虚拟化体验的强大工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561298&idx=1&sn=43116b5059743fed3df2677263a75aec&chksm=e919954ede6e1c5844c5786360ef663470400b31bf16735fcd5e649be824c0f1cbd0fd23e197&scene=21#wechat_redirect)

[亏损、裁员、降薪，网络安全行业还“安全”吗？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247562052&idx=1&sn=86ebd0d41053ad2869b8107ce7a7689c&chksm=e9199658de6e1f4e8507a42d90e2ba1d37d47d132e3da60fccb03d1ba0219b71456ac84dbb2c&scene=21#wechat_redirect)

[半年营收 9057 万，净利润 21.38 万](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561994&idx=1&sn=209638180353a9a3b3b5665f0c47ebd4&chksm=e9199616de6e1f003eecb82017614ed59676532fd0d6a101b7f68b5c3168e93a12bb8e9dc68c&scene=21#wechat_redirect)

[半年营收 1.2 亿，亏损 8844.11 万！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561993&idx=1&sn=72afcf1b9027dc25dcd65aabfae0d02e&chksm=e9199615de6e1f03115d8ce0b49ef1c50f3dc714b32296b3ccaefa68971f960d0e6a64e5b61b&scene=21#wechat_redirect)

[不想工作还天天看 BOSS？网友：看你们工作](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561962&idx=1&sn=e81a2f9e4cc7065ed7a6facd5e98d88e&chksm=e91997f6de6e1ee0d20eee833e348ca5e37a415af79e9e38ddc3020e56cc63748d95534466ad&scene=21#wechat_redirect)

[突发！一锅端？IBM 中国研发员工访问权限一夜关闭](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561258&idx=1&sn=ca8087ec3788c00f80d37e3395c1d002&chksm=e9199536de6e1c204889d95628dfa2a4f5fe174c1bb475887397ee49398c11f42027126adedc&scene=21#wechat_redirect)

[统信软件 2024 上半年：营收 1.9 亿，亏损 1.4 亿](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561776&idx=1&sn=970ec10ed2e35f1a6be7405a532af102&chksm=e919972cde6e1e3a6ca5b1d965e4bfb2ff47e5757f60bbd64271e9cfa25072cf44ca85a4de71&scene=21#wechat_redirect)

[半年营收仅 6477 万，亏损 5.3 亿，裁减研发 253 人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561742&idx=1&sn=4f28160b9c3fdac81883adc899077d65&chksm=e9199712de6e1e0435a27854f59e30e4c33dfff8a77cf7464353db8498dcf84dfa7731687fb1&scene=21#wechat_redirect)

[突发！曝国产某 GPU 大厂宣布倒闭，400 人原地解散](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561729&idx=1&sn=f99663f66b97acd46fcde8b3d90f3d15&chksm=e919971dde6e1e0ba7957cfb63dcc45c89866b45a2b8a15ef163a493f06be01c9a5700bfe7b5&scene=21#wechat_redirect)

[浏览器上的虚拟机！可以直接线上使用各种编程语言](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247561134&idx=1&sn=7ef3fbfa2d038b6fea027ae780918ca9&chksm=e9198ab2de6e03a403ce88ed6b093a6456ac814b3d38a190bf4500a05536e32c409f549d5ba4&scene=21#wechat_redirect)

![](assets/img_003.png)

PS：因为公众号平台更改了推送规则，如果不想错过内容，记得读完点一下**“****在看****”**，加个**“****星标****”**，这样每次新文章推送才会第一时间出现在你的订阅列表里。点**“****在看****”**支持我们吧!
