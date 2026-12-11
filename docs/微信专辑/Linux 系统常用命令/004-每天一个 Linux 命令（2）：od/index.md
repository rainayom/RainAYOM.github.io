---
title: "每天一个 Linux 命令（2）：od"
author: "民工哥技术之路"
date: 2020-12-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=3&sn=c694ebc5b8936ce42064d7d9f91b987c&chksm=e918b0cbde6f39dd9a918b9747378a9293cb2b28e9a8e913e5e5c5c965d9e72a748ad2543eff#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect&__biz=MzI0MDQ4MTM5NQ==#wechat_redirect)

**推荐：**[每天一个Linux命令（1）：xargs](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505036&idx=3&sn=3c06cdcede81d1e75bf072fd661bc7db&chksm=e918b190de6f3886f8e696ab5f0953b3874e746460f5720a09ccab2d85f8563873a1596e3e2e&scene=21#wechat_redirect)

## 功能简介

od（Octal Dump）命令用于将指定文件内容以八进制、十进制、十六进制、浮点格式或ASCII编码字符方式显示，通常用于显示或查看文件中不能直接显示在终端的字符。od命令系统默认的显示方式是八进制。

常见的文件为文本文件和二进制文件。od命令主要用来查看保存在二进制文件中的值，按照指定格式解释文件中的数据并输出，不管是IEEE754格式的浮点数还是ASCII码，od命令都能按照需求输出它们的值。

大家也可以了解一下hexdump命令，以十六进制输出，但感觉hexdump命令没有od命令强大。

## 命令格式

```
od [OPTION]... [FILE]...
```

## 选项说明

```
-A RADIX
  --address-radix=RADIX
 #选择以何种基数表示地址偏移
-j BYTES
  --skip-bytes=BYTES
 #跳过指定数目的字节
-N BYTES
  --read-bytes=BYTES
 #输出指定字节数
-S [BYTES]
  --strings[=BYTES]
 #输出长度不小于指定字节数的字符串，BYTES 缺省为 3
-v
  --output-duplicates
 #输出时不省略重复的数据
-w [BYTES]
  --width[=BYTES]
 #设置每行显示的字节数，BYTES 缺省为 32 字节
-t TYPE
  --format=TYPE
 #指定输出格式，格式包括 a、c、d、f、o、u 和 x，各含义如下：
  a：具名字符；比如换行符显示为 nl
  c：可打印字符或反斜杠表示的转义字符；比如换行符显示为 \n
  d[SIZE]：SIZE 字节组成一个有符号十进制整数。SIZE 缺省为 sizeof(int)
  f[SIZE]：SIZE 字节组成一个浮点数。SIZE 缺省为 sizeof(double)
  o[SIZE]：SIZE 字节组成一个八进制整数。SIZE 缺省为 sizeof(int)
  u[SIZE]：SIZE 字节组成一个无符号十进制整数。SIZE 缺省为 sizeof(int)
  x[SIZE]：SIZE 字节组成一个十六进制整数。SIZE 缺省为 sizeof(int)
  SIZE可以为数字，也可以为大写字母。如果 TYPE 是 [doux] 中的一个，那么SIZE 可以为C = sizeof(char)，S = sizeof(short)，I = sizeof(int)，L = sizeof(long)。如果 TYPE 是 f，那么 SIZE 可以为 F = sizeof(float)，D = sizeof(double) ，L = sizeof(long double)
--help
 #在线帮助
--version
 #显示版本信息
```

## 常用示例

1、设置第一列偏移地址以十进制显示。

```
od -Ad testfile
#偏移地址显示基数有：d for decimal, o for octal, x for hexadecimal or n for none。
```

2、od 不显示第一列偏移地址。

```
od -An testfile
```

3、以十六进制输出，默认以四字节为一组（一列）显示。

```
od -tx testfile
```

4、以十六进制输出，每列输出一字节。

```
od -tx1 testfile
```

5、显示ASCII字符和ASCII字符名称，注意换行符显示方式的区别。

```
#显示ASCII字符
[b3335@localhost]$ echo lvlv|od -a
0000000   l   v   l   v  nl
0000005

#显示ASCII字符名称
[b3335@localhost]$ echo lvlv|od -tc
0000000   l   v   l   v  \n
0000005
```

6、以十六进制显示的同时显示原字符。

```
[b3335@localhost]$ echo lvlv|od -tcx1
0000000   l   v   l   v  \n
         6c  76  6c  76  0a
0000005
```

7、指定每行显示512字节。

```
od -w512 -tx1 testfile
```

8、od 命令输出时去除列与列之间的空格符。

当我们需要将文件内容显示为十六进制，需要输出连续的单个字节，每个字节以十六进制显示。这时我们可以通过od命令将文件以单个字节为一组，十六进制输出在同一行，并去除每个字节之间的空格。目前还不知道怎么通过指定od命令的相关选项去除列与列之间的空格，也许od命令本身并不支持。我的做法是：

- （a）使用-An不输出偏移地址；
- （b）使用-v输出时不省略重复的数据；
- （c）使用-tx1以单个字节为一组按照十六进制输出，-w1每列输出一个字节；
- （d）最后通过管道传递给 awk 的标准输入，通过awk不换行输出所有行，拼接为一行输出。

具体命令如下：

```
od -An -w1 -tx1 testfile|awk '{for(i=1;i<=NF;++i){printf "%s",$i}}'
```

*来源：https://dablelv.blog.csdn.net/article/details/54177989*

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[鸿蒙系统，真机上手](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504973&idx=1&sn=a6de80ccb11382edb7d3a79ccd85c515&chksm=e918b151de6f3847500ee44515fba0aa6a1d6b9defa7d6eb034521002619c171879bbef563ed&scene=21#wechat_redirect)

[阿里巴巴官方最新Redis开发规范！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504861&idx=2&sn=cd62c69d35122dd66610e4e0af13f298&chksm=e918b6c1de6f3fd79f2f5f95bea3352d1e3100a9ea8bd9d1b1a856f35b4914a793b4d4f200b4&scene=21#wechat_redirect)

[5 天后，微信将封杀这种行为。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504836&idx=1&sn=c381f13b11f2c69da60f46a93a12816b&chksm=e918b6d8de6f3fceea3590e6b1bc8c0ca0b4c63c68fbebce44a850e343122d7303ec52553265&scene=21#wechat_redirect)

[再见！摩拜](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504781&idx=1&sn=1985d932f5e6ad2e6bfb3b1b0b12bf50&chksm=e918b691de6f3f8735c9fea3a5246d04ae341ce88d1a9b630a49f97a6d92bc3b4e9869430f5b&scene=21#wechat_redirect)

[超经典！十步完全理解 SQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505036&idx=2&sn=68c247401c83eb23b3ffb95e81613114&chksm=e918b190de6f3886d2422e9e1fe1955d5a594d278da0f9f2d120e2e269040c8aac5f95189d65&scene=21#wechat_redirect)

[你还为网络故障排查头大？试试这些工具，真心强大！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504976&idx=2&sn=3f7c5bed8c226306a9478c6260749560&chksm=e918b14cde6f385ab9b7bb73fc1495b4f8b794f411ac8bf4af6146b71ae2a3a1e0573b4cc678&scene=21#wechat_redirect)

[不会这些搜索技巧，别说你懂GitHub！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504836&idx=2&sn=ef25e54acbe5e7d2ea50458b035d4d10&chksm=e918b6d8de6f3fceff950884da8dafe15281d69e2bafebd2ab7d3a7db85c4c0ea2811db8151c&scene=21#wechat_redirect)

[Linux 系统的备份、恢复](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504781&idx=3&sn=b96f0b244bb4df4b7706370e268180b6&chksm=e918b691de6f3f8742ce385dcc48958569cbc7ad597c4f62a16c669172c4b6af8707dac2c780&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
