---
title: "Linux 新变革已经开始，文本三剑客地位不保！"
author: "民工哥技术之路"
date: 2024-03-12
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247551441&idx=1&sn=6de39a2f75568fe797074c835eb6caeb&chksm=e9186ccdde6fe5db9b0ee0deafeeeb7d03ebef85e49109a0637aa0f12a22e611be93881cca6b#rd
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

众所周知，在 Linux 系统中，awk、grep、sed 这三个命令，因其功能强大，日常使用频繁，在 Linux 系统下处理文本是个非常不错的神器，grep 用于查找，sed 用于取行和替换，awk 用于运算。因此，这三个命令一直都有着文本三剑客的称号！

![](assets/img_001.jpeg)

但是，随着这个命令的出现，怕是三剑客的地位要不保了！

今天，我们就来聊一聊这个**强大的、横空出世的命令：ripgrep！**

## ripgrep 简介

ripgrep 是一款基于 Rust 语言开发的文本搜索工具，是一款面向行的搜索工具，它递归地在当前目录中搜索正则表达式模式。默认情况下，ripgrep 将尊重 Gitignore 规则，并自动跳过隐藏文件`/`目录和二进制文件。

![](assets/img_002.png)

ripgrep 可以在多平台下运行，支持 Mac、Linux 和 Windows 等平台。

ripgrep 命令的作用在于帮助用户在指定的目录中快速定位包含特定内容的文本文件，从而极大的提高了我们的日常工作效率。它在搜索查找的过程还支持正则，使用我们的搜索查找模式更加的灵活，轻松实现我们想要的结果。

![](assets/img_003.png)

项目地址：https://github.com/BurntSushi/ripgrep

## ripgrep 特点

- 非常快速的搜索速度。
- 极为丰富和实用的搜索功能。
- 支持查找替换。
- 支持搜索多种中文编码的文件（使用--encoding指定编码）。
- 支持通过配置文件.ripgreprc改变默认行为。
- 支持将搜索结果输出为json格式。
- 支持搜索多种格式的压缩文件，例如gz、bz2等。
- 对输出结果进行排序。
- 默认会读取.gitignore文件并忽略其中设置的文件（可以使用--no-ignore打开）。
- 默认不会读取隐藏文件（可以使用--hidden打开）。
- 默认不会搜索非文本文件（可以使用--text打开）。

## ripgrep 使用场景

ripgrep是一个非常好用的工具，它可以在多种场景下使用，例如：

- 在代码搜索方面：ripgrep可以快速搜索代码文件，查找特定的代码模式或函数。
- 日志文件分析：ripgrep可以用于分析大型日志文件，快速查找特定的文本模式或关键字。
- 配置文件检查：ripgrep可以检查配置文件，查找特定的配置项或错误。
- 任何需要快速搜索特定文本内容的场景：ripgrep的高效搜索引擎使其在海量文本数据中定位所需信息变得轻而易举。

## ripgrep 安装

ripgrep 的二进制名称是 rg。

对于 Windows 系统，推荐直接从GitHub Releases页面下载对应的ripgrep程序，解压并加入到环境变量中。

###### Mac 系统

```
brew install ripgrep
```

###### rhel/centos7/8 系统

```
$ sudo yum-config-manager --add-repo=https://copr.fedorainfracloud.org/coprs/carlwgeorge/ripgrep/repo/epel-7/carlwgeorge-ripgrep-epel-7.repo
$ sudo yum install ripgrep
```

```
[root@CentOS7-1 ~]# rg --version
ripgrep 13.0.0
-SIMD -AVX (compiled)
+SIMD +AVX (runtime)
```

## ripgrep 使用操作

语法格式如下

```
USAGE:
    
    rg [OPTIONS] PATTERN [PATH ...]
    rg [OPTIONS] -e PATTERN ... [PATH ...]
    rg [OPTIONS] -f PATTERNFILE ... [PATH ...]
    rg [OPTIONS] --files [PATH ...]
    rg [OPTIONS] --type-list
    command | rg [OPTIONS] PATTERN
    rg [OPTIONS] --help
    rg [OPTIONS] --version

For more information try --help
```

ripgrep支持多种命令行参数和选项，例如：

