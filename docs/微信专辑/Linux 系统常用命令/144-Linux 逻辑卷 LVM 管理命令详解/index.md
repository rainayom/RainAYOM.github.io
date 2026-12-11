---
title: "Linux 逻辑卷 LVM 管理命令详解"
author: "民工哥技术之路"
date: 2024-07-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247558243&idx=2&sn=cf026e0722730f7fe627b49da1f7e4f2&chksm=e919817fde6e08697d4780184ff7f97cf133343686ff2352a5fa10c3dceea4d157af9f7f7534#rd
tags: [wechat]
---
**戳下方名片，关注并****星标****！**

**回复“****1024****”获取****2TB****学习资源！**

**![](assets/img_001.png)**

👉**体系化学习：**[**运维工程师打怪升级进阶之路 4.0**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247549854&idx=1&sn=3708d573b5ee2b2e775a29e452b3305f&chksm=e9186682de6fef9479e1fe1af0f4cb2ec1e7821dcbd9ff774fd5074f91713f0cd6500fff7e61&scene=21#wechat_redirect)

[MySQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2796093473857929216#wechat_redirect) / [PostgreSQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect) / [MongoDB](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2893529094972538880#wechat_redirect)

[ElasticSearch /](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2931171682919415809#wechat_redirect)[Hadoop /](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2957050176765198340#wechat_redirect)[Redis](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2859886684946333701#wechat_redirect)

[Kubernetes](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790241575034290179#wechat_redirect) / [Docker](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1479950328543444997#wechat_redirect) / [DevOps](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110611013500174336#wechat_redirect)

[Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect) / [RabbitMQ](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3091862520287756292#wechat_redirect) / [Zookeeper](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475#wechat_redirect)

[监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect) / [应用与服务](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3191844532553023488#wechat_redirect) / [集群管理](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3218136782744354820#wechat_redirect)

[Nginx](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1463291332122017795#wechat_redirect) / [Git](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790418411420778499#wechat_redirect) / [Tools](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1790352360813232129#wechat_redirect)[/](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3065821236393705475#wechat_redirect)[OpenStack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)

LVM逻辑卷管理是Linux对磁盘分区进行管理的一种机制，普通磁盘无法实现动态扩展，而LVM就是将物理磁盘融合成一个巨大的存储池，用户可以按需求动态的调整磁盘的容量，使磁盘容量更好的被利用。

#### LVM的组成部分

- • 物理卷(PV): 由磁盘或分区转化而成的物理分区.
- • 卷组(VG): 将多个物理卷组合在一起组成了卷组,组成同一个卷组的可以是同一个硬盘的不同分区,也可以是不同硬盘上的不同分区,我们通常把卷组理解为一块硬盘.
- • 逻辑卷(LV): 把卷组理解为硬盘的话,那么我们的逻辑卷则是硬盘上的分区,逻辑卷可以进行格式化,存储数据.
- • 物理扩展(PE): PE卷组的最小存储单元,PE所在的位置是VG卷组,即硬盘上,那么我们可以把PE理解为硬盘上的扇区,默认是4MB,可自由配置.

**创建/移除物理卷(PV)**: 使用系统中存在的/dev/sdb /dev/sdc磁盘,并将两个磁盘加入到PV物理卷组中.

```
[root@localhost ~]# ll /dev/sd[b-z]
brw-rw---- 1 root disk 8, 16 Sep 21 22:04 /dev/sdb
brw-rw---- 1 root disk 8, 32 Sep 21 22:04 /dev/sdc

[root@localhost ~]# pvcreate /dev/sdb /dev/sdc           # 此处拿2块硬盘创建
[root@localhost ~]# pvremove /dev/sdc                    # 移除/dev/sdd磁盘

[root@localhost ~]# pvs                                  #查询创建好的硬盘
  PV         VG     Fmt  Attr PSize  PFree
  /dev/sda2  centos lvm2 a--  <9.00g     0
  /dev/sdb          lvm2 ---  10.00g 10.00g
```

**创建VG卷组**: 创建VG卷组,VG卷组要在PV物理卷中选择,创建命令如下.

```
vgcreate -s [指定PE大小] [VG卷组名] [分区路径] [分区路径][.....]

[root@localhost ~]# pvs
  PV         VG     Fmt  Attr PSize  PFree
  /dev/sda2  centos lvm2 a--  <9.00g     0
  /dev/sdb          lvm2 ---  10.00g 10.00g
  /dev/sdc          lvm2 ---  10.00g 10.00g

[root@localhost ~]# vgcreate -s 4M my_vg /dev/sdb /dev/sdc        #此处就是创建一个VG卷组
[root@localhost ~]# vgs
  VG     #PV #LV #SN Attr   VSize  VFree
  centos   1   2   0 wz--n- <9.00g     0
  my_vg    2   0   0 wz--n- 19.99g 19.99g                         #这就是VG卷组,名字是my_vg
```

**添加新的PV到VG卷组**: 给当前my_vg卷组添加新的PV,也就是扩展卷组

```
vgextend [卷组名] [物理卷分区]

[root@localhost ~]# vgextend my_vg /dev/sdd                 #添加一个PV到指定卷组
[root@localhost ~]# pvs
  PV         VG     Fmt  Attr PSize   PFree
  /dev/sda2  centos lvm2 a--   <9.00g      0
  /dev/sdb   my_vg  lvm2 a--  <10.00g <10.00g
  /dev/sdc   my_vg  lvm2 a--  <10.00g <10.00g
  /dev/sdd   my_vg  lvm2 a--  <10.00g <10.00g               #已被划分到my_vg卷组
```

**移除单个PV**: 在VG卷组里移除一个PV,将/dev/sdd从my_vg卷组里移除

```
vgreduce [卷组名] [物理卷分区]

[root@localhost ~]# pvs
  PV         VG     Fmt  Attr PSize   PFree
  /dev/sda2  centos lvm2 a--   <9.00g      0
  /dev/sdb   my_vg  lvm2 a--  <10.00g <10.00g
  /dev/sdc   my_vg  lvm2 a--  <10.00g <10.00g
  /dev/sdd   my_vg  lvm2 a--  <10.00g <10.00g

[root@localhost ~]# vgreduce my_vg /dev/sdd                #将/dev/sdd从my_vg卷组里移除

[root@localhost ~]# pvs
  PV         VG     Fmt  Attr PSize   PFree
  /dev/sda2  centos lvm2 a--   <9.00g      0
  /dev/sdb   my_vg  lvm2 a--  <10.00g <10.00g
  /dev/sdc   my_vg  lvm2 a--  <10.00g <10.00g
  /dev/sdd          lvm2 ---   10.00g  10.00g
```

**移除整个VG卷组**: 将创建的my_vg彻底移除,移除整个卷组

```
[root@localhost ~]# vgs
  VG     #PV #LV #SN Attr   VSize  VFree
  centos   1   2   0 wz--n- <9.00g     0
  my_vg    2   0   0 wz--n- 19.99g 19.99g

[root@localhost ~]# vgremove my_vg                    #移除整个卷组
  Volume group "my_vg" successfully removed

[root@localhost ~]# vgs
  VG     #PV #LV #SN Attr   VSize  VFree
  centos   1   2   0 wz--n- <9.00g    0
```

**移除空闲VG卷组**: 将卷组中空闲的VG从PV中移除,也就是如果该卷组空间为空,则移除掉.

```
vgreduce -a [卷组名]

[root@localhost ~]# vgs
  VG     #PV #LV #SN Attr   VSize   VFree
  centos   1   2   0 wz--n-  <9.00g      0
  my_vg    3   0   0 wz--n- <29.99g <29.99g

[root@localhost ~]# vgreduce -a my_vg                 #只移除空卷组
[root@localhost ~]# vgs
  VG     #PV #LV #SN Attr   VSize   VFree
  centos   1   2   0 wz--n-  <9.00g      0
  my_vg    1   0   0 wz--n- <10.00g <10.00g
```

**创建LVM逻辑卷**: 创建一个LVM逻辑卷名字是my_lv并从my_vg中划分空间,划分10G空间

```
lvcreate -L [指定大小] -n [LV名字] [VG卷组:从哪个卷组里划分]

[root@localhost ~]# lvs
  LV   VG     Attr       LSize  Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  root centos -wi-ao---- <8.00g
  swap centos -wi-ao----  1.00g

[root@localhost ~]# lvcreate -L 10G -n my_lv my_vg            #创建LVM逻辑卷
[root@localhost ~]# lvs
  LV    VG     Attr       LSize  Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  root  centos -wi-ao---- <8.00g
  swap  centos -wi-ao----  1.00g
  my_lv my_vg  -wi-a----- 10.00g
```

**格式化并挂载LVM**: 测试LVM是否正常工作,在创建好LVM以后需要手动格式化

```
[root@localhost ~]# mkdir /LVM                            #首先创建一个挂载点
[root@localhost ~]# mkfs.ext4 /dev/my_vg/my_lv            #格式化LVM分区
[root@localhost ~]# mount /dev/my_vg/my_lv /LVM/          #挂载LVM
```

**LV容量增加(扩容)**: 将LV的容量增加5G的空间,需要注意扩展要先扩展LVM,然后再扩展文件系统

```
[root@localhost ~]# df -h
Filesystem               Size  Used Avail Use% Mounted on
/dev/mapper/centos-root  8.0G  1.2G  6.9G  15% /
/dev/sda1               1014M  130M  885M  13% /boot
/dev/mapper/my_vg-my_lv  9.8G   37M  9.2G   1% /LVM                  ←此处是10G

[root@localhost ~]# lvextend -L +5G /dev/my_vg/my_lv                 #执行增加命令,从VG卷组划分5G
[root@localhost ~]# resize2fs -f /dev/my_vg/my_lv                    #扩展文件系统

[root@localhost ~]# df -h                                            #验证扩展结果
Filesystem               Size  Used Avail Use% Mounted on
/dev/mapper/centos-root  8.0G  1.2G  6.9G  15% /
/dev/sda1               1014M  130M  885M  13% /boot
/dev/mapper/my_vg-my_lv   15G   41M   14G   1% /LVM                  ←此处已经从10G 增加到15G
```

**LV容量缩小(收缩)**: 将LV的容量缩小5G的空间,缩小要先卸载分区并检查分区,然后缩小文件系统,最后再缩小LVM

```
[root@localhost ~]# df -h
Filesystem               Size  Used Avail Use% Mounted on
/dev/mapper/centos-root  8.0G  1.2G  6.9G  15% /
/dev/sda1               1014M  130M  885M  13% /boot
/dev/mapper/my_vg-my_lv   15G   41M   14G   1% /LVM                 ←此处显示15G空间

[root@localhost ~]# umount /dev/my_vg/my_lv                         #卸载LVM卷组
[root@localhost ~]# e2fsck -f /dev/my_vg/my_lv                      #检查文件系统

[root@localhost ~]# resize2fs -f /dev/my_vg/my_lv 10G(减小后的大小)   #缩小文件系统
[root@localhost ~]# lvreduce -L 10G /dev/my_vg/my_lv                 #缩小LVM
Do you really want to reduce my_vg/my_lv? [y/n]: y                   #输入y

[root@localhost ~]# mount /dev/my_vg/my_lv /LVM/                    #挂载
[root@localhost ~]# df -h                                           #再次查看分区变化
Filesystem               Size  Used Avail Use% Mounted on
/dev/mapper/centos-root  8.0G  1.2G  6.9G  15% /
/dev/sda1               1014M  130M  885M  13% /boot
/dev/mapper/my_vg-my_lv  9.8G   37M  9.2G   1% /LVM                 ←此处已经从15G变成10G
```

**对LVM拍摄快照**: LVM支持快照的拍摄与恢复,快照拍摄可以使用lvcreate命令.

```
lvcreate [-s 快照] -n [快照名] -L [快照大小] [指定分区] 

[root@localhost LVM]# lvcreate -s -n mylv_back -L 200M /dev/my_vg/my_lv            #给/LVM目录拍摄快照
[root@localhost LVM]# lvs                                                          #查看快照
  LV        VG     Attr       LSize   Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  root      centos -wi-ao----  <8.00g
  swap      centos -wi-ao----   1.00g
  my_lv     my_vg  owi-aos---  10.00g
  mylv_back my_vg  swi-a-s--- 200.00m      my_lv  0.01                             ←此处就是快照
```

**对LVM恢复快照**: 回复LVM快照时,第一步需要创建一个挂载点,然后将mylv_back挂载到挂载点上,从中拷贝出来即可.

```
[root@localhost LVM]# rm -fr *                                #模拟被删除
[root@localhost LVM]# mkdir /back                             #创建挂载点
[root@localhost LVM]# mount /dev/my_vg/mylv_back /back/       #挂载备份文件
[root@localhost LVM]# cp -a /back/* ./                        #复制备份文件
[root@localhost LVM]# ls
```

> *出处：cnblogs.com/LyShark/p/10167313.html*

****👍 如果你喜欢这篇文章，请点赞并分享给你的朋友！****

**公众号读者专属技术群**

构建高质量的技术交流社群，欢迎从事后端开发、运维技术进群（**备注岗位，已在技术交流群的请勿重复添加微信好友**）。主要以技术交流、内推、行业探讨为主，请文明发言。广告人士勿入，切勿轻信私聊，防止被骗。

**扫码加我好友，拉你进群**

![](assets/img_002.jpeg)

**![](assets/img_003.gif)**

[腾讯课堂关闭的原因曝光！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247558174&idx=1&sn=6fdf039c3409ec2a2fdb7da9a2755f11&chksm=e9198102de6e081471aed6bb3c12d1280190133a8791e2f8577f337d9a9d627940c1e04a6857&scene=21#wechat_redirect)

[裁员！赔偿 N+2！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247558049&idx=1&sn=464586bbe208037d4ba053b3d341f03c&chksm=e91986bdde6e0fabefe65a42242bcfc65ffb3cf57f7a8d6889645ddc7af609d5aed8d0190840&scene=21#wechat_redirect)

[某知名SaaS服务平台宣布：取消所有HRBP岗位](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247558023&idx=1&sn=b8d04cba71a9c491251dcb8ce9ad46dc&chksm=e919869bde6e0f8da80aa63310c32bdefa3d3c6fab1cdd6a0abfd6cf602375164cd9c87df484&scene=21#wechat_redirect)

[卸载 Jenkins？事实请明，它更牛逼！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247557941&idx=1&sn=d25dff419ec0ac87c11424342fcfe177&chksm=e9198629de6e0f3fbe9ba62bcc3877b31a623ebf851547551dd566908e7e5b45caf298210f1b&scene=21#wechat_redirect)

[Linux 下多种方式实现文件共享详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247558174&idx=2&sn=b9b135e068b424bc9dc1a50a992da0bc&chksm=e9198102de6e0814e2a7d27cba005297186bb88e1a41a47efcec88136abad765db4364f2974a&scene=21#wechat_redirect)

[阿里内部员工曝料：高德大调（裁）整（员）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247557851&idx=1&sn=865d3b5ff9a91926bd2eb652fe0fc146&chksm=e91987c7de6e0ed1e786bfb61cbf74b10b1e3f45696445818c0c7cf095fb586156b29882dd74&scene=21#wechat_redirect)

[博通突然宣布！VMware 不再支持简体中文](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247557710&idx=1&sn=473f351963084a9d46fb1973e7321222&chksm=e9198752de6e0e44ea5168744b42b894d725b1d9f3d667e0c9bb4d32b7944491070df7c20938&scene=21#wechat_redirect)

[腾讯突然宣布！彻底关停](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247557638&idx=1&sn=0406f57ca784ff75e0f7cdf2704a6ba7&chksm=e919871ade6e0e0cd2a8374ae21c3e4a86e5a4eaa63d7263ed1d5a27de222c80a1f7c532d561&scene=21#wechat_redirect)

[喜大普奔！Navicat 免费了！支持 MySQL、Redis等](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247557410&idx=1&sn=87136a1ebf2e020301a9e3cad0bdd549&chksm=e919843ede6e0d2885e3834d7e56d92366ee63a79b85ab44b0aba63ca775c62aebfd26a7e33e&scene=21#wechat_redirect)

![](assets/img_004.png)

PS：因为公众号平台更改了推送规则，如果不想错过内容，记得读完点一下**“****在看****”**，加个**“****星标****”**，这样每次新文章推送才会第一时间出现在你的订阅列表里。点**“****在看****”**支持我们吧!
