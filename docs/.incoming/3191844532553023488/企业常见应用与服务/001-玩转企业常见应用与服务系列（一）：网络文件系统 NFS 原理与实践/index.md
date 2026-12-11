---
title: "玩转企业常见应用与服务系列（一）：网络文件系统 NFS 原理与实践"
author: "民工哥技术之路"
date: 2023-11-14
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546196&idx=2&sn=eac4b43fe3b8c438c876ec6bc1437645&chksm=e9185048de6fd95eb5f864cd742de9d5f53b5e0aaa273b1cf8d0d170a81b0f5efd5afc2e932e#rd
tags: [wechat]
---
在这之前，我们相继卷完了：关系型数据库 [MySQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537464&idx=2&sn=e1c3aab270ee81d045584a10dcbe788b&chksm=e9183624de6fbf3255c6810f3c572ee4ea411d65bccf19c61e4ff98f32faf809e1f92a774618&scene=21#wechat_redirect) 、 NoSQL 数据库 [Redis](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539081&idx=2&sn=d7bf6e87400b2d4dce5190ec806be5fc&chksm=e9183c95de6fb583be78d4a3c2a0f5eb6b0d5afba4e1ac3d25ac51d1828e89504c9cb88f18cb&scene=21#wechat_redirect) 、 [MongoDB](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539639&idx=2&sn=e0a951c1736df69d96b8164c7f46b2a0&chksm=e9183eabde6fb7bd0b696114b51aa304a4f568a2ec022314fece4fe90d5705f3c4885b77ced5&token=1121588473&lang=zh_CN&scene=21#wechat_redirect) 、搜索引擎 [ElasticSearch](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247540366&idx=2&sn=ac6fabde6f37563aa7937014ad710823&chksm=e9183b92de6fb284cd2028d0089a2bd9684f78be79706a6b887eb307ab19e75715fe2858e36a&scene=21#wechat_redirect) 、[大数据 Hadoop](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541429&idx=2&sn=2f619e137836b2c15d251ad0b1314455&chksm=e91847a9de6fcebfe7bbad64740603d5782b68e4e16b7e2f1234ea9190dd34f8c5fd2cb040b2&scene=21#wechat_redirect)框架、[PostgreSQL 数据库](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542039&idx=2&sn=8e1e47e525f888024d8a2b12f2b77f85&chksm=e918400bde6fc91d6507359b0175f54b3023f449fe339df4f0393736767bc47b00cf76ad67be&scene=21#wechat_redirect)、消息中间件 [Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect)、分布式协调中间件 [Zookeeper](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543638&idx=2&sn=e3a7cc360ce55d6203124f9578f61e64&chksm=e9184e4ade6fc75c57f4a2af6b9d5c85b8bfd8515445e9f609e043823d72299bcf262da9e34b&token=1331684306&lang=zh_CN&scene=21#wechat_redirect)、消息中间件 [RabbitMQ](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544472&idx=2&sn=5bb548e4ba63fcdad7cc319283922462&chksm=e9184b84de6fc292c66a825828488be111d8ec70cbe76eb5194e456e28ff2255c4ad71ca326d&token=277564220&lang=zh_CN&scene=21#wechat_redirect) 、构建[企业级监控平台](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546137&idx=2&sn=3e17c1501c35f5c7e947eec1115eb048&chksm=e9185005de6fd913bbc9ea8e76ad3ac59591ca52b9b4f8be733b91deeeff142da4c092a46f07&scene=21#wechat_redirect)这些系列的知识体系。今天开始，我们将踏上另一个系列的学习之路：企业常用服务软件。

**这是一个非常基础的知识点系列**，学习完网络、系统基础，常用命令之后，就需要完成这部分内容的学习。安装部署只是起步，真正在企业实际环境中运用自如才是王道。

## NFS 概述

NFS是一种基于TCP/IP 传输的网络文件系统协议。通过使用NFS协议，客户机可以像访问本地目录一样访问远程服务器中的共享资源。

NAS存储: NFS服务的实现依赖于RPC (Remote Process Call，远端过程调用)机制，以完成远程到本地的映射过程。

## NFS的文件传输

NFS这个服务器的端口开在2049,但由于文件系统非常复杂。因此NFS还有其他的程序去启动额外的端口，这些额外的用来传输数据的端口是随机选择的，是小于1024的端口；既然是随机的那么客户端又是如何知道NFS服务器端到底使用的是哪个端口呢？这时就需要通过远程过程调用（Remote Procedure Call,RPC）协议来实现了RPC服务（portmap 或rpcbind服务）。

#### 什么是RPC服务？

RPC（Remote Procedure Call）即远程过程调用。RPC 最主要的功能就是在指定每个 NFS 功能所对应的 port number ，并且回报给客户端，让客户端可以连结到正确的port上去。

## NFS工作原理

NFS服务器可以让PC将网络中的NFS服务器共享的目录挂载到本地端的文件系统中，而在本地端的系统中来看，那个远程主机的目录就好像是自己的一个磁盘分区一样，在使用上相当便利。

#### NFS工作流程

![](assets/img_001.png)

- 1.首先服务器端启动RPC服务，并开启111端口
- 2.服务器端启动NFS服务，并向RPC注册端口信息
- 3.客户端启动RPC（portmap服务），向服务端的RPC(portmap)服务请求服务端的NFS端口
- 4.服务端的RPC(portmap)服务反馈NFS端口信息给客户端。
- 5.客户端通过获取的NFS端口来建立和服务端的NFS连接并进行数据的传输。

#### 挂载原理

![](assets/img_002.png)当我们在NFS服务器设置好一个共享目录/opt后，其他的有权访问NFS服务器的NFS客户端就可以将这个目录挂载到自己文件系统的某个挂载点，这个挂载点可以自己定义，如上图客户端A与客户端B挂载的目录就不相同。并且挂载好后我们在本地能够看到服务端/opt的所有数据。

三种挂载方式：

- 手动挂载（临时挂载）
- 开机自动挂载
- autofs挂载（自动挂载）

## NFS的优缺点

#### 优点

- a.节省本地存储空间将常用的数据存放在一台服务器可以通过网络访问。
- b.简单容易上手。
- c.方便部署非常快速，维护十分简单。

#### 缺点

- a.局限性容易发生单点故障，及server机宕机了所有客户端都不能访问。
- b.在高并发下NFS效率/性能有限。
- c.客户端没用用户认证机制，且数据是通过明文传送，安全性一般（一般建议在局域网内使用）。
- d.NFS的数据是明文的，对数据完整性不做验证。
- e.多台机器挂载NFS服务器时，连接管理维护麻烦。

## NFS 安装部署

在Centos 7系统中，需要安装nfs-utils、rpcbind 软件包来提供NFS共享服务，前者用于NFS共享发布和访问，后者用于RPC支持。手动加载NFS共享服务时，应该先启动rpcbind，再启动nfs。

- nfs端口：2049
- RPC端口：111

#### 安装nfs和rpcbind软件

```
rpm -q rpcbind nfs-utils     #查询是否安装
yum install -y nfs-utils rpcbind   #安装nfs和rpc的软件包
```

#### 设置共享目录

NFS 的配置文件为 /etc/exports ,文件内容默认为空（无任何共享）。在exports 文件中设置共享资源时，记录格式为“目录位置 客户机地址（权限选项）。

例如，将文件夹 /opt/web 共享给 192.168.109.0/24网段使用，允许读写操作，配置如下。

```
mkdir /opt/web
vim /etc/exports
/opt/web 192.168.109.0/24(rw,sync,no_root_squash)
```

![](assets/img_003.png)

###### 常用参数说明

```
rw #允许读写
ro #只读
sync #同步写入
async #先写入缓冲区，必要时才写入磁盘，速度快，但会丢数据
subtree_check #若输出一个子目录，则nfs服务将检查其父目录权限
no_subtree_check #若输出一个字目录，不检查父目录，提高效率
no_root_squash #客户端以root登录时，赋予其本地root权限
oot_squash #客户端以root登录时，将其映射为匿名用户
all_squash #将所有用户映射为匿名用户
```

#### 启动 NFS服务并验证结果

需要先启动rpc服务，因为nfs要向rpc注册端口。

```
systemctl start nfs      #开启nfs服务
systemctl start rpcbind   #开启rpcbind服务
systemctl enable nfs     #开机自启nfs服务
systemctl enable rpcbind   #开机自启rpcbind服务

netstat -anpu | grep rpc  #过滤出rpc所有UDP连接信息

rpcinfo -p localhost   #查看nfs向rpc注册的端口信息

exports -v     #验证结果
exports -r     #刷新结果

showmount -e localhost   #验证共享
```

![](assets/img_004.png)![](assets/img_005.png)![](assets/img_006.png)

#### 客户机中访问 NFS 共享资源

```
yum install -y nfs-utils rpcbind

showmount -e 192.168.109.11   #客户端验证共享

yum install -y httpd

mount -t nfs 192.168.109.11：/opt/web /var/www/html   #将共享目录挂载到网页目录

systemctl start httpd   #启动web服务

curl 127.0.0.1   #访问主页内容

echo "到此一游" >> /var/www/html/index.html    #客户端修改主页文件（服务端会同步）
```

- NFS 协议的目标是提供一种网络文件系统，因此对 NFS 共享的访问也使用 mount 命令来进行挂载，对应的文件系统类型为 nfs 。
- 可以手动挂载，也可以加入 fstab 配置文件来实现开机自动挂载。

###### 手动挂载 NFS 共享目录

以 root 用户身份执行 mount 操作,将 NFS 服务器共享的 /opt/web目录挂载到本地目录 /var/www/html。与挂载本地文件系统不同的是,设备位置处应指出服务器地址。

```
mount -t nfs 192.168.109.11:/opt/web /var/www/html
```

![](assets/img_007.png)

###### fstab自动挂载设置

修改 /etc/fstab 配置文件,加入 NFS 共享目录的挂载设置（文件系统类型为nfs）。挂载参数建议添加_netdev（设备需要网络）， 若添加 soft、intr 参数可以实现软挂载，允许在网络中断时放弃挂载。这样客户机就可以在每次开机后自动挂载 NFS 共享资源了。

```
vim /etc/fstab

192.168.109.11:/opt/web /var/www/html       nfs     default,_netdev 0 0
```

![](assets/img_008.png)

###### 强制卸载 NFS

- NFS客户端与服务器端的耦合度是非常高的，如果客户端正在挂载使用,服务器端 NFS 服务突然间停掉了，那么在客户端就会出现执行 df -h 命令卡死的现象。
- 这个时候使用 umount 命令是无法直接卸载的，需要加上-lf 选项才能卸载。
- 当出现卡死现象时,要重新开一个终端，执行 cat /etc/rc.local 命令，查看挂载点。然后使用 umount 命令卸载，其中-l 选项表示解除正在繁忙的文件系统，-f 选项表示强制。

```
systemctl stop nfs    #服务器端模拟nfs挂掉

umount /var/www/html   #客户端卸载时会卡住

umount -lf /var/www/html   #加lf参数成功卸载
```

其他nfs文件

```
/var/lib/nfs/etab     #记录NFS分享出来的目录的完整权限设定值
/var/lib/nfs/xtab     #记录曾经登录过的客户端信息
```

## NFS 实战案例

架设一台NFS服务器，并按照以下要求配置：

- 1、开放/nfs/shared目录，供所有用户查询资料 ro。
- 2、开放/nfs/upload目录，为192.168.211.0/24网段主机可以上传目录，rw o=rwx并将所有用户及所属的用户组映射为nfs-upload,其UID和GID均为210。
- 3、将/home/tom目录仅共享给192.168.211.131这台主机，并只有用户tom可以完全访问该目录。

#### 分析

- 第一个文件的权限是所有用户都可以查询资料 则保持文件创建时的初始权限 755。
- 第二个文件的权限是指定网段的用户可以上传文件，则其他用户有读写执行权限  757；参数设置含义是客户端上传的文件在服务器上都是以uid，gid为210的来进行处理，且都为nfs-upload用户与组，所以要在服务器上创建uid，gid为210的所属用户与组。
- 第三个文件的权限是只有tom用户可以访问，即其他用户是没有权限的 750。

以上都是再目录权限层更改操作权限。

#### 服务器端配置

![](assets/img_009.png)通过下面的这条命令使服务器端读取配置了的文件。![](assets/img_010.png)创建uid,gid为210的nfs-upload用户，tom用户。![](assets/img_011.png)![](assets/img_012.png)创建文件后，更改权限。![](assets/img_013.png)![](assets/img_013.png)查看挂载的文件![](assets/img_014.png)

#### 客户端进行测试

首先，在服务器上创建一些用于测试的文件。![](assets/img_015.png)

###### 客户端上创建文件并挂载

创建/shared，挂载的是NFS服务器的/nfs/shared。![](assets/img_016.png)创建/upload文件，挂载的是NFS服务器的/nfs/upload。![](assets/img_017.png)在131主机上创建/tom 文件，挂载的是NFS服务器的/home/tom。![](assets/img_018.png)

###### 测试

1.不能再客户端的shared文件下创建文件是因为服务器端对此文件的权限是只读，这是文件系统层的拒绝。![](assets/img_019.png)2．再客户端创建一个文件，由于映射关系的存在，则服务器端的此文件的所属用户与组应该是nfs-upload，而客户端显示的仍然是服务器设置的匿名用户创建文件时的uid，gid都为210。![](assets/img_020.png)![](assets/img_021.png)3.由于只有tom用户才可以访问这个tom文件夹，所以客户端的root也不能cd到tom文件夹下。![](assets/img_022.png)tem用户可以进入tom文件夹内。![](assets/img_023.png)NFS服务多用于局域网内，搭建服务时一定要先启动rpc后启动nfs，配置文件中的信息格式一定要对，否则报错。

> *参考：https://blog.csdn.net/weixin_44175418/**article/details/124286904**https://blog.csdn.net/qq_45088125/article/**details/124287805 https://blog.csdn.net/qq_41959899**/article/details/105899689*
