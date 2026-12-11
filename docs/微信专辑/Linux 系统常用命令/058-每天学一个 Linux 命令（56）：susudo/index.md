---
title: "每天学一个 Linux 命令（56）：su/sudo"
author: "民工哥技术之路"
date: 2021-03-08
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509442&idx=3&sn=b356c2a3d76c7eba7f1211d43ad8faa6&chksm=e918c0dede6f49c869b7cac255007c236c5aeaab37eb440b4306cb0f82aca313d5159b9b10d8#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect)

**昨日推荐：**[每天学一个 Linux 命令（55）：id](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509386&idx=3&sn=2ba765d6bb2c99f48d19ffaeb9db4406&chksm=e918c096de6f498046f8b542e6dcb0571b50f27ef2b0ae1f9d644fb82b54f95aac0f7979ceea&scene=21#wechat_redirect)

## 命令简介

su 命令用于切换当前用户身份到其他用户身份。

sudo 命令用于切换用户执行权限，这个命令可使其它非 root 用户具有 root 权限。默认情况下，sudo 要求用户使用密码进行身份验证，这是用户密码，不是 root 密码。

## 语法格式

```
su [ options ] [ username ]
sudo [ options ] [ command ]
```

## 选项说明

su 命令选项

```
-c<指令>  #执行完指定的指令后，即恢复原来的身份
-f  #使shell不用去读取启动文件
-l  #切换身份时，同时变更工作目录
-m  #切换身份时，不变更环境变量
-s  #指定要执行的shell
--help     #打印帮助信息
--version  #打印版本信息
```

sudo 命令选项

```
-b  #在后台执行指令
-h  #打印帮助信息
-H  #将HOME环境变量设为新身份的HOME环境变量
-k  #结束密码的有效期限，也就是下次再执行sudo时便需要输入密码
-l  #列出目前用户可执行与无法执行的指令
-s<shell>  #执行指定的shell
-u<用户>   #以指定的用户作为新的身份
-v  #延长密码有效期限5分钟
-V  #打印版本信息
```

## 应用举例

```
#切换用户到 mingongge
[root@centos7 ~]# su - mingongge
Last login: Sun Jan 17 08:08:46 EST 2021 on pts/0

#切换到root用户后执行pwd命令后再切换至原用户
[mingongge@centos7 ~]$ su -c pwd root
Password: 
/home/mingongge
```

```
[mingongge@centos7 ~]$ sudo -i
[sudo] password for mingongge: 
mingongge is not in the sudoers file.  This incident will be reported.
#普通用户如果没有在/etc/sudoers文件里配置相关的信息，则无法执行sudo这个命令
[mingongge@centos7 ~]$ sudo -l
[sudo] password for mingongge: 
Sorry, user mingongge may not run sudo on centos7.
```

用户需要执行 sudo 命令时就需要在/etc/sudoers配置文件中配置，然后直接使用sudo + 需要执行的命令 这种组合来让自己具有管理员权限。

[每天学一个 Linux 命令（53）：who](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509225&idx=3&sn=47f683895936860348d2dd54c81436d8&chksm=e918c1f5de6f48e3ee3e3602e7c5d6b50cfe285b7e2c5598573c30ad8c82d21ddc1d7381cc87&scene=21#wechat_redirect)

[每天学一个 Linux 命令（54）：w](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=3&sn=c856c696fb93766338746cde65e5e241&chksm=e918c07cde6f496a4b5658b40b54608001c1e1079c41ef0c53e6338df0d40a1f8ae80bbf4149&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[Windows 10 要成绝唱了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509386&idx=1&sn=6a0d61bee8e02a341a7820982709a840&chksm=e918c096de6f49805034fa10801fd57874fde7d8cec1fd686215193ebf4234b27c0bf4bec175&scene=21#wechat_redirect)

[华为：鸿蒙绝不是安卓换皮！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=1&sn=481e462aee375c0322ca073a5d497b44&chksm=e918c07cde6f496ab2f46abdd84307d82f277671b32c8314d17ac5b34189a992eed76c0e1360&scene=21#wechat_redirect)

[CentOS 搭建 Vsftpd 服务，一次性成功，收藏了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=1&sn=74972358142775c0fee4c18b2692ad9e&chksm=e918c19cde6f488af62da32d41840a085df58647c4caf7feb46c5338c6c133613eca4ac391ea&scene=21#wechat_redirect)

[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)

[退了一笔钱！！！赚了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=1&sn=aa9b82c6db00ed8885637db3cf628205&chksm=e918c6d5de6f4fc3b4d1ddf7f1c0badba84696460fe688b4e0198acf7565ac6e9c1b3d0144b6&scene=21#wechat_redirect)

[Linux 系统安装 AutoFs 挂载服务](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509386&idx=2&sn=d09ab4c90de49590b787c4172923e174&chksm=e918c096de6f4980e0be8d11267364302190b855889c18cc3d3abe21b1ba78d086497b3daa11&scene=21#wechat_redirect)

[互联网公司理想的技术架构！看完我收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=2&sn=df2090cf50537fc39deb66a01276d102&chksm=e918c07cde6f496aebd53475a4b4f668fa020f414bad1b0e5a92447127fe6617e3705307d659&scene=21#wechat_redirect)

[Docker 服务终端 UI 管理工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509225&idx=2&sn=df58e5a088f56e0db6c09720317da9e3&chksm=e918c1f5de6f48e3d72df38b1f1972b99e8acf2bc860bc4f06fc7946faf8c65559e3837231d1&scene=21#wechat_redirect)

[超详细！k8s 面试题总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=2&sn=7a1541742111f5faee1716aac58bbf28&chksm=e918c19cde6f488a1e67f9a83ced62449027412e90ab349027e458c9a68c15dfdadb2843db63&scene=21#wechat_redirect)

[谁动了我的主机？之活用history命令](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=2&sn=3ad1e7174d633b6082c6357961b98f9d&chksm=e918c104de6f48128066a8ef54d2e2a276d349396d7c48ec1f86c330ab3e592bde2ab6ea1429&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
