---
title: "每天学一个 Linux 命令（18）：mv"
author: "民工哥技术之路"
date: 2021-01-15
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=3&sn=d2fa26ccf8409017c6e1e0d700f7a717&chksm=e918be1fde6f370927e9f7e6715ca1875188b6ecdf9c7e02baa257cb7872da46229892e26b27#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**推荐：**[每天学一个 Linux 命令（17）：chmod](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=3&sn=e141cc4838dd46f3f6f6bfe9a0ea862a&chksm=e918bfcbde6f36dd2be7ee6cdb118db02c4d49e4a7d5953f0c10fc9f290669f33f6e3b3dad17&scene=21#wechat_redirect)

## 命令简介

mv 命令用于移动并重命名文件和目录。或者将文件从一个目录移动到另一个目录中，如果将一个文件移动到一个已经存在的目标文件中，这时目标文件的内容会被此文件内容覆盖。

如果源为文件，而目标为目录，mv 将进行文件的位置移动。如果源为目录，则目标只能是目录（不能为文件），mv 将进行目录的重命令名。

mv 命令移动文件时，在目标不同的情况下，会有下面4种不同的结果：

- 如果目标是指定的某一个具体路径，则源文件会被移动到此目录下，且文件名不变。
- 如果目标不是目录，则源文件名（只能有一个）会变为此目标文件名，如果存在同名文件，则会覆盖己存在的同名文件。
- 如果源文件和目标文件在同一个目录下，mv 的作用就是修改文件名。
- 当目标是目录时，源文件或目录可以是多个，这时所有的源文件都会被移至目标目录下。且所有的文件都将保留以前的文件名。

## 语法格式

```
mv [选项] 源文件或目录 目标文件或目录
mv [options] source destination
```

## 选项说明

```
-b   #当文件存在时，覆盖前，为其创建一个备份
-f   #如果移到的文件或目录与目标重复，则直接覆盖
-i   #交互式操作，覆盖前会提示用户进行确认操作，用户通过输入Y/N来确认是否覆盖
-u   #若目标文件已存在，且与需移动的文件同名，只有在源文件比目标文件较新时，才会更新目标文件
-t   #指定mv的目标目录，此选项使用于移动多个文件到一个目录的情况，此时目标文件在前，源文件在后。
-S<后缀>：#为备份文件指定后缀，而不使用默认的后缀（删除源文件中的斜杠“/”）
-n  #不覆盖任何现有文件
-T  #将目标当作普通文件，而不是目录
-v  #详细输出命令的执行过程
```

## 应用举例

```
#移动文件到目标目录
[root@centos7 testdir]# ll
total 0
-rw-r--r-- 1 root root 0 Feb 25  2021 filetest
-rw-r--r-- 1 root root 0 Feb 25  2021 testfile
[root@centos7 ~]# mv mingongge.txt testdir/
[root@centos7 ~]# ll testdir/
total 0
-rw-r--r-- 1 root root 0 Feb 25  2021 filetest
-rw-r--r-- 1 root root 0 Jan  2 08:43 mingongge.txt
-rw-r--r-- 1 root root 0 Feb 25  2021 testfile

#移动并重命令文件
[root@centos7 testdir]# mv mingongge.txt test/mingongge
[root@centos7 testdir]# ll test/
total 0
-rw-r--r-- 1 root root 0 Jan  2 08:50 mingongge
```

如果目标位置有同名文件，我们不希望它被覆盖，可以加上-n选项。

```
[root@centos7 testdir]# ll *.txt dir/*.txt
-rw-r--r-- 1 root root 0 Jan  2 08:58 dir/test1.txt
-rw-r--r-- 1 root root 0 Jan  2 08:58 dir/test2.txt
-rw-r--r-- 1 root root 0 Jan  2 09:03 test1.txt
-rw-r--r-- 1 root root 0 Jan  2 08:57 test2.txt
-rw-r--r-- 1 root root 0 Jan  2 09:03 test3.txt
[root@centos7 testdir]# mv -nv *.txt dir/
‘test3.txt’ -> ‘dir/test3.txt’    
#目标目录中没有test3.txt文件，所以移动成功
[root@centos7 testdir]# ll
total 0
drwxr-xr-x 2 root root 57 Jan  2 09:04 dir
-rw-r--r-- 1 root root  0 Jan  2 09:03 test1.txt
-rw-r--r-- 1 root root  0 Jan  2 08:57 test2.txt
```

