---
title: "每天学一个 Linux 命令（17）：chmod"
author: "民工哥技术之路"
date: 2021-01-14
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=3&sn=e141cc4838dd46f3f6f6bfe9a0ea862a&chksm=e918bfcbde6f36dd2be7ee6cdb118db02c4d49e4a7d5953f0c10fc9f290669f33f6e3b3dad17#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

**昨日推荐：**[每天学一个 Linux 命令（16）：mkdir](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=4&sn=4c12e59fd68ed2221cb6c2694baba0f1&chksm=e918bfbfde6f36a98d448ec0088f66b6d0e038c368ee5433eb2edd0f2d9f97987eb59b89fcd3&scene=21#wechat_redirect)

## 命令简介

chmod 命令用来变更文件或目录的权限。

文件或目录权限有读取、写入、执行这3种，另外还有3种特殊权限。用户可以使用chmod去设置文件与目录的权限，设置方式采用文字或数字皆可。链接文件的权限无法直接变更，如果用户需要对链接文件修改权限，其真实作用是作用在原始文件上。

## 语法格式

```
chmod  [选项]   [权限] [文件或目录]
chmod [OPTION] [MODE]  FILE
chmod [OPTION] [MODE]  DIRECETORY
```

## 选项说明

```
u  #用户user，文件或目录的所有者。
g  #用户组group，文件或目录所属组
o  #其它用户others
a  #所有用户all，系统默认
+  #添加权限
-  #取消权限
=  #配置文件的权限为指定的权限
r  #可读权限
w  #可写权限
x  #可执行权限
-  #没有权限
x  #设置可执行权限
s  #设置suid和sgid，可以使用“u+s”，“g+s”的方式来设置
t  #只有目录或文件的所有者才可以删除目录下的文件
-c    #效果类似“-v”参数
-f    #操作过程中不显示任何错误信息；
-R    #递归处理，将指定目录下的所有文件及子目录一并处理；
-v或——verbose    #显示命令运行时的详细执行过程；
--reference=<参考文件或目录> #把指定文件或目录的所属组权限设成参考文件或目录的所属组一样；
<权限范围>+<权限设置> #开启权限范围的文件或目录的该选项权限设置；
<权限范围>-<权限设置> #关闭权限范围的文件或目录的该选项权限设置；
<权限范围>=<权限设置> #指定权限范围的文件或目录的该选项权限设置；
--help     #显示帮助信息
--version  #显示版本信息
```

## 权限说明

```
 -rw-r--r--   1 mingongge  mingongge   651 Oct 12 12:53 test.txt
# ↑╰┬╯╰┬╯╰┬╯
# ┆ ┆  ┆  ╰┈ 0 其他人
# ┆ ┆  ╰┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈ g 属组
# ┆ ╰┈┈┈┈ u 属组
# ╰┈┈ 第一个字母是文件类型   

#d代表的是目录(directroy)
#-代表的是文件(regular file)
#s代表的是套字文件(socket)
#p代表的管道文件(pipe)或命名管道文件(named pipe)
#l代表的是符号链接文件(symbolic link)
#b代表的是该文件是面向块的设备文件(block-oriented device file)
#c代表的是该文件是面向字符的设备文件(charcter-oriented device file)

r=读取属性 ＝4
w=写入属性 ＝2
x=执行属性 ＝1
```

## 特殊权限说明

Linux系统除了正常的读写操作权限外，还有Linux特殊权限。包括SET位权限（suid，sgid）和粘滞位权限（sticky）。

```
chmod u+s filename  #设置suid位
chmod u-s filename  #去掉suid设置
chmod g+s filename  #设置sgid位
chmod g-s filename  #去掉sgid设置
chmod +t  filename  #设置粘滞位权限
chmod -t  filename  #去掉粘滞位权限
```

如果一个文件被设置了suid或sgid，在其所有者或所属组权限的可执行位上有明显的标记，如果文件设置了suid且也设置了x（执行）权限，则在其执行权限位上会显示一个字母s(小写)。但是，如果没有设置x权限，则显示为字母S(大写)。如下：

```
-rwsr-xr-x #设置了suid，且文件所有者也配置了可执行权限
-rwSr--r-- #设置了suid，但文件所有者没有配置可执行权限
-rwxr-sr-x #设置了guid，且所属组也配置了可执行权限
-rw-r-Sr-- #设置了guid，但所属组没有配置可执行权限
```

一个文件或目录如果被设置了粘滞位权限，会在其他人权限的可执行位上有标记。如果文件设置了sticky还设置了x（执行）位，其他人权限的可执行位显示一个字母t(小写)。但是，如果没有设置x位，则显示一个字母T(大写)。如下：

```
-rwsr-xr-t #表示设置了粘滞位且其他人用户也配置了可执行权限
-rwSr--r-T #表示设置了粘滞位但其他人用户没有配置可执行权限
```

## 应用实例

```
$ chmod u+x file      
#给file的属主增加执行权限

$ chmod 751 mingongge     
#给mingongge的属主分配读、写、执行权限

$ chmod u=rwx,g=rx,o=x mingongge      
#给mingongge属主分配读写执行权限，属组分配读执行权限，其它人分配执行权限

$ chmod =r mingongge    
$ chmod 444 mingongge   
#为mingongge的所有者、所属组、其他人分配读权限
                
$ chmod -R u+r mingongge           
#递归地给mingongge录下所有文件和子目录的属主分配读的权限

$ chmod 4755 mingongge                           
#设置用户ID，给属主分配读、写和执行权限，给所属组和其他用户分配读、执行的权限。
```

[每天学一个 Linux 命令（15）：man](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506027&idx=2&sn=c912e7d0a77a55750674323a3df0fcbc&chksm=e918bd77de6f346127bbbd8222179b78050c76226f945d4d3f3e46ad725edb3bb2c66efa262d&scene=21#wechat_redirect)

[每天学一个 Linux 命令（14）：cat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505993&idx=3&sn=b8a5fe9ed7df98a7dd3f5d68726c7bd9&chksm=e918bd55de6f3443af74687bb4c78fc16372aee0af5826f6abe02186bdd087c481c447199eef&scene=21#wechat_redirect)

[每天学一个 Linux 命令（13）：touch](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505943&idx=3&sn=34f63297cf21839d1546612d5eb57e49&chksm=e918bd0bde6f341d090e6a1a67e72a8d24ab81c0757f9c0530b9ae6112e81671bcd9f7492dcf&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[淦！又是美团。。。。这次吃相太难看了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=1&sn=2baa81b2f91f4c48885200341b93fcc9&chksm=e918bfbfde6f36a9e3b236eca2ec68c9ae9278daa518f9c8f2098fb4f1f79317ebc925748120&scene=21#wechat_redirect)

[职场防坑指南（2020 版）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=2&sn=55092622d21178c083e044ec74b4cc01&chksm=e918bfbfde6f36a9f755bd17eb343759de292da3b449951dd083c5d120acb23ec11556b03e90&scene=21#wechat_redirect)

[全球最大色情网站宣布：封杀特朗普](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506525&idx=1&sn=f62a2391b5b9337ca7d4f3ab6873b0a1&chksm=e918bf41de6f3657214b067544f6bf65de6e6cfe704cf993ac4298167a1fe34111b7304ec52b&scene=21#wechat_redirect)

[红旗 Linux 桌面操作系统 11 来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506354&idx=1&sn=6f8d24fd517ab236c6609ffcc861c4b6&chksm=e918bcaede6f35b8b0bae415d0fa3d7bedbc2ce338803751759403657d0ea09c833bedad3f8f&scene=21#wechat_redirect)

[华为悄悄推出"应用市场"，免费、无广告，贼好用！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506289&idx=1&sn=87abe16e16d0a7c2478c0aa3b60cfeef&chksm=e918bc6dde6f357bcc0e8b5d09a00f42b24425553b527c5e9bc149a109fcb7a0a23b869fb2fa&scene=21#wechat_redirect)

[有人靠"抢茅台"月入百万，脚本曝光，开源可用！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506224&idx=1&sn=813fa2d7361e390a279e67eedc1c58d9&chksm=e918bc2cde6f353afc18449456d606febe129f438eface1ad429b5902515a72513f0867ed0c5&scene=21#wechat_redirect)

[万字详解！Git 入门最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506187&idx=2&sn=f9fb8c8378aec674cc30a77270125a7b&chksm=e918bc17de6f35016686105c16329e2a5ea5e67d4a2cf3670520b9b80fac207fccaf12f8ced8&scene=21#wechat_redirect)

[分布式存储 GlusterFS 介绍与部署](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506441&idx=2&sn=eba20b14de948226c200dc93c974656b&chksm=e918bf15de6f3603bb81cf0d5c8a4a23bf2be1d880fa4502c57f9c0d78264d21d17ce966996c&scene=21#wechat_redirect)

[6 个〞吓人〞的 Linux 命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506354&idx=2&sn=0ffb5f5fcdc5d8b4d0aca4350d6fdecd&chksm=e918bcaede6f35b8fe8474a04d268806048d40235c1ff3c02e3db0011cb9f714768da707ccc4&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
