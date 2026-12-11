---
title: "每天学一个 Linux 命令（6）：shutdown"
author: "民工哥技术之路"
date: 2021-01-15
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=4&sn=8ebb0680b1f4b605dcf58ae04bfe44b7&chksm=e918be1fde6f3709dd66d71dce79cfb4de384db5314afec0af86af1749acc7a6f618ccd4bb55#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect&__biz=MzI0MDQ4MTM5NQ==#wechat_redirect)

**推荐：**[每天学一个 Linux 命令（5）：grep](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505498&idx=3&sn=9aa9f127da5ed122d9d26d5169dc6d3b&chksm=e918b346de6f3a50c59dc8e3d24cf1c595b59f41c4c3f944747e3870519b1051fcab0da44dc7&scene=21#wechat_redirect)

## 命令介绍

shutdown 命令可以用执行系统关机或系统重启，shutdown可以关闭系统的所有应用程序，并按用户的指定要求，进行系统关闭或重启的动作执行。此命令需要具备系统管理员权限才能使用。

## 命令格式

```
shutdown [选项] [其它信息]
```

## 参数说明

```
-c：#执行shutdown命令后，只需要按+键就可以中断正在执行的命令
-f：#重启时不执行fsck
-F：#重启时执行fsck
-h：#关机
-k：#发送信息给所有用户，但不会关机
-n：#不调用init程序进行关机
-r：#关机之后再重新启动
-t<秒数>：#发送警告信息和删除信息之间的延迟时间
```

## 示例详解

1、马上关机

```
shutdown -H now
//或
halt
```

2、系统将在今天指定的时间23:59分关机

```
# shutdown -H 23:59
```

3、马上重启系统

```
shutdown -r now
//或
reboot
```

4、向所有用户发送告警信息，系统会在30分钟自动重启

```
shutdown -r +30 'The system will reboot 30mins later' 
```

5、仅向所有用户发出警告信息，系统并不会真正关机

```
shutdown -k now 'This is just a warning message'
```

6、立即执行关机操作并且断电

```
shutdown -P now
//或
poweroff
```

7、仅发出警告，实际上不会执行关机操作，恶搞~~~~

```
shutdown +10 -k '10分钟后关机'
```

8、设置系统在那个时间点关机

```
shutdown -h 12:30
或后台执行 
shutdown -h 12:30 &
```

9、取消shutdown命令的执行

```
如果执行了下面的命令，突然发现时间上有冲突，可以使用ctrl+c取消
shutdown -h 12:3
Shutdown cancelled.
或者，在另一个命令行窗口，使用下面的命令取消。
shutdown -c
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
