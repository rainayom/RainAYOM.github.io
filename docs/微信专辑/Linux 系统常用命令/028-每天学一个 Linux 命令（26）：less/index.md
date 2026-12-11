---
title: "每天学一个 Linux 命令（26）：less"
author: "民工哥技术之路"
date: 2021-01-23
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=3&sn=c5507ee9e3b112486f5ca88a57b0d113&chksm=e918b9e6de6f30f0f1fb918704a516f00b7cbd9f8b53493c7b54fb4e8399dd91051002726863#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

## 命令简介

less 命令分页上下翻页浏览文件内容。

less 命令与 more 命令相似，都可以用来查看文件内容，不同的是 less 命令可以向前或向后查看文件，而 more 命令只能向前查看。

用 less 命令显示文件时，按 PageUp 键向上翻页，按PageDown 键向下翻页，按 Q 键退出查看。

## 命令格式

```
less [选项] [文件名]
less [option] [file ...]
```

## 选项说明

```
-e  #文件内容显示完成后，自动退出
-f  #强制显示文件
-g  #不加亮显示
-l  #忽略大小写
-N  #行首显示行号
-s  #合并多个空行只显示一行
-S  #不换行显示内容
-x<数字>   #将TAB字符显示为指定个数的空格字符
```

## 应用举例

```
#分页显示mingongge.log文件内容
less /var/log/mingongge.log

#显示文件mingongge的内容，并在每行行首加上行号
less -N mingongge.txt

#下/上一页：
<Space> (down), b (up)

#less 命令转到文件的末尾/开始：
G (end), g (start)

#向前查找字符串（按 n N 跳转到下一个/上一个）
/mingongge
#向后查找字符串（按 n N 跳转到下一个/上一个）
?mingongge

#退出 less 命令
q
```

常用的用法基本就这些，与more命令一样，都属于比较常用且简单的命令。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[大更新！微信 8.0 来啦](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=1&sn=f69a0c7c812b64e6f26b2aaa7ac90713&chksm=e918b9b6de6f30a0c793b6da2e039260ce5c213ba75c0a5915102ed6fd0afa317f890afdd1f4&scene=21#wechat_redirect)

[Flash 已死？莫慌！中国特供版来了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=1&sn=5fe3c50a333f53ed560db9b1c0d8c38a&chksm=e918b925de6f303307ef37b660b1c4fbe9492526fd441a8684c83f849b69a71bee98965dc471&scene=21#wechat_redirect)

[Linux 的安全合规性检查和加固](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=2&sn=d1f59a9b0d1dbdf596ec8228bf602498&chksm=e918b9b6de6f30a09ee2454c5ead254ffde4cfb3bc4f45f16e33b39d32e94cb6d3d9cb25afa4&scene=21#wechat_redirect)

[小米经营十年的软件倒了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=1&sn=5b3f0fd865cc8bb62787d02b632d50f3&chksm=e918b900de6f3016fcf0c1f34a7d0176f4a8c835285f4dd33ba2744ec576966c53349958b4e9&scene=21#wechat_redirect)

[ELK Stack 日志平台性能优化实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=2&sn=1ed52e067a3d719639ad9a054ec9f7f1&chksm=e918b925de6f3033da622fd60ded7e0fed9733a84dcbe4c2dab7d5af76f7461ed6d126793166&scene=21#wechat_redirect)

[字节跳动的无奈！20 亿打水漂。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[国家出手！严令禁止](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=1&sn=5e3b8c32cbe13feafbdb7a34692314b7&chksm=e918be77de6f376114d37b24a62c1fad1fbad67909bec169dc749d115ff2a8dd4b18da2f7327&scene=21#wechat_redirect)

[再见 Win10！下一代操作系统来了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=1&sn=eb39ab8557b5f2eb1b1c5cbeb7b830a5&chksm=e918be24de6f3732eb745c333924045301dfbd383a3fe46bd7bc5046bf816e9196a1bbd692e2&scene=21#wechat_redirect)

[一文详解负载均衡和反向代理的真实区别](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=2&sn=32122231816398034db76b99dc731d9c&chksm=e918b900de6f3016ba12d448d845132ac8c4aaf19f2f2cde2d23eec2f35449e791e33ae4f338&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