```
-a 或 --text：搜索二进制文件。
-j 或 --threads <NUM>：指定搜索时使用的线程数。
-t 或 --type <TYPE>：只搜索指定类型的文件。
--type-list：列出支持的文件类型。
-u 或 --unrestricted：搜索 .gitignore 里的文件。
-u 或 --uu：搜索二进制文件。
-u 或 --uuu：搜索大文件。
-V 或 --version：打印版本信息。
-H 或 --with-filename：打印匹配的文件路径。
-w 或 --word-regexp：把搜索参数作为单独单词匹配。
--sort <SORTBY>：将输出结果按降序进行排序。
--stats：打印出统计结果。
--vimgrep：每一次匹配都单独打印一行。
```

#### 实例操作

搜索当前目录下所有文件中的字符串“hello”：

```
rg hello
```

![](assets/img_004.png)搜索当前目录及其子目录下所有文件中包含字符串“hello”的文件，并将结果输出到终端：

```
rg -l hello
```

![](assets/img_005.png)搜索当前目录及其子目录下所有文件中包含字符串“hello”的文件，并将结果输出到文件output.txt中：

```
rg -o hello > output.txt
```

![](assets/img_006.png)在当前目录及其子目录下递归搜索所有.txt文件，并搜索字符串“hello”：

```
rg hello *.txt
```

![](assets/img_007.png)在当前目录及其子目录下递归搜索所有文件，并搜索字符串“hello”，忽略大小写：

```
rg -i hello
```

在当前目录及其子目录下递归搜索所有文件，并搜索字符串“hello”，只显示匹配行的行号：

```
rg --line-number hello
```

![](assets/img_008.png)搜索当前目录及其子目录下所有以“.txt”结尾的文件中包含字符串“hello”的文件，并将结果输出到终端，同时显示匹配行的行号：

```
rg --line-number hello *.txt
```

在当前目录及其子目录下递归搜索所有文件，并搜索字符串“hello”，忽略名为.git的文件：

```
rg hello --no-ignore .git
```

ripgrep可以搜索压缩文件中的内容，如.gz、.bz2等。例如，要搜索所有包含“GPL”的gzip压缩文件，可以使用：

```
[root@CentOS7-1 ~]# rg GPL *.gz
apache-tomcat-8.5.55.tar.gz: binary file matches (found "\0" byte around offset 3)
mysql-5.7.25-linux-glibc2.12-x86_64.tar.gz: binary file matches (found "\0" byte around offset 3)
node-v0.10.25.tar.gz: binary file matches (found "\0" byte around offset 27)
node-v18.16.1.tar.gz: binary file matches (found "\0" byte around offset 27)
zellij-x86_64-unknown-linux-musl.tar.gz: binary file matches (found "\0" byte around offset 3)
```

![](assets/img_009.png)ripgrep 还可以通过将匹配的文本替换为一些其他文本，比如：用 FAST 替换所有出现的 fast ，使用 ripgrep 的 --replace参数：![](assets/img_010.png)

```
[root@CentOS7-1 ripgrep-0.7.1]# rg fast README.md --replace FAST
75:  FASTer than both. (N.B. It is not, strictly speaking, a "drop-in" replacement
88:  color and full Unicode support. Unlike GNU grep, `ripgrep` stays FAST while
119:### Is it really FASTer than everything else?
124:Summarizing, `ripgrep` is FAST because:
129:  optimizations to make searching very FAST.
```

![](assets/img_011.png)注意：这个功能只是替换字符输出，并不是真正的替换掉文本的内容。

打印输出系统内置的文件类型

```
[root@CentOS7-1 ~]# rg --type-list
```

![](assets/img_012.png)更多相关的使用，大家可以参考官方的文档，或下载自行体验。

## 总结

总体使用下来，可以说 ripgrep 是一个快速、高效、非常优秀的文本搜索工具，它可以在指定的目录及其子目录下的文件中搜索匹配的字符串或正则表达式。

它提供了丰富的选项和参数，可以根据需要进行定制和调整，具有快速、高效、可定制性强等特点，能够满足不同用户的搜索需求。

**公众号读者专属技术群**

构建高质量的技术交流社群，欢迎从事后端开发、运维技术进群（**备注岗位，已在技术交流群的请勿重复添加微信好友**）。主要以技术交流、内推、行业探讨为主，请文明发言。广告人士勿入，切勿轻信私聊，防止被骗。

**扫码加我好友，拉你进群**

![](assets/img_013.jpeg)

**![](assets/img_014.gif)**

![](assets/img_015.png)

PS：因为公众号平台更改了推送规则，如果不想错过内容，记得读完点一下**“****在看****”**，加个**“****星标****”**，这样每次新文章推送才会第一时间出现在你的订阅列表里。点**“****在看****”**支持我们吧!
