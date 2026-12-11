---
title: "每天学一个 Linux 命令（24）：chattr/lsattr"
author: "民工哥技术之路"
date: 2021-01-21
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=3&sn=b08829fdf720b9af9dc8dcdbfec515c6&chksm=e918b925de6f3033347a8b97d930147de6de5d94b4cc3f3552f645f00613f74dad18d4b4915f#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（23）：file](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=3&sn=f7d31d88e6f43a23d33a12e708dd81f5&chksm=e918b900de6f3016ab279224f7ad4fff2396e82b641a8f1860658cbd2831122c1bc7aaefb6a8&scene=21#wechat_redirect)

## 命令简介

chattr 用来改变文件（扩展）属性。通常我们叫这个属性为特殊属性。

lsattr 查看文件扩展属性。

这种特殊属性有以下8种模式：

```
a #限定文件具有某种功能。这个对于日志文件非常有作用，比如，不允许删除，只允许向里面追加内容。
b #不更新或修改文件或目录的最后存储时间
c #将文件或目录压缩后存储
d #将文件或目录排除在倾倒操作之外
i #锁定文件或目录，不被更改
s #秘密删除文件或目录
S #动态实时更新文件或目录
u #防止文件或目录被意外删除
```

如果文件或目录被配置了上述8种之一的扩展属性，通过lsattr命令可以查看到：

```
[root@centos7 testdir]# lsattr
----i----------- ./dir
#结果说明这个目录被配置扩展属性
[root@centos7 testdir]# chattr -i dir
[root@centos7 testdir]# lsattr
---------------- ./dir
```

## 语法格式

```
chattr [选项] mode file
lsattr [选项] file
```

## 选项说明

chattr选项说明

```
-R  #递归处理，将目录下的所有文件及子目录都加上此扩展属性
-v<版本编号> #设置文件或目录版本号
-V  #显示指令执行过程；
+ <属性> #添加文件或目录的某个扩展属性
- <属性> #解除文件或目录的某个扩展属性
= <属性> #指定某个扩展性至指定的文件或目录
```

lsattr选项说明

```
-E  #显示属性的当前值
-D  #显示扩展属性的名称
-R  #递归
-V  #显示版本信息
-a  #列出目录下所有文件，包括隐藏文件
#注意-E -D -R三个选项是不可以一起使用的，它们是相互排斥的。
```

## 应用举例

```
#防止误删除的作用
[root@centos7 testdir]# chattr +a test2.txt
[root@centos7 testdir]# lsattr test2.txt
-----a---------- test2.txt
#不允许直接替换，只允许追加内容
[root@centos7 testdir]# echo "12345">test2.txt
-bash: test2.txt: Operation not permitted  

#查看文件或目录有没有扩展属性
[root@centos7 testdir]# echo "12345">>test2.txt
[root@centos7 testdir]# lsattr
---------------- ./dir
---------------- ./test2.txt~
-----a---------- ./test2.txt
lsattr: Operation not supported While reading flags on ./cp
```

这两个命令在日常工作也会常用到，锁定文件，或者当文件或系统出现故障时用于排查。

```
[root@centos7 testdir]# lsattr
---------------- ./dir
---------------- ./test2.txt~
----i----------- ./test2.txt
lsattr: Operation not supported While reading flags on ./cp
[root@centos7 testdir]# echo "12345">>test2.txt
-bash: test2.txt: Permission denied
```

比如上述情况，如果此文件是一个要实时存储数据的文件，被锁定了，那么就可能会引发应用运行故障，所以，这时就可以通过lsattr命令来查看与排查。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[小米经营十年的软件倒了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=1&sn=5b3f0fd865cc8bb62787d02b632d50f3&chksm=e918b900de6f3016fcf0c1f34a7d0176f4a8c835285f4dd33ba2744ec576966c53349958b4e9&scene=21#wechat_redirect)

[一文详解负载均衡和反向代理的真实区别](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=2&sn=32122231816398034db76b99dc731d9c&chksm=e918b900de6f3016ba12d448d845132ac8c4aaf19f2f2cde2d23eec2f35449e791e33ae4f338&scene=21#wechat_redirect)

[字节跳动的无奈！20 亿打水漂。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[7款小“神器”火了！让 Windows 效率起飞](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506924&idx=2&sn=0dc1816738ec171b2e57a2885ac3aa98&chksm=e918bef0de6f37e6abd54cff04239e006010966a6bbb9f9a1937e2b34419ac760819d0188442&scene=21#wechat_redirect)

[国家出手！严令禁止](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=1&sn=5e3b8c32cbe13feafbdb7a34692314b7&chksm=e918be77de6f376114d37b24a62c1fad1fbad67909bec169dc749d115ff2a8dd4b18da2f7327&scene=21#wechat_redirect)

[干货！Linux 上 OS、CPU、内存、硬盘信息查询](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=2&sn=ccbab721d64f20d08a5546c11a1f0c44&chksm=e918be80de6f3796bcf639827e9ceb7baaad266c5ecae31fd767dcb64f895cfcbc58c59747ab&scene=21#wechat_redirect)

[再见 Win10！下一代操作系统来了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=1&sn=eb39ab8557b5f2eb1b1c5cbeb7b830a5&chksm=e918be24de6f3732eb745c333924045301dfbd383a3fe46bd7bc5046bf816e9196a1bbd692e2&scene=21#wechat_redirect)

[996 违法？？？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=1&sn=ad34b0a25f3c195cb67a85bf5774e030&chksm=e918be1fde6f37090713d25359ed761c3372c488d2e49e13c8d25fe040070919c631d40ec612&scene=21#wechat_redirect)

[微信出硬件了！或于春节上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=1&sn=3283c10df2814a41e23b3e130d30db6c&chksm=e918bfcbde6f36dd274ba8179dbde9c7c948ebb3c7e8deebdaedc9ce708b7c97ab19df261aff&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
