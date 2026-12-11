---
title: "每天学一个 Linux 命令（22）：pwd"
author: "民工哥技术之路"
date: 2021-01-19
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506924&idx=3&sn=d1a98c2098b8633038d9c8021fa79c54&chksm=e918bef0de6f37e60d3e944165f0f1c5c11e4fbcab3cf27e60e9f9854414845dd884841588af#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（21）：tree](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=3&sn=671219b562406617faf722700a60f9db&chksm=e918be80de6f3796482fc4823bba199390de4d145466d186c3f36fcfed2338f92cbe9180c181&scene=21#wechat_redirect)

## 命令简介

pwd (print working directory)显示用户当前工作目录的绝对路径。

pwd 命令将当前用户的工作目录的全路径名称（从根目录）以绝对路径的方式标准输出在屏幕上。

## 语法格式

```
tree [选项] [.....]
pwd  [OPTION]...
```

## 选项说明

```
-P  #打印当前目录的完整路径信息
--help  #显示帮助信息
--version #显示版本信息
```

## 应用举例

```
#打印当前工作目录路径
[root@centos7 dir]# pwd
/root/testdir/dir
#下面就是有链接文件
[root@centos7 var]# ll mail
lrwxrwxrwx. 1 root root 10 Aug 20 10:31 mail -> spool/mail
[root@centos7 mail]# pwd
/var/mail
[root@centos7 mail]# pwd -P
/var/spool/mail
```

pwd命令非常简单，基本上只会用到打印当前工作目录的功能，所以掌握起来很容易，同cd/ls/shutdown等一些命令一样，属于入门的最基础命令。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[字节跳动的无奈！20 亿打水漂。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[国家出手！严令禁止](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=1&sn=5e3b8c32cbe13feafbdb7a34692314b7&chksm=e918be77de6f376114d37b24a62c1fad1fbad67909bec169dc749d115ff2a8dd4b18da2f7327&scene=21#wechat_redirect)

[再见 Win10！下一代操作系统来了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=1&sn=eb39ab8557b5f2eb1b1c5cbeb7b830a5&chksm=e918be24de6f3732eb745c333924045301dfbd383a3fe46bd7bc5046bf816e9196a1bbd692e2&scene=21#wechat_redirect)

[996 违法？？？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=1&sn=ad34b0a25f3c195cb67a85bf5774e030&chksm=e918be1fde6f37090713d25359ed761c3372c488d2e49e13c8d25fe040070919c631d40ec612&scene=21#wechat_redirect)

[微信出硬件了！或于春节上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=1&sn=3283c10df2814a41e23b3e130d30db6c&chksm=e918bfcbde6f36dd274ba8179dbde9c7c948ebb3c7e8deebdaedc9ce708b7c97ab19df261aff&scene=21#wechat_redirect)

[淦！又是美团。。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=1&sn=2baa81b2f91f4c48885200341b93fcc9&chksm=e918bfbfde6f36a9e3b236eca2ec68c9ae9278daa518f9c8f2098fb4f1f79317ebc925748120&scene=21#wechat_redirect)

[全球最大色情网站宣布：封杀特朗普](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506525&idx=1&sn=f62a2391b5b9337ca7d4f3ab6873b0a1&chksm=e918bf41de6f3657214b067544f6bf65de6e6cfe704cf993ac4298167a1fe34111b7304ec52b&scene=21#wechat_redirect)

[干货！Linux 上 OS、CPU、内存、硬盘信息查询](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=2&sn=ccbab721d64f20d08a5546c11a1f0c44&chksm=e918be80de6f3796bcf639827e9ceb7baaad266c5ecae31fd767dcb64f895cfcbc58c59747ab&scene=21#wechat_redirect)

[为啥这么多公司用 ZooKeeper？它到底解决了什么问题？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=2&sn=025f54b5fd56c4dcb453bc56fa5eedd0&chksm=e918be77de6f37619b0439c447232662cad8de97573b50f24089dc671fff711e9d71c7bba20f&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
