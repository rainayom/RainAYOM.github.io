---
title: "每天学一个 Linux 命令（42）：unzip"
author: "民工哥技术之路"
date: 2021-02-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=3&sn=1c48f0711d935072a31a55bd22ad0fee&chksm=e918c5a8de6f4cbe59709c5987d515d3a10f3ababe7ab35429e63f79ac78be61f68a2fa2322b#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（41）：zip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=3&sn=7db862ea6cc6bb84560c31588ea2bc1a&chksm=e918c56ade6f4c7c689300dcd039f67c2274a12e2c7dd9d230a35cbb85136e0f321e841ed014&scene=21#wechat_redirect)

## 命令简介

unzip 命令用于解压由zip命令压缩的压缩包文件。

```
#Debian/Ubuntu安装
apt-get install unzip

#CentOS安装
[root@centos7 ~]# unzip 
-bash: unzip: command not found
[root@centos7 ~]# yum install unzip -y
```

## 语法格式

```
unzip [ OPTIONS ] file[.zip] [file(s) ...]
```

## 选项说明

```
-c  #将解压缩的结果输出，并对字符做适当的转换
-f  #更新现有的文件
-l  #列出压缩文件内所包含的文件
-p  #将解压缩的结果显示到屏幕上，但不执行任何的转换
-t  #检查压缩文件是否正确；
-u  #除了更新现有的文件外，也会将压缩文件中的其他文件解压缩到目录中
-v  #显示详细的信息
-z  #仅显示压缩文件的备注信息
-a  #对文本文件进行必要的字符转换
-b  #不对文本文件进行字符转换
-C  #压缩文件名称区分大小写
-j  #不处理压缩文件中原有的目录路径
-L  #将压缩文件中的全部文件名改为小写
-M  #将输出结果再交给more程序处理
-n  #解压缩时不覆盖原有的文件
-o  #unzip执行后覆盖原有的文件，不提示
-P<密码>  #使用zip的密码选项
-q  #不显示任何命令执行过程信息
-s  #将文件名中的空白字符转换为底线字符
-d<目录>  #将解压缩后存至指定的目录下
-x<文件>  #指定不要处理.zip压缩文件中的哪些文件
-Z  #unzip -Z相当于执行zipinfo命令
```

## 应用举例

解压一个文件

```
[root@centos7 testdir]# unzip mingongge.zip
```

查看一个压缩文件但不解压

```
[root@centos7 testdir]# unzip -v mingongge.zip 
Archive:  mingongge.zip
 Length   Method    Size  Cmpr    Date    Time   CRC-32   Name
--------  ------  ------- ---- ---------- ----- --------  ----
      59  Stored       59   0% 01-16-2021 12:15 b32621da  cest.txt.gz
      57  Stored       57   0% 01-16-2021 12:12 cbda1ce8  cuttest.txt.gz
       0  Stored        0   0% 01-16-2021 16:18 00000000  dir/
       0  Stored        0   0% 01-16-2021 16:18 00000000  file
      81  Stored       81   0% 01-16-2021 09:55 da9f2476  mingongge1.txt.gz
      51  Stored       51   0% 01-16-2021 03:36 8fdf382e  mingongge2.txt.gz
      87  Stored       87   0% 01-16-2021 09:59 982ab7bb  mingongge.txt.md5.gz
      65  Stored       65   0% 01-16-2021 10:19 17350869  sort.cut.txt.gz
--------          -------  ---                            -------
     400              400   0%                            8 files
```

指定解压后的文件存放目录

