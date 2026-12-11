---
title: "每天学一个 Linux 命令（15）：man"
author: "民工哥技术之路"
date: 2021-01-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506027&idx=2&sn=c912e7d0a77a55750674323a3df0fcbc&chksm=e918bd77de6f346127bbbd8222179b78050c76226f945d4d3f3e46ad725edb3bb2c66efa262d#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**推荐：**[每天学一个 Linux 命令（14）：cat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505993&idx=3&sn=b8a5fe9ed7df98a7dd3f5d68726c7bd9&chksm=e918bd55de6f3443af74687bb4c78fc16372aee0af5826f6abe02186bdd087c481c447199eef&scene=21#wechat_redirect)

**Github地址：**

https://github.com/mingongge/Learn-a-Linux-command-every-day

## 命令简介

man 命令用于查看、显示 Linux 中命令的帮助信息，显示的帮助信息，可上下滚动，搜索特定文本的出现以及其他有用的功能。

man 命令是 Linux 系统下的帮助命令，通过 man 命令可以查看 Linux 系统中的命令帮助、配置文件帮助和编程帮助等信息,并且格式化显示出来所有的信息。

## 命令语法

```
man [选项] [命令]
```

## 选项说明

man命令常用参数

```
-a    #显示所有匹配项
-d   #显示man查照手册文件时候，搜索路径信息,不显示手册页内容
-D   #同-d,显示手册页内容
-f   #同命令whatis ，将在whatis数据库查找以关键字开同的帮助索引信息
-h   #显示帮助信息
-k   #同命令apropos 将搜索whatis数据库，模糊查找关键字
-S list #指定搜索的领域及顺序 如：-S 1:1p httpd 将搜索man1然后 man1p目录
-t   #使用troff 命令格式化输出手册页 默认：groff输出格式页
-w   #不带搜索title 打印manpath变量 带title关键字 打印找到手册文件路径,默认搜索一个文件后停止
-W   #同-w
```

man命令其它参数

```
-c #显示使用 cat 命令的手册信息
-C #指定man 命令搜索配置文件 默认是man.config
-K #搜索一个字符串在所有手册页中,速度很慢
-M #指定搜索手册的路径
-P pro #使用程序pro显示手册页面，默认是less
-B pro #使用pro程序显示HTML手册页，默认是less
-H pro #使用pro程序读取HTML手册，用txt格式显示，默认是cat
-p str #指定通过groff格式化手册之前，先通过其它程序格式化手册
```

## 应用举例

显示帮助文件的路径

```
[root@centos7 ~]# man -w cd
/usr/share/man/man1/builtins.1.gz
[root@centos7 ~]# man -w ls
/usr/share/man/man1/ls.1.gz
[root@centos7 ~]# man -w chmod
/usr/share/man/man1/chmod.1.gz

#显示所有帮助文件的路径
[root@centos7 ~]# man -aw passwd
/usr/share/man/man1/passwd.1.gz
/usr/share/man/man1/sslpasswd.1ssl.gz
```

显示man执行过程搜索查找方法，以及查询手册通过怎么样格式化语句显示

![](assets/img_002.png)

显示man命令查找手册的路径

```
[root@centos7 ~]# man -w
/usr/local/share/man:/usr/share/man
```

显示某个命令的帮助信息![](assets/img_003.png)所以，man命令对于任何一个学习Linux命令的人来说绝对是一个神器，也是必不可少的工具，大家一定要掌握并且能熟练运用它。

[每天学一个 Linux 命令（13）：touch](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505943&idx=3&sn=34f63297cf21839d1546612d5eb57e49&chksm=e918bd0bde6f341d090e6a1a67e72a8d24ab81c0757f9c0530b9ae6112e81671bcd9f7492dcf&scene=21#wechat_redirect)

[每天学一个 Linux 命令（12）：chown](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=3&sn=6eeb19ec8fdd889576f3a8583ff5f41d&chksm=e918b2c9de6f3bdfb35c3f97d09e132fffee68ce141728bf148c4965f2be32e1382b2df4312c&scene=21#wechat_redirect)

[每天学一个 Linux 命令（11）：cp](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505820&idx=3&sn=81901b7399074ef67b2cfe409d6dd234&chksm=e918b280de6f3b9693be662b613cb28ccec2e6a41b7bf0795936759ad80477c3ab358f61b306&scene=21#wechat_redirect)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

![](assets/img_006.jpeg)

![](assets/img_007.jpeg)

[美团道歉了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505993&idx=1&sn=4c4bc8adbe7f3e0fac416113595ddbee&chksm=e918bd55de6f34439ce4197ea40caffffc4846cae61811187bffbb4d3a096989fd9329cb6201&scene=21#wechat_redirect)

[彻底炸锅！刚刚，比特币突破3万美元大关，100元狂赚12亿！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505943&idx=1&sn=38665c2d5a62f865685f95d4c8210c4a&chksm=e918bd0bde6f341d7c84d3b8ce6f4f21fbd964f23e0db046731baa2759f5d86f991954ce64da&scene=21#wechat_redirect)

[2021 年第一天，华为跟腾讯“干起来”了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=1&sn=39f75523bb80dc52c54d60276be838a4&chksm=e918b2c9de6f3bdfd931c4a1e96eccd9113f5b7bdc2a849e39fc8796c9e6fa024a2c3eaeba41&scene=21#wechat_redirect)

[重磅！iPhone 13 型号曝光](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505852&idx=1&sn=b17fe122fa65615fc1de94a5032866ba&chksm=e918b2a0de6f3bb6ba9fb105a06cca9918f53359015e0cda7be70e642baa627652715fcbb06c&scene=21#wechat_redirect)

[Git重磅推荐！5 款强大的开源报表工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505993&idx=2&sn=4873dbd5742a2d000a86f47ec5386088&chksm=e918bd55de6f34430b6f8a0661ccfb9eefe759658dfd04dc0dbf70a132edf5841e54b298d373&scene=21#wechat_redirect)

[你知道吗？du 和 df 的统计结果为什么不一样](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=2&sn=c20fde7d8bd9e9b909d8dd7b642eae87&chksm=e918b2c9de6f3bdfdf468a0af153d131c6cfc27cdf4f5b0b188cebbe998cd9814bebe8aa32b8&scene=21#wechat_redirect)

[总结：容灾与备份区别、灾备技术、容灾体系规划](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505820&idx=2&sn=e43b8b5c6b0c17225f2a6c5de9f2e3e5&chksm=e918b280de6f3b966d61f5a0f97b433b68078fbfed2624859d50ad98efe9edfef4ecfe16945b&scene=21#wechat_redirect)

[重磅：微信国产系统版上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=1&sn=b1fb6ac2c2e23d204424f36c57c140f6&chksm=e918b255de6f3b43104cf40fdf52eacf92f054a39e8908010492dfc193db7a0185c5f625043d&scene=21#wechat_redirect)

[Redis 低成本高可用方案设计](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=2&sn=40cd237449349cc7d59b166263b262a1&chksm=e918b255de6f3b43e2c57d62aaae334ab8deb79af983510e25222f0bd42c3ae62cd96a2d3082&scene=21#wechat_redirect)

![](assets/img_008.png)

![](assets/img_009.gif)