备份功能

```
#如果test2.txt存在，它将会被重命令为test2.txt,原来的文件会被备份
[root@centos7 dir]# cat test1.txt 
1
[root@centos7 dir]# cat test2.txt 
2
[root@centos7 dir]# mv -b test1.txt test2.txt
mv: overwrite ‘test2.txt’? y
[root@centos7 dir]# ll
total 12
-rw-r--r-- 1 root root 2 Jan  2 09:12 test2.txt
-rw-r--r-- 1 root root 2 Jan  2 09:12 test2.txt~
-rw-r--r-- 1 root root 2 Jan  2 09:12 test3.txt
[root@centos7 dir]# cat test2.txt
1
[root@centos7 dir]# cat test2.txt~
2
#如果test3.txt存在，它将会被重命令为test3.txt.bak
[root@centos7 dir]# mv -b --suffix=.bak test2.txt test3.txt
mv: overwrite ‘test3.txt’? y
[root@centos7 dir]# ll
total 12
-rw-r--r-- 1 root root 2 Jan  2 09:12 test2.txt~
-rw-r--r-- 1 root root 2 Jan  2 09:12 test3.txt
-rw-r--r-- 1 root root 2 Jan  2 09:12 test3.txt.bak
[root@centos7 dir]# cat test3.txt
1
[root@centos7 dir]# cat test3.txt.bak 
3
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[微信出硬件了！或于春节上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=1&sn=3283c10df2814a41e23b3e130d30db6c&chksm=e918bfcbde6f36dd274ba8179dbde9c7c948ebb3c7e8deebdaedc9ce708b7c97ab19df261aff&scene=21#wechat_redirect)

[淦！又是美团。。。。这次吃相很难看！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=1&sn=2baa81b2f91f4c48885200341b93fcc9&chksm=e918bfbfde6f36a9e3b236eca2ec68c9ae9278daa518f9c8f2098fb4f1f79317ebc925748120&scene=21#wechat_redirect)

[全球最大色情网站宣布：封杀特朗普](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506525&idx=1&sn=f62a2391b5b9337ca7d4f3ab6873b0a1&chksm=e918bf41de6f3657214b067544f6bf65de6e6cfe704cf993ac4298167a1fe34111b7304ec52b&scene=21#wechat_redirect)

[红旗 Linux 桌面操作系统 11 来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506354&idx=1&sn=6f8d24fd517ab236c6609ffcc861c4b6&chksm=e918bcaede6f35b8b0bae415d0fa3d7bedbc2ce338803751759403657d0ea09c833bedad3f8f&scene=21#wechat_redirect)

[华为悄悄推出"应用市场"，免费、无广告，贼好用！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506289&idx=1&sn=87abe16e16d0a7c2478c0aa3b60cfeef&chksm=e918bc6dde6f357bcc0e8b5d09a00f42b24425553b527c5e9bc149a109fcb7a0a23b869fb2fa&scene=21#wechat_redirect)

[有人靠"抢茅台"月入百万，脚本曝光，开源可用！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506224&idx=1&sn=813fa2d7361e390a279e67eedc1c58d9&chksm=e918bc2cde6f353afc18449456d606febe129f438eface1ad429b5902515a72513f0867ed0c5&scene=21#wechat_redirect)

[这款国产SSH客户端很牛逼！网友直呼：666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=2&sn=d402aa5009f17a34196322e76fe007f4&chksm=e918bfcbde6f36dd2d88c9a049f063472fa8a4bb4c41968f72a96603c82f6de6355f979cd157&scene=21#wechat_redirect)

[职场防坑指南（2020 版）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=2&sn=55092622d21178c083e044ec74b4cc01&chksm=e918bfbfde6f36a9f755bd17eb343759de292da3b449951dd083c5d120acb23ec11556b03e90&scene=21#wechat_redirect)

[2020 年公众号最受欢迎文章！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506525&idx=2&sn=064f4fa1266932d747271f016df5607e&chksm=e918bf41de6f365766fe3b87ce8aabd4c74ecf4aa7d54ece3fdbc34a71dfa723bfaf5c608303&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
