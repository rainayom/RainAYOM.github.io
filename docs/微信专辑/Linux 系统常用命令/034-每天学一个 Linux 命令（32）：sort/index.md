---
title: "每天学一个 Linux 命令（32）：sort"
author: "民工哥技术之路"
date: 2021-01-29
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507510&idx=3&sn=3b39274ba3343222cc49279438dcb626&chksm=e918bb2ade6f323cf54e4f9f2c2abdfed89a8c7087a1c26b9cb6ba9d8d4330fb073b7a0c8467#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（31）：md5sum](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=3&sn=85dcf9cf13296b4b1ab976833f018559&chksm=e918b8e1de6f31f7253ff94508b89022742872b3715b370d55f74cce0fdf3f664cea2d2419b2&scene=21#wechat_redirect)

## 命令简介

sort 对文件的文本内容排序。

系统默认情况下，排序规则如下：

- 以数字开头的行，将排在以字母开头的行前面
- 以小写字母开头的行，将排在以大写字母开头的行前面
- 按字母表的顺序排列以字母开头的行

## 语法格式

```
sort [选项] [文件]
sort [OPTION] [FILE]
```

## 选项说明

```
-b    #排除开头的空白
-d    #只考虑空白、字母、数字
-f    #将小写字母视为大写字母考虑
-g    #根据数字排序
-i    #排除不可打印字符
-M    #按非月份的顺序排序
-h    #根据存储容量排序
-n    #根据数字排序。
-R    #随机排序
-r    #倒序
--sort=WORD    #根据指定的WORD排序
-V   #按文本中(版本)数字的自然排序
-o   #将排序结果写入一个文件
--help     #显示帮助信息并退出
--version  #显示版本信息并退出
```

## 应用举例

```
[root@centos7 testdir]# cat cuttest.txt 
1 2 3 4 5 6 8
9 8 7 6 5 4 3
2 1 9 8 7 6 5
[root@centos7 testdir]# sort cuttest.txt
1 2 3 4 5 6 8
2 1 9 8 7 6 5
9 8 7 6 5 4 3

#将结果输出到文件
[root@centos7 testdir]# sort -o sort.cut.txt cuttest.txt
[root@centos7 testdir]# cat sort.cut.txt
1 2 3 4 5 6 8
2 1 9 8 7 6 5
9 8 7 6 5 4 3

#倒序排列
[root@centos7 testdir]# sort -r cuttest.txt
9 8 7 6 5 4 3
2 1 9 8 7 6 5
1 2 3 4 5 6 8
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[别瞎学了，这几门语言要被淘汰了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=1&sn=1aed3a84a4ea97ba1a478178dac2008c&chksm=e918b8e1de6f31f75c5c660e4dba9d9d4865b6a57005b4f38ee7ad830cbcbc668b8ed35d56b5&scene=21#wechat_redirect)

[CentOS搭建VPN服务，一次性成功，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=1&sn=f68b7e4b6c5af64694639749c5543bfb&chksm=e918b872de6f31648be2a6c7e3c9692f548e6f2d678cc881fc04595a501ee2214f507ee3960b&scene=21#wechat_redirect)

[再见 CentOS! Rocky Linux 要来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=1&sn=489347be0754aef49eae8fb1a5c2c56c&chksm=e918b82fde6f31394fe86ac3240285fe0b4813e8db899c9e664daf0c5833aba57871c149126f&scene=21#wechat_redirect)

[马云消失后首次露面！神态似有疲惫。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=1&sn=57d4782f7cb5db85028dac0fdff21746&chksm=e918b9e6de6f30f0bdfc8ae24ae18c9144c39631176063c6c9fed2b2df418d6d0a5e272789d5&scene=21#wechat_redirect)

[只知道HDFS和GFS？你其实并不懂分布式文件系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=2&sn=a44f747927adf54f88834b25340c688b&chksm=e918b8e1de6f31f70b8373c4d2ceaaf300c20416b50d869f80adf8f28af770b54df7e9439fb4&scene=21#wechat_redirect)

[Kubernetes生产环境最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=2&sn=5887ec3021ce80e44a4c62e2253560a8&chksm=e918b8a2de6f31b45a71be736919c2a99f4ed2f77b48c10c7482bada97198f9a35682962e683&scene=21#wechat_redirect)

[6 个JVM性能监控、调优工具使用详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=2&sn=d2cd1b6c6185408454dc26a82538036b&chksm=e918b872de6f31648907c8a88c2fb97f948ffbd425a1dcd40af09b8fee300352af4d3f5cd2f4&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
