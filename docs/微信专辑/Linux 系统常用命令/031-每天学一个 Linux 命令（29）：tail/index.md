---
title: "每天学一个 Linux 命令（29）：tail"
author: "民工哥技术之路"
date: 2021-01-26
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=3&sn=e57cb89d8d5b03dc6e7c5d6a1a44e52c&chksm=e918b872de6f3164fff81dd8526843e39bbacdc7a7dd7387af80bcfa8cb2b22881d5faeedada#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（28）：ln](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=3&sn=b678598cf12ead6196b43d29f0a14094&chksm=e918b84ade6f315ccb1f2be94bd90fa06cab84765c5e6ada4f367d7dc630f741253e6751dd86&scene=21#wechat_redirect)

## 命令简介

tail 显示文件内容的尾部，默认也是显示指定文件的末尾10行。

tail 命令还可以查看文件实时写入的数据，例如，我们常用它来查看应用运行的日志文件，可以动态实时显示应用运行所产生的日志，便于排错或查看应用运行是否正常。

## 命令格式

```
tail [选项] [链接文件名]
tail [OPTION] [LINKNAME]
```

## 选项说明

```
-f #显示文件最新追加的内容，实时动态展示一个文件的写入数据
-n<N> #输出文件的尾部N（N位数字）行内容。
--pid=<进程号>  #与“-f”选项配合，如果指定进程号的进程终止后，自动退出
-v  #显示文件名信息
-q  #不显示文件名信息
--help     #打印帮助信息
--version  #打印版本信息
```

## 应用举例

```
#显示文件mingongge从第200行至文件末尾的内容
tail -n +200 mingongge
 
#显示文件mingongge的最后100个字符
[root@centos7 ~]# tail -c 100 mingongge
 
#显示mingongge.log最后的250行
[root@centos7 ~]# tail -250 mingongge.log 
 
#实时展示mingongge.log文件的写入数据
[root@centos7 ~]# tail -f mingongge.log 

#带文件名与不带文件名举例
[root@centos7 ~]# tail -v -n 10 /etc/passwd /etc/shadow
==> /etc/passwd <==
operator:x:11:0:operator:/root:/sbin/nologin
games:x:12:100:games:/usr/games:/sbin/nologin
ftp:x:14:50:FTP User:/var/ftp:/sbin/nologin
nobody:x:99:99:Nobody:/:/sbin/nologin
systemd-network:x:192:192:systemd Network Management:/:/sbin/nologin
dbus:x:81:81:System message bus:/:/sbin/nologin
polkitd:x:999:998:User for polkitd:/:/sbin/nologin
sshd:x:74:74:Privilege-separated SSH:/var/empty/sshd:/sbin/nologin
postfix:x:89:89::/var/spool/postfix:/sbin/nologin
chrony:x:998:996::/var/lib/chrony:/sbin/nologin

==> /etc/shadow <==
operator:*:17834:0:99999:7:::
games:*:17834:0:99999:7:::
ftp:*:17834:0:99999:7:::
nobody:*:17834:0:99999:7:::
systemd-network:!!:18494::::::
dbus:!!:18494::::::
polkitd:!!:18494::::::
sshd:!!:18494::::::
postfix:!!:18494::::::
chrony:!!:18494::::::
[root@centos7 ~]# tail -q -n 10 /etc/passwd /etc/shadow
operator:x:11:0:operator:/root:/sbin/nologin
games:x:12:100:games:/usr/games:/sbin/nologin
ftp:x:14:50:FTP User:/var/ftp:/sbin/nologin
nobody:x:99:99:Nobody:/:/sbin/nologin
systemd-network:x:192:192:systemd Network Management:/:/sbin/nologin
dbus:x:81:81:System message bus:/:/sbin/nologin
polkitd:x:999:998:User for polkitd:/:/sbin/nologin
sshd:x:74:74:Privilege-separated SSH:/var/empty/sshd:/sbin/nologin
postfix:x:89:89::/var/spool/postfix:/sbin/nologin
chrony:x:998:996::/var/lib/chrony:/sbin/nologin
operator:*:17834:0:99999:7:::
games:*:17834:0:99999:7:::
ftp:*:17834:0:99999:7:::
nobody:*:17834:0:99999:7:::
systemd-network:!!:18494::::::
dbus:!!:18494::::::
polkitd:!!:18494::::::
sshd:!!:18494::::::
postfix:!!:18494::::::
chrony:!!:18494::::::
```

基础入门必备命令之一，非常简单易学，掌握这些就够了。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[马云消失后首次露面！神态似有疲惫](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507194&idx=1&sn=57d4782f7cb5db85028dac0fdff21746&chksm=e918b9e6de6f30f0bdfc8ae24ae18c9144c39631176063c6c9fed2b2df418d6d0a5e272789d5&scene=21#wechat_redirect)

[大更新！微信 8.0 来啦](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=1&sn=f69a0c7c812b64e6f26b2aaa7ac90713&chksm=e918b9b6de6f30a0c793b6da2e039260ce5c213ba75c0a5915102ed6fd0afa317f890afdd1f4&scene=21#wechat_redirect)

[配置 Linux 的时钟同步](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=2&sn=dcad7b3d72169b5f9ae8730acff854e3&chksm=e918b84ade6f315c299437c3baba4fc9e25294e7b4586432ace56e4c71487ceac273be9098d2&scene=21#wechat_redirect)

[Flash 已死？莫慌！中国特供版来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507001&idx=1&sn=5fe3c50a333f53ed560db9b1c0d8c38a&chksm=e918b925de6f303307ef37b660b1c4fbe9492526fd441a8684c83f849b69a71bee98965dc471&scene=21#wechat_redirect)

[高性能 Nginx HTTPS 调优！为 HTTPS 提速 30%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)

[小米经营十年的软件倒了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506972&idx=1&sn=5b3f0fd865cc8bb62787d02b632d50f3&chksm=e918b900de6f3016fcf0c1f34a7d0176f4a8c835285f4dd33ba2744ec576966c53349958b4e9&scene=21#wechat_redirect)

[字节跳动的无奈！20 亿打水漂](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506844&idx=1&sn=5a199d9e09083edee9d6d556a5b1ca4d&chksm=e918be80de6f3796be70d45ad0f1683fb46a484b65c99ca7f559efbd128e13c81651c9ea91df&scene=21#wechat_redirect)

[Linux 的安全合规性检查和加固](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=2&sn=d1f59a9b0d1dbdf596ec8228bf602498&chksm=e918b9b6de6f30a09ee2454c5ead254ffde4cfb3bc4f45f16e33b39d32e94cb6d3d9cb25afa4&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
