---
title: "每天学一个 Linux 命令（28）：ln"
author: "民工哥技术之路"
date: 2021-01-25
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=3&sn=b678598cf12ead6196b43d29f0a14094&chksm=e918b84ade6f315ccb1f2be94bd90fa06cab84765c5e6ada4f367d7dc630f741253e6751dd86#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

**昨日推荐：**[每天学一个 Linux 命令（27）：head](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=3&sn=092d4ee0e55c983a3a5ade7886866d38&chksm=e918b82fde6f3139ce466f1869b5d6d70f17f2bbbd4f614bdde15d7218510d12c7e0ed86bcdb&scene=21#wechat_redirect)

## 命令简介

ln 命令用于创建（软/硬）链接文件。

在linux系统中，有两种链接类型：硬链接与软件，默认创建的就是硬链接，创建软链接需要-s选项来配合完成。

**硬链接文件**是指通过索引节点来进行链接，在Linux系统中多个文件同时指向同一个索引节点，这种情况下的文件被称为硬链接文件。

**软链接文件**也称做符号链接（同Windows系统中快捷方式）。实际上它是一个文本文件，文本文件里存储着指向源文件链接的位置信息。

## 命令格式

```
ln [选项] [链接文件名]
ln [OPTION] [LINKNAME]
```

## 选项说明

```
-b #创建备份文件
-f #强行删除任何已存在的目标文件
-i #覆盖现有文件前先询问用户
-s #给一个文件创建软链接
-v #打印每个链接文件的名称
--help     #打印帮助信息后退出
--version  #打印版本信息后退出
```

## 应用举例

```
#在当前目录中创建硬链接
[root@centos7 testdir]# ln test2.txt test3
[root@centos7 testdir]# ls -li test*
50342754 -rw-r--r-- 2 root root 6 Jan 16 02:47 test2.txt
50342754 -rw-r--r-- 2 root root 6 Jan 16 02:47 test3
#从结果可以看出硬链接文件与源文件的inode号一样

#在当前目录中创建软链接
[root@centos7 testdir]# ln -s test2.txt test4
[root@centos7 testdir]# ls -li test*
50342754 -rw-r--r-- 2 root root 6 Jan 16 02:47 test2.txt
50342754 -rw-r--r-- 2 root root 6 Jan 16 02:47 test3
50342753 lrwxrwxrwx 1 root root 9 Jan 16 03:57 test4 -> test2.txt
#从结果可以看出，软链接与源文件的inode号不一样

#创建源文件test2.txt的软件链接文件名为test3，如果test3存，则将其改名为test3~
[root@centos7 testdir]# ln -s -b test2.txt test3
[root@centos7 testdir]# ls -li test*
50342754 -rw-r--r-- 2 root root 6 Jan 16 02:47 test2.txt
50342767 lrwxrwxrwx 1 root root 9 Jan 16 04:06 test3 -> test2.txt
50342754 -rw-r--r-- 2 root root 6 Jan 16 02:47 test3~
50342753 lrwxrwxrwx 1 root root 9 Jan 16 03:57 test4 -> test2.txt
```

基础入门必备命令之一，非常简单易学，掌握这些就够了。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见 CentOS! Rocky Linux 要来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=1&sn=489347be0754aef49eae8fb1a5c2c56c&chksm=e918b82fde6f31394fe86ac3240285fe0b4813e8db899c9e664daf0c5833aba57871c149126f&scene=21#wechat_redirect)

[马云消失后首次露面！神态似有疲惫](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=1&sn=57d4782f7cb5db85028dac0fdff21746&chksm=e918b9e6de6f30f0bdfc8ae24ae18c9144c39631176063c6c9fed2b2df418d6d0a5e272789d5&scene=21#wechat_redirect)

[大更新！微信 8.0 来啦，满屏的炸弹！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=1&sn=f69a0c7c812b64e6f26b2aaa7ac90713&chksm=e918b9b6de6f30a0c793b6da2e039260ce5c213ba75c0a5915102ed6fd0afa317f890afdd1f4&scene=21#wechat_redirect)

[Flash 已死？莫慌！中国特供版来了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=1&sn=5fe3c50a333f53ed560db9b1c0d8c38a&chksm=e918b925de6f303307ef37b660b1c4fbe9492526fd441a8684c83f849b69a71bee98965dc471&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

[小米经营十年的软件倒了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=1&sn=5b3f0fd865cc8bb62787d02b632d50f3&chksm=e918b900de6f3016fcf0c1f34a7d0176f4a8c835285f4dd33ba2744ec576966c53349958b4e9&scene=21#wechat_redirect)

[Linux 的安全合规性检查和加固](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=2&sn=d1f59a9b0d1dbdf596ec8228bf602498&chksm=e918b9b6de6f30a09ee2454c5ead254ffde4cfb3bc4f45f16e33b39d32e94cb6d3d9cb25afa4&scene=21#wechat_redirect)

[字节跳动的无奈！20 亿打水漂。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[ELK Stack 日志平台性能优化实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=2&sn=1ed52e067a3d719639ad9a054ec9f7f1&chksm=e918b925de6f3033da622fd60ded7e0fed9733a84dcbe4c2dab7d5af76f7461ed6d126793166&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
