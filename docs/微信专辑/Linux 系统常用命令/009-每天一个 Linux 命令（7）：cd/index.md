---
title: "每天一个 Linux 命令（7）：cd"
author: "民工哥技术之路"
date: 2020-12-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505576&idx=3&sn=a73d90226197275116c0d942564567e2&chksm=e918b3b4de6f3aa25ca5e9caf9b431b1a0bf4c3ed71f55434b334b31d40e9677f07aaff3d352#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect&__biz=MzI0MDQ4MTM5NQ==#wechat_redirect)

**推荐：**[每天学一个 Linux 命令（6）：shutdown](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=3&sn=f37d5fdb6df79d5b2a5df21d83ffa8d0&chksm=e918b36fde6f3a79eaf1285a7c121be86e4ae5e4195e85762c70050ae8f23c266e1f2d55d1f5&scene=21#wechat_redirect)

## 命令简介

cd（Change Directory），用来切换工作目录至指定的目录。

指定的目录可以是绝对路径或相对路径。若指定目录名称省略，则直接切换至当前用户的home directory（也就是刚login时所在的目录）。另外，~ 也表示为 home directory 的意思，. 则是表示目前所在的目录，… 则表示目前目录位置的上一层目录。

## 命令格式

```
cd [-L|-P] [DIR]
```

## 参数说明

```
-p
 #如果要切换到的目标目录是一个符号连接，直接切换到符号连接指向的目标目录
-L
 #如果要切换的目标目录是一个符号的连接，直接切换到字符连接名代表的目录，而非符号连接所指向的目标目录。
-
 #当仅使用一个横杠-时，切换到环境变量OLDPWD所表示的目录
--
 #两个横杠，切换到用户家目录
```

## 常用示例

1、切换至上一级目录。

```
cd ..
```

2、切换至根目录。

```
cd /
```

3、回到上次使用的目录。

```
cd –
```

4、回到用户家目录。

```
cd ~ 或  cd --
还可以使用绝对路径 cd /home/user_name/
cd /home/mingongge/    #切换到用户为mingongge的家目录
但是root用户除外，它的家目录就是/root
```

5、返回上两级目录

```
cd ../..  
```

6、把上个命令的参数作为cd参数使用

```
cd !$  
```

cd命令可以说是Linux中最基本的命令语句，其他的命令语句要进行操作，都是建立在使用 cd命令上的。所以，学习Linux常用命令，首先就要学好cd命令的使用方法技巧。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[最牛逼的求职者！北大辍学创业，求职现场和老板们干起来了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=1&sn=9b482744e98f61b76995d3d9e8c5edef&chksm=e918b36fde6f3a79c41ea891b20457b88f9e2b920f7fdf9b9ad3483bd73b154bdba148c6de6e&scene=21#wechat_redirect)

[卧槽！华为终于对 JDK 下手了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=1&sn=45a0a20aea386c2a2b415b8daf98467e&chksm=e918b330de6f3a26227af37aa812baca52bf7fcb0ccdf2b03852cd15a6e74bf0d60aaf6e9db7&scene=21#wechat_redirect)

[CentOS 已死！用哪个？Ubuntu or Debian](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=2&sn=b8af47604267f6c314f1bee9d373b1ba&chksm=e918b36fde6f3a793e8236350d5c7ec8c30cddf195c2c8daf3383894c926ed81a8d96b85d911&scene=21#wechat_redirect)

[蛋壳终于＂退钱＂了（附指南）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=1&sn=4824fed082fd9b72870e4c502ae7cc00&chksm=e918b0cbde6f39dd181a782ac706c17364dea47d0b8cd99e40ad8c45d4bf00de8b5068ea141f&scene=21#wechat_redirect)

[超经典！十步完全理解 SQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505036&idx=2&sn=68c247401c83eb23b3ffb95e81613114&chksm=e918b190de6f3886d2422e9e1fe1955d5a594d278da0f9f2d120e2e269040c8aac5f95189d65&scene=21#wechat_redirect)

[你还为网络故障排查头大？试试这些工具，真心强大！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504976&idx=2&sn=3f7c5bed8c226306a9478c6260749560&chksm=e918b14cde6f385ab9b7bb73fc1495b4f8b794f411ac8bf4af6146b71ae2a3a1e0573b4cc678&scene=21#wechat_redirect)

[本文把 TCP/IP 讲绝了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=2&sn=0f50c8087960b13c0b7762a6611c3a96&chksm=e918b330de6f3a26e46d7bb8e96b8da7b0daf1c2761cac76117118406ee8a82aa8e2d8fbbbd1&scene=21#wechat_redirect)

[太厉害了！目前 Redis 可视化工具最全的横向评测](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505422&idx=2&sn=ce618a2cd611564dddfacadc948ab75c&chksm=e918b312de6f3a0452f8e5e188464103b471cf4a2d8083889a71acd3059430da99253c266b26&scene=21#wechat_redirect)

[高性能Mysql主从架构的复制原理及配置详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=2&sn=8eaf87e3d8d108fbee06799ff9f80cbd&chksm=e918b0cbde6f39dd540ac9758c5fe1b15c7abd47b2245c8c6d446a67a266170d3de0c316e712&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
