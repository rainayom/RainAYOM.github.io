---
title: "每天学一个 Linux 命令（77）：dd"
author: "民工哥技术之路"
date: 2021-03-25
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=5&sn=76fec87e3bc0d05cfaf0e4b9d4c09332&chksm=e918cf10de6f4606fe9f7a3d58747cfa70f705ac76a03a82bb2a3e08b69771a199ac32a3d1ca#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

dd 命令用于复制文件并对原文件的内容进行转换和格式化处理

## 语法格式

```
dd [OPTIONS]...
```

## 选项说明

```
if=文件名   #指定源文件。
of=文件名   #指定目的文件。
ibs=bytes  #指定一个块大小为bytes个字节
obs=bytes  #指定一个块大小为bytes个字节
bs=bytes   #同时设置读入/输出的块大小为bytes个字节
cbs=bytes  #指定转换缓冲区大小
skip=blocks   #从输入文件开头跳过blocks个块后再开始复制
seek=blocks   #从输出文件开头跳过blocks个块后再开始复制
count=blocks  #仅拷贝blocks个块，块大小等于ibs指定的字节数
conv=<关键字>
#关键字可以有以下11种：
    conversion  #用指定的参数转换文件。
    ascii     #转换ebcdic为ascii
    ebcdic   #转换ascii为ebcdic
    ibm      #转换ascii为alternate ebcdic
    block    #把每一行转换为长度为cbs
    unblock  #使每一行的长度都为cbs
    lcase    #把大写字符转换为小写字符
    ucase    #把小写字符转换为大写字符
    swab     #交换输入的每对字节
    noerror  #出错时不停止
    notrunc  #不截短输出文件
    sync     #将每个输入块填充到ibs个字节
--help     #显示帮助信息
--version  #显示版本信息
```

## 应用举例

创建 ISO 光盘映像。

```
dd if=/dev/sr0 of=/cd/cdrom.iso bs=2048 conv=noerror,sync
```

创建 /dev/sda 硬盘驱动器的 img 文件

```
dd if=/dev/sda of=~/disk1.img
```

将内容从 if= drive /dev/sda 复制到 of= drive /dev/sdb：

```
dd if=/dev/sda of=/dev/sdb
```

创建一个文件，大小为100M

```
[root@localhost text]# dd if=/dev/zero of=mingongge.txt bs=100M count=1
1+0 records in
1+0 records out
104857600 bytes (1.0 MB) copied, 0.006107 seconds, 172 MB/s
 
[root@localhost text]# du -sh mingongge.txt 
100.1M    mingongge.txt
```

生成随机字符串

```
[root@centos7 ~]# dd if=/dev/urandom bs=1 count=33|base64 -w 0
33+0 records in
33+0 records out
33 bytes (33 B) copied, 0.000199534 s, 165 kB/s
XrjvbxfTkz97rBuTmP5Ahb6gWN6E/uPyXqi/CAgBkEZ8
```

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[2020 国内互联网公司薪酬、加班排名出炉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=1&sn=8bbe3be7e87ce5999deb1ff8f7be325f&chksm=e918cc02de6f4514da91ccd76c382b7a067d8c0e67c2d07809b5bf7bc0d43b4c9aa5ec8c1d9d&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[彻夜怒肝！Docker 常见疑难杂症解决方案已撸完](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=1&sn=c78499a0684f7d7ef82bfdcedd4b4150&chksm=e918c28fde6f4b993d5a3ea0600b3a06b6cca768037425dae7142833c8f4cadfbae5dd9d0fc3&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[每天学一个 Linux 命令（73）：curl](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510446&idx=2&sn=07ff201c5bfdc3c93b0169ca2447e3b4&chksm=e918ccb2de6f45a44b0e1a47925f08c472c5924d85d5e118be211f043a2ebd3e29529c9ae778&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