```
[root@centos7 testdir]# unzip -n mingongge.zip -d /tmp/
Archive:  mingongge.zip
 extracting: /tmp/cest.txt.gz        
 extracting: /tmp/cuttest.txt.gz     
   creating: /tmp/dir/
 extracting: /tmp/file               
 extracting: /tmp/mingongge1.txt.gz  
 extracting: /tmp/mingongge2.txt.gz  
 extracting: /tmp/mingongge.txt.md5.gz  
 extracting: /tmp/sort.cut.txt.gz    
[root@centos7 testdir]# ll /tmp/
total 24
-rw-r--r-- 1 root root 59 Jan 16 12:15 cest.txt.gz
-rw-r--r-- 1 root root 57 Jan 16 12:12 cuttest.txt.gz
drwxr-xr-x 2 root root  6 Jan 16 16:18 dir
-rw-r--r-- 1 root root  0 Jan 16 16:18 file
-rw-r--r-- 1 root root 81 Jan 16 09:55 mingongge1.txt.gz
-rw-r--r-- 1 root root 51 Jan 16 03:36 mingongge2.txt.gz
-rw-r--r-- 1 root root 87 Jan 16 09:59 mingongge.txt.md5.gz
-rw-r--r-- 1 root root 65 Jan 16 10:19 sort.cut.txt.gz
```

[每天学一个 Linux 命令（38）：vi/vim](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507677&idx=3&sn=caf553401c93052b49780bfdec0afa96&chksm=e918bbc1de6f32d7941cff5c9fcedb971a6c2372b6e253fcf3f3e16445975a3dc9ff0515ccfe&scene=21#wechat_redirect)

[每天学一个 Linux 命令（39）：tar](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507900&idx=2&sn=968de5395cc1524af561db8a300725a9&chksm=e918baa0de6f33b638378a9bb6b1eea78fb1033b4e97ae7082a65bf01fe161ff094d70e6e247&scene=21#wechat_redirect)

[每天学一个 Linux 命令（40）：gzip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=2&sn=a76e5216155c9d43b26073f1ae5acc6b&chksm=e918bacbde6f33dde93462e2d0db0d2d2be9df8308cbc5f7cf978d85205652bd2dc6f620308a&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见了，收费的 Navicat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=1&sn=19020fa5c68494383a14b2f08cd5f273&chksm=e918c56ade6f4c7c5781b0725ae8be8fecb2fed82ece41e17b679f0f304fd27275b17f08e0ed&scene=21#wechat_redirect)

[入职腾讯第九年，我辞职了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=1&sn=8a8f23ee362263c2125486b9a5ff9f77&chksm=e918bacbde6f33ddd8cd8a2fad15509acf1b05370561b03bad9d1cebad10cbd07816cd7873b1&scene=21#wechat_redirect)

[8000 亿元！你贡献了多少？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507889&idx=1&sn=e9fdb7b4c440b24315a3f818ecd1b533&chksm=e918baadde6f33bbc0df4cb78ec6241bf52b3efa0b123df0a59347f26b5cb89d3b80e8f1970a&scene=21#wechat_redirect)

[公务员 or 996 ？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507877&idx=1&sn=511fefba71c176c497b62cf43c231fcf&chksm=e918bab9de6f33aff7ff9d1bbcabb2f4ceff7c413f3272cc7c3896c6a2961f4a206228ed21c6&scene=21#wechat_redirect)

[墙裂推荐！一款 VM 大规模集群管理工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507820&idx=1&sn=a55c236395733255f663fe636d35fde4&chksm=e918ba70de6f33664d92bffb6e64befaf3f5c5ab1f5f4558e3af270f0cdf500e89776976f239&scene=21#wechat_redirect)

[搞懂 ELK 并不是一件特别难的事](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=2&sn=ece0982f917d9c1c066bd9cd561a049f&chksm=e918c56ade6f4c7c957ce5e3791b8ec7107fefeaff554c6c1168fb2c1fbefdd2f8d683546bf3&scene=21#wechat_redirect)

[超详细！kafka 入门最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507677&idx=2&sn=213a27d76ff4d83e7ba80431d7b80b60&chksm=e918bbc1de6f32d7067d76179212371f6040805c78809e911a6486c72f936a75d54cb492d4d2&scene=21#wechat_redirect)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
