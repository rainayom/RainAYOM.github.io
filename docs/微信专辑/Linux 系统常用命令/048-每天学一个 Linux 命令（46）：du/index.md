---
title: "每天学一个 Linux 命令（46）：du"
author: "民工哥技术之路"
date: 2021-02-26
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508774&idx=3&sn=54843e2fcc2592025a0450569ea511e7&chksm=e918c63ade6f4f2c051b7ef35342077b06bc310a05cf40a949180913762edf961e1dbff08f6d#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

## 命令简介

du 命令用于显示每个文件和目录使用磁盘空间大小，du 会显示指定的目录或文件所占用的磁盘空间大小。还可以利用 du 命令，可以快速的查找 Linux 下的大目录。

## 命令语法

```
du [OPTION]... [FILE]...
```

## 选项说明

```
-a  #显示目录中所有文件的大小
-b  #显示目录或文件大小时，以byte为单位。
-c  #除了显示个别目录或文件的大小外，同时也显示所有目录或文件的总和
-D  #显示指定符号连接的源文件大小
-h  #以K，M，G为单位，提高可读性
-H  #与-h参数相同，但以1000为换算单位
-k  #以1024 bytes为单位
-l  #重复计算硬件连接的文件
-L<符号连接>  #显示选项中所指定符号连接的源文件大小
-m  #以1MB为单位
-s  #只显示总和
-S  #显示指定目录的大小，但是不显示其子目录
--exclude=<目录或文件> #忽略指定的目录或文件
--max-depth=<目录层数> #超过指定层数的目录后，忽略
--help  #打印帮助信息
--version  #打印版本信息
```

## 应用举例

显示目录或者文件所占用的磁盘空间

```
[root@centos7 testdir]# du
0 ./dir
28 .
[root@centos7 testdir]# du -h *.gz
4.0K cest.txt.gz
4.0K cuttest.txt.gz
4.0K mingongge1.txt.gz
4.0K mingongge2.txt.gz
4.0K mingongge.txt.md5.gz
4.0K sort.cut.txt.gz
[root@centos7 testdir]# du -a
4 ./cest.txt.gz
4 ./cuttest.txt.gz
4 ./mingongge1.txt.gz
4 ./mingongge2.txt.gz
4 ./mingongge.txt.md5.gz
4 ./sort.cut.txt.gz
0 ./dir
0 ./file
4 ./mingongge.zip
28 .
```

显示指定文件所占的磁盘空间

```
[root@centos7 ~]# du test.txt
4 test.txt
[root@centos7 ~]# du -h test.txt
4.0K test.txt
```

查看大目录

```
[root@centos7 ~]# du -h --max-depth=1
0 ./.pki
38M ./goinception
46M ./httpd-2.4.46
28K ./testdir
114M .

[root@centos7 ~]# du -h --max-depth=1 |sort -nr
114M .
46M ./httpd-2.4.46
38M ./goinception
28K ./testdir
0 ./.pki
```

[每天学一个 Linux 命令（43）：dmesg](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=3&sn=78bab0f942a6fb0c5697bee6a33794f1&chksm=e918c4b5de6f4da3ac087b1c5cb9ca3885fed6811d9b6b79fefc32160bb19dce00b61ff1d828&scene=21#wechat_redirect)

[每天学一个 Linux 命令（44）：uptime](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=3&sn=aa63ec3aaf8bf38c778a3daa52ab0d4b&chksm=e918c742de6f4e5491248378c8c7e7c122f2133d506f2c95175b8d7ff508f44f6f64ac238b0b&scene=21#wechat_redirect)

[每天学一个 Linux 命令（45）：stat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=3&sn=1385f0387df3ef9840e0f50c35897ec5&chksm=e918c7f3de6f4ee540888face974bc808da1d35ea7880e0bf9ca9aa6dd7b23f7bfb155a5d3f5&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见了，MySQL！性能被 MariaDB 吊打..](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=1&sn=a831ad8a8d676fddd11cbb8f1779da03&chksm=e918c7f3de6f4ee5b1bb3dee36a72932e688c2099c2899b17eb28a2e28a1ea26cd76f5a92aa2&scene=21#wechat_redirect)

[再见了，收费的 Navicat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=1&sn=19020fa5c68494383a14b2f08cd5f273&chksm=e918c56ade6f4c7c5781b0725ae8be8fecb2fed82ece41e17b679f0f304fd27275b17f08e0ed&scene=21#wechat_redirect)

[入职腾讯第九年，我辞职了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=1&sn=8a8f23ee362263c2125486b9a5ff9f77&chksm=e918bacbde6f33ddd8cd8a2fad15509acf1b05370561b03bad9d1cebad10cbd07816cd7873b1&scene=21#wechat_redirect)

[Linux 网卡 bond 的七种模式详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=2&sn=f2a5ba2d0c6a21a9c5f45fd6e24e8ea9&chksm=e918c7f3de6f4ee57a661660316d8fba13a4bf67e1a135ced74886d5d6337e95511110db903a&scene=21#wechat_redirect)

[Ceph 架构及性能优化](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=2&sn=dcf3d9ba077cb0add5fe01e65507d3fa&chksm=e918c742de6f4e54625383972b6b3de2c69f95918586aa78f1dcac15b1d153a3137ab921d8a3&scene=21#wechat_redirect)

[图文详解 Git 工作原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=2&sn=36bcbd46a1539d2939ca4dce9a0828da&chksm=e918c4b5de6f4da378ad358fdb7c3e812b94aa508457cf837ab6247b45fd1718fc90b389abfa&scene=21#wechat_redirect)

[采用 jenkins pipeline 实现自动构建并部署至 k8s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=2&sn=2ac39b210daa1a5c348cefc82aaddecc&chksm=e918c5a8de6f4cbe312a64cfa171d1f0ebbb3d7fde9c0ea8b52f2933ec66b92bc7d853b3808c&scene=21#wechat_redirect)

[搞懂 ELK 并不是一件特别难的事](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=2&sn=ece0982f917d9c1c066bd9cd561a049f&chksm=e918c56ade6f4c7c957ce5e3791b8ec7107fefeaff554c6c1168fb2c1fbefdd2f8d683546bf3&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
