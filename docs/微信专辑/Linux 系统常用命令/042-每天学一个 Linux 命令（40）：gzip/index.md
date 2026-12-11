---
title: "每天学一个 Linux 命令（40）：gzip"
author: "民工哥技术之路"
date: 2021-02-20
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=2&sn=a76e5216155c9d43b26073f1ae5acc6b&chksm=e918bacbde6f33dde93462e2d0db0d2d2be9df8308cbc5f7cf978d85205652bd2dc6f620308a#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（39）：tar](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507900&idx=2&sn=968de5395cc1524af561db8a300725a9&chksm=e918baa0de6f33b638378a9bb6b1eea78fb1033b4e97ae7082a65bf01fe161ff094d70e6e247&scene=21#wechat_redirect)

## 命令简介

gzip 命令用来压缩文件，gzip，gunzip命令用于压缩或扩展 GNU GZIP 格式的文件。

如果压缩文件名对其文件系统而言太长，则gzip会将其截断。默认情况下，gzip 会将原始文件名和时间戳等信息保留在新产生的压缩文件中。

## 语法格式

```
gzip [ OPTIONS ]  [ name ]
gunzip [ OPTIONS ] [ name ]
```

## 选项说明

```
-a  #使用ASCII文字模式
-c  #将输出写入到标准输出，保持原始文件不变。
-d  #解压缩文件
-f  #强制压缩文件
-h  #显示在线帮助信息
-l  #列出压缩文件的相关信息
-L  #显示版本与版权信息
-n  #压缩文件时，不保留原来的文件名称及时间戳等属性信息
-N  #压缩文件时，保留原来的文件名称及时间戳属性信息
-q  #不显示警告信息
-r  #递归处理，将指定目录下的所有文件及子目录一并处理
-t  #测试压缩文件是否正确无误
-v  #显示命令执行过程信息
-V  #显示版本信息
-<压缩效率>  #压缩效率是一个介于1~9的数值，默认值为“6”，指定的值越高，压缩率就越高
```

## 应用举例

把当前目录所有的文件压缩成.gz包

```
[root@centos7 testdir]# gzip *
[root@centos7 testdir]# ll
total 24
-rw-r--r-- 1 root root 59 Jan 16 12:15 cest.txt.gz
-rw-r--r-- 1 root root 57 Jan 16 12:12 cuttest.txt.gz
-rw-r--r-- 1 root root 81 Jan 16 09:55 mingongge1.txt.gz
-rw-r--r-- 1 root root 51 Jan 16 03:36 mingongge2.txt.gz
-rw-r--r-- 1 root root 87 Jan 16 09:59 mingongge.txt.md5.gz
-rw-r--r-- 1 root root 65 Jan 16 10:19 sort.cut.txt.gz
```

把当前目录的每个压缩的文件解压，并列出详细的信息

```
[root@centos7 testdir]# gzip -dv *
cest.txt.gz:  77.8% -- replaced with cest.txt
cuttest.txt.gz:  73.5% -- replaced with cuttest.txt
mingongge1.txt.gz:  61.3% -- replaced with mingongge1.txt
mingongge2.txt.gz:  25.0% -- replaced with mingongge2.txt
mingongge.txt.md5.gz:  -4.1% -- replaced with mingongge.txt.md5
sort.cut.txt.gz:  19.0% -- replaced with sort.cut.txt
[root@centos7 testdir]# ll
total 24
-rw-r--r-- 1 root root 144 Jan 16 12:15 cest.txt
-rw-r--r-- 1 root root 102 Jan 16 12:12 cuttest.txt
-rw-r--r-- 1 root root 124 Jan 16 09:55 mingongge1.txt
-rw-r--r-- 1 root root  24 Jan 16 03:36 mingongge2.txt
-rw-r--r-- 1 root root  49 Jan 16 09:59 mingongge.txt.md5
-rw-r--r-- 1 root root  42 Jan 16 10:19 sort.cut.txt
```

详细显当前目录每个压缩的文件的信息，但不将文件解压出来

```
[root@centos7 testdir]# gzip -l *
         compressed        uncompressed  ratio uncompressed_name
                 59                 144  77.8% cest.txt
                 57                 102  73.5% cuttest.txt
                 81                 124  61.3% mingongge1.txt
                 51                  24  25.0% mingongge2.txt
                 87                  49  -4.1% mingongge.txt.md5
                 65                  42  19.0% sort.cut.txt
                400                 485  23.9% (totals)
```

和tar命令的常用用法基本一样，都属于文件压缩与解压命令。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[8000 亿元！你贡献了多少？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507889&idx=1&sn=e9fdb7b4c440b24315a3f818ecd1b533&chksm=e918baadde6f33bbc0df4cb78ec6241bf52b3efa0b123df0a59347f26b5cb89d3b80e8f1970a&scene=21#wechat_redirect)

[每天学一个 Linux 命令（39）：tar](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507900&idx=2&sn=968de5395cc1524af561db8a300725a9&chksm=e918baa0de6f33b638378a9bb6b1eea78fb1033b4e97ae7082a65bf01fe161ff094d70e6e247&scene=21#wechat_redirect)

[公务员 or 996 ？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507877&idx=1&sn=511fefba71c176c497b62cf43c231fcf&chksm=e918bab9de6f33aff7ff9d1bbcabb2f4ceff7c413f3272cc7c3896c6a2961f4a206228ed21c6&scene=21#wechat_redirect)

[为什么黑客从不用鼠标，一直在敲键盘？看完长见识了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507824&idx=1&sn=d39b5820ad77e897bb801be9294c0058&chksm=e918ba6cde6f337ac242d43309df1dacc785b36d325b81b056685e4a5cddb290f09adb9294d1&scene=21#wechat_redirect)

[超详细！kafka 入门最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507677&idx=2&sn=213a27d76ff4d83e7ba80431d7b80b60&chksm=e918bbc1de6f32d7067d76179212371f6040805c78809e911a6486c72f936a75d54cb492d4d2&scene=21#wechat_redirect)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

[Bash 脚本进阶，经典用法及其案例](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=1&sn=f3bfe38e4b4bc67c241c403b1570bfc2&chksm=e918bb4bde6f325de74b34262fc1053ab2dc637fa71ea6e4e79a3925c6cd6a4a5e561b5504e4&scene=21#wechat_redirect)

[只知道HDFS和GFS？你其实并不懂分布式文件系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=2&sn=a44f747927adf54f88834b25340c688b&chksm=e918b8e1de6f31f70b8373c4d2ceaaf300c20416b50d869f80adf8f28af770b54df7e9439fb4&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
