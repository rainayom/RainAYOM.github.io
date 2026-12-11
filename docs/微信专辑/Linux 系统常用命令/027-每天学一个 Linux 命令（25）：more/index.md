---
title: "每天学一个 Linux 命令（25）：more"
author: "民工哥技术之路"
date: 2021-01-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=3&sn=ffabdae8ee85375e6d3d8f9da917a7bb&chksm=e918b9b6de6f30a0f97bdf10c577a66e9b0c5cc606168d6ae006bc1ac36400497cbf187299a5#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（24）：chattr/lsattr](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=3&sn=b08829fdf720b9af9dc8dcdbfec515c6&chksm=e918b925de6f3033347a8b97d930147de6de5d94b4cc3f3552f645f00613f74dad18d4b4915f&scene=21#wechat_redirect)

## 命令简介

more 分页显示文件内容。

以全屏的方式来显示文件的内容，每次显示一页，可按键向下翻页。more 命令中自带了很多快捷键，H（获得帮助信息），Enter（向下翻一行），空格（向下滚一屏），Q（退出）。

当你打开一个文件时，可以使用下面的快捷键进行相关的操作：

```
Space（空格）键  #向下翻动一页
Enter（回车）键  #显示文本的下一行
 |    #输入一个模式，可以在当前文本内容查找一个相匹配的模式
H 键  #显示帮助信息
B 键  #向上翻一页
Q 键  #退出
```

## 命令格式

```
more [选项] [文件名]
more [option] [file ...]
```

## 选项说明

```
-<数字>  #指定每页显示的行数
-c  #不进行滚屏操作
-s  #将多个空行压缩成一行显示
-u  #去除下划线
+<数字>  #从指定的行开始显示
```

## 应用举例

```
#查看文件mingongge的内容，在显示之前先清屏并且显示当前页数的百分比
more -dc mingongge

#显示文件mingongge的内容，每100行显示一次，显示之前清屏
more -c -100 mingongge

#从第十行开始显示mingongge.txt文件内容
more +10 mingongge.txt

#从包含字符串 "mingonggee" 行开始显示mingongge.txt文件内容
more +/"mingonggee" mingonggee.txt

#用ls打印当前目录列表，配合more分页显示
ls | more
```

常用的用法基本就这些，也属于比较常用且简单的命令。

[每天学一个 Linux 命令（22）：pwd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506924&idx=3&sn=d1a98c2098b8633038d9c8021fa79c54&chksm=e918bef0de6f37e60d3e944165f0f1c5c11e4fbcab3cf27e60e9f9854414845dd884841588af&scene=21#wechat_redirect)

[每天学一个 Linux 命令（23）：file](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=3&sn=f7d31d88e6f43a23d33a12e708dd81f5&chksm=e918b900de6f3016ab279224f7ad4fff2396e82b641a8f1860658cbd2831122c1bc7aaefb6a8&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[Flash 已死？莫慌！中国特供版来了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=1&sn=5fe3c50a333f53ed560db9b1c0d8c38a&chksm=e918b925de6f303307ef37b660b1c4fbe9492526fd441a8684c83f849b69a71bee98965dc471&scene=21#wechat_redirect)

[ELK Stack 日志平台性能优化实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=2&sn=1ed52e067a3d719639ad9a054ec9f7f1&chksm=e918b925de6f3033da622fd60ded7e0fed9733a84dcbe4c2dab7d5af76f7461ed6d126793166&scene=21#wechat_redirect)

[小米经营十年的软件倒了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=1&sn=5b3f0fd865cc8bb62787d02b632d50f3&chksm=e918b900de6f3016fcf0c1f34a7d0176f4a8c835285f4dd33ba2744ec576966c53349958b4e9&scene=21#wechat_redirect)

[一文详解负载均衡和反向代理的真实区别](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=2&sn=32122231816398034db76b99dc731d9c&chksm=e918b900de6f3016ba12d448d845132ac8c4aaf19f2f2cde2d23eec2f35449e791e33ae4f338&scene=21#wechat_redirect)

[7款小“神器”火了！让 Windows 效率起飞](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506924&idx=2&sn=0dc1816738ec171b2e57a2885ac3aa98&chksm=e918bef0de6f37e6abd54cff04239e006010966a6bbb9f9a1937e2b34419ac760819d0188442&scene=21#wechat_redirect)

[字节跳动的无奈！20 亿打水漂](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[国家出手！严令禁止](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=1&sn=5e3b8c32cbe13feafbdb7a34692314b7&chksm=e918be77de6f376114d37b24a62c1fad1fbad67909bec169dc749d115ff2a8dd4b18da2f7327&scene=21#wechat_redirect)

[再见 Win10！下一代操作系统来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=1&sn=eb39ab8557b5f2eb1b1c5cbeb7b830a5&chksm=e918be24de6f3732eb745c333924045301dfbd383a3fe46bd7bc5046bf816e9196a1bbd692e2&scene=21#wechat_redirect)

[干货！Linux 上 OS、CPU、内存、硬盘信息查询](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=2&sn=ccbab721d64f20d08a5546c11a1f0c44&chksm=e918be80de6f3796bcf639827e9ceb7baaad266c5ecae31fd767dcb64f895cfcbc58c59747ab&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
