---
title: "每天学一个 Linux 命令（9）：useradd/userdel"
author: "民工哥技术之路"
date: 2020-12-29
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=3&sn=b7dfea602ce3097e29351363e47f04d0&chksm=e918b3e7de6f3af1036f6f1d30b4b7eec2974f7b687d87c2435a0f88ea268ecb270b041ff96c#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

## 命令简介

useradd/userdel 创建新用户/删除用户，需要管理员权限操作。

在创建用户时，如果不配置密码，用户的默认密码是不可用的，所以，useradd命令一般与passwd命令配合使用，下节我们将介绍这个命令。

## 语法格式

```
useradd 选项 用户名
userdel 选项 用户名
```

用户的分类

- 超级用户：root，拥有对系统的最高管理权限，UID默认为0。
- 虚拟用户：又叫系统用户或伪用户，具有一定特权，与系统或程序服务相关，但没有真正的使用者。一般不会用来登录系统，它主要用于维持某个访问的正常运行，如ftp，apache等。
- 普通用户：是一种受限制的用户，一般新建的用户都是普通用户。默认只能执行/bin、/usr/bin、/usr/local/bin以及自身主目录里的命令。

注意：UID即每个用户的身份标识，虽然可以修改/etc/passwd（命令设置的UID不允许重复），但尽量保持唯一性，类似于每个人的身份证号码。

## 选项说明

useradd 选项

```
-c #加上备注文字，备注文字保存在passwd的备注栏中。
-d #指定用户登入时的主目录，替换系统默认值/home/<用户名>
-D #变更预设值。
-e #指定账号的失效日期，日期格式为MM/DD/YY，例如06/30/12。缺省表示永久有效。
-f #指定在密码过期后多少天即关闭该账号。如果为0账号立即被停用；如果为-1则账号一直可用。默认值为-1.
-g #指定用户所属的群组。值可以使组名也可以是GID。用户组必须已经存在的，期默认值为100，即users。
-G #指定用户所属的附加群组。
-m #自动建立用户的登入目录。
-M #不要自动建立用户的登入目录。
-n #取消建立以用户名称为名的群组。
-r #建立系统账号。
-s #指定用户登入后所使用的shell。默认值为/bin/bash。
-u #指定用户ID号。该值在系统中必须是唯一的。0~499默认是保留给系统用户账号使用的，所以该值必须大于499。
```

userdel 选项

```
-f #强制删除用户账号
-r #删除用户主目录及其中的任何文件
-h #显示命令的帮助信息
```

## 应用实例

```
useradd -s mingongge   
#新建系统用户mingongge

useradd mingongge -u 888    
#设定ID值时尽量要大于500，以免冲突;一般0到499之间的值留给bin、mail这样的系统账号

useradd -m -d /home/mingongge mingongge   
#指定创建用户家目录的路径，/home/mingongge目录会被创建

useradd -s /sbin/nologin mingongge     
#创建一个没有家目录且不能登录的用户

useradd -m -G test,sudo mingongge      
#创建时把用户加入不同的用户组test,sudo

useradd -u 2020 -m -g root mingongge       
#添加用户mingongge其id为2020，并且将其添加到组群root中
```

使用useradd -D可以查看创建新用户时的默认信息，或直接cat /etc/default/useradd

```
useradd -D
GROUP=888
HOME=/home
INACTIVE=888
EXPIRE=
SHELL=/bin/bash
SKEL=/etc/skel
CREATE_MAIL_SPOOL=yes
```

修改创建新用户时的默认信息。

```
useradd -D -f 999

#查看是否修改成功
useradd -D | grep INACTIVE
INACTIVE=999
```

删除用户，但不删除其家目录及文件

```
[root@mingongge ~]# userdel mingongge
```

删除用户，并将其家目录及文件一并删除

```
[root@mingongge ~]# userdel -r mingongge
```

强制删除用户

```
[root@mingongge ~]# userdel -f mingongge
```

下一节我们将介绍passwd这个命令，它与useradd命令是配合使用的，用来配置/修改用户的密码。

