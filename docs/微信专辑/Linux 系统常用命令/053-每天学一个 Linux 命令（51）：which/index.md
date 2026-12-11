---
title: "每天学一个 Linux 命令（51）：which"
author: "民工哥技术之路"
date: 2021-03-03
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=4&sn=3cd884e1fc8e9c9942f4439bfe1f73c1&chksm=e918c104de6f48129c780cdd825bf8db43af3b47c08c1d3c5eb6f810332baec3e50a2e3ef656#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

**昨日推荐：**[每天学一个 Linux 命令（50）：date](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508950&idx=3&sn=9a8591bec9aaee94680b00aa8797d7ff&chksm=e918c6cade6f4fdc2c87267ae79cea42e7c020b7cb667168e6567da7a119ab3ed1268ba6af67&scene=21#wechat_redirect)

## 命令简介

which 命令用于查找并显示指定的命令的绝对路径信息，按环境变量PATH路径查找。使用 which 命令，也可以看到某个系统命令是否存在。

## 语法格式

```
which [options] [--] programname [...]
```

## 选项说明

```
-a  #打印每个匹配文件名的所有匹配路径名
-V  #打印版本信息
```

## which 退出状态

```
0 #找到了所有文件名，所有文件都是可执行的
1 #找不到一个或多个文件名，或者文件名不可执行
2 #指定的选项无效
```

## 应用举例

显示命令的完整路径

```
[root@centos7 ~]# which which
alias which='alias | /usr/bin/which --tty-only --read-alias --show-dot --show-tilde'
 /usr/bin/alias
 /usr/bin/which
[root@centos7 ~]# which ls
alias ls='ls --color=auto'
 /usr/bin/ls
[root@centos7 ~]# which pwd
/usr/bin/pwd
[root@centos7 ~]# which rz
/usr/bin/rz
[root@centos7 ~]# which ifconfig
/usr/sbin/ifconfig
```

[每天学一个 Linux 命令（48）：top](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=3&sn=acf8055d38b85b5a11f55b30e676da8a&chksm=e918c647de6f4f51b07c9f5e4f9c78e01abf8e58e2b09cb7dd10ec04c96d646050851cd6db65&scene=21#wechat_redirect)

[每天学一个 Linux 命令（49）：free](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=3&sn=855e5925882fc4137ea590f645a68f47&chksm=e918c6d5de6f4fc36587250265dcbc5901c25145483021c28ebf3bc980a24188387b8d0452e3&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[卡里刚退了一笔钱！！！小赚一波](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=1&sn=aa9b82c6db00ed8885637db3cf628205&chksm=e918c6d5de6f4fc3b4d1ddf7f1c0badba84696460fe688b4e0198acf7565ac6e9c1b3d0144b6&scene=21#wechat_redirect)

[一款好用到爆的工具！网友们直呼 666](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=1&sn=e653bf939e05f19ef1e11318fed81f9e&chksm=e918c647de6f4f51609a5e03033c77b1312f971d0598dab99bcd99bddf56447d57fe85f17ed4&scene=21#wechat_redirect)

[记住！看小电影前一定要检查一下域名是不是 HTTPS 的，不然....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=1&sn=5c159fbde47dba6e6b117523ce9402f2&chksm=e918c65ade6f4f4cdde0992c71bdb0e03d933956fd1727b00617397e96a696cf91f970191ba9&scene=21#wechat_redirect)

[超详细！Codis 入门与实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508950&idx=2&sn=3175ace2d9f6d934129a864dd885a40c&chksm=e918c6cade6f4fdcb5aa896e3a80e96e817ea8c1f4be8a8187174733e6f271d0053716ab13ea&scene=21#wechat_redirect)

[再见了，MySQL！性能被 MariaDB 吊打..](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508719&idx=1&sn=a831ad8a8d676fddd11cbb8f1779da03&chksm=e918c7f3de6f4ee5b1bb3dee36a72932e688c2099c2899b17eb28a2e28a1ea26cd76f5a92aa2&scene=21#wechat_redirect)

[速度快，性能好！压缩神器 zstd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=2&sn=5793e1cbf0cbe106e497e3dd358e3d99&chksm=e918c647de6f4f5109a2140531a948afed5881ba523563a13ec1293738eb4e9cc3e98709a334&scene=21#wechat_redirect)

[Redis 性能测试工具介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508806&idx=2&sn=82eef6b17ab3f10f1da48be91807534b&chksm=e918c65ade6f4f4c75a1a4a14d8f2b10e901b8e641c1b543e24c902b8a874beca8fb832149e5&scene=21#wechat_redirect)

[Docker 图形化管理工具使用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508774&idx=2&sn=8802a06a3f2cc1617ff5e32353b11c2d&chksm=e918c63ade6f4f2c6aeaddfad813000b9f0a3a5ae5b535f39976e47bdc1df2bbec05c337d5ca&scene=21#wechat_redirect)

[月报 | 2021 年 2 月文章汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=2&sn=a5f861421ec5ce94a23e31373a4bc20e&chksm=e918c6d5de6f4fc3866ce485bb212bee1bf1e674f65d44c0eca208fb4d91d2e19d66da157eb5&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
