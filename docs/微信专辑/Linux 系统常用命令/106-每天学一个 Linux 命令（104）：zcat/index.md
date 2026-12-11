---
title: "每天学一个 Linux 命令（104）：zcat"
author: "民工哥技术之路"
date: 2021-04-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511496&idx=2&sn=7ceeaacf7271da0a06240da306b89c47&chksm=e918c8d4de6f41c26149292d3c877eca9a8fefa3f4827e20871b29efcbedb08215b17a56387c#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

zcat 命令用于显示压缩包中文件的内容，可以使用 gzip -d 或 gunzip 或 zcat 将压缩文件恢复为原始格式。zcat 与 gunzip -c 相同。

zcat 命令用于不真正解压缩文件，就能显示压缩包中文件的内容的场合。

## 语法格式

```
zcat [ -fhLV ] [ name ...  ]
```

## 选项说明

```
-S  #指定gzip格式的压缩包的后缀
-c  #将文件内容写到标注输出
-d  #执行解压缩操作
-l  #显示压缩包中文件的列表
-L  #显示软件许可信息
-q  #禁用警告信息
-r  #在目录上执行递归操作
-t  #测试压缩文件的完整性
-V  #显示指令的版本信息
-l  #更快的压缩速度
-9  #更高的压缩比
```

## 应用举例

打印压缩的内容，将内容传给more命令进行分页显示

```
[root@centos7 ~]# zcat httpd-2.4.46.tar.gz | more
```

![](assets/img_001.png)

查看压缩属性信息

```
[root@centos7 ~]# zcat -l httpd-2.4.46.tar.gz
         compressed        uncompressed  ratio uncompressed_name
            9363314            42301440  77.9% httpd-2.4.46.tar
compressed          #压缩大小    
uncompressed        #未压缩大小
ratio               #压缩比率
uncompressed_name    #未压缩文件的名称
```

查看普通文件(类似于cat功能)

```
[root@centos7 ~]# zcat -f test.txt
This is a test line
This is a test line
This is a test line
This is also a test line
This is also a test line
This is also also a test line
```

其它实例

```
#测试压缩包的完整性
[root@centos7 ~]# zcat -t httpd-2.4.46.tar.gz

#显示软件许可信息
[root@centos7 ~]# zcat -L httpd-2.4.46.tar.gz
gzip 1.5
Copyright (C) 2007, 2010, 2011 Free Software Foundation, Inc.
Copyright (C) 1993 Jean-loup Gailly.
This is free software.  You may redistribute copies of it under the terms of
the GNU General Public License <http://www.gnu.org/licenses/gpl.html>.
There is NO WARRANTY, to the extent permitted by law.
```

[每天学一个 Linux 命令（101）：pstree](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=2&sn=bc76f7455e4786dbcee2fcd416b9ff56&chksm=e918c9ccde6f40da46a4ca2b4a6ffff8843b5797b01b6af07b88ee2c64b072711e73b14b4a33&scene=21#wechat_redirect)

[每天学一个 Linux 命令（102）：tac](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511248&idx=3&sn=aed085c1bf6edd4f68ab7c3cf33bf9ec&chksm=e918c9ccde6f40dab747dd00998cd64b95820d505b3a6c23e2f4422d5aa4a0454656bbb023c3&scene=21#wechat_redirect)

[每天学一个 Linux 命令（103）：dstat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=3&sn=0c04d1dda26d472bd64efecef8a3340c&chksm=e918c87ade6f416c3bf96e75555e3d81a209b6261c4fcde612ff516a57d259e359694077f8b0&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

[这款 Web SSH 客户端工具超牛逼！爱了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=1&sn=a307015167c24ce6fe4801aba434912a&chksm=e918c87ade6f416c117c9bcbfd6c9600700ae89b115f5703e7be4bab6478b1b53a56b48c9c5e&scene=21#wechat_redirect)

# [超实用！送你 11 个 Git 使用技巧，个个惊艳](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=1&sn=8c99e7348cafdc38e45b3b603ecbb21d&chksm=e918c9acde6f40ba5af34a816c87b535968ba213747c92bc42b1c8b8fe62f0272d95854392a5&scene=21#wechat_redirect)

[全网最新、最详细的部署最小化 K8S 集群教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510899&idx=1&sn=6c136480f2812261681309aeac17d73e&chksm=e918ce6fde6f4779a86d1f78fd123310614a1ae895e8a3bece27c68f7f434e86a4a65746637e&scene=21#wechat_redirect)

[技术公司与非技术公司的区别，太真实了…](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511070&idx=1&sn=44f42ef70fa3cc3535c5173f4423588d&chksm=e918c902de6f401467329a87d6ac615cdbe8167b236d78ef5f4e5d4d7516c3b5c67d2e2e6bf8&scene=21#wechat_redirect)

[武汉最最最牛逼的 IT 公司全在这了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=1&sn=8d90fa979f92f2f4f641863d4779f170&chksm=e918c9bade6f40acddff99aad278f1e54ba544276cb6355c43dd757f728e79fb771a0ce382a8&scene=21#wechat_redirect)

[使用 AutoSSH 实现自动化跨网络访问](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510913&idx=1&sn=69bce32b01208be7edd49ec6926d7660&chksm=e918ce9dde6f478b7532a49d110eab526746198c78ddbae9527a06c35fa727af536688cfec5f&scene=21#wechat_redirect)

[Kubernetes 前世今生（ 附学习导图 ）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=2&sn=1447c3a9026dc8c364e38f3fa4ccdfbc&chksm=e918c87ade6f416c105add3e3669747898c7af09ee93cadc724e3916ede832b1d364949e9dd6&scene=21#wechat_redirect)

[MySQL 与 PostgreSQL 比较，哪个更好、用哪个？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511216&idx=2&sn=9f3a189bb1e9b9215bafbee6b2490079&chksm=e918c9acde6f40ba730d3d7db0870cba987ab92e9ba2947f4974e21001ff0aaa6cfb582da4cf&scene=21#wechat_redirect)

[精心整理！面试必问的 kafka 知识点](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511053&idx=2&sn=94e494c5bedf0da4ba422420cacb3ed7&chksm=e918c911de6f400737153e871fef36244dea9c2d7ee423ba89e27b659750b158a7b99aee7213&scene=21#wechat_redirect)

![](assets/img_005.png)

![](assets/img_006.gif)
