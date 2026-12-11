---
title: "每天学一个 Linux 命令（27）：head"
author: "民工哥技术之路"
date: 2021-01-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=3&sn=092d4ee0e55c983a3a5ade7886866d38&chksm=e918b82fde6f3139ce466f1869b5d6d70f17f2bbbd4f614bdde15d7218510d12c7e0ed86bcdb#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（26）：less](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=3&sn=c5507ee9e3b112486f5ca88a57b0d113&chksm=e918b9e6de6f30f0f1fb918704a516f00b7cbd9f8b53493c7b54fb4e8399dd91051002726863&scene=21#wechat_redirect)

## 命令简介

head 显示文件内容的头部。在系统默认情况下，head 命令只显示文件的头10 行内容。

## 命令格式

```
head [选项] [文件名]
head [OPTION] [FILE]
```

## 选项说明

```
-n<数字>  #按指定行数显示（从文件开头位置计算）
-c<字符数>  #按指定的字符数显示（从文件的第一个字符开始计算）
-v  #显示文件名信息
-q  #不显示文件名信息
--help     #打印帮助信息后退出
--version  #打印版本信息后退出
```

## 应用举例

```
#显示文件mingongge.txt前150行内容(如果没有其它参数，可以不需要-n)
head -150 mingongge.txt 

#显示文件mingongge1.txt 和mingongge2.txt的前100行内容
head -100 mingongge1.txt mingongge2.txt
 
[root@centos7 testdir]# head -100 mingongge1.txt mingongge2.txt
==> mingongge1.txt <==
11111111111111111111
22222222222222222222222
33333333333333333333333333
444444444444444444444444
....

==> mingongge2.txt <==
head1
head2
head3
head4
....
#注意：默认情况，一次显示多个文件的话，默认是显示文件名信息的，可以不加-v参数。
[root@centos7 testdir]# head -q -n 3 mingongge1.txt mingongge2.txt
11111111111111111111
22222222222222222222222
33333333333333333333333333
head1
head2
head3
```

常用的用法基本就这些，与more\less命令一样，都属于比较常用且简单的命令。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[马云消失后首次露面！神态似有疲惫](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=1&sn=57d4782f7cb5db85028dac0fdff21746&chksm=e918b9e6de6f30f0bdfc8ae24ae18c9144c39631176063c6c9fed2b2df418d6d0a5e272789d5&scene=21#wechat_redirect)

[非常强悍的 RabbitMQ 总结，写得真好！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=2&sn=9ec87ca8e88207365c0c4154b5b4f471&chksm=e918b9e6de6f30f09aa9bbdce0359a73a0d0fb2ca24c3653e153586d9c456a849599348aa93f&scene=21#wechat_redirect)

[大更新！微信 8.0 来啦，满屏的炸弹。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=1&sn=f69a0c7c812b64e6f26b2aaa7ac90713&chksm=e918b9b6de6f30a0c793b6da2e039260ce5c213ba75c0a5915102ed6fd0afa317f890afdd1f4&scene=21#wechat_redirect)

[Flash 已死？莫慌！中国特供版来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=1&sn=5fe3c50a333f53ed560db9b1c0d8c38a&chksm=e918b925de6f303307ef37b660b1c4fbe9492526fd441a8684c83f849b69a71bee98965dc471&scene=21#wechat_redirect)

[小米经营十年的软件倒了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=1&sn=5b3f0fd865cc8bb62787d02b632d50f3&chksm=e918b900de6f3016fcf0c1f34a7d0176f4a8c835285f4dd33ba2744ec576966c53349958b4e9&scene=21#wechat_redirect)

[字节跳动的无奈！20 亿打水漂](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[国家出手！严令禁止](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=1&sn=5e3b8c32cbe13feafbdb7a34692314b7&chksm=e918be77de6f376114d37b24a62c1fad1fbad67909bec169dc749d115ff2a8dd4b18da2f7327&scene=21#wechat_redirect)

[Linux 的安全合规性检查和加固](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=2&sn=d1f59a9b0d1dbdf596ec8228bf602498&chksm=e918b9b6de6f30a09ee2454c5ead254ffde4cfb3bc4f45f16e33b39d32e94cb6d3d9cb25afa4&scene=21#wechat_redirect)

[ELK Stack 日志平台性能优化实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=2&sn=1ed52e067a3d719639ad9a054ec9f7f1&chksm=e918b925de6f3033da622fd60ded7e0fed9733a84dcbe4c2dab7d5af76f7461ed6d126793166&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
