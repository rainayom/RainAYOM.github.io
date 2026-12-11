---
title: "每天学一个 Linux 命令（45）：stat"
author: "民工哥技术之路"
date: 2021-02-25
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=3&sn=1385f0387df3ef9840e0f50c35897ec5&chksm=e918c7f3de6f4ee540888face974bc808da1d35ea7880e0bf9ca9aa6dd7b23f7bfb155a5d3f5#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

**昨日推荐：**[每天学一个 Linux 命令（44）：uptime](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=3&sn=aa63ec3aaf8bf38c778a3daa52ab0d4b&chksm=e918c742de6f4e5491248378c8c7e7c122f2133d506f2c95175b8d7ff508f44f6f64ac238b0b&scene=21#wechat_redirect)

## 命令简介

stat 命令用于显示文件或文件系统的状态。

## 命令语法

```
stat [OPTION]... FILE...
```

文件：指定要显示信息的普通文件或者文件系统对应的设备文件名

## 选项说明

```
-L  #支持符号连接
-f  #显示文件系统状态而非文件状态
-t  #以简洁方式输出信息
-c  #使用指定的格式而不是默认格式
-Z  #打印 SELinux 安全上下文
--help  #打印帮助信息
--version  #打印的版本信息
```

## 应用举例

查看文件test.txt详细信息

```
[root@centos7 ~]# stat test.txt
  File: ‘test.txt’
  Size: 140        Blocks: 8          IO Block: 4096   regular file
Device: fd00h/64768d Inode: 33575001    Links: 1
Access: (0644/-rw-r--r--)  Uid: (    0/    root)   Gid: (    0/    root)
Access: 2021-01-16 11:34:32.000000000 -0500
Modify: 2021-01-16 11:32:55.000000000 -0500
Change: 2021-01-16 11:38:17.157156882 -0500
 Birth: -
 
[root@centos7 ~]# stat -f test.txt
  File: "test.txt"
    ID: fd0000000000 Namelen: 255     Type: xfs
Block size: 4096       Fundamental block size: 4096
Blocks: Total: 4452864    Free: 3984106    Available: 3984106
Inodes: Total: 8910848    Free: 8860529

[root@centos7 ~]# stat -t test.txt
test.txt 140 8 81a4 0 0 fd00 33575001 1 0 0 1610814872 1610814775 1610815097 0 4096
```

获取文件权限的数字

```
[root@centos7 ~]# stat test.txt |awk 'NR==4' |awk -F '[(0/]' '{print $3}'
644
[root@centos7 ~]# stat test.txt |awk 'NR==4' |cut -c 11-13 
644
[root@centos7 ~]# stat test.txt |sed -n '4p' |cut -c 11-13 
644
[root@centos7 ~]# stat -c %a test.txt
644
```

文件有效格式说明

```
The valid format sequences for files (without --file-system):

  %a   #显示8进制访问权限
  %A   #可读格式的访问权限
  %b   #可分配的块数
  %B   #每个块的字节大小
  %C   #SELinux安全上下文字符串
  %d   #设备编号（十进制）
  %D   #设备编号（十六进制）
  %f   #文件类型（十六进制）
  %F   #文件类型
  %g   #所有者的组ID
  %G   #所有者的组名
  %h   #硬链接数
  %i   #inode号
  %m   #挂载点
  %n   #文件名
  %N   #带引号的文件名，如果有软链接则取消引用
  %o   #IO块大小
  %s   #总大小（以字节为单位）
  %t   #十六进制的主要设备类型
  %T   #次设备类型（十六进制）
  %u   #所有者的用户ID
  %U   #所有者的用户
  %x   #最后访问时间
  %X   #最后访问时间（以秒为单位）
  %y   #最后修改时间
  %Y   #最后修改时间（以秒为单位）
  %z   #最后更改时间
  %Z   #最后更改时间（以秒为单位）
```

文件系统有效格式说明：

```
Valid format sequences for file systems:

  %a   #非超级用户可用的空闲块
  %b   #文件系统中的数据块总数
  %c   #文件系统中的文件节点总数
  %d   #文件系统中的空闲文件节点
  %f   #文件系统中的空闲块
  %i   #十六进制文件系统ID
  %l   #文件名的最大长度
  %n   #文件名
  %s   #最佳传输块大小
  %t   #十六进制的形式输入
  %T   #以易读的形式输入
```

```
[root@centos7 ~]# stat -f /dev/sda
  File: "/dev/sda"
    ID: 0        Namelen: 255     Type: tmpfs
Block size: 4096       Fundamental block size: 4096
Blocks: Total: 121517     Free: 121517     Available: 121517
Inodes: Total: 121517     Free: 121132
```

[每天学一个 Linux 命令（42）：unzip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=3&sn=1c48f0711d935072a31a55bd22ad0fee&chksm=e918c5a8de6f4cbe59709c5987d515d3a10f3ababe7ab35429e63f79ac78be61f68a2fa2322b&scene=21#wechat_redirect)

[每天学一个 Linux 命令（43）：dmesg](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=3&sn=78bab0f942a6fb0c5697bee6a33794f1&chksm=e918c4b5de6f4da3ac087b1c5cb9ca3885fed6811d9b6b79fefc32160bb19dce00b61ff1d828&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见了，收费的 Navicat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=1&sn=19020fa5c68494383a14b2f08cd5f273&chksm=e918c56ade6f4c7c5781b0725ae8be8fecb2fed82ece41e17b679f0f304fd27275b17f08e0ed&scene=21#wechat_redirect)

[入职腾讯第九年，我辞职了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=1&sn=8a8f23ee362263c2125486b9a5ff9f77&chksm=e918bacbde6f33ddd8cd8a2fad15509acf1b05370561b03bad9d1cebad10cbd07816cd7873b1&scene=21#wechat_redirect)

[8000 亿元！你贡献了多少？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507889&idx=1&sn=e9fdb7b4c440b24315a3f818ecd1b533&chksm=e918baadde6f33bbc0df4cb78ec6241bf52b3efa0b123df0a59347f26b5cb89d3b80e8f1970a&scene=21#wechat_redirect)

[采用 jenkins pipeline 实现自动构建并部署至 k8s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=2&sn=2ac39b210daa1a5c348cefc82aaddecc&chksm=e918c5a8de6f4cbe312a64cfa171d1f0ebbb3d7fde9c0ea8b52f2933ec66b92bc7d853b3808c&scene=21#wechat_redirect)

[搞懂 ELK 并不是一件特别难的事](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=2&sn=ece0982f917d9c1c066bd9cd561a049f&chksm=e918c56ade6f4c7c957ce5e3791b8ec7107fefeaff554c6c1168fb2c1fbefdd2f8d683546bf3&scene=21#wechat_redirect)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

[图文详解 Git 工作原理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=2&sn=36bcbd46a1539d2939ca4dce9a0828da&chksm=e918c4b5de6f4da378ad358fdb7c3e812b94aa508457cf837ab6247b45fd1718fc90b389abfa&scene=21#wechat_redirect)

[Ceph 架构及性能优化](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508574&idx=2&sn=dcf3d9ba077cb0add5fe01e65507d3fa&chksm=e918c742de6f4e54625383972b6b3de2c69f95918586aa78f1dcac15b1d153a3137ab921d8a3&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
