---
title: "每天学一个 Linux 命令（21）：tree"
author: "民工哥技术之路"
date: 2021-01-18
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=3&sn=671219b562406617faf722700a60f9db&chksm=e918be80de6f3796482fc4823bba199390de4d145466d186c3f36fcfed2338f92cbe9180c181#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（20）：find](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=3&sn=c08337c2474c7878f00e478cda4d0224&chksm=e918be77de6f37613ba2f94e7fe248d73b9cb0a7b6ea09002f976b1eec06ddc7cda41c7156fd&scene=21#wechat_redirect)

## 命令简介

tree 命令的作用是以树形结构显示目录下的内容。

常用的Linux发行版系统中默认没有这个命令，你需要通过安装才可以使用：

```
#Centos
yum install tree -y
#Ubuntu
sudo apt-get install tree
```

安装完成之后就可以正常使用这个tree命令了。

## 语法格式

```
tree [选项] [目录]
```

## 选项说明

```
-a   #显示所有文件
-d   #只显示目录（名称）
-l   #显示链接文件的原始文件
-f   #显示所列出的文件或目录的完整目录路径
-i   #不以阶梯的形式显示文件或目录名称
-q   #将控制字符以?字符代替，显示文件和目录名称
-N   #直接显示文件或目录的名称
-p   #显示每个文件的权限信息
-u   #显示文件所有者或者uid
-g   #显示文件所属组或者gid
-s   #显示每个文件的大小信息
-h   #以可读的方式显示文件的大小信息
-D   #显示最后修改日期
-v   #按字母数字正序显示文件
-r   #按字母数字倒序显示文件
-t   #按最后时间排序显示文件
-C   #在文件和目录列表上加上色彩，便于区分文件类型
-P pattern    #只显示匹配正则表式的文件或目录名称
-I pattern    #与上结果相反
```

## 应用举例

```
#树形显示当前目录及其子目录下的文件及目录名称
[root@centos7 testdir]# tree
.
├── dir
│   ├── test2.txt~
│   ├── test3.txt
│   └── test3.txt.bak
├── test2.txt
└── test2.txt~

1 directory, 5 files
#只显示目录名称
[root@centos7 testdir]# tree -d
.
└── dir

1 directory
#显示目录及文件的权限信息
[root@centos7 testdir]# tree -p
.
├── [drwxr-xr-x]  dir
│   ├── [-rw-r--r--]  test2.txt~
│   ├── [-rw-r--r--]  test3.txt
│   └── [-rw-r--r--]  test3.txt.bak
├── [-rw-r--r--]  test2.txt
└── [-rw-r--r--]  test2.txt~

1 directory, 5 files
#显示几层信息2代表2层（向下）
[root@centos7 testdir]# tree -L 2
.
├── dir
│   ├── test2.txt~
│   ├── test3.txt
│   └── test3.txt.bak
├── test2.txt
└── test2.txt~

1 directory, 5 files
[root@centos7 testdir]# tree -L 1
.
├── dir
├── test2.txt
└── test2.txt~

1 directory, 2 files
```

-C 显示各种文件类型，以颜色区分![](assets/img_002.png)

```
#显示文件和目录的所有者
[root@centos7 testdir]# tree -u
.
├── [root    ]  cp -> /usr/bin/cp
├── [root    ]  dir
│?? ├── [root    ]  test2.txt~
│?? ├── [root    ]  test3.txt
│?? └── [root    ]  test3.txt.bak
├── [root    ]  test2.txt
└── [root    ]  test2.txt~

1 directory, 6 files
#显示文件和目录的所属组
[root@centos7 testdir]# tree -g
.
├── [root    ]  cp -> /usr/bin/cp
├── [root    ]  dir
│?? ├── [root    ]  test2.txt~
│?? ├── [root    ]  test3.txt
│?? └── [root    ]  test3.txt.bak
├── [root    ]  test2.txt
└── [root    ]  test2.txt~

1 directory, 6 files
#不按树形形式显示文件和目录
[root@centos7 testdir]# tree -i
.
cp -> /usr/bin/cp
dir
test2.txt~
test3.txt
test3.txt.bak
test2.txt
test2.txt~

1 directory, 6 files
[root@centos7 testdir]# tree
.
├── cp -> /usr/bin/cp
├── dir
│   ├── test2.txt~
│   ├── test3.txt
│   └── test3.txt.bak
├── test2.txt
└── test2.txt~

1 directory, 6 files
#显示文件和目录的完整路径
[root@centos7 testdir]# pwd
/root/testdir
[root@centos7 testdir]# tree -f
.
├── ./cp -> /usr/bin/cp
├── ./dir
│   ├── ./dir/test2.txt~
│   ├── ./dir/test3.txt
│   └── ./dir/test3.txt.bak
├── ./test2.txt
└── ./test2.txt~

1 directory, 6 files
[root@centos7 ~]# tree -f ./testdir/
./testdir
├── ./testdir/cp -> /usr/bin/cp
├── ./testdir/dir
│   ├── ./testdir/dir/test2.txt~
│   ├── ./testdir/dir/test3.txt
│   └── ./testdir/dir/test3.txt.bak
├── ./testdir/test2.txt
└── ./testdir/test2.txt~

1 directory, 6 files
```

