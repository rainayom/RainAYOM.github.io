---
title: "每天学一个 Linux 命令（8）：ls"
author: "民工哥技术之路"
date: 2020-12-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=4&sn=318c53151e8f556909b482676941036b&chksm=e918b3c3de6f3ad5e45756e786c645e4d9df5d50df698310216216f4a57944ea82940d9dfcdf#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

## 命令简介

ls(list)，ls命令显示指定目录下的内容，列出指定目录下所含的文件及子目录。此命令与Windows系统中dir命令功能相似。

ls命令的输出信息可以进行彩色加亮显示，以分区不同类型的文件。

## 语法格式

```
ls（选项）（参数）
```

## 选项说明

```
-a #显示指定目录下的所有文件以及子目录，包含隐藏文件
-A #显示指定目录下的（除“.”和“..”之外）所有文件及子目录
-d #显示指定目录的属性信息
-l #显示指定目录下的文件及子目录详细信息,输出的信息从左到右依次包括文件名，文件类型、权限模式、硬连接数、所有者、组、文件大小和文件的最后修改时间等
-r #倒序显示指定目录下的文件及子目录
-t #以时间顺序显示指定目录下的文件及子目录
-F  #在列出的文件名称后加一符号；例如可执行档则加 "*", 目录则加 "/"
-k：#以KB（千字节）为单位显示文件大小
-m：#用“,”号区隔每个文件和目录的名称
-n：#以用户识别码和群组识别码替代其名称
-s：#显示文件和目录的大小，以区块为单位
-L：#如果遇到性质为符号链接的文件或目录，直接列出该链接所指向的原始文件或目录
-R：#递归处理，将指定目录下的所有文件及子目录一并处理
```

## 应用实例

1、以下命令列出/root目录下文件及子目录。

```
[root@test ~]# ls -l /root/
total 4
-rw-------. 1 root root 1330 Mar 26 09:50 anaconda-ks.cfg
drwxr-xr-x  2 root root    6 Apr 24 01:59 test
drwxr-xr-x  2 root root    6 Apr 24 01:59 tools
```

2、以下命令以时间顺序倒序显示/root目录下的文件及子目录，并显示其详细信息。

```
[root@test ~]# ls -lrt /root/
total 4
-rw-------. 1 root root 1330 Mar 26 09:50 anaconda-ks.cfg
drwxr-xr-x  2 root root    6 Apr 24 01:59 test
drwxr-xr-x  2 root root    6 Apr 24 01:59 tools
```

3、显示文件索引节点号（inode）。一个索引节点代表一个文件；

```
[root@ ~]# ls -i *
134435243 1.sh  134318146 anaconda-ks.cfg
```

4、列出当前工作目录下所有档案及目录；目录于名称后加'/'，可执行档于名称后加'*'

```
ls -AF
```

5、计算当前目录下的文件数和目录数

```
ls -l * |grep "^-" |wc -l
ls -l * |grep  "^d" |wc -l
```

6、在ls中列出文件的绝对路径

```
#ls |sed "s:^:`pwd`/:"
/root/scripts/1.c
/root/scripts/2.c
/root/scripts/3.c
/root/scripts/a b.txt
/root/scripts/b.pdf
/root/scripts/cecho.sh
/root/scripts/echo.sh
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[最牛逼的求职者！北大辍学创业，求职现场和老板们干起来了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=1&sn=9b482744e98f61b76995d3d9e8c5edef&chksm=e918b36fde6f3a79c41ea891b20457b88f9e2b920f7fdf9b9ad3483bd73b154bdba148c6de6e&scene=21#wechat_redirect)

[卧槽！华为终于对 JDK 下手了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=1&sn=45a0a20aea386c2a2b415b8daf98467e&chksm=e918b330de6f3a26227af37aa812baca52bf7fcb0ccdf2b03852cd15a6e74bf0d60aaf6e9db7&scene=21#wechat_redirect)

[蛋壳终于＂退钱＂了（附指南）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=1&sn=4824fed082fd9b72870e4c502ae7cc00&chksm=e918b0cbde6f39dd181a782ac706c17364dea47d0b8cd99e40ad8c45d4bf00de8b5068ea141f&scene=21#wechat_redirect)

[超经典！十步完全理解 SQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505036&idx=2&sn=68c247401c83eb23b3ffb95e81613114&chksm=e918b190de6f3886d2422e9e1fe1955d5a594d278da0f9f2d120e2e269040c8aac5f95189d65&scene=21#wechat_redirect)

[CentOS 已死！用哪个？Ubuntu or Debian](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=2&sn=b8af47604267f6c314f1bee9d373b1ba&chksm=e918b36fde6f3a793e8236350d5c7ec8c30cddf195c2c8daf3383894c926ed81a8d96b85d911&scene=21#wechat_redirect)

[本文把 TCP/IP 讲绝了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=2&sn=0f50c8087960b13c0b7762a6611c3a96&chksm=e918b330de6f3a26e46d7bb8e96b8da7b0daf1c2761cac76117118406ee8a82aa8e2d8fbbbd1&scene=21#wechat_redirect)

[太厉害了！目前 Redis 可视化工具最全的横向评测](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505422&idx=2&sn=ce618a2cd611564dddfacadc948ab75c&chksm=e918b312de6f3a0452f8e5e188464103b471cf4a2d8083889a71acd3059430da99253c266b26&scene=21#wechat_redirect)

[高性能Mysql主从架构的复制原理及配置详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=2&sn=8eaf87e3d8d108fbee06799ff9f80cbd&chksm=e918b0cbde6f39dd540ac9758c5fe1b15c7abd47b2245c8c6d446a67a266170d3de0c316e712&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
