---
title: "每天学一个 Linux 命令（11）：cp"
author: "民工哥技术之路"
date: 2020-12-31
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505820&idx=3&sn=81901b7399074ef67b2cfe409d6dd234&chksm=e918b280de6f3b9693be662b613cb28ccec2e6a41b7bf0795936759ad80477c3ab358f61b306#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123&scene=21#wechat_redirect)

**推荐：**[每天学一个 Linux 命令（10）：passwd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=3&sn=09e47ea16f90e76e31a4f4e1630eb79f&chksm=e918b255de6f3b434f9b2708ac76f332a49b719527c54239779274ee10f8d6eb6e72c63b5014&scene=21#wechat_redirect)

**Github地址：**

## 命令简介

cp命令用来复制文件或目录。

cp命令用来将一个或多个文件或者目录复制到指定的目的文件或目录。它可以将单个源文件复制成一个指定文件名的具体的文件或一个已经存在的目录下。cp命令还支持同时复制多个文件，当一次复制多个文件时，目标文件参数必须是一个已经存在的目录，否则将出现错误。

所以，cp命令还具备重命名的功能。

## 语法格式

```
cp [选项] [源文件或目录] [目标文件或目录]
cp [option] source destination
cp [option] source directory
```

注：cp命令默认情况下是不能直接复制目录，需要与-R选项配合使用。

## 选项说明

```
-a：#此参数的效果和同时指定"-dpR"参数相同；
-d：#当复制符号连接时，把目标文件或目录也建立为符号连接，并指向与源文件或目录连接的原始文件或目录；
-f：#强行复制文件或目录，不论目标文件或目录是否已存在；
-i：#覆盖既有文件之前先询问用户；
-l：#对源文件建立硬连接，而非复制文件；
-p：#保留源文件或目录的属性；
-R/r：#递归处理，将指定目录下的所有文件与子目录一并处理；
-s：#对源文件建立符号连接，而非复制文件；
-u：#使用这项参数后只会在源文件的更改时间较目标文件更新时或是名称相互对应的目标文件并不存在时，才复制文件；
-S：#在备份文件时，用指定的后缀“SUFFIX”代替文件的默认后缀；
-b：#覆盖已存在的文件目标前将目标文件备份；
-v：#详细显示命令执行的操作。
```

## 应用实例

复制文件举例

```
cp /usr/app/a.txt /usr/mingongge/b.txt 
#b.txt不存在，创建b.txt文件

cp /usr/app/a.txt /usr/mingongge/b.sh   
#b.sh不存在，创建b.sh文件,类似改名功能

cp /usr/app/a.txt /usr/mingongge/abc   
#abc不存在，创建abc文件
```

将目录/usr/app中的以s开头的所有.x结尾的文件复制到目录/usr/mingongge中。

```
$ cp -i /usr/app s*.x /usr/mingongge
```

cp命令复制文件时，如果在目标目录下有同名文件时，我们需要通过输入Y来进行确认操作。

```
$cp mmm/* /MMM
#复制目录mmm下所有到/MMM目录下，这时如果/MMM目录下有和mmm同名的文件，需要按Y来确认，且会略过mmm目录下的子目录。
 
$cp -r mmm/* /MMM
#也需要输入Y来确认操作，但是没有忽略子目录。
 
$cp -r -a mmm/* /MMM
#也需要输入Y来确认操作，并且把mmm目录以及子目录和文件属性也传递到了/MMM。
 
$\cp -r -a mmm/* /MMM
#不会提示需要输入Y来确认操作、传递了目录属性、没有略过目录。
```

## cp命令复制说明

```
如果源是一个文件，目标也是一个文件，则会覆盖这个目标文件
如果源是一个文件，目标文件不存在，则创建新文件
如果源是一个文件，目标是一个目录，则直接复制此文件到目标目录下

如果源是多个文件，目标是一个文件，复制失败
如果源是多个文件，目标是目录，则直接复制所有文件到目标目录下
如果源是多个文件，目标目录不存在，复制失败

如果源是一个目录，目标是一个文件且存在，复制失败
如果源是一个目录，目标是目录不存在，则会创建新目录
如果源是一个目录，目标是目录且存在，则会复制源目录至目标目录中，成为子目录，且保持原名
```

[每天学一个 Linux 命令（9）：useradd/userdel](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=3&sn=b7dfea602ce3097e29351363e47f04d0&chksm=e918b3e7de6f3af1036f6f1d30b4b7eec2974f7b687d87c2435a0f88ea268ecb270b041ff96c&scene=21#wechat_redirect)

[每天学一个 Linux 命令（8）：ls](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=4&sn=318c53151e8f556909b482676941036b&chksm=e918b3c3de6f3ad5e45756e786c645e4d9df5d50df698310216216f4a57944ea82940d9dfcdf&scene=21#wechat_redirect)

[每天学一个 Linux 命令（7）：cd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505576&idx=3&sn=a73d90226197275116c0d942564567e2&chksm=e918b3b4de6f3aa25ca5e9caf9b431b1a0bf4c3ed71f55434b334b31d40e9677f07aaff3d352&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[重磅：微信国产系统版上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=1&sn=b1fb6ac2c2e23d204424f36c57c140f6&chksm=e918b255de6f3b43104cf40fdf52eacf92f054a39e8908010492dfc193db7a0185c5f625043d&scene=21#wechat_redirect)

[阮一峰在 GitHub 又一开源力作！抓紧下载](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=1&sn=0df930b21eef78f00eae952d4b9d2813&chksm=e918b3e7de6f3af11ee81595d5d70777da2fd431a337e01225cd8419e2377b29b4c6096eaa4b&scene=21#wechat_redirect)

[微软官宣，干掉所有密码！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=1&sn=bc169217fcb48d72cbb9acc795570c30&chksm=e918b3c3de6f3ad5bb40861d5f34f0d7fbe6591db09f39d9b170a2b1a7d79b64a40a552ba93c&scene=21#wechat_redirect)

[卧槽！华为终于对 JDK 下手了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=1&sn=45a0a20aea386c2a2b415b8daf98467e&chksm=e918b330de6f3a26227af37aa812baca52bf7fcb0ccdf2b03852cd15a6e74bf0d60aaf6e9db7&scene=21#wechat_redirect)

[Redis 低成本高可用方案设计](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=2&sn=40cd237449349cc7d59b166263b262a1&chksm=e918b255de6f3b43e2c57d62aaae334ab8deb79af983510e25222f0bd42c3ae62cd96a2d3082&scene=21#wechat_redirect)

[惊了！MySQL 热冷数据分离设计还能这样！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=2&sn=2b78b87f8b400952794738d9152f2462&chksm=e918b3e7de6f3af1130dc2ade083f2818db9454e7c560c45d2622920cdf4bbbf79621c016226&scene=21#wechat_redirect)

[史上最便捷搭建 Zookeeper 服务器的方法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=2&sn=11159cc9e0142f3faafb35678540eaab&chksm=e918b3c3de6f3ad57f2b4a08bb7028c479b1ca3c02422bcd545f6e8818a1448c387cd6314165&scene=21#wechat_redirect)

[CentOS 已死！用哪个？Ubuntu or Debian](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=2&sn=b8af47604267f6c314f1bee9d373b1ba&chksm=e918b36fde6f3a793e8236350d5c7ec8c30cddf195c2c8daf3383894c926ed81a8d96b85d911&scene=21#wechat_redirect)

[本文把 TCP/IP 讲绝了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=2&sn=0f50c8087960b13c0b7762a6611c3a96&chksm=e918b330de6f3a26e46d7bb8e96b8da7b0daf1c2761cac76117118406ee8a82aa8e2d8fbbbd1&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