tree 命令不难掌握，常用的选项不多，掌握上面的例子中的常见用法之后，在日常工作中应该是够用了。

[每天学一个 Linux 命令（19）：rm](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=3&sn=dd2e93e3858be3ae8a87d4e00d278445&chksm=e918be24de6f373224af89b3f7d74331d8c8f656b60d3b04bf2d211bb506e2743cf354fdc8a5&scene=21#wechat_redirect)

[每天学一个 Linux 命令（18）：mv](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=3&sn=d2fa26ccf8409017c6e1e0d700f7a717&chksm=e918be1fde6f370927e9f7e6715ca1875188b6ecdf9c7e02baa257cb7872da46229892e26b27&scene=21#wechat_redirect)

[每天学一个 Linux 命令（17）：chmod](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=3&sn=e141cc4838dd46f3f6f6bfe9a0ea862a&chksm=e918bfcbde6f36dd2be7ee6cdb118db02c4d49e4a7d5953f0c10fc9f290669f33f6e3b3dad17&scene=21#wechat_redirect)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

![](assets/img_006.jpeg)

[国家出手！严令禁止](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=1&sn=5e3b8c32cbe13feafbdb7a34692314b7&chksm=e918be77de6f376114d37b24a62c1fad1fbad67909bec169dc749d115ff2a8dd4b18da2f7327&scene=21#wechat_redirect)

[为啥这么多公司用 ZooKeeper？它到底解决了什么问题？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=2&sn=025f54b5fd56c4dcb453bc56fa5eedd0&chksm=e918be77de6f37619b0439c447232662cad8de97573b50f24089dc671fff711e9d71c7bba20f&scene=21#wechat_redirect)

[再见 Win10！下一代操作系统来了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=1&sn=eb39ab8557b5f2eb1b1c5cbeb7b830a5&chksm=e918be24de6f3732eb745c333924045301dfbd383a3fe46bd7bc5046bf816e9196a1bbd692e2&scene=21#wechat_redirect)

[996 违法？？？真相是这样的。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=1&sn=ad34b0a25f3c195cb67a85bf5774e030&chksm=e918be1fde6f37090713d25359ed761c3372c488d2e49e13c8d25fe040070919c631d40ec612&scene=21#wechat_redirect)

[这款国产SSH客户端很牛逼！网友直呼：666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=2&sn=d402aa5009f17a34196322e76fe007f4&chksm=e918bfcbde6f36dd2d88c9a049f063472fa8a4bb4c41968f72a96603c82f6de6355f979cd157&scene=21#wechat_redirect)

[微信出硬件了！或于春节上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=1&sn=3283c10df2814a41e23b3e130d30db6c&chksm=e918bfcbde6f36dd274ba8179dbde9c7c948ebb3c7e8deebdaedc9ce708b7c97ab19df261aff&scene=21#wechat_redirect)

[淦！又是美团。。。。这次吃相很难看](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=1&sn=2baa81b2f91f4c48885200341b93fcc9&chksm=e918bfbfde6f36a9e3b236eca2ec68c9ae9278daa518f9c8f2098fb4f1f79317ebc925748120&scene=21#wechat_redirect)

[全球最大色情网站宣布：封杀特朗普](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506525&idx=1&sn=f62a2391b5b9337ca7d4f3ab6873b0a1&chksm=e918bf41de6f3657214b067544f6bf65de6e6cfe704cf993ac4298167a1fe34111b7304ec52b&scene=21#wechat_redirect)

[Redis 6.0 集群搭建实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=2&sn=45645ef63701a94ec5d71273322a75b9&chksm=e918be1fde6f3709eaa33d9706c1e803b7816e3158f5c642fe949230094e4142d4dbc6528d0a&scene=21#wechat_redirect)

![](assets/img_007.png)

![](assets/img_008.gif)
