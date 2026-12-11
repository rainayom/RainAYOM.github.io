---
title: "每天学一个 Linux 命令（55）：id"
author: "民工哥技术之路"
date: 2021-03-07
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509386&idx=3&sn=2ba765d6bb2c99f48d19ffaeb9db4406&chksm=e918c096de6f498046f8b542e6dcb0571b50f27ef2b0ae1f9d644fb82b54f95aac0f7979ceea#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（54）：w](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=3&sn=c856c696fb93766338746cde65e5e241&chksm=e918c07cde6f496a4b5658b40b54608001c1e1079c41ef0c53e6338df0d40a1f8ae80bbf4149&scene=21#wechat_redirect)

## 命令简介

id 命令用于查看用户的 UID\GID 及所属的用户组等信息。

需要注意的就是：UID在系统中是唯一的，也是用户的身份标识，但GID可以对应多个UID(简单理解就是一个用户可以加入多个用户组)。

## 语法格式

```
id [OPTIONS][用户名称]
```

## 选项说明

```
-g  #显示用户所属群组的ID
-G   #显示用户所属附加群组的ID
-n  #显示用户，所属群组或附加群组的名称
-r  #显示实际ID
-u  #显示用户ID
-Z   #仅打印当前用户的安全上下文
-help   #打印帮助信息
-version      #打印版本信息
```

## 应用举例

```
[root@centos7 ~]# id
uid=0(root) gid=0(root) groups=0(root)
#root 的 UID = 0，GID = 0

[root@centos7 ~]# id -a
uid=0(root) gid=0(root) groups=0(root)
[root@centos7 ~]# id -g
0
[root@centos7 ~]# id -G
0
[root@centos7 ~]# id mingongge
uid=1000(mingongge) gid=1000(mingongge) groups=1000(mingongge)
```

[每天学一个 Linux 命令（51）：which](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=4&sn=3cd884e1fc8e9c9942f4439bfe1f73c1&chksm=e918c104de6f48129c780cdd825bf8db43af3b47c08c1d3c5eb6f810332baec3e50a2e3ef656&scene=21#wechat_redirect)

[每天学一个 Linux 命令（52）：whereis](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=3&sn=fde531c9916a6d54f79bf5384cb7f828&chksm=e918c19cde6f488a8236cc465d8d1518d4f0ef86e848e8d4660c45e3a35fdf3cc04955cd29be&scene=21#wechat_redirect)

[每天学一个 Linux 命令（53）：who](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509225&idx=3&sn=47f683895936860348d2dd54c81436d8&chksm=e918c1f5de6f48e3ee3e3602e7c5d6b50cfe285b7e2c5598573c30ad8c82d21ddc1d7381cc87&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

![](assets/img_006.png)

![](assets/img_007.gif)
