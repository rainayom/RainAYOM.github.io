---
title: "每天学一个 Linux 命令（16）：mkdir"
author: "民工哥技术之路"
date: 2021-01-13
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=4&sn=4c12e59fd68ed2221cb6c2694baba0f1&chksm=e918bfbfde6f36a98d448ec0088f66b6d0e038c368ee5433eb2edd0f2d9f97987eb59b89fcd3#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日：**[每天学一个 Linux 命令（15）：man](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506027&idx=2&sn=c912e7d0a77a55750674323a3df0fcbc&chksm=e918bd77de6f346127bbbd8222179b78050c76226f945d4d3f3e46ad725edb3bb2c66efa262d&scene=21#wechat_redirect)

## 命令简介

mkdir 命令用于创建新目录。创建目录时，如果目录名前没有指定路径，那么就直接在当前工作目录下创建新的目录。如指定了路径，那么就会在这个指定的目录下创建一个新目录。

创建目录是需要注意，你所创建的目录名与当前目录下的文件名没有重名，如果有重名，系统会出现如下的提示，无法创建成功。

```
[root@centos7 test]# ls -l
total 0
-rw-r--r-- 1 root root 0 Jan  2 07:06 test
[root@centos7 test]# mkdir test
mkdir: cannot create directory ‘test’: File exists
```

## 命令语法

```
mkdir [选项] [目录名]
mkdir [option] [directory]
```

## 选项说明

```
-m，--mode=模式 #设定权限<模式>（类似 chmod）
-p，--parents #可以是一个路径名称，递归创建目录，可以创建目录路径不存在的目录，即一次可以建立多个目录;
-v，--verbose #显示创建目录的创建过程信息
--help #显示帮助信息并退出
--version #输出版本信息并退出
```

## 应用举例

创建新目录（一个目录）

```
[root@centos7 ~]# mkdir testdir
[root@centos7 ~]# ls -l
total 21884
-rw-------.  1 root root     1320 Aug 20 10:39 anaconda-ks.cfg
drwxr-xr-x   2 root root        6 Jan  2 07:12 testdir
```

一次创建多个目录

```
[root@centos7 ~]# cd testdir
[root@centos7 testdir]# ls
[root@centos7 testdir]# mkdir test1 test2 test3 test4
[root@centos7 testdir]# ls
test1  test2  test3  test4

[root@centos7 testdir]# mkdir -p test6/{1..5}
[root@centos7 testdir]# tree test6
test6
├── 1
├── 2
├── 3
├── 4
└── 5

5 directories, 0 files
```

递归创建目录，当上一级目录不存在时，需要使用递归参数

```
[root@centos7 testdir]# mkdir test5/test
mkdir: cannot create directory ‘test5/test’: No such file or directory
[root@centos7 testdir]# mkdir -p test5/test
[root@centos7 testdir]# tree
.
├── test1
├── test2
├── test3
├── test4
└── test5
    └── test

6 directories, 0 files
```

创建目录时，并配置其权限

```
#创建的新目录，默认权限是755
[root@centos7 test5]# ll
total 0
drwxr-xr-x 2 root root 6 Jan  2 07:16 test
[root@centos7 test5]# mkdir -m 777 test1
[root@centos7 test5]# ll
total 0
drwxr-xr-x 2 root root 6 Jan  2 07:16 test
drwxrwxrwx 2 root root 6 Jan  2 07:38 test1
```

mkidr命令在日常的使用过程，基本上都是创建目录，没有其它常用的用途。所以，这个命令掌握起来也比较简单，易学、易上手。

[每天学一个 Linux 命令（14）：cat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505993&idx=3&sn=b8a5fe9ed7df98a7dd3f5d68726c7bd9&chksm=e918bd55de6f3443af74687bb4c78fc16372aee0af5826f6abe02186bdd087c481c447199eef&scene=21#wechat_redirect)

[每天学一个 Linux 命令（13）：touch](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505943&idx=3&sn=34f63297cf21839d1546612d5eb57e49&chksm=e918bd0bde6f341d090e6a1a67e72a8d24ab81c0757f9c0530b9ae6112e81671bcd9f7492dcf&scene=21#wechat_redirect)

[每天学一个 Linux 命令（12）：chown](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=3&sn=6eeb19ec8fdd889576f3a8583ff5f41d&chksm=e918b2c9de6f3bdfb35c3f97d09e132fffee68ce141728bf148c4965f2be32e1382b2df4312c&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[全球最大色情网站宣布：封杀特朗普](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506525&idx=1&sn=f62a2391b5b9337ca7d4f3ab6873b0a1&chksm=e918bf41de6f3657214b067544f6bf65de6e6cfe704cf993ac4298167a1fe34111b7304ec52b&scene=21#wechat_redirect)

[2020 年公众号最受欢迎文章！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506525&idx=2&sn=064f4fa1266932d747271f016df5607e&chksm=e918bf41de6f365766fe3b87ce8aabd4c74ecf4aa7d54ece3fdbc34a71dfa723bfaf5c608303&scene=21#wechat_redirect)

[红旗 Linux 桌面操作系统 11 来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506354&idx=1&sn=6f8d24fd517ab236c6609ffcc861c4b6&chksm=e918bcaede6f35b8b0bae415d0fa3d7bedbc2ce338803751759403657d0ea09c833bedad3f8f&scene=21#wechat_redirect)

## [墙裂推荐，华为再次引领行业潮流，速来抢鲜体验！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506289&idx=1&sn=87abe16e16d0a7c2478c0aa3b60cfeef&chksm=e918bc6dde6f357bcc0e8b5d09a00f42b24425553b527c5e9bc149a109fcb7a0a23b869fb2fa&scene=21#wechat_redirect)

[有人靠"抢茅台"月入百万，脚本曝光，开源可用！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506224&idx=1&sn=813fa2d7361e390a279e67eedc1c58d9&chksm=e918bc2cde6f353afc18449456d606febe129f438eface1ad429b5902515a72513f0867ed0c5&scene=21#wechat_redirect)

[这款老牌国产软件，凉了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506120&idx=1&sn=9b9d542b187133a0ca9a45136cb7b4db&chksm=e918bdd4de6f34c291c7e2e25ad932be22f85dca89b4e225e3821c012d3514d23ec7a7c2d1bf&scene=21#wechat_redirect)

[分布式存储 GlusterFS 介绍与部署](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506441&idx=2&sn=eba20b14de948226c200dc93c974656b&chksm=e918bf15de6f3603bb81cf0d5c8a4a23bf2be1d880fa4502c57f9c0d78264d21d17ce966996c&scene=21#wechat_redirect)

[6 个〞吓人〞的 Linux 命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506354&idx=2&sn=0ffb5f5fcdc5d8b4d0aca4350d6fdecd&chksm=e918bcaede6f35b8fe8474a04d268806048d40235c1ff3c02e3db0011cb9f714768da707ccc4&scene=21#wechat_redirect)

[Zookeeper集群“脑裂”问题处理大全](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506289&idx=2&sn=e7f4c5f1ba9cd9e2aac0da291c0eedc2&chksm=e918bc6dde6f357be3dfd243d6b2fa29d548dc066ff1e2a9ca5c28116a9470cb604ac71a99a2&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
