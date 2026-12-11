---
title: "每天学一个 Linux 命令（13）：touch"
author: "民工哥技术之路"
date: 2021-01-03
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505943&idx=3&sn=34f63297cf21839d1546612d5eb57e49&chksm=e918bd0bde6f341d090e6a1a67e72a8d24ab81c0757f9c0530b9ae6112e81671bcd9f7492dcf#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**推荐：**[每天学一个 Linux 命令（12）：chown](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=3&sn=6eeb19ec8fdd889576f3a8583ff5f41d&chksm=e918b2c9de6f3bdfb35c3f97d09e132fffee68ce141728bf148c4965f2be32e1382b2df4312c&scene=21#wechat_redirect)

**Github地址：**

https://github.com/mingongge/Learn-a-Linux-command-every-day

## 命令简介

touch 命令用来创建新的空文件。touch命令也可以用来修改文件时间戳。如果该文件不存在，则创建具有该名称的空文件。

与文件关联的时间戳

```
Access time        #上次读取文件的时间，简称atime
Modification time  #最后一次修改文件的内容，简称mtime
Change time        #上次更改文件的元数据（称为“状态”）。状态信息包括文件的权限及其时间戳。每当文件发生任何事件时，其状态的至少一个元素都会更改，并且其ctime将设置为当前系统时间。简称ctime
```

atime和mtime是文件状态元数据的一部分。因此，当更改文件的atime（-a）或mtime（-m）时，其ctime会自动设置为当前时间。无法手动设置 ctime。

## 命令语法

```
touch [选项] [文件名]
touch [option] [filename]
```

## 选项说明

```
-a：或--time=atime或--time=access或--time=use  #只更改读取时间
-c：或--no-create  #不建立任何文件
-d：<时间日期> #更改文件的修改时间，使用指定的日期时间，而非现在的时间
-h,--no-dereference #如果file是符号链接并且指定了此选项，则touch将修改符号链接的时间戳，而不是其引用的文件。 如果未指定此选项，则在进行修改之前触摸将取消引用符号链接。此选项意味着-c：如果文件不存在，则不会创建任何内容。
-f：#此参数将忽略不予处理，仅负责解决BSD版本touch指令的兼容性问题；
-m：或--time=mtime或--time=modify  #只更该变动时间；
-r：<参考文件或目录>  #把指定文件或目录的日期时间，统统设成和参考文件或目录的日期时间相同；
-t：<日期时间>  #使用指定的日期时间，而非现在的时间；
--help：       #在线帮助；
--version：    #显示版本信息。
```

## 应用举例

创建新文件

```
[root@centos7 testdir]# touch testfile
[root@centos7 testdir]# ls -l
total 0
-rw-r--r-- 1 root root 0 Jan  2 07:55 testfile
```

如果创建文件时，此文件存在，则会修改这个文件的其访问，修改和更改时间（atime，mtime和ctime）设置为当前系统时间。

```
[root@centos7 testdir]# date
Sat Jan  2 07:57:00 EST 2021
[root@centos7 testdir]# touch testfile
[root@centos7 testdir]# ls -l
total 0
-rw-r--r-- 1 root root 0 Jan  2 07:57 testfile
```

修改文件的atime与mtime

```
[root@centos7 testdir]# touch -d "25 Feb" testfile
[root@centos7 testdir]# ls -l
total 0
-rw-r--r-- 1 root root 0 Feb 25  2021 testfile
```

复制文件访问时间，把另一个文件的访问时间直接赋予到新创建的文件上

```
[root@centos7 testdir]# touch -r testfile filetest
[root@centos7 testdir]# ls -l
total 0
-rw-r--r-- 1 root root 0 Feb 25  2021 filetest
-rw-r--r-- 1 root root 0 Feb 25  2021 testfile
```

touch命令和mkdir命令功能相同，都是用来创建文件或目录所用，touch命令的功能稍多一些，也都是Linux上的基础必备命令。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[2021 年第一天，华为跟腾讯“打起来”了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=1&sn=39f75523bb80dc52c54d60276be838a4&chksm=e918b2c9de6f3bdfd931c4a1e96eccd9113f5b7bdc2a849e39fc8796c9e6fa024a2c3eaeba41&scene=21#wechat_redirect)

[刚刚！iPhone 13 型号曝光，还是十三香啊。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505852&idx=1&sn=b17fe122fa65615fc1de94a5032866ba&chksm=e918b2a0de6f3bb6ba9fb105a06cca9918f53359015e0cda7be70e642baa627652715fcbb06c&scene=21#wechat_redirect)

[重磅：微信国产系统版上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=1&sn=b1fb6ac2c2e23d204424f36c57c140f6&chksm=e918b255de6f3b43104cf40fdf52eacf92f054a39e8908010492dfc193db7a0185c5f625043d&scene=21#wechat_redirect)

[阮一峰在 GitHub 又一开源力作！抓紧下载](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=1&sn=0df930b21eef78f00eae952d4b9d2813&chksm=e918b3e7de6f3af11ee81595d5d70777da2fd431a337e01225cd8419e2377b29b4c6096eaa4b&scene=21#wechat_redirect)

[微软官宣，干掉所有密码！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=1&sn=bc169217fcb48d72cbb9acc795570c30&chksm=e918b3c3de6f3ad5bb40861d5f34f0d7fbe6591db09f39d9b170a2b1a7d79b64a40a552ba93c&scene=21#wechat_redirect)

[你知道吗？du 和 df 的统计结果为什么不一样](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=2&sn=c20fde7d8bd9e9b909d8dd7b642eae87&chksm=e918b2c9de6f3bdfdf468a0af153d131c6cfc27cdf4f5b0b188cebbe998cd9814bebe8aa32b8&scene=21#wechat_redirect)

[总结：容灾与备份区别、灾备技术、容灾体系规划](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505820&idx=2&sn=e43b8b5c6b0c17225f2a6c5de9f2e3e5&chksm=e918b280de6f3b966d61f5a0f97b433b68078fbfed2624859d50ad98efe9edfef4ecfe16945b&scene=21#wechat_redirect)

[Redis 低成本高可用方案设计](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=2&sn=40cd237449349cc7d59b166263b262a1&chksm=e918b255de6f3b43e2c57d62aaae334ab8deb79af983510e25222f0bd42c3ae62cd96a2d3082&scene=21#wechat_redirect)

[惊了！MySQL 热冷数据分离设计还能这样！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=2&sn=2b78b87f8b400952794738d9152f2462&chksm=e918b3e7de6f3af1130dc2ade083f2818db9454e7c560c45d2622920cdf4bbbf79621c016226&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
