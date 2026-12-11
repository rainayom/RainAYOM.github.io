---
title: "每天学一个 Linux 命令（23）：file"
author: "民工哥技术之路"
date: 2021-01-20
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=3&sn=f7d31d88e6f43a23d33a12e708dd81f5&chksm=e918b900de6f3016ab279224f7ad4fff2396e82b641a8f1860658cbd2831122c1bc7aaefb6a8#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（22）：pwd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506924&idx=3&sn=d1a98c2098b8633038d9c8021fa79c54&chksm=e918bef0de6f37e60d3e944165f0f1c5c11e4fbcab3cf27e60e9f9854414845dd884841588af&scene=21#wechat_redirect)

## 命令简介

file 命令用于查看指定文件的类型。

在Linux系统中，一切皆文件。这里就不得不提一下Linux系统中的文件类型：

```
普通文件 #属性信息表示为 - 
目录文件 #属性信息表示为 d
链接文件 #属性信息表示为 l
套接字文件 #属性信息表示为 s
字符设备文件 #属性信息表示为 b
块设备文件 #属性信息表示为 c
管道文件 #属性信息表示为 p
```

文件的属性信息在之前的文章： [每天学一个 Linux 命令（17）：chmod](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=3&sn=e141cc4838dd46f3f6f6bfe9a0ea862a&chksm=e918bfcbde6f36dd2be7ee6cdb118db02c4d49e4a7d5953f0c10fc9f290669f33f6e3b3dad17&scene=21#wechat_redirect) 中有介绍，文件类型信息一般都是位于文件权限信息之首的位置。

```
[root@centos7 testdir]# ll
total 0
lrwxrwxrwx 1 root root 11 Jan 15 22:50 cp -> /usr/bin/cp
drwxr-xr-x 2 root root 62 Jan  2 09:15 dir
-rw-r--r-- 1 root root  0 Jan  2 09:03 test2.txt
-rw-r--r-- 1 root root  0 Jan  2 08:57 test2.txt~
```

## 语法格式

```
file [选项] [文件名或目录名]
```

## 选项说明

```
-b：#列出结果，但不显示文件名称
-c：#详细显示指令执行过程
-L：#显示链接文件的源文件类型
-m<魔法数字文件>：#指定魔法数字文件
-v：#打印出版本信息
-z：#查看压缩文件的内容
```

## 应用举例

```
#查看文件类型
[root@centos7 testdir]# file cp
cp: symbolic link to `/usr/bin/cp`
[root@centos7 testdir]# file dir
dir: directory
[root@centos7 testdir]# file test2.txt
test2.txt: empty
[root@centos7 testdir]# file test2.txt~
test2.txt~: empty

#直接显示结果，不显示文件名
[root@centos7 testdir]# file -b dir
directory

#解读压缩文件的内容
[root@centos7 ~]# file -z httpd-2.4.46.tar.gz
httpd-2.4.46.tar.gz: POSIX tar archive (GNU) (gzip compressed data, was "httpd-2.4.46.tar", from Unix, last modified: Sat Aug  1 10:12:01 2020, max compression)
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[字节跳动的无奈！20 亿打水漂。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[7款小“神器”火了！让 Windows 效率起飞](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506924&idx=2&sn=0dc1816738ec171b2e57a2885ac3aa98&chksm=e918bef0de6f37e6abd54cff04239e006010966a6bbb9f9a1937e2b34419ac760819d0188442&scene=21#wechat_redirect)

[刚刚，国家出手！严令禁止](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=1&sn=5e3b8c32cbe13feafbdb7a34692314b7&chksm=e918be77de6f376114d37b24a62c1fad1fbad67909bec169dc749d115ff2a8dd4b18da2f7327&scene=21#wechat_redirect)

[再见 Win10！下一代操作系统来了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=1&sn=eb39ab8557b5f2eb1b1c5cbeb7b830a5&chksm=e918be24de6f3732eb745c333924045301dfbd383a3fe46bd7bc5046bf816e9196a1bbd692e2&scene=21#wechat_redirect)

[996 违法？？？真相可能不是你想的那样](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=1&sn=ad34b0a25f3c195cb67a85bf5774e030&chksm=e918be1fde6f37090713d25359ed761c3372c488d2e49e13c8d25fe040070919c631d40ec612&scene=21#wechat_redirect)

[微信出硬件了！或于春节上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=1&sn=3283c10df2814a41e23b3e130d30db6c&chksm=e918bfcbde6f36dd274ba8179dbde9c7c948ebb3c7e8deebdaedc9ce708b7c97ab19df261aff&scene=21#wechat_redirect)

[淦！又是美团。。。。这次吃相太难看！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=1&sn=2baa81b2f91f4c48885200341b93fcc9&chksm=e918bfbfde6f36a9e3b236eca2ec68c9ae9278daa518f9c8f2098fb4f1f79317ebc925748120&scene=21#wechat_redirect)

[干货！Linux 上 OS、CPU、内存、硬盘信息查询](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=2&sn=ccbab721d64f20d08a5546c11a1f0c44&chksm=e918be80de6f3796bcf639827e9ceb7baaad266c5ecae31fd767dcb64f895cfcbc58c59747ab&scene=21#wechat_redirect)

[为啥这么多公司用 ZooKeeper？它到底解决了什么问题？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=2&sn=025f54b5fd56c4dcb453bc56fa5eedd0&chksm=e918be77de6f37619b0439c447232662cad8de97573b50f24089dc671fff711e9d71c7bba20f&scene=21#wechat_redirect)

[Redis 6.0 集群搭建实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=2&sn=45645ef63701a94ec5d71273322a75b9&chksm=e918be1fde6f3709eaa33d9706c1e803b7816e3158f5c642fe949230094e4142d4dbc6528d0a&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
