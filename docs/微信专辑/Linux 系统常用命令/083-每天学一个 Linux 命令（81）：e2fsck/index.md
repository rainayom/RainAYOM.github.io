---
title: "每天学一个 Linux 命令（81）：e2fsck"
author: "民工哥技术之路"
date: 2021-03-26
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510586&idx=2&sn=23cc226808800e19df1d3769c764563e&chksm=e918cf26de6f4630483c4f06190dfcce04a4ea98f9020b26437d21e182f0c6ff08b0d2083121#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

**推荐阅读：**[每天学一个 Linux 命令（76）：fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=4&sn=0aaa6d577695f58beb7e6f7e740bb2a8&chksm=e918cf10de6f4606d5863e74aee919d426e9655021153c6e944b3c442c2abf652cc6be3061dc&scene=21#wechat_redirect)

## 命令简介

e2fsck 命令用于检查 ext2/ext3/ext4 类型文件系统。

## 语法格式

```
e2fsck [-panyrcdfvtDFV] [-b superblock] [-B blocksize]
  [-I inode_buffer_blocks] [-P process_inode_size]
  [-l|-L bad_blocks_file] [-C fd] [-j external_journal]
  [-E extended-options] device
```

## 选项说明

```
-d     #显示debug排错信息
-t     #显示时间信息
-p      #不提示，自动修复文件系统
-n      #以只读模式开启文件系统
-y      #采取非互动方式执行，所有提示都以"yes"确认
-c      #执行badblocks，把损坏的区块标记出来
-f      #强制检查
-v      #显示详细信息
-b superblock        #设定 superblock 位置
-B blocksize         #指定区块的大小，单位为字节
-j external_journal  #设置在哪里可以找到这个文件系统的外部日志的路径名
-l bad_blocks_file   #将文件中指定的区块加到损坏区块列表
-L bad_blocks_file   #先清除损坏区块列表，再将文件中指定的区块加到损坏区块列表
-C<文件描述符>        #将检查过程的信息完整记录在 file descriptor 中，使得整个检查过程都能完整监控。
```

e2fsck 命令执行后返回值及意义如下

```
0   #没有任何错误发生
1   #文件系统发生错误，并且已经修正
2   #文件系统发生错误，并且已经修正
4   #文件系统发生错误，但没有修正
8   #运作时发生错误
16  #使用的语法发生错误
128 #共享的函数库发生错误
```

## 应用举例

检查磁盘分区/dev/sdb 的文件系统

```
[root@centos7 ~]# e2fsck /dev/sdb
e2fsck 1.42.9 (28-Dec-2013)
/dev/sdb: clean, 11/655360 files, 83137/2621440 blocks
```

检查磁盘分区/dev/sdb 的文件系统，自动修复文件系统

```
[root@centos7 ~]# e2fsck -p /dev/sdb
```

[每天学一个 Linux 命令（74）：host](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=2&sn=b052597f5f277ee1bdd4615d1a6522ee&chksm=e918cf10de6f46066a697a76f234d63cc28a84df1182fc99daeb2486b75ab9fe1d8137f23ef1&scene=21#wechat_redirect)

[每天学一个 Linux 命令（75）：mount/umount](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=3&sn=b5adbfd66005108535d961623f0708c0&chksm=e918cf10de6f4606780b4b87d0e5c5517bdc183c89062195647c44eafdc1829d9cda39f9f8cb&scene=21#wechat_redirect)

[每天学一个 Linux 命令（77）：dd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=5&sn=76fec87e3bc0d05cfaf0e4b9d4c09332&chksm=e918cf10de6f4606fe9f7a3d58747cfa70f705ac76a03a82bb2a3e08b69771a199ac32a3d1ca&scene=21#wechat_redirect)

[每天学一个 Linux 命令（78）：fdisk](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=6&sn=4f08021e7678cdf302fa16852118721a&chksm=e918cf10de6f460691ae5f470a666485db6414948710dddfc65ac26844741fc227d6233acb24&scene=21#wechat_redirect)

[每天学一个 Linux 命令（79）：parted](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=7&sn=3d9f2baef5ea4f861621ff4c71da05f0&chksm=e918cf10de6f4606a4d9e59ddb6711821ed215afefc1176db44033d6c736d7ace84044d2f584&scene=21#wechat_redirect)

[每天学一个 Linux 命令（80）：mkfs](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=8&sn=7bab90cf5722d6c78dc9f1fafd5a2161&chksm=e918cf10de6f4606c1f00adda4d8b00ffe17326cc07429af87cdf6fe5881cb943dc3f91355ee&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[从零开始掌握 HAProxy，也不难嘛！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=1&sn=6f304c49aaee84e414736550e0f905a5&chksm=e918cf10de6f4606e9536eac44c255ed08ed29dde5cfab1a73c15f3a4526d96bb279b0145a6c&scene=21#wechat_redirect)

[2020 国内互联网公司薪酬、加班排名出炉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=1&sn=8bbe3be7e87ce5999deb1ff8f7be325f&chksm=e918cc02de6f4514da91ccd76c382b7a067d8c0e67c2d07809b5bf7bc0d43b4c9aa5ec8c1d9d&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[每天学一个 Linux 命令（73）：curl](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510446&idx=2&sn=07ff201c5bfdc3c93b0169ca2447e3b4&chksm=e918ccb2de6f45a44b0e1a47925f08c472c5924d85d5e118be211f043a2ebd3e29529c9ae778&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[彻夜怒肝！Docker 常见疑难杂症解决方案已撸完](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=1&sn=c78499a0684f7d7ef82bfdcedd4b4150&chksm=e918c28fde6f4b993d5a3ea0600b3a06b6cca768037425dae7142833c8f4cadfbae5dd9d0fc3&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