[每天学一个 Linux 命令（7）：cd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505576&idx=3&sn=a73d90226197275116c0d942564567e2&chksm=e918b3b4de6f3aa25ca5e9caf9b431b1a0bf4c3ed71f55434b334b31d40e9677f07aaff3d352&scene=21#wechat_redirect)

[每天学一个 Linux 命令（6）：shutdown](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=3&sn=f37d5fdb6df79d5b2a5df21d83ffa8d0&chksm=e918b36fde6f3a79eaf1285a7c121be86e4ae5e4195e85762c70050ae8f23c266e1f2d55d1f5&scene=21#wechat_redirect)

[每天学一个 Linux 命令（5）：grep](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505498&idx=3&sn=9aa9f127da5ed122d9d26d5169dc6d3b&chksm=e918b346de6f3a50c59dc8e3d24cf1c595b59f41c4c3f944747e3870519b1051fcab0da44dc7&scene=21#wechat_redirect)

[每天学一个 Linux 命令（4）：awk](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=3&sn=1eb4247926473c7dbeb69d1e1fe6ebb5&chksm=e918b330de6f3a264a59ed4adff8a9bb842ec80c24719b106a3da090fc39726f622ff3f3d06e&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[微软官宣，干掉所有密码！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=1&sn=bc169217fcb48d72cbb9acc795570c30&chksm=e918b3c3de6f3ad5bb40861d5f34f0d7fbe6591db09f39d9b170a2b1a7d79b64a40a552ba93c&scene=21#wechat_redirect)

[最牛逼的求职者！北大辍学创业，求职现场和老板们干起来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=1&sn=9b482744e98f61b76995d3d9e8c5edef&chksm=e918b36fde6f3a79c41ea891b20457b88f9e2b920f7fdf9b9ad3483bd73b154bdba148c6de6e&scene=21#wechat_redirect)

[卧槽！华为终于对 JDK 下手了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=1&sn=45a0a20aea386c2a2b415b8daf98467e&chksm=e918b330de6f3a26227af37aa812baca52bf7fcb0ccdf2b03852cd15a6e74bf0d60aaf6e9db7&scene=21#wechat_redirect)

[蛋壳终于＂退钱＂了（附指南）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=1&sn=4824fed082fd9b72870e4c502ae7cc00&chksm=e918b0cbde6f39dd181a782ac706c17364dea47d0b8cd99e40ad8c45d4bf00de8b5068ea141f&scene=21#wechat_redirect)

[史上最便捷搭建 Zookeeper 服务器的方法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=2&sn=11159cc9e0142f3faafb35678540eaab&chksm=e918b3c3de6f3ad57f2b4a08bb7028c479b1ca3c02422bcd545f6e8818a1448c387cd6314165&scene=21#wechat_redirect)

[CentOS 已死！用哪个？Ubuntu or Debian](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505523&idx=2&sn=b8af47604267f6c314f1bee9d373b1ba&chksm=e918b36fde6f3a793e8236350d5c7ec8c30cddf195c2c8daf3383894c926ed81a8d96b85d911&scene=21#wechat_redirect)

[本文把 TCP/IP 讲绝了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=2&sn=0f50c8087960b13c0b7762a6611c3a96&chksm=e918b330de6f3a26e46d7bb8e96b8da7b0daf1c2761cac76117118406ee8a82aa8e2d8fbbbd1&scene=21#wechat_redirect)

[太厉害了！目前 Redis 可视化工具最全的横向评测](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505422&idx=2&sn=ce618a2cd611564dddfacadc948ab75c&chksm=e918b312de6f3a0452f8e5e188464103b471cf4a2d8083889a71acd3059430da99253c266b26&scene=21#wechat_redirect)

[高性能Mysql主从架构的复制原理及配置详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=2&sn=8eaf87e3d8d108fbee06799ff9f80cbd&chksm=e918b0cbde6f39dd540ac9758c5fe1b15c7abd47b2245c8c6d446a67a266170d3de0c316e712&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
