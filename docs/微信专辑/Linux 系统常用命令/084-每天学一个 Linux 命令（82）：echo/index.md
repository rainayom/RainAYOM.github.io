---
title: "每天学一个 Linux 命令（82）：echo"
author: "民工哥技术之路"
date: 2021-03-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510620&idx=2&sn=910d398ba520e0e6be04c185556efd15&chksm=e918cf40de6f4656592da7bd9a52057af4545d3ad614ab1481238779b4f99aae43fcdec763bf#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

**推荐阅读：**[每天学一个 Linux 命令（81）：e2fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510586&idx=2&sn=23cc226808800e19df1d3769c764563e&chksm=e918cf26de6f4630483c4f06190dfcce04a4ea98f9020b26437d21e182f0c6ff08b0d2083121&scene=21#wechat_redirect)

## 命令简介

echo 命令用于打印变量，或直接将指定的字符串标准输出。

## 语法格式

```
echo [SHORT-OPTION]... [STRING]...
```

## 选项说明

```
-n  #不输出结尾的换行符
-e  #激活转义字符
\a  #发出警告声
\b  #删除前一个字符
\c  #不输出
\f  #换行但光标仍旧停留在原来的位置
\n  #换行且光标移至行首
\r  #光标移至行首，但不换行
\t  #插入tab
\v  #与\f相同
\\  #插入\字符
\nnn #插入 nnn（八进制）所代表的ASCII字符
-E   #禁止反斜杠转移
--version  #查看版本信息
--help     #查看帮助信息
```

## 应用举例

简单输出指定的字符串

```
[root@centos7 ~]# echo "欢迎关注微信公众号：民工哥技术之路"
欢迎关注微信公众号：民工哥技术之路

[root@centos7 ~]# echo -e "欢迎关注微信公众号：民工哥技术之路\nID:jishuroad\n民工哥，10多年IT老司机，《Linux系统运维指南 从入门到企业实战》作者。专注Linux系统、架构、集群、分布式、中间件等后端开源技术分享，关注回复“1024”领取技术资源大礼包一份。欢迎关注，我们一同成长"
欢迎关注微信公众号：民工哥技术之路
ID:jishuroad
民工哥，10多年IT老司机，《Linux系统运维指南 从入门到企业实战》作者。专注Linux系统、架构、集群、分布式、中间件等后端开源技术分享，关注回复“1024”领取技术资源大礼包一份。欢迎关注，我们一同成长
```

将反引号符的命令执行，然输出结果

```
[root@centos7 ~]# echo `date`
Wed Mar 24 05:23:48 EDT 2021
[root@centos7 ~]# echo 'date'
date
```

输出结果前将转义符前的字符删除（0）

```
[root@centos7 ~]# echo -e "1234567890\babcdefghijklmnopqrstuvwxyz"
123456789abcdefghijklmnopqrstuvwxyz
```

打印环境变量

```
[root@centos7 ~]# echo $PATH
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/root/bin
```

输出字符串，并设置指定的色彩![](assets/img_001.png)

```
重置=0，黑色=30，红色=31，绿色=32，黄色=33，蓝色=34，洋红=35，青色=36，白色=37
#\e[1;31m 将颜色设置为红色
#\e[0m 将颜色重置回原来的
```

打印文字时带闪动

![](assets/img_002.gif)

```
[root@centos7 ~]# echo -e "\033[31;5m 欢迎关注微信公众号：民工哥技术之路 \033[39;49;0m"
 欢迎关注微信公众号：民工哥技术之路 
[root@centos7 ~]# echo -e "\033[31;4m 欢迎关注微信公众号：民工哥技术之路 \033[39;49;0m"
 欢迎关注微信公众号：民工哥技术之路 
[root@centos7 ~]# echo -e "\033[31;7m 欢迎关注微信公众号：民工哥技术之路 \033[39;49;0m"
 欢迎关注微信公众号：民工哥技术之路 
[root@centos7 ~]# echo -e "\033[31;8m 欢迎关注微信公众号：民工哥技术之路 \033[39;49;0m"
 欢迎关注微信公众号：民工哥技术之路 
[root@centos7 ~]# echo -e "\033[32;5m 欢迎关注微信公众号：民工哥技术之路 \033[39;49;0m"
 欢迎关注微信公众号：民工哥技术之路 
[root@centos7 ~]# echo -e "\033[32;1m 欢迎关注微信公众号：民工哥技术之路 \033[39;49;0m"
 欢迎关注微信公众号：民工哥技术之路 
```

[每天学一个 Linux 命令（74）：host](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=2&sn=b052597f5f277ee1bdd4615d1a6522ee&chksm=e918cf10de6f46066a697a76f234d63cc28a84df1182fc99daeb2486b75ab9fe1d8137f23ef1&scene=21#wechat_redirect)

[每天学一个 Linux 命令（75）：mount/umount](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=3&sn=b5adbfd66005108535d961623f0708c0&chksm=e918cf10de6f4606780b4b87d0e5c5517bdc183c89062195647c44eafdc1829d9cda39f9f8cb&scene=21#wechat_redirect)

[每天学一个 Linux 命令（76）：fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=4&sn=0aaa6d577695f58beb7e6f7e740bb2a8&chksm=e918cf10de6f4606d5863e74aee919d426e9655021153c6e944b3c442c2abf652cc6be3061dc&scene=21#wechat_redirect)

[每天学一个 Linux 命令（77）：dd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=5&sn=76fec87e3bc0d05cfaf0e4b9d4c09332&chksm=e918cf10de6f4606fe9f7a3d58747cfa70f705ac76a03a82bb2a3e08b69771a199ac32a3d1ca&scene=21#wechat_redirect)

[每天学一个 Linux 命令（78）：fdisk](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=6&sn=4f08021e7678cdf302fa16852118721a&chksm=e918cf10de6f460691ae5f470a666485db6414948710dddfc65ac26844741fc227d6233acb24&scene=21#wechat_redirect)

[每天学一个 Linux 命令（79）：parted](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=7&sn=3d9f2baef5ea4f861621ff4c71da05f0&chksm=e918cf10de6f4606a4d9e59ddb6711821ed215afefc1176db44033d6c736d7ace84044d2f584&scene=21#wechat_redirect)

[每天学一个 Linux 命令（80）：mkfs](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=8&sn=7bab90cf5722d6c78dc9f1fafd5a2161&chksm=e918cf10de6f4606c1f00adda4d8b00ffe17326cc07429af87cdf6fe5881cb943dc3f91355ee&scene=21#wechat_redirect)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[2020 国内互联网公司薪酬、加班排名出炉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=1&sn=8bbe3be7e87ce5999deb1ff8f7be325f&chksm=e918cc02de6f4514da91ccd76c382b7a067d8c0e67c2d07809b5bf7bc0d43b4c9aa5ec8c1d9d&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[每天学一个 Linux 命令（81）：e2fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510586&idx=2&sn=23cc226808800e19df1d3769c764563e&chksm=e918cf26de6f4630483c4f06190dfcce04a4ea98f9020b26437d21e182f0c6ff08b0d2083121&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

[每天学一个 Linux 命令（80）：mkfs](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510540&idx=8&sn=7bab90cf5722d6c78dc9f1fafd5a2161&chksm=e918cf10de6f4606c1f00adda4d8b00ffe17326cc07429af87cdf6fe5881cb943dc3f91355ee&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
